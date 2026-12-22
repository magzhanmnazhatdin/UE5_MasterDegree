# Шпаргалка к защите: ДЗ №7 (Inventory) и Endterm (враги и AI)

Проект: UE 5.8, только Blueprints, карта `L_Sandbox`. Ветка git: `feature/endterm-combat`.
Всё ниже считано из редактора (графы, значения по умолчанию, свойства нод) без запуска игры. Пометка **неточно** значит, что инструмент чтения графов мог потерять деталь. Пометка **замечание** значит расхождение с текстом задания или странность, о которой стоит знать заранее.

## Что лежит в Docs
| Файл | Что это |
|---|---|
| `Docs/DEFENSE_GUIDE.md` | этот файл: как всё устроено, по ассетам |
| `Docs/ENDTERM_NOTES.md` | краткая сводка по Endterm; обновлена, актуальные подробности в этом файле |
| `Docs/AUDIT_UNUSED.md` | аудит лишнего и подозрительного в блюпринтах |
| `SourceAssets/Data/DT_Items.csv` | исходник таблицы предметов (импортируется в `DT_Items`) |
| `SourceAssets/Animations/*.fbx` | исходные Mixamo-клипы hit-реакций игрока |

## Что проверить до защиты (самое важное)
1. **Stamina Drink (ItemId 2)** теперь размещён в `L_Sandbox` в точке (410, -440), так что выносливость можно восстановить (в Tick регенерации нет, только Drink или респаун).
2. В уровне **1 Brute и 1 Runner** (проверено в редакторе). Это нормально для задания: два потомка по одному экземпляру. Если нужно "по два", скопируйте актёров в уровне.
3. **Подтверждено чтением графа: `BP_Door` кастует к `BP_Swat`, а `BP_PlayerCharacter` наследуется от `Character`, а не от `BP_Swat`.** Cast к `BP_Swat` для игрока провалится, и дверь (и, судя по аудиту, остальные интерактивные BP) на игрока не среагирует. К ДЗ №7 и Endterm это не относится, но если покажете двери, они не откроются. Не исправлялось, ждёт решения владельца.
4. Полный бой (игрок бьёт врагов, враги умирают, игрок умирает) в этом проходе не запускался: все выводы по чтению графов и свойств (редактор был открыт, PIE я не запускал). В `ENDTERM_NOTES.md` раньше стояла запись о PIE-проверке боя, но проверить её по текущему коду я не могу.
5. Ветка `feature/endterm-combat` только локальная; Behavior Tree и `BTT_*` (`BT_Enemy`, `BTT_Chase`, `BTT_Patrol`, `BTT_ClearKey`) пока в git не закоммичены (untracked), как и часть правок ассетов.

---

# Часть A. ДЗ №7: Inventory


Проект: UE 5.8, только Blueprints. Уровень: `/Game/Maps/L_Sandbox`. Все данные ниже прочитаны из редактора (read-only). Пометки: **неточно** — не уверен на 100% (DSL-отображение теряет часть значений); **замечание** — расхождение с текстом ДЗ или странность.

---

## A. 1. Обзор и соответствие требованиям

Архитектура одной фразой: вся логика инвентаря живёт в **компоненте `BP_InventoryComponent`** на `BP_PlayerCharacter`. Предметы — это актёры `BP_ItemPickup`, их параметры (имя, тип, урон, меши, материалы) берутся из **DataTable `DT_Items`** по `ItemId`. Инвентарь — это массив ссылок на актёры-предметы (`Slots`), максимум `Capacity = 6`. Подобранный предмет не уничтожается, а прячется; выброшенный — показывается и ставится перед игроком.

| Требование ДЗ | Где реализовано |
|---|---|
| Инвентарь фиксированного размера | `BP_InventoryComponent.Capacity = 6`, массив `Slots` (Array of BP_ItemPickup); проверка в `TryPickup` |
| Предмет нельзя поднять -> не уничтожать + сообщение | `TryPickup`: ветка "полон" вызывает `ShowMsg("Inventory is full (6/6)! Cannot pick up <имя> - drop something first (G)")`, предмет остаётся в мире |
| >= 10 типов предметов с разными мешами/материалами (расходники, не расходуемые, оружие) | `DT_Items`: 11 строк (ID 0..10): 4 расходника, 3 квестовых, 4 оружия. Меши/материалы — в колонках meshA/B/C, materialA/B/C |
| Подобрать | `TryPickup` (клавиша E, `IA_Pickup`) + `FindNearest` |
| Выбросить | `DropSelected` (клавиша G, `IA_Drop`) |
| Использовать/расходовать | `UseSelected` (F, `IA_Use`) -> `Consume` |
| Снаряжение по снарядам тратит патроны | `Attack` (ЛКМ) для weaponType 1: `Ammo - 1`, `Fire` спавнит `BP_Projectile` |
| Ближний бой тратит выносливость за удар | `Attack` для weaponType 2: `Stamina -= Cost (20)`, затем `MeleeHit` |
| Перезарядка / восполнение выносливости / лечение | `Reload` (R), `UseSelected` для ItemId 3 (патроны), 2 (выносливость), 0 и 1 (HP) |
| Песочница с дамажимым манекеном и хёртбоксом | `L_Sandbox`: 2x `BP_TrainingDummy` (`BP_HW7Dummy_*`) и 1x `BP_Hurtbox` (`BP_HW7Hurtbox_0`) |

---

## A. 2. Ассеты

### A2.1 `/Game/Blueprints/Items/DT_Items` (DataTable, struct `S_ItemData`)

Назначение: единый источник данных о предметах. Имя строки = `ItemId` в виде строки ("0".."10"). Поля struct `S_ItemData`: `itemName`, `kind`, `weaponType`, `value`, `cost`, `damage`, `magSize`, `meshA/B/C`, `materialA/B/C`, `transformA/B/C`, `showB`, `showC`.

Смысл полей:
- `kind`: 0 = расходуемый, 1 = нерасходуемый (квестовый), 2 = оружие.
- `weaponType`: 0 = нет, 1 = огнестрельное/метательное (тратит патроны), 2 = ближний бой (тратит выносливость). (Есть ещё `E_WeaponType` — см. 2.7.)
- `value`: для расходников — сколько восстановить/добавить.
- `cost`: для оружия — цена применения (патрон = 1 на выстрел; для топора = 20 выносливости за удар).
- `damage`, `magSize` — урон и размер магазина.

| ID | Название | kind | weaponType | value | cost | damage | magSize | Меши (A / B / C), материалы |
|---|---|---|---|---|---|---|---|---|
| 0 | Medkit | 0 | 0 | 60 | 0 | 0 | 0 | A: Cube (MI_White), B: Cube (MI_Red), C: Cube (MI_Red) — белая коробка с красным крестом |
| 1 | Health Potion | 0 | 0 | 25 | 0 | 0 | 0 | A: Sphere (MI_RedGlow), B: Cylinder (MI_Gray) |
| 2 | Stamina Drink | 0 | 0 | 50 | 0 | 0 | 0 | A: Cylinder (MI_Green), B: Cylinder (MI_White) |
| 3 | Ammo Box | 0 | 0 | 30 | 0 | 0 | 0 | A: Cube (MI_Orange), B,C: Cylinder (MI_Yellow) — "патроны" |
| 4 | Gold Key | 1 | 0 | 0 | 0 | 0 | 0 | A: Cylinder, B: Sphere, C: Cube (все MI_Gold) |
| 5 | Crystal | 1 | 0 | 0 | 0 | 0 | 0 | A,B: Cone (MI_Purple) |
| 6 | Pistol | 2 | 1 | 0 | 1 | 15 | 12 | A: `SM_Pistol` (свой материал меша; поле material = None) |
| 7 | Rifle | 2 | 1 | 0 | 1 | 12 | 30 | A: `SM_Rifle` |
| 8 | Grenade Launcher | 2 | 1 | 0 | 1 | 60 | 4 | A: `SM_GrenadeLauncher` |
| 9 | Battle Axe | 2 | 2 | 0 | 20 | 30 | 0 | A: `SM_Axe` |
| 10 | Ancient Coin | 1 | 0 | 0 | 0 | 0 | 0 | A,B: Cylinder (MI_Gold, MI_Yellow) |

Итого: 4 расходника (ID 0-3), 3 нерасходуемых (4, 5, 10), 4 оружия (6-9). Базовые формы (Cube/Sphere/Cylinder/Cone) — из `/Engine/BasicShapes`, материалы — `/Game/Materials/Instances/MI_*`. Оружие использует отдельные меши из `/Game/Weapons/...`.

Исходник таблицы: `SourceAssets/Data/DT_Items.csv`.

### A2.2 `/Game/Blueprints/Items/BP_ItemPickup` (актёр-предмет)

Назначение: физический предмет в мире (и одновременно "объект в инвентаре"). Имеет три StaticMesh-компонента `MeshA/B/C` — составной вид из простых форм.

Переменные: `ItemId` (int, Instance Editable — задаётся на экземпляре в уровне), `ItemName`, `Kind`, `WeaponType`, `Value`, `Cost`, `Damage`, `MagSize` (все int, заполняются из таблицы), `Ammo` (int, текущие патроны в магазине), `InInventory` (bool, false).

Функции/события:
- `UserConstructionScript` -> вызывает `ApplyItem`. Благодаря этому вид предмета обновляется прямо в редакторе при смене `ItemId`.
- `ApplyItem`: 1) выключает коллизии на MeshA/B/C (`SetCollisionEnabled` -> NoCollision; значение enum не показано DSL — **неточно**, но по смыслу NoCollision); 2) берёт строку `DT_Items` с именем `ToString(ItemId)`; 3) если строка есть — записывает все поля в переменные, ставит меш/материал/трансформ для A, B, C и видимость B и C по `showB/showC`; 4) если строки нет — `PrintString("ApplyItem: no row in DT_Items for this ItemId")`.
- `EventBeginPlay`: `Ammo = MagSize` (новое оружие появляется с полным магазином).
- `EventTick`: если `InInventory == false` — вращает актёр вокруг Z на 90 град/с (визуальное вращение предмета в мире).
- `EventActorBeginOverlap` — пустой.

Заметка: `ApplyItem` вызывается и из `Unequip` (после открепления оружия) — это возвращает мешам исходные относительные трансформы из таблицы (в `Equip` для оружия MeshA трансформ сбрасывается в 0).

### A2.3 `/Game/Blueprints/Components/BP_InventoryComponent` (ядро ДЗ)

Назначение: хранит слоты, выбранный слот, снаряжённое оружие, запас патронов, статы игрока (HP/выносливость), рисует HUD, обрабатывает атаку.

Переменные (имя, тип, значение по умолчанию):
- `Capacity` int = **6** — фиксированный размер.
- `Slots` array of BP_ItemPickup — содержимое; пусто.
- `Selected` int = 0 — индекс выбранного слота (0-based).
- `Equipped` BP_ItemPickup — оружие в руках (или None).
- `Nearest` BP_ItemPickup — ближайший предмет для подбора; `BestDist` float.
- `Reserve` int = **12** — запас патронов "в кармане" (общий для всего огнестрела).
- `Health` / `MaxHealth` float = 100 / 100; `Stamina` / `MaxStamina` float = 100 / 100.
- `Msg` string, `MsgTime` float — последнее сообщение и время его показа.
- `NextAttack` float — кулдаун атаки (игровое время).
- `HitActors` array — для `MeleeHit`.
- `InvStr`, `WTxt`, `PTxt` — строки для HUD (инвентарь, оружие, подсказка).
- `TmpInt`, `TmpItem` — временные.
- `Char` (Character), `PC` (PlayerController), `HUD` (WBP_PlayerHUD) — ссылки.

События:
- `EventBeginPlay`: `Char = Cast to Character(Owner)`; `PC = GetPlayerController(0)`; `HUD = CreateWidget(WBP_PlayerHUD)` + `AddToViewport`; `ShowMsg("Welcome to the sandbox! Walk to an item and press E")`.
- `EventTick`: если `PC` валиден — `UpdateHUD` (каждый кадр).

Функции (пошагово):

**Как собираются строки (Format Text).** Раньше сообщения склеивались цепочками нод `Append` (до 4-5 штук подряд). Теперь многосоставные строки собираются одной нодой `Format Text` с шаблоном вида `"Slot {Number}: {Name}"`, а числа и имена подаются в её входы. Так на графе меньше нод (около -110 за этот проход вместе с литералами) и шаблон читается целиком. Нюанс: `ShowMsg`, переменные HUD и `SetHUD` остались типа String, поэтому после `Format Text` (тип Text) стоит маленькая нода `ToString(Text)`. Полный перевод всего HUD на Text обсуждался и не делался: в MCP нельзя сменить тип переменной или параметра, пришлось бы пересоздавать переменные и перепривязывать около 26 вызовов `ShowMsg`; выигрыш около 15-20 нод, риск сломать HUD. Одиночные склейки (`"Used: " + имя`) оставлены на `Append`: замена на `Format Text` + `ToString(Text)` дала бы не меньше, а больше нод.
Во всех графах компонента числовые константы (было много нод `MakeLiteralInt/Float`) теперь вписаны прямо в пины сравнений и сложений, отдельных нод-литералов нет (минус около 37 нод).

**`ShowMsg(Text)`** — единая точка вывода сообщений (параметр типа String): `Msg = Text`, `MsgTime = GetGameTimeInSeconds`, плюс `PrintString(Text)` (дублирует в экран/лог). На HUD сообщение показывается 3 секунды (см. `UpdateHUD`).

**`FindNearest`** — `Nearest = None`, `BestDist = 260`. Берёт все `BP_ItemPickup` в мире (`GetAllActorsOfClass`), для каждого с `InInventory == false`: считает дистанцию до `Char` и, если меньше `BestDist`, запоминает как `Nearest`. Радиус подбора, следовательно, **260 uu**. (DSL показывает расчёт дистанции вне цикла — артефакт отображения, в графе он внутри цикла; **неточно**.)

**`TryPickup`** (E) — главный для требования "полон -> не удалять + сообщение":
1. `FindNearest`.
2. Если `Nearest` не валиден -> `ShowMsg("Nothing to pick up nearby")`.
3. Если `Length(Slots) >= Capacity` -> `ShowMsg("Inventory is full (6/6)! Cannot pick up <ItemName> - drop something first (G)")`. Предмет **остаётся в мире**, ничего не удаляется.
4. Иначе: `Slots.Add(Nearest)`; `Nearest.InInventory = true`; `SetActorHiddenInGame(true)`; `SetActorEnableCollision(false)`; `ShowMsg("Picked up: <имя>")`.

**`SelectSlot(Index)`** — `Selected = Index`; если слот занят -> `ShowMsg("Slot N: <имя>")`, иначе `ShowMsg("Slot N is empty")`.

**`UseSelected`** (F) — по `Kind` выбранного предмета:
- Если `Selected >= Length(Slots)` -> `"Selected slot is empty"`.
- `Kind 0` (расходник), далее switch по `ItemId`:
  - ID 0 (Medkit, +60) и ID 1 (Health Potion, +25): если `Health >= MaxHealth` -> `"Health is already full"` (предмет **не** тратится); иначе `Health = Min(Health + Value, MaxHealth)` и `Consume`.
  - ID 2 (Stamina Drink, +50): если `Stamina >= MaxStamina` -> `"Stamina is already full"`; иначе `Stamina = Min(Stamina + Value, MaxStamina)` и `Consume`.
  - ID 3 (Ammo Box): `Reserve += Value (30)` и `Consume`. Никакой проверки на максимум запаса нет.
- `Kind 1` -> `ShowMsg("<имя> is not consumable (quest item)")`.
- `Kind 2` (оружие): если это уже `Equipped` -> `Unequip`, иначе -> `Equip(предмет)` (то есть F — "достать/убрать оружие").

**`Consume(It)`** — удаляет `Selected` из `Slots` (RemoveIndex), `ShowMsg("Used: <имя>")`, **`DestroyActor(It)`** — единственное место, где предмет реально уничтожается (только при употреблении). Замечание: в `Consume` индекс берётся из `Selected`, а не ищется по `It` — работает, т.к. вызывается только из `UseSelected`.

**`Equip(It)`**:
1. `Unequip` (убрать текущее).
2. `Equipped = It`, `SetActorHiddenInGame(false)`.
3. `AttachActorToComponent(It, Char.Mesh, сокет, SnapToTarget)`; сокет: `"WeaponSocket_Axe"` если `WeaponType == 2`, иначе `"WeaponSocket_Rifle"` (то есть пистолет, винтовка и гранатомёт крепятся к `WeaponSocket_Rifle`, топор — к `WeaponSocket_Axe`). Сокеты на меше персонажа (скелет Swat).
4. Для weaponType 1 или 2: `MeshA.SetRelativeTransform(0,0,0)` (сброс смещения из таблицы, чтобы оружие село в сокет).
5. `SetAnimWeapon(WeaponType)` — кастит Char в `BP_PlayerCharacter` и задаёт `CurrentWeaponType` в AnimBP (`ABP_Swat`): 0/1/2 — enum `E_WeaponType` (NewEnumerator0/1/2) -> меняется поза/анимация.
6. `ShowMsg("Equipped: <имя> (LMB to attack)")`.

Что именно в руке: визуально — сам актёр-предмет (его `MeshA`: SM_Pistol / SM_Rifle / SM_GrenadeLauncher / SM_Axe). Отдельный `BP_Weapon_Rifle/Axe` из `BP_PlayerCharacter.EquipWeapon` к инвентарю отношения не имеет (старый код, см. замечания).

**`Unequip`**: если `Equipped` валиден — `DetachFromActor(KeepWorld)`, `ApplyItem` (вернуть исходный вид), `SetActorHiddenInGame(true)` (оружие остаётся в инвентаре, но спрятано), `ShowMsg("Holstered: <имя>")`, `Equipped = None`, `SetAnimWeapon(0)`.

**`DropSelected`** (G):
1. Если слот пуст -> `"Selected slot is empty - nothing to drop"`.
2. `TmpItem = Slots[Selected]`; если это `Equipped` — `Unequip`.
3. `Slots.RemoveIndex(Selected)`; `DetachFromActor`.
4. **Позиция**: `ActorLocation(Char) + ForwardVector(Char) * 140 + (0, 0, -90)` (140 uu перед игроком, на 90 вниз — примерно к уровню земли).
5. `InInventory = false`; `SetActorHiddenInGame(false)`; `SetActorEnableCollision(true)`; `ShowMsg("Dropped: <имя>")`.
Важно: **новый актёр не спавнится** — переиспользуется тот же объект, поэтому `Ammo` оружия сохраняется (выброшенное наполовину пустое оружие остаётся таким же). Предмет снова вращается (Tick) и его можно поднять заново.

**`Reload`** (R):
- Нет `Equipped` -> `"Equip a firearm first (select slot, press F)"`.
- `WeaponType != 1` -> `"Reload works only for firearms (the axe uses stamina)"`.
- `need = MagSize - Ammo`; если `need <= 0` -> `"Magazine is already full"`.
- Если `Reserve <= 0` -> `"No spare ammo! Pick up and use an Ammo Box (F)"`.
- Иначе: `TmpInt = Min(need, Reserve)`; `Ammo += TmpInt`; `Reserve -= TmpInt`; проигрывается монтаж `AM_Reload`; `ShowMsg("Reloaded <имя>: Ammo/MagSize")`.
То есть "магазин + запас": запас (`Reserve`) пополняется Ammo Box'ами.

**`Attack`** (ЛКМ, вызывается по `Triggered`, т.е. удержание = автоогонь с кулдауном):
- Пока `GameTime < NextAttack` — ничего не делает.
- Нет `Equipped` -> `NextAttack = +1.0`, `"No weapon equipped: select a weapon slot (1-6) and press F"`.
- `WeaponType 1` (огнестрел): если `Ammo <= 0` -> `NextAttack = +1.0`, `"Out of ammo! Press R to reload"`. Иначе `Ammo -= 1`; кулдаун: Rifle (ID 7) **0.12 с**, Grenade Launcher (ID 8) **0.9 с**, остальные (Pistol) **0.3 с**; монтаж `AM_Firing_Rifle`; `Fire(Kind)`, где `Kind = 1` для гранатомёта (ID 8), иначе 0.
- `WeaponType 2` (топор): если `Stamina < Cost (20)` -> `NextAttack = +1.0`, `"Not enough stamina for an axe swing!"`. Иначе `Stamina -= 20`; кулдаун **0.8 с**; монтаж `AM_Axe_Attack`; `MeleeHit`.
Это и есть "ближний бой тратит выносливость за удар" (Cost берётся из таблицы: 20). Маны в проекте нет (удалена намеренно).

**`Fire(Kind)`**: спавнит `BP_Projectile` в точке `ActorLocation(Char) + ControlForward * 90 + (0,0,45)`; направление — `ControlRotation` контроллера (куда смотрит камера). Вызывает `Projectile.Setup(Damage=Equipped.Damage, Velocity, Gravity, Kind, Shooter=Char)`: Kind 0 (пуля) — скорость `forward*4500` (для Rifle/Pistol; **неточно**: в DSL один `select` для 1600/2200/4500 — по Kind==1 -> 1600 с подбросом +250 по Z, Kind==2 -> 2200, иначе 4500), гравитация 0; Kind 1 (граната) — скорость `forward*1600 + (0,0,250)`, гравитация **980**.

**`MeleeHit`**: `HitActors.Clear`; `MultiSphereTraceByChannel` радиусом 60 от точки `Char + Forward*50` до `Char + Forward*170` (канал Visibility, `TraceTypeQuery1`, игнорирует себя, debug-линии 2 с); все попавшие актёры добавляются в `HitActors` через `AddUnique` (один актёр бьётся один раз); каждому — `ApplyDamage(Damage = Equipped.Damage (30), DamageCauser = Char)`.

**`TakeHit(Amount)`** (вызывается хёртбоксом и `EventAnyDamage` игрока): `Health = Max(Health - Amount, 0)`; `ShowMsg("Ouch! -<N> HP")`; если `Health <= 0` -> `ShowMsg("You died! Respawning...")` + `BP_PlayerCharacter.PlayerDeath`; иначе -> `BP_PlayerCharacter.HurtReaction(Amount)` (анимация получения урона — в другом гайде).

**`RestoreStats`**: `Health = MaxHealth`, `Stamina = MaxStamina` (после респауна).

**`UpdateHUD`** (каждый тик): строит `InvStr` вида
```
INVENTORY  2 / 6
>> 1. Rifle  [equipped]
    2. Medkit
    3. - empty -  ... (до 6 строк)
```
(`>>` — выбранный слот); вызывает `FindNearest`, `HudWeapon`, `HudPrompt`; затем `HUD.SetHUD(строка "HP x / y     STAMINA z", WTxt, InvStr, Msg если прошло < 3 c иначе "", PTxt, Health/MaxHealth, Stamina/MaxStamina)`. Четыре строки здесь (заголовок инвентаря, строка слота занятого/пустого, строка HP/стамины) собираются `Format Text`: `"INVENTORY  {Count} / {Cap}\n"`, `"{Inv}{Sel}{N}. {Name}{Eq}\n"`, `"{Inv}{Sel}{N}. - empty -\n"`, `"HP {HP} / {Max}     STAMINA {ST}"`. Метки `>>` / `[equipped]` по-прежнему выбираются нодами `Select String`.

**`HudWeapon`**: формирует `WTxt`: нет оружия — `"Weapon: none   (reserve ammo N)"`; weaponType 1 — `"Weapon: <имя>   Ammo A / M   (reserve R)"`; weaponType 2 — `"Weapon: <имя>   (melee: -20 stamina per hit)"`. Ветки "нет оружия", "огнестрел" и "ближний бой" собираются `Format Text`; ветка weaponType 0 ("Weapon: <имя>") осталась одним `Append`.

**`HudPrompt`**: `PTxt = "[E] Pick up <имя>"` если есть `Nearest`, иначе пусто.

**`SetAnimWeapon(WType)`**: см. выше (Equip).

Регенерации выносливости/здоровья со временем в компоненте **нет** (Tick только обновляет HUD). Выносливость восстанавливается только Stamina Drink / респауном — см. замечания.

### A2.4 `/Game/UI/WBP_PlayerHUD` (виджет)

Назначение: только отображение, логики нет. Единственная функция `SetHUD(Stats, Weapon, Inv, Msg, Prompt, HP, ST)`: пишет строки в текстовые блоки `StatsText`, `WeaponText`, `InvText`, `MsgText`, `PromptText` и значения в ProgressBar `HealthBar`, `StaminaBar` (0..1). Создаётся в `BP_InventoryComponent.BeginPlay`. Отсюда: **сообщение "Inventory is full" показывается на HUD (MsgText, 3 с) и дублируется `PrintString`** (текст в левом верхнем углу экрана/в логе). `GameMode` класс HUD — стандартный `/Script/Engine.HUD` (не используется).

### A2.5 `/Game/Blueprints/Weapons/BP_Projectile`

Назначение: снаряд (пуля/граната), движется "вручную" в Tick.

Переменные: `Damage` (float, 0), `Velocity` (vector), `Gravity` (float), `Shooter` (Actor). Компонент `Ball` (меш-шар).

- `Setup(Dmg, Vel, Grav, Kind, From)`: записывает переменные; Kind 0 — жёлтый материал `MI_Yellow`, масштаб шара 0.1; Kind 1 — оранжевый `MI_Orange`, масштаб 0.25.
- `EventBeginPlay`: `SetLifeSpan(4.0)` (самоуничтожение через 4 с); включает коллизию шара (значение — **неточно**).
- `EventTick`: `Velocity += (0,0,-Gravity*dt)`; `Next = Location + Velocity*dt`; `LineTraceByChannel(Location -> Next, Visibility, игнор Shooter)`; если попали — `ApplyDamage(HitActor, Damage, causer=self)` и `DestroyActor`; иначе `SetActorLocation(Next)`. Трассировка линией (а не физика) — снаряд не проходит сквозь стену на большой скорости. Трасса рисуется отладочной линией (`DrawDebugType = ForDuration`, 2 с, красная линия, зелёная точка попадания), чтобы лучи выстрела были видны.
- Гранатомёт — прямое попадание, **взрыва с радиусом нет** (в графе нет Apply Radial Damage).

### A2.6 `/Game/Blueprints/Gameplay/BP_TrainingDummy` (манекен)

Переменные: `MaxHealth` = **150**, `Health` = 150 (на экземплярах в уровне MaxHealth тоже 150). Компоненты: `Body`, `Head` (меши), `HPText` (TextRender над головой).
- `EventBeginPlay`: `Health = MaxHealth`, `UpdateText`.
- `UpdateText`: `HPText = "HP <Health> / <MaxHealth>"` (одна нода `Format Text` с шаблоном `"HP {HP} / {Max}"`, значения округляются; результат (Text) идёт прямо в `SetText` без преобразований). Сообщение о попадании тоже `Format Text`: `"Dummy hit: -{Dmg}  HP left: {HP}"` (+ `ToString(Text)` для `PrintString`).
- `EventAnyDamage(Damage)` (срабатывает от `ApplyDamage` — пуля, граната, топор):
  - если `Health > 0`: `Health = Max(Health - Damage, 0)`; `UpdateText`; `PrintString("Dummy hit: -N  HP left: M")` (голубой, 1.5 с); оба меша на 0.15 с красный `MI_RedGlow`, затем возврат `MI_Dummy`;
  - если `Health <= 0`: текст `"DESTROYED - respawn in 3s"`, `Delay 3.0`, `Health = MaxHealth`, `UpdateText` (манекен не уничтожается, а "воскресает" через 3 с).
  - пока манекен "мёртв" (Health = 0) новый урон игнорируется (`Health > 0` проверка).

### A2.7 `/Game/Blueprints/Weapons/E_WeaponType` (enum)

Используется для AnimBP: `NewEnumerator0/1/2` (нет оружия / винтовка / топор) — именно в них `SetAnimWeapon` превращает int-тип. Имена значений в редакторе — "NewEnumerator" (без осмысленных названий) — **замечание**. (Подробности значений enum не запрашивал — **неточно**.)

### A2.8 `/Game/Blueprints/Gameplay/BP_Hurtbox` (зона урона)

Назначение: куб с боксом-триггером. `OnComponentBeginOverlap(Box)`:
1. `GetComponentByClass(OtherActor, BP_InventoryComponent)` -> Cast.
2. `BP_InventoryComponent.TakeHit(20.0)` — **20 HP за каждое вхождение** в зону.
3. Визуальный отклик: материал куба `MI_RedGlow` на 0.3 с (Delay), потом `MI_Hurt`.
Урон наносится в момент входа (BeginOverlap), не непрерывно: чтобы получить урон снова, нужно выйти и войти. **Неточно/замечание**: если в бокс зайдёт актёр без компонента инвентаря, `TakeHit` вызовется на пустой ссылке (нет `IsValid`) — в логе будет "Accessed None"; для игрока работает корректно. После смерти: `PlayerDeath` -> рэгдолл, `DisableInput`, таймер 3 с -> `RespawnPlayer`.

### A2.9 `/Game/Blueprints/Characters/BP_PlayerCharacter` (только то, что относится к ДЗ)

- Компонент `Inventory` (BP_InventoryComponent), камера на `CameraBoom`.
- Ввод (Enhanced Input), все — вызовы методов `Inventory`:
  - `IA_Pickup` (Started) -> `Inventory.TryPickup`
  - `IA_Use` (Started) -> `Inventory.UseSelected`
  - `IA_Drop` (Started) -> `Inventory.DropSelected`
  - `IA_Reload` (Started) -> `Inventory.Reload`
  - `IA_Attack` (Triggered) -> `Inventory.Attack`
  - `IA_SelectSlot` (Started) -> `Inventory.SelectSlot(Round(ActionValue) - 1)` — клавиша даёт значение 1..6 (Scalar-модификатор), индекс 0..5.
  - `IA_Interact` (E, для кнопок/дверей) -> `CurrentButton.ActivateButton` если кнопка валидна. На E висят и `IA_Pickup`, и `IA_Interact` — работают оба независимо.
  - `IA_Aim` (ПКМ): `StartAiming` / `StopAiming` (камера ближе, поворот по камере); `IA_Sprint` (Shift) — спринт; `IA_Move`, `IA_Look`, `IA_Jump` — движение.
- Данные для смерти/респауна: `RespawnTransform` (запоминается в `BeginPlay` = стартовый трансформ), `IsPlayerDead`, `MeshRestTransform`.
- `EventAnyDamage(Damage)` -> `Inventory.TakeHit(Damage)` — любой `ApplyDamage` по игроку отнимает HP через компонент.
- `PlayerDeath`: если ещё не мёртв — `IsPlayerDead = true`, запомнить относительный трансформ меша, `DisableInput`, профиль коллизии меша `Ragdoll`, `SimulatePhysics = true`, таймер 3 с -> `RespawnPlayer`.
- `RespawnPlayer`: выключить физику меша, профиль `CharacterMesh`, прикрепить меш обратно к капсуле и вернуть `MeshRestTransform`, `Inventory.RestoreStats` (HP и стамина = 100), `DieAndRespawn` (телепорт в `RespawnTransform`), `EnableInput`, `IsPlayerDead = false`.
- `HurtReaction`, `EndHurt` (анимация урона) — в другом гайде.
- Старое: `Custom EquipWeapon(NewWeapon)` спавнит `BP_Weapon_Rifle/BP_Weapon_Axe` — наследие более раннего ДЗ, в инвентаре не используется (**неточно**: вызывается ли оно где-либо ещё, не проверял).

### A2.10 `/Game/Blueprints/Framework/BP_SandboxGameMode`

`DefaultPawnClass = BP_PlayerCharacter`; `PlayerControllerClass = BP_ThirdPersonPlayerController`; HUDClass = стандартный `HUD` (виджеты создаются компонентом, не HUD-классом). (Подтверждено чтением CDO.)

---

## A. 3. Управление (из `/Game/Input/IMC_Default`)

| Клавиша | Действие (IA) | Что делает |
|---|---|---|
| W/A/S/D, стрелки, левый стик | IA_Move | ходьба |
| Мышь (IMC_MouseLook), правый стик | IA_MouseLook / IA_Look | камера |
| Space / Gamepad A | IA_Jump | прыжок |
| Left Shift | IA_Sprint | спринт (пока зажат) |
| ПКМ | IA_Aim | прицеливание |
| **E** | IA_Pickup (и IA_Interact) | подобрать ближайший предмет (радиус 260) / нажать кнопку |
| **1-6** | IA_SelectSlot | выбрать слот 1..6 (значения 1..6 заданы Scalar-модификаторами) |
| **F** | IA_Use | расходник: использовать; оружие: достать/убрать; квестовый: сообщение "not consumable" |
| **G** | IA_Drop | выбросить выбранный слот |
| **R** | IA_Reload | перезарядка (только огнестрел) |
| **ЛКМ** | IA_Attack | выстрел / удар топором |

Клавиши 1-6 назначены только на слоты (Six=6 ... One=1; маппинг проверен по скалярам модификаторов).

---

## A. 4. Уровень `/Game/Maps/L_Sandbox`

PlayerStart_0: (0, 0, 92), yaw 0. Все предметы лежат на z=0 в ряду x = 400 (ряды 650 — дубликаты).

Предметы (`BP_ItemPickup`, всего **15** актёров; ItemId всех 15 прочитан в редакторе, позиции ряда x=400 взяты из предыдущего прохода, Stamina Drink и ряд x=650 перепроверены):

| ItemId | Название | Позиция (x, y) |
|---|---|---|
| 0 | Medkit | (400, -700); (650, -150) |
| 1 | Health Potion | (400, -590); (650, -700); (650, -590) |
| 2 | Stamina Drink | (410, -440) |
| 3 | Ammo Box | (400, -260); (650, -260) |
| 4 | Gold Key | (400, -150) |
| 5 | Crystal | (400, -40) |
| 6 | Pistol | (400, 70) |
| 7 | Rifle | (400, 180) |
| 8 | Grenade Launcher | (400, 290) |
| 9 | Battle Axe | (400, 400) |
| 10 | Ancient Coin | (400, 620) |

Манекены (`BP_TrainingDummy`, в уровне называются `BP_HW7Dummy_C_0/1`): 2 штуки — (1300, -300, 0) и (1300, 300, 0), MaxHealth 150.

Хёртбокс (`BP_Hurtbox`, `BP_HW7Hurtbox_C_0`): 1 штука — (-300, 700, 0).

(Другие актёры уровня — кнопки, двери и т.п. из других ДЗ — не относятся к ДЗ №7.)

Сценарий демонстрации на защите: подобрать Pistol/Rifle/Grenade Launcher/Axe + Ammo Box (E) -> заполнить 6 слотов -> попробовать поднять 7-й: сообщение "Inventory is full", предмет остаётся -> G выбросить -> F достать оружие -> ЛКМ по манекену (HP 150 -> ...) -> R перезарядка, Ammo Box (F) пополняет запас -> топор тратит 20 стамины за удар -> Health Potion/Medkit (F) после урона от хёртбокса.

---

## A. 5. Замечания

1. **Stamina Drink (ID 2)** есть в таблице, обрабатывается в `UseSelected` и теперь размещён в уровне (410, -440). Выносливость тратится топором (20/удар, 100 макс = 5 ударов); восполняется Stamina Drink (+50) и респауном (`RestoreStats`); регена в Tick нет (замечание, если спросят "почему не восстанавливается сама").
2. **замечание: расходников-"лечилок" два (Medkit +60, Potion +25), Ammo Box — тоже расходник (kind 0, +30 к `Reserve`)**, т.е. "перезарядка" = Reload (берёт из `Reserve`) + использование Ammo Box.
3. **замечание: общий `Reserve` на все виды оружия** (12 по умолчанию): Pistol, Rifle и Grenade Launcher расходуют/пополняют один и тот же запас, патроны не типизированы.
4. **замечание: гранатомёт без взрыва по радиусу** — урон 60 только прямому попаданию.
5. **замечание: при смерти инвентарь не очищается** (`RestoreStats` лишь восстанавливает HP/стамину).
6. **замечание: `Equipped`-оружие остаётся в `Slots`**, поэтому, чтобы выбросить оружие, `DropSelected` сначала `Unequip`.
7. **замечание: имена enum `E_WeaponType` — `NewEnumerator0/1/2`**; в `S_ItemData`/`BP_ItemPickup` `WeaponType` — int (0/1/2), а в AnimBP — enum; перевод делает `SetAnimWeapon`.
8. **замечание: `BP_Hurtbox` не проверяет `IsValid` компонента инвентаря** — для не-игроков возможна ошибка "Accessed None" в логе.
9. **неточно:** DSL-просмотр блупринтов местами путает имена нод (например, урон показан как `AbilitySystemTestAttributeSet|GetDamage`, на деле это `BP_ItemPickup.Damage`; `Fire` показан со смешанным `select` скоростей). Числа в таблице DT_Items, Capacity, Reserve, радиусы (260 / 60 / 140), задержки (0.12 / 0.9 / 0.3 / 0.8 / 3.0), урон хёртбокса (20) и MaxHealth манекена (150) проверены напрямую.
10. **неточно:** точные значения коллизий в `ApplyItem`/`BeginPlay` проектайла и значения `E_WeaponType` не считывал.
11. Сообщение о заполненном инвентаре: создаётся в `BP_InventoryComponent.TryPickup`, хранится в `Msg`, выводится `WBP_PlayerHUD.MsgText` в течение 3 с (`UpdateHUD`) и дополнительно через `PrintString` в `ShowMsg`.

---

# Часть B. Endterm: враги, AI и боёвка


Проект: UE 5.8, только Blueprints. Карта: `/Game/Maps/L_Sandbox`.
Данные ниже считаны напрямую из редактора (графы, CDO, свойства нод). Что не удалось проверить, помечено словом **неточно**.
Примечание о чтении графов: инструмент `read_graph_dsl` показывает часть нод с чужими именами классов (например `AbilitySystemTestAttributeSet|SetMaxHealth` или `BPPlayerCharacter|GetWalkSpeed`). На самом деле это обычные Set/Get переменных (`MaxHealth` в компоненте здоровья, `WalkSpeed` врага). Значения enum и литералов перепроверены через `get_node_infos`.

---

## B. 1. Обзор и соответствие требованиям

Идея в одну фразу: базовый враг `BP_EnemyBase` (Character) умеет сам атаковать, получать урон, реагировать на удар и умереть. Его "мозг" это `BP_EnemyAIController` с Perception (зрение) и Behavior Tree `BT_Enemy`. Два дочерних класса, `BP_Enemy_Brute` и `BP_Enemy_Runner`, отличаются только значениями переменных (скорости, урон, замах, отступление, рэгдолл), а логика одна и та же.

| Требование задания | Где реализовано |
|---|---|
| Базовый враг + 2 потомка с разными скоростями, тактикой, AI | `BP_EnemyBase` -> `BP_Enemy_Brute` (медленный, тяжёлый удар) и `BP_Enemy_Runner` (быстрый, рывок и отступление). Разница в переменных: раздел 3 |
| AI Controller | `BP_EnemyAIController` (`AIControllerClass` у `BP_EnemyBase`, `AutoPossessAI = PlacedInWorldOrSpawned`) |
| Behavior Tree | `BT_Enemy` (Selector из 3 веток), `UseBehaviorTree = true` по умолчанию, `BehaviorTreeAsset = BT_Enemy` |
| Blackboard | `BB_Enemy` (ключи `TargetActor`, `CanSeePlayer`, `LastKnownLocation`, `HomeLocation` и др.) |
| NavMesh | `NavMeshBoundsVolume_0` + `RecastNavMesh-Default` в `L_Sandbox`, `runtimeGeneration = Dynamic` |
| Враги обнаруживают игрока | `AIPerception` (зрение) в контроллере, событие `OnTargetPerceptionUpdated` -> `SetSensed` |
| Враги преследуют игрока | Функция `Chase` (`MoveToActor`), вызывается задачей `BTT_Chase` |
| Враги атакуют игрока | `TryAttack` -> `BP_EnemyBase.DoAttack` -> таймер `AttackHit` -> `ApplyDamage` игроку |
| Игрок может ранить и убить врага | Выстрел (`BP_Projectile`) и топор (`BP_InventoryComponent.MeleeHit`) делают `ApplyDamage`; враг ловит `EventAnyDamage` |
| Анимации здоровья/атаки/получения урона у игрока и врагов | Враг: `AnimIdle/Walk/Run/Attack/Hurt/Death`. Игрок: монтаж hit-реакций (Hit_Short/Run/Long) в слоте `DefaultSlot` |
| Смерть: анимация или рэгдолл, состояние Dead, стоп движения и атак, отключение коллизий | `BP_EnemyBase.Die` (раздел 2.3). У игрока `PlayerDeath` (рэгдолл + респаун через 3 с) |
| Интеграция в уровень sandbox | `L_Sandbox`: 1 Brute, 1 Runner, NavMesh, PlayerStart (раздел 6) |

---

## B. 2. Ассеты

### B2.1 `/Game/Blueprints/Combat/BPC_Health` (ActorComponent)

**Назначение.** Компонент здоровья, лежит на врагах (в `BP_EnemyBase` это переменная-компонент `Health`). Хранит HP и флаг смерти, умеет вычитать урон.

**Переменные:** `MaxHealth` (float), `CurrentHealth` (float), `IsDead` (bool), диспетчеры `OnHealthChanged`, `OnDeath`. Значения по умолчанию у компонента не читались; реальные задаются из `BP_EnemyBase.StartHealth` на BeginPlay (неточно, какие дефолты у самого компонента).

**Как работает:**
- `EventBeginPlay`: `CurrentHealth = MaxHealth`.
- `TakeDamage(Amount)`: считает `новое = Clamp(CurrentHealth - Amount, 0, MaxHealth)`. Если `IsDead` ложь: пишет `CurrentHealth`, вызывает диспетчер `OnHealthChanged`; если `новое <= 0`, то `IsDead = true` и вызывается `OnDeath`. Если уже мёртв, ничего не делает (защита от повторного урона).
- К диспетчерам никто в графах не подписан. Враг сам читает `Health.IsDead` после `TakeDamage` (см. 2.3). Пустой `EventTick` лишний (отмечено в `Docs/AUDIT_UNUSED.md`).

### B2.2 `/Game/Blueprints/Combat/BP_EnemyBase` (родитель `Character`)

**Назначение.** Общий враг. Содержит параметры, состояние и всю "физику боя" (атака, боль, смерть, выбор анимации). Дочерние классы только меняют значения.

**Компоненты/настройки (CDO):** Mesh `SKM_Manny_Simple` (Z=-90, yaw -90), капсула R=34, HalfHeight=88, `bUseControllerRotationYaw = true` (враг поворачивается за контролером), `AnimationMode` в классе = AnimationBlueprint, но на BeginPlay переключается на `AnimationSingleNode` (анимации играются прямо ассетами). `AIControllerClass = BP_EnemyAIController`, `AutoPossessAI = PlacedInWorldOrSpawned`. `MaxWalkSpeed` компонента движения 600 в CDO, но на BeginPlay перезаписывается значением `RunSpeed`.

**Ключевые переменные (дефолты базы):**

| Переменная | Тип | База |
|---|---|---|
| WalkSpeed / RunSpeed | float | 250 / 450 |
| AttackRange | float | 160 |
| AttackDamage | float | 15 |
| AttackWindup (задержка до удара) | float | 0.5 |
| AttackDuration (длительность атаки) | float | 1.4 |
| AttackCooldown | float | 1.5 |
| HurtDuration | float | 0.7 |
| AttackRadius | float | 90 |
| LungeSpeed | float | 0 |
| CorpseLifeSpan | float | 10 |
| UseRagdoll | bool | false |
| RetreatTime | float | 0 |
| PatrolRadius | float | 800 |
| PreferredDistance | float | 150 (в графах не читается, неточно, видимо остаток) |
| StartHealth | float | 100 |
| LastAttackTime | float | время последней атаки |
| State | Name | Idle / Chasing / Attacking / Hurt / Dead (строки, enum через инструменты не создавался) |
| IsAttacking, IsHurt, IsDead | bool | флаги состояния |
| AnimIdle/Walk/Run/Attack/Hurt/Death | AnimationAsset | ассеты Mannequin (см. раздел 3) |
| CurrentLoopAnim | AnimationAsset | какой цикл сейчас играет (чтобы не перезапускать каждый кадр) |

**Функции и события:**

- **UserConstructionScript.** Ставит капсуле ответ на канал `Visibility = Block`. Без этого трассы оружия игрока (`Visibility`) проходили сквозь врага (раздел 7).
- **EventBeginPlay.** `Health.MaxHealth = StartHealth`; `Health.CurrentHealth = StartHealth`; `Mesh.SetAnimationMode(AnimationSingleNode)`; `CharacterMovement.MaxWalkSpeed = RunSpeed`; `State = "Idle"`.
- **EventTick.** Вызывает `UpdateLocomotion` каждый кадр.
- **EventAnyDamage(Damage, ...).** Если не `IsDead`: `Health.TakeDamage(Damage)`. Если после этого `Health.IsDead`, то `Die`, иначе `PlayHurt`.
- **PlayLoop(Anim).** Если `Anim != CurrentLoopAnim`: запомнить и `Mesh.PlayAnimation(Anim, looping = true)`. То есть цикл перезапускается только при смене.
- **UpdateLocomotion.** Берёт горизонтальную скорость `|Velocity.XY|`. Если враг не мёртв, не атакует и не в hurt:
  - скорость < 10: `AnimIdle`;
  - скорость < (WalkSpeed + RunSpeed) / 2: `AnimWalk`;
  - иначе `AnimRun`.
  Пороги: Brute (110+230)/2 = 170, Runner (300+650)/2 = 475, база 350.
- **DoAttack** (вызывается контроллером):
  1. Условие: не мёртв, не атакует, не в hurt.
  2. `IsAttacking = true`, `State = "Attacking"`, `LastAttackTime = GameTimeInSeconds`.
  3. `StopMovementImmediately`.
  4. `Mesh.PlayAnimation(AnimAttack)` (один раз, не цикл), `CurrentLoopAnim = AnimAttack`.
  5. Если `LungeSpeed > 0`: `LaunchCharacter(ForwardVector * LungeSpeed, XYOverride = true, ZOverride = true)`. Это рывок вперёд (Runner). Z-скорость при этом 0.
  6. Таймер `AttackHit` через `AttackWindup`, таймер `EndAttack` через `AttackDuration`.
- **AttackHit** (момент удара). Если не мёртв: берёт `GetPlayerCharacter(0)`; считает расстояние по XY до игрока; если `дистанция <= AttackRange + AttackRadius` **и** `dot(ForwardVector, нормаль_к_игроку) > 0.3`, то `ApplyDamage(Player, AttackDamage, instigator=none, causer=self)`. Dot > 0.3 означает, что игрок примерно впереди (угол около 72 градусов от направления взгляда). Это проверка попадания "по дальности и по сектору", а не физическая коллизия оружия.
- **EndAttack.** `IsAttacking = false`, `State = "Chasing"`, `CurrentLoopAnim = None` (чтобы `UpdateLocomotion` снова включил цикл).
- **PlayHurt** (получил урон, но жив):
  `IsHurt = true`, `IsAttacking = false`, `State = "Hurt"`, `StopMovementImmediately`, проигрывает `AnimHurt` (один раз), `CurrentLoopAnim = AnimHurt`, таймер `EndHurt` через `HurtDuration`.
- **EndHurt.** `IsHurt = false`, `CurrentLoopAnim = None`. `State` в этой функции не меняется (остаётся "Hurt" до следующего изменения; на логику не влияет, неточно используется ли где-то).
- **Die:**
  1. `IsDead = true`, `IsAttacking = false`, `State = "Dead"`.
  2. `StopMovementImmediately` + `DisableMovement` (режим движения None).
  3. Капсула: `SetCollisionEnabled(NoCollision)` (проверено по ноде).
  4. Ветвление по `UseRagdoll`:
     - **true** (Runner): коллизия меша `SetCollisionProfileName("Ragdoll")`, `SetSimulatePhysics(true)` — тело падает физикой;
     - **false** (Brute): меш `SetCollisionEnabled(NoCollision)` и `PlayAnimation(AnimDeath)` (один раз, без цикла, остаётся на последнем кадре).
  5. `SetLifeSpan(CorpseLifeSpan)` — труп удаляется через 10 с.
  6. Если у пешки есть AIController: `BrainComponent.StopLogic("Dead")` — Behavior Tree останавливается.

  Итого: движение остановлено, логика AI остановлена, коллизия капсулы выключена, труп самоудаляется, смерть через рэгдолл или анимацию.

### B2.3 `/Game/Blueprints/Combat/BP_Enemy_Brute` и `BP_Enemy_Runner`

Родитель обоих `BP_EnemyBase`. Собственных переменных нет. В графах только заглушки `Parent:BeginPlay/Tick/ActorBeginOverlap/ConstructionScript`, то есть вся логика наследуется. Отличия заданы в дефолтах (таблица в разделе 3).
- Brute: меш `SKM_Manny_Simple`, scale 1.35, материал `MI_Red`.
- Runner: меш `SKM_Quinn_Simple`, scale 0.92, материал `MI_Green`.
- Капсулы у всех одинаковые (R=34, HH=88, scale 1), то есть увеличенный Brute по коллизии не больше (замечание, неточно влияет ли на игру).

### B2.4 `/Game/Blueprints/Combat/AI/BB_Enemy` (BlackboardData)

Ключи:

| Ключ | Тип | Кто пишет | Кто читает |
|---|---|---|---|
| `TargetActor` | Object | `SetSensed` (ставит при обнаружении, очищает при потере) | в BT напрямую не используется |
| `CanSeePlayer` | Bool | `SetSensed` | декоратор ветки Chase |
| `LastKnownLocation` | Vector | `SetSensed` при потере игрока; очищает `BTT_ClearKey` | декоратор ветки "искать", `MoveTo` |
| `HomeLocation` | Vector | `OnPossess` контроллера | в BT не читается (дом хранится ещё и в переменной контроллера) |
| `PatrolLocation`, `EnemyState`, `SelfActor` | Vector/Name/Object | никто (в графах не найдено) | никто, неиспользуемые ключи |

### B2.5 `/Game/Blueprints/Combat/AI/BP_EnemyAIController` (AIController)

**Назначение.** Видит игрока, пишет Blackboard, запускает BT (или запасной таймер Think) и реализует тактику (преследование, патруль, отступление, атака).

**Переменные:** `BehaviorTreeAsset` (= `BT_Enemy`), `UseBehaviorTree` (bool, **true**), `Target` (Actor), `Enemy` (ссылка на `BP_EnemyBase`), `LastKnownLocation`, `HomeLocation` (Vector), `HasTarget` (bool).

**AIPerception (компонент `Perception`), одна конфигурация `AISenseConfig_Sight`:**
- `SightRadius = 1800` (на этой дистанции начинает видеть);
- `LoseSightRadius = 2300` (теряет, если игрок дальше);
- `PeripheralVisionAngleDegrees = 80` (это половина угла, то есть общий сектор около 160 градусов);
- `DetectionByAffiliation`: враги, нейтралы и союзники все = true (у игрока нет команды, он считается нейтралом, поэтому именно эти флаги и нужны);
- `AutoSuccessRangeFromLastSeenLocation = 300`, `MaxAge = 0` (стимул не "забывается" по времени), `NearClippingRadius = 0`, `PointOfViewBackwardOffset = 0`;
- `DominantSense` не задан.

**События и функции:**
- **EventOnPossess(Pawn).** Приводит пешку к `BP_EnemyBase`, сохраняет в `Enemy`; `HomeLocation = позиция пешки`; `UseBlackboard(BB_Enemy)`; пишет в Blackboard `HomeLocation`; затем: если `UseBehaviorTree`, то `RunBehaviorTree(BehaviorTreeAsset)`, иначе запускает таймер `Think` каждые 0.3 с (looping).
- **OnTargetPerceptionUpdated(Actor, Stimulus).** Реагирует только если `Actor == GetPlayerCharacter(0)`. Берёт из стимула флаг "успешно воспринят" и вызывает `SetSensed(Seen, Actor)`. Событие приходит и при обнаружении, и при потере.
- **SetSensed(Seen, Who):**
  - `HasTarget = Seen`; Blackboard `CanSeePlayer = Seen`;
  - если `Seen`: `Target = Who`, Blackboard `TargetActor = Who`;
  - иначе: `LastKnownLocation = позиция Who` (переменная и ключ Blackboard), ключ `TargetActor` очищается (`ClearValue`). Переменная `Target` при потере не обнуляется.
- **Think** (запасной режим без BT). Если враг не мёртв, не атакует и не в hurt: при `HasTarget` вызывает `Chase`, иначе `Patrol`.
- **Chase.** Если `Enemy` валиден и он не (мёртв или атакует или hurt): `MaxWalkSpeed = RunSpeed`; `SetFocus(Target)` (поворот к цели); дальше:
  1. если `Время - LastAttackTime < RetreatTime`, то `Retreat`;
  2. иначе если `GetDistanceTo(Target) <= AttackRange`, то `TryAttack`;
  3. иначе `MoveToActor(Target, радиус приёмки = AttackRange * 0.7)`.
  (Защита "не мёртв/не атакует/не hurt" добавлена коммитом b5d0f07: в режиме BT каждый вызов `Chase` иначе прерывал бы атаку и боль.)
- **TryAttack.** Если `Время - LastAttackTime >= AttackCooldown`, то `Enemy.DoAttack`; иначе `StopMovement` (стоит на месте и ждёт перезарядки).
- **Retreat.** `MoveToLocation(точка = позиция врага + нормаль(от игрока к врагу) * 700, радиус приёмки 60)`. То есть враг отходит на 700 uu от игрока по линии "игрок -> враг".
- **Patrol.** Если враг свободен: `MaxWalkSpeed = WalkSpeed` (в DSL подписано `BPPlayerCharacter|GetWalkSpeed`, на деле `WalkSpeed` врага); `ClearFocus`; если горизонтальная скорость < 20 (стоит), то `GetRandomReachablePointInRadius(HomeLocation, PatrolRadius)` и `MoveToLocation` туда (радиус 60). Замечание: случайная точка запрашивается дважды (одна для проверки, другая для `MoveTo`), это отмечено в аудите.

### B2.6 `/Game/Blueprints/Combat/AI/BT_Enemy` (BehaviorTree) и задачи BTT_*

См. раздел 4 (структура дерева). Кастомные задачи:
- **`BTT_Chase`.** `EventReceiveExecuteAI`: каст контроллера в `BP_EnemyAIController`, вызов `Chase`, `FinishExecute(true)`; при неудаче каста `FinishExecute(false)`. Задача мгновенная: сама ходьба продолжается асинхронно внутри `MoveToActor`.
- **`BTT_Patrol`.** То же самое, но вызывает `Patrol`.
- **`BTT_ClearKey`.** `EventReceiveExecuteAI`: `Get Blackboard(OwnerController)` -> `Clear Value` с именем ключа `LastKnownLocation` (имя зашито литералом `MakeLiteralName`), затем `FinishExecute(true)`. Кастов нет.
- `BTT_Attack` и `BTT_FindPatrolPoint` всё ещё лежат в `Content/Blueprints/Combat/AI`, но в `BT_Enemy` не используются (атака идёт через `Chase -> TryAttack`). Это неиспользуемые остатки, на защите честный ответ "остались от первой версии дерева, можно удалить" (удаление в списке ожидающих решений, см. `AUDIT_UNUSED.md`).

---

## B. 3. Как тактики отличаются (Brute и Runner)

Значения прочитаны с CDO, одинаковы на экземплярах в уровне.

| Параметр | База | Brute | Runner |
|---|---|---|---|
| StartHealth | 100 | **250** | **60** |
| WalkSpeed / RunSpeed | 250 / 450 | **110 / 230** | **300 / 650** |
| AttackRange | 160 | 170 | **380** |
| AttackDamage | 15 | **35** | 12 |
| AttackWindup | 0.5 | **0.9** (долгий замах) | 0.25 |
| AttackDuration | 1.4 | 2.2 | 0.9 |
| AttackCooldown | 1.5 | **2.5** | 1.2 |
| AttackRadius | 90 | 110 | 80 |
| LungeSpeed | 0 | 0 (нет рывка) | **1400** |
| RetreatTime | 0 | **0** (не отступает) | **1.6** (бей и беги) |
| HurtDuration | 0.7 | 0.35 (почти не вздрагивает) | 0.6 |
| PatrolRadius | 800 | 500 | 1100 |
| UseRagdoll | false | false (анимация смерти) | **true** (рэгдолл) |
| CorpseLifeSpan | 10 | 10 | 10 |
| Меш / цвет / scale | Manny | Manny, красный, 1.35 | Quinn, зелёный, 0.92 |
| AnimAttack | MM_Attack_01 | MM_ChargedAttack | MM_Attack_02 |
| AnimHurt | MM_HitReact_Front_Lgt_01 | MM_HitReact_Front_Hvy_01 | MM_HitReact_Front_Lgt_02 |
| AnimDeath | MM_Death_Front_01 | MM_Death_Front_02 | MM_Death_Back_01 |
| AnimIdle/Walk/Run | MM_Idle / MF_Unarmed_Walk_Fwd / MF_Unarmed_Jog_Fwd | те же | те же |

**Тактика Brute (танк).** Медленно идёт, дистанция удара 170 (близко). Встал, замахнулся (0.9 с, это видно по анимации `MM_ChargedAttack`) и ударил на 35 урона по сектору радиусом 170+110=280 uu. Между ударами 2.5 с. Не отступает: если кулдаун не прошёл, просто стоит (`StopMovement`) и ждёт. Игрок успевает уйти из зоны за 0.9 с замаха, поэтому против Brute работает "кайт" (отходить во время замаха).

**Тактика Runner (hit-and-run).** Бежит быстро (650), атакует с 380 uu: сразу при начале атаки `LaunchCharacter` на 1400 uu/с вперёд (рывок), через 0.25 с проверка попадания (радиус 380+80=460, сектор dot>0.3), урон 12. После атаки контроллер в течение `RetreatTime = 1.6` с от `LastAttackTime` вместо атаки вызывает `Retreat`: отбегает на 700 uu от игрока. Затем возвращается и снова рвётся. Из-за того, что окно отступления (1.6) больше кулдауна (1.2), атака происходит сразу после окончания отступления. Умирает рэгдоллом.

Как отличается "AI": одни и те же функции контроллера, но параметры (`RetreatTime`, `AttackRange`, скорости) меняют поведение. Новые тактики не требуют менять код.

Сколько ударов нужно игроку (для демонстрации): топор 30 урона: Brute 9 ударов (250/30), Runner 2 удара (60/30). Винтовка 12: Brute 21, Runner 5. Пистолет 15: Brute 17, Runner 4. Гранатомёт 60: Brute 5, Runner 1.

---

## B. 4. Дерево поведения `BT_Enemy` (Blackboard `BB_Enemy`)

```
Selector (корень)
 |- [Decorator: Blackboard CanSeePlayer is Set (true); AbortMode = Both]
 |    Sequence
 |      BTT_Chase            (Chase: догнать/атаковать/отступить)
 |      Wait 0.3
 |- [Decorator: Blackboard LastKnownLocation is Set; AbortMode = Self]
 |    Sequence
 |      MoveTo LastKnownLocation (acceptable radius 100, track moving goal = true, allow partial path = true)
 |      Wait 2.0
 |      BTT_ClearKey         (очистить LastKnownLocation)
 |- (без декоратора)
      Sequence
        BTT_Patrol           (Patrol: идти в случайную точку у дома)
        Wait 0.3
```

Значения прочитаны из ассета `BT_Enemy` (список нод: Selector, 3 Sequence; Wait 0.3 / 2.0 / 0.3, без случайного отклонения). Оба декоратора это `Blackboard` с условием `Is Set` (не инвертированные) и `Notify Observer = On Result Change`: перепроверка идёт, когда результат условия сменился (ключ стал Set или перестал им быть), а не при любом изменении значения.

Как читается:
1. **Приоритет сверху вниз.** Selector выбирает первую ветку, у которой декоратор проходит.
2. **Ветка 1: видит игрока.** `CanSeePlayer` пишет `SetSensed`. Режим abort `Both` значит: если ключ изменился, ветка прерывает саму себя (когда игрок потерян) и прерывает нижестоящие ветки (когда игрок появился, пока враг патрулирует). Внутри `BTT_Chase` каждые 0.3 с (Wait) повторно вызывает `Chase` и так обновляет цель, атаку, отступление.
3. **Ветка 2: потерял игрока.** При потере `SetSensed(false)` записывает `LastKnownLocation`. Враг идёт в эту точку, ждёт 2 с, очищает ключ. Декоратор `AbortMode = Self`, после очистки ключа ветка заканчивается, и Selector уходит в ветку 3.
4. **Ветка 3: патруль** по умолчанию. Вызывает `Patrol` (случайная точка в радиусе `PatrolRadius` от `HomeLocation`), пауза 0.3 с.
5. Если `UseBehaviorTree = false`, дерево не запускается, а таймер `Think` (0.3 с) делает то же самое двумя функциями `Chase`/`Patrol` (запасной путь, оставлен намеренно). Ветки 2 (поиск в последней точке) в таймерной версии нет.
6. В `Die` вызывается `StopLogic("Dead")`, дерево останавливается.

Что уточнить на защите (неточно): если `MoveTo LastKnownLocation` не может построить путь, Sequence упадёт, ключ не очистится, и в следующем цикле всё повторится. В нормальной песочнице с покрытым NavMesh не проявлялось, но стоит знать.

---

## B. 5. Игрок: урон, реакция, смерть

### B5.1 Как игрок наносит урон врагам
- **Огнестрел** (`BP_InventoryComponent.Attack -> Fire`): создаётся `BP_Projectile` с уроном из `DT_Items` (Pistol 15, Rifle 12, Grenade Launcher 60). Скорость снаряда зависит от `Kind` (0: 4500 uu/с; 1 для гранатомёта: 1600 вперёд + 250 вверх, гравитация 980). Задержка между выстрелами: винтовка (item 7) 0.12 с, гранатомёт (item 8) 0.9 с, остальные 0.3 с; нужен боезапас.
- **`BP_Projectile.EventTick`:** сам двигает снаряд и каждый тик делает `LineTraceByChannel` по каналу `Visibility` (`TraceTypeQuery1`), игнорируя стрелка. При попадании `ApplyDamage(HitActor, Damage, causer=self)` и `DestroyActor`. Время жизни 4 с. Взрыва по области нет (неточно: у гранаты нет отдельного взрыва, только прямое попадание).
- **Топор** (`Attack` для WeaponType 2, `MeleeHit`): тратит стамину (Cost = 20), проигрывает `AM_Axe_Attack`, кулдаун 0.8 с. `MeleeHit` делает `MultiSphereTraceByChannel` (Visibility, радиус 60) от точки +50 до +170 uu перед игроком, собирает уникальные акторы и каждому делает `ApplyDamage` на 30 (урон топора из `DT_Items`).
- Оба пути идут по каналу **Visibility**, поэтому капсула врага обязана его блокировать (см. раздел 7).
- В `BP_EnemyBase.EventAnyDamage` урон идёт в `Health.TakeDamage`, затем `Die` или `PlayHurt`.

### B5.2 Как игрок получает урон и реагирует
`BP_PlayerCharacter.EventAnyDamage -> BP_InventoryComponent.TakeHit(Amount)`:
1. `Health = max(Health - Amount, 0)` (здоровье игрока живёт в инвентаре: `Health` и `MaxHealth` по 100, `Stamina` 100/100).
2. HUD-сообщение "Ouch! -N HP".
3. Если `Health <= 0`: сообщение "You died! Respawning..." и `PlayerCharacter.PlayerDeath`. Иначе `PlayerCharacter.HurtReaction(Amount)`.

**`HurtReaction(Amount)`:** работает только если `IsHurtPlaying` ложь. Выбор клипа:
- `Amount >= 25` -> `HurtAnimLong` (`Hit_Long_Reaction_Stand`);
- иначе если скорость XY > 300 (бежит) -> `HurtAnimRun` (`Hit_Reaction_Run`);
- иначе -> `HurtAnimShort` (`Hit_Short_Reaction`).
Затем `IsHurtPlaying = true`, `PlaySlotAnimationAsDynamicMontage` в слот `DefaultSlot` (из `ABP_Swat`, blend in 0.1, blend out 0.15), таймер `EndHurt` через длину клипа (сбрасывает `IsHurtPlaying`). То есть реакция накладывается поверх ходьбы/стояния, пока она играет, новая не запускается.
(Урон Brute 35 даёт Long-реакцию, Runner 12 даёт Short/Run.)

**`PlayerDeath`:** если ещё не мёртв: `IsPlayerDead = true`; запоминает относительную трансформацию меша (`MeshRestTransform`); `DisableInput`; меш `SetCollisionProfileName("Ragdoll")` + `SetSimulatePhysics(true)` (рэгдолл); таймер `RespawnPlayer` через 3 с.

**`RespawnPlayer`:** выключает физику меша; профиль меша обратно `CharacterMesh`; прикрепляет меш к капсуле и возвращает `MeshRestTransform`; `Inventory.RestoreStats` (здоровье и стамина до максимума); `DieAndRespawn` (телепорт на `RespawnTransform`, сохранённый на BeginPlay); `EnableInput`; `IsPlayerDead = false`.

Замечание (неточно, из чтения графов): у "мёртвого" игрока капсула остаётся, поэтому враги могут продолжать его видеть и бить на время рэгдолла; повторный `PlayerDeath` защищён флагом `IsPlayerDead`.

---

## B. 6. Уровень `L_Sandbox` (`/Game/Maps/L_Sandbox`)

| Актор | Положение | Примечание |
|---|---|---|
| `PlayerStart_0` | (0, 0, 92) | старт игрока |
| `BP_Enemy_Brute_C_0` | (-1500, -1200, 120), yaw 45 | Brute, значения как в CDO |
| `BP_Enemy_Runner_C_0` | (-1500, 1200, 120), yaw -45 | Runner, значения как в CDO |
| `NavMeshBoundsVolume_0` | (0,0,0), **scale 90 x 90 x 10** | коробка охватывает весь пол. Границы прочитаны через bounds актора: от (-9000, -9000, -1000) до (9000, 9000, 1000), то есть 18000 x 18000 x 2000 uu |
| `RecastNavMesh-Default` | (0,0,0) | `runtimeGeneration = Dynamic`, `agentRadius = 35`, `agentHeight = 144` |

Замечания:
- В уровне **один Brute и один Runner** (поиск по актёрам, подтверждено); `ENDTERM_NOTES.md` исправлен под это.
- Дистанция между врагами и PlayerStart: около 1900 uu, то есть вне `SightRadius = 1800`. Враги стартуют патрулём и замечают игрока при приближении.
- Оба врага имеют `AutoPossessAI = PlacedInWorldOrSpawned`, поэтому контроллер создаётся автоматически и для размещённых, и для заспавненных.
- Динамический NavMesh нужен, чтобы враги могли ходить, а `GetRandomReachablePointInRadius` и `MoveTo` находили путь.

---

## B. 7. Что было сломано и починено (по git-истории)

1. **Враги не получали урон (7ec065f).** Трассы снарядов и топора идут по каналу `Visibility`, но капсула врага его не блокировала (переопределение профиля коллизии на рантайме не применялось), поэтому трасса проходила насквозь и попадала в пол. Решение: в `BP_EnemyBase.UserConstructionScript` вызывается `SetCollisionResponseToChannel(Capsule, ECC_Visibility, ECR_Block)`.
2. **NavMesh не покрывал весь пол (15ee87f).** Враги не могли найти путь за пределами малой зоны. Решение: расширен `NavMeshBoundsVolume_0` (scale 90x90x10) и включена динамическая генерация (737426a), чтобы патруль и преследование работали по всему полу.
3. **В режиме BT прерывались атака и боль (b5d0f07).** Задача `BTT_Chase` вызывает `Chase` каждые 0.3 с; без проверки состояния `MoveToActor` обрывал атаку или hurt. Решение: в `Chase` и `Patrol` добавлена проверка NOR(IsDead или IsAttacking, IsHurt), и в этих состояниях только выставляется скорость.
4. **Hurt-реакция игрока (3234c05).** Процедурный наклон заменён на импортированные Mixamo-клипы (FBX в `SourceAssets/Animations`), играются динамическим монтажом в `DefaultSlot`.
5. **Behavior Tree.** Ранее BT был "руками": пока он не был собран, работал запасной путь (таймер `Think`). Теперь `BT_Enemy` создан и подключён (`UseBehaviorTree = true`); таймерный путь остался как fallback.

---

## B. 8. Замечания и неточности (что проверить перед защитой)

- `PreferredDistance`, ключи BB `PatrolLocation`, `EnemyState`, `SelfActor`, задачи `BTT_Attack`, `BTT_FindPatrolPoint` не используются. На вопрос "зачем" честный ответ: остатки итераций, вычищать можно (см. `Docs/AUDIT_UNUSED.md`).
- Таймеры `AttackHit` и `EndAttack` не отменяются при `PlayHurt`: если игрок ударил врага во время замаха, удар врага всё равно может дойти (в `AttackHit` проверяется только `IsDead`), а `EndAttack` позже выставит `State = "Chasing"`. Это поведение прочитано из графов, в игре не проверялось.
- `State` это обычный `Name` с текстовыми значениями, не enum. Для логики используются флаги `IsAttacking/IsHurt/IsDead`, а не `State`.
- Два флага смерти: `BP_EnemyBase.IsDead` и `BPC_Health.IsDead`; `Die` вызывается по флагу компонента, и оба должны быть согласованы.
- Подписки на диспетчеры `OnDeath/OnHealthChanged` у `BPC_Health` нет; они оставлены как расширение.
- Поворот к цели при патруле: `bUseControllerRotationYaw = true`, в `Chase` вызывается `SetFocus(Target)`, в `Patrol` `ClearFocus`; поворот по направлению движения при патруле обеспечивает стандартный `PathFollowing`/`AIController` (неточно, в графах это не видно).
- Перцепция: стимулы для игрока создаются автоматически (по умолчанию все Pawn регистрируются источниками зрения); это стандартное поведение UE, в графах не настраивалось (неточно).
- Игровые тесты (PIE) в рамках этого чтения не запускались, все выводы по статическому чтению графов и значений.

---

# Часть C. Вопросы на защите, короткие ответы и честные ограничения

## C. 1. DataTable вместо `Switch on Int` (почему и как)

- **Как было.** `BP_ItemPickup.ApplyItem` был длинной цепочкой `Switch on Int` по `ItemId`: в каждой ветке десятки нод `Set` для имени, меша, материала и трансформа (очень длинный граф).
- **Как стало.** Все данные лежат в таблице `DT_Items` (структура `S_ItemData`). Исходник таблицы это `SourceAssets/Data/DT_Items.csv`. `ApplyItem` делает `Get Data Table Row` по имени строки `ToString(ItemId)`, разбирает строку нодой `Break S_ItemData` и записывает поля. Если строки нет, выходит ветка `RowNotFound` с `PrintString` (около 43 нод в итоге).
- **Зачем.** Новый предмет это новая строка таблицы, а не новая ветка в графе; данные видно в одном месте; баланс правится без правки Blueprint.
- **Что ответить на "а почему не Data Asset на каждый предмет".** Таблица проще для 11 однотипных записей и импортируется из CSV; Data Asset удобнее, когда у каждого предмета своя логика или тяжёлые ссылки.

## C. 2. Format Text (чистка графов)

- Раньше сообщение вида `"Slot " + N + ": " + имя` собиралось 3-5 нодами `Append` + `ToString`. Теперь одна нода `Format Text` с шаблоном `"Slot {Number}: {Name}"`. Применено в `SelectSlot`, `TryPickup`, `Reload`, `HudWeapon`, `TakeHit`, `UpdateHUD` и у `BP_TrainingDummy`.
- Литералы: ноды `MakeLiteralInt/Float` убраны, число вписано в пин самой ноды сравнения/сложения.
- Что не сделано и почему: ShowMsg и HUD оставлены на String (смена типа в MCP невозможна без пересоздания переменных); одиночные `Append` оставлены (замена не уменьшает число нод). В `TakeHit` есть мёртвые (не подключённые к выполнению) дубли цепочек, они не удалены и ждут решения владельца.

## C. 3. Вопросы по инвентарю

- **Почему инвентарь это компонент.** `BP_InventoryComponent` можно повесить на любого персонажа; логика (слоты, HUD, атака) не смешивается с движением в `BP_PlayerCharacter`, а персонаж только передаёт ввод в компонент.
- **Почему слоты это массив ссылок на актёров.** Подобранный предмет не удаляется, а прячется (`SetActorHiddenInGame`, коллизия выключена): так сохраняются его параметры (например, `Ammo`), выбросить его легко (показать и поставить перед игроком).
- **Что будет, если инвентарь полон.** `TryPickup` проверяет `Length(Slots) >= Capacity`, показывает "Inventory is full" и ничего не меняет, предмет остаётся в мире.
- **Как огнестрел тратит патроны.** `Attack`: `Ammo - 1` на выстрел, `Fire` спавнит `BP_Projectile`; `Reload` переносит патроны из `Reserve` в магазин, `Reserve` пополняется Ammo Box.
- **Как ближний бой тратит выносливость.** `Attack` для weaponType 2: `Stamina -= Cost (20)` и `MeleeHit` (sphere trace + `ApplyDamage`); при нехватке выносливости удар не происходит.
- **Откуда HUD знает, что показывать.** `UpdateHUD` вызывается каждый тик и передаёт строки в `WBP_PlayerHUD.SetHUD`; виджет логики не содержит.

## C. 4. Вопросы по врагам и AI

- **Почему BT + функции в контроллере, а не вся логика в задачах.** Дерево отвечает только за выбор поведения (видит / потерял / патруль), а "как" вынесено в функции `Chase`/`Patrol` контроллера. Задачи `BTT_Chase`/`BTT_Patrol` одна нода: вызвать функцию и `FinishExecute`. Плюсы: нет дублирования логики, те же функции вызывает запасной таймер `Think` (`UseBehaviorTree = false`), логику проще читать и тестировать.
- **Как восприятие обновляет Blackboard.** `AIPerception` (зрение) вызывает `OnTargetPerceptionUpdated` для игрока; `SetSensed` пишет `CanSeePlayer`, `TargetActor`, а при потере игрока `LastKnownLocation` и очищает `TargetActor`. Декораторы дерева читают эти ключи.
- **Что такое Observer Aborts (flow abort mode).** Режим, при котором декоратор сам прерывает выполняющиеся ветки при смене условия. `Self` прерывает свою ветку, `Lower Priority` прерывает ветки ниже, `Both` оба. У ветки "видит игрока" стоит `Both` (прервать патруль, когда игрок появился, и прервать преследование, когда он пропал). У ветки "идти в последнюю известную точку" стоит `Self`.
- **Как враги видят игрока.** Зрение: радиус 1800, потеря 2300, полуугол 80 градусов; игрок нейтрал, поэтому в `DetectionByAffiliation` включены все три группы.
- **Как смерть выключает коллизии.** `Die`: капсула `SetCollisionEnabled(NoCollision)`; меш либо рэгдолл (профиль "Ragdoll", `SimulatePhysics`), либо `NoCollision` + анимация смерти; `DisableMovement`; `BrainComponent.StopLogic` останавливает дерево; `SetLifeSpan` удаляет труп через 10 с. Флаг `IsDead` блокирует новые атаки и урон.
- **Чем Brute и Runner отличаются без отдельной логики.** Одни и те же функции читают разные значения переменных: скорость, дальность и урон атаки, замах, `LungeSpeed`, `RetreatTime`, `UseRagdoll` (раздел B.3).
- **Почему капсула врага блокирует Visibility.** Оружие игрока попадает по трассе `Visibility`; без блока трассы шли сквозь врага (раздел B.7, пункт 1).
- **Зачем NavMesh.** `MoveToActor`, `MoveToLocation` и `GetRandomReachablePointInRadius` работают по навигационной сетке; `NavMeshBoundsVolume_0` покрывает весь пол, генерация динамическая.

## C. 5. Известные ограничения и честные ответы

| Что | Как ответить |
|---|---|
| Двери и кнопки не реагируют на игрока | Они кастуют к `BP_Swat`, а игрок это `BP_PlayerCharacter` (проверено по `BP_Door`). Это наследие другого ДЗ, на ДЗ №7 и Endterm не влияет. Исправление: каст к `Character`/`BP_PlayerCharacter` или смена родителя; пока не сделано |
| Нет регена здоровья и выносливости | Сознательно: восстановление только предметами и респауном |
| Гранатомёт без взрыва по области | Только прямое попадание, 60 урона |
| Общий запас патронов на всё оружие | Упрощение: один `Reserve` |
| `State` врага это Name, не enum | Инструменты не создают enum; логика идёт по булевым флагам |
| Таймеры `AttackHit`/`EndAttack` не отменяются при ударе по врагу | Возможен "удар из-под удара" на замахе; в игре не проверялось |
| `BTT_Attack`, `BTT_FindPatrolPoint`, лишние ключи Blackboard | Остатки первой версии, ни на что не влияют (список в `AUDIT_UNUSED.md`) |
| Мёртвые ноды в `TakeHit`, пустые события и т.п. | Не влияют на работу; чистка ждёт решения |
| HUD и ShowMsg на String, а не Text | Перевод невозможен без пересоздания переменных и перепривязки вызовов; не стоит риска ради ~15-20 нод |
| Полный бой в игре не прогонялся в этом проходе | Всё сверено по графам и свойствам; перед защитой пройдите сценарий из A.4 вручную |
| `BT_Enemy` и `BTT_*` не в git | Файлы есть на диске, но не закоммичены; закоммитить после подтверждения, что дерево финальное |
