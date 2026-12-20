# Шпаргалка к защите финального проекта: BLACKOUT — Sector 7

UE 5.9, только Blueprints, ветка `feature/endterm-manny`. Старые файлы `DEFENSE_GUIDE.md`, `ENDTERM_NOTES.md` и `AUDIT_UNUSED.md` относятся к прошлым заданиям (ДЗ №7 и мидтерм на `L_Sandbox`). Этот файл про финальный проект.

## 1. Идея за 30 секунд
Исследовательский комплекс «Сектор 7» обесточен и захвачен. Игрок, боец SWAT, должен запустить **3 генератора** (у каждого своя головоломка). Когда все три работают, открывается выход и включается лифт эвакуации. Встал на лифт: **Victory**. Умер: **Game Over**. Оба экрана с кнопками Restart и Main Menu. На экране победы видно время прохождения и число убитых врагов.

## 2. Как игра соответствует заданию
| Пункт задания | Что показать |
|---|---|
| Начало, геймплей, концовка | `L_MainMenu` → `L_Endterm` → Victory / Game Over |
| Цель | счётчик целей в HUD «Restore power: 0 / 3 generators», лифт открывается после 3/3 |
| Головоломки | предохранитель для генератора A; рубильник и электро-пол перед генератором B; кодовые консоли C-A-B перед генератором C |
| Оружие | топор (ближний бой), пистолет (одиночные), винтовка (автомат); смена клавишами 1/2/3 |
| Типы врагов | стрелок (очереди издалека, 90 HP) и громила (топор, 220 HP, крупнее) |
| AI | AI Perception (зрение) + Behavior Tree: патруль → погоня → атака |
| UI | главное меню, HUD, пауза, Victory, Game Over |
| Полировка | свет меняется при восстановлении питания, фонарик, звуки, реакции на попадания, рэгдолл, подсказки на стенах и сообщения |

## 3. Архитектура и SOLID (частый вопрос)
- **S (единственная ответственность).** Здоровье живёт в `BPC_Health`, оружие в `BPC_WeaponHandler`, поиск интерактивов в `BPC_Interaction`, предметы в `BPC_Inventory`. Персонаж только соединяет компоненты.
- **O (открыт для расширения).** Новый интерактив = наследник `BP_InteractableBase` с переопределённым `OnInteracted`. Базу менять не нужно. Новый враг = наследник `BP_EnemyBase` с другими значениями переменных.
- **L (подстановка).** Любой наследник `BP_WeaponBase` работает в `BPC_WeaponHandler`. Любой враг работает с тем же контроллером и деревом.
- **I (разделение интерфейсов).** Пять маленьких интерфейсов: `BPI_Interactable`, `BPI_Activatable`, `BPI_PickupReceiver`, `BPI_GameFlow`, `BPI_AnimState`.
- **D (зависимость от абстракций).** Генератор не знает про двери: он вызывает `SetActivated` через интерфейс у всех актёров с нужным тегом (`TargetTag`). Геймплей сообщает GameMode через `BPI_GameFlow`, а не через Cast.
- **Шаблонный метод.** `Interact` в базе проверяет `bEnabled`/`bUsed`, проигрывает звук и вызывает `OnInteracted`, который переопределяет наследник.
- **События вместо опроса.** HUD подписан на диспетчеры (`OnHealthChanged`, `OnWeaponChanged`, `OnAmmoChanged`, `OnFocusChanged`, прогресс целей). Interaction ищет цель таймером 10 раз в секунду, а не в Tick.

## 4. Основные блюпринты
**Core/Framework**
- `BP_EndtermGameMode`: хранит `CompletedObjectives`, `RequiredObjectives` (3), `EnemiesKilled`, время старта. `ReportObjectiveCompleted` засчитывает цель один раз. После 3/3 вызывается `OpenExit`: `SetActivated(true)` у всех актёров с тегом `Exit` (дверь и лифт). `ReportPlayerDied` даёт анимации смерти доиграть и вызывает `LoseGame`. `EndGame` срабатывает только один раз.
- `BP_EndtermPlayerController`: создаёт HUD, `HandleGameEnded` заменяет HUD на экран победы или поражения, ставит паузу и включает курсор. Ещё в нём `TogglePause`, `RestartGame` (перезапуск уровня), `GoToMainMenu` и `ShowMessage` (геймплей пишет в HUD только через контроллер).
- `BP_MenuGameMode`: показывает `WBP_MainMenu`.

**Компоненты (Core/Components)**
- `BPC_Health`: `MaxHealth`, `Health`, `HandleDamage` (по событию урона владельца), `Heal`, диспетчеры `OnHealthChanged` и `OnDied`.
- `BPC_WeaponHandler`: стартовое оружие, `AddWeapon` (оружие того же класса только пополняет патроны), `EquipIndex`, `StartFire`/`StopFire` (автомат стреляет по таймеру), `Reload`, `GetAim` (игрок целится из камеры, AI из глаз).
- `BPC_Interaction`: sphere trace из камеры, принимает цель, только если она реализует `BPI_Interactable`, близко и `CanInteract`.
- `BPC_Inventory`: массив имён предметов, функции `AddItem`, `HasItem`, `RemoveItem`.

**Оружие** (`BP_WeaponBase` и наследники)
| | Урон | Интервал | Магазин / запас |
|---|---|---|---|
| Топор | 45 | 0.9 с | ближний бой, урон по сфере перед атакующим |
| Пистолет | 24 | 0.22 с | 12 / 48 |
| Винтовка | 12 | 0.11 с, автомат | 30 / 90 |
| Винтовка врага | 4 | очередь из 3 выстрелов | бесконечно |
| Топор громилы | 16 | 1.2 с | |

Выстрел работает как hitscan line trace только по WorldStatic и Pawn. Так триггеры и пикапы не останавливают пули.

**Враги** (`Characters/Enemies`)
- `BP_EnemyBase`: компоненты `Health` и `WeaponHandler`; переменные `AttackRange`, `BurstCount`, `WalkSpeed`/`ChaseSpeed`, `StartWeapon`, `EnemyMaxHealth`. Construction Script выставляет меш, масштаб, здоровье и оружие. При уроне играет реакцию и сразу замечает стрелявшего. При смерти: рэгдолл, звук, `ReportEnemyKilled`.
- `BP_Enemy_Rifleman`: 90 HP, дистанция 1500, очередь из 3 выстрелов. `BP_Enemy_Brute`: 220 HP, дистанция 170, топор, масштаб 1.18. **Отличаются только значениями.**
- `BP_EnemyController`: AI Perception (зрение 2600, угол 70°). Реагирует только на игрока. Если потерял игрока из виду, запоминает последнюю точку и через 5 с забывает цель.
- `BB_Enemy`: ключи `TargetActor`, `HomeLocation`, `PatrolLocation`.
- `BT_Enemy`: Selector → (1) Sequence «Combat» с декоратором «TargetActor is set», abort Both: `BTT_ApproachTarget` → `BTT_Attack` → Wait; (2) Sequence «Patrol»: `BTT_FindPatrolPoint` → MoveTo → Wait.

**Геймплей (Gameplay)**
- `BP_Generator`: если нужен предмет (`RequiredItem`), проверяет инвентарь, забирает предмет, загорается зелёным, включает зону своим тегом и сообщает цель.
- `BP_KeyItem` (предохранитель), `BP_Switch` (рубильник выключает `BP_HazardField`), `BP_SequenceConsole` + `BP_SequencePuzzle` (верный порядок `[2,0,1]` = CHARLIE, ALPHA, BRAVO; ошибка сбрасывает прогресс).
- `BP_Door` (панель уезжает через `MoveComponentTo`), `BP_PowerLight` (красный свет без питания и белый с питанием), `BP_HazardField` (урон только игроку), `BP_ExitLift`, `BP_MessageTrigger`, пикапы `BP_Pickup_Health/Ammo/Weapon`.

**Анимация**: один `ABP_Humanoid` для героя и врагов (скелет Manny, анимации Lyra): локомоушен для без оружия, пистолета и винтовки, прыжок, aim offset, слоты для монтажей. Персонаж отдаёт свою позу через `BPI_AnimState`.

## 5. Как собран контент
- Swat перенесён на скелет Manny (кости совпадают с Manny, анимации подходят без ретаргета).
- Пропсы: референс-лист сгенерирован ChatGPT (`SourceAssets/Props/PropSheet_ChatGPT_screenshot.jpg`), модели собраны в Blender скриптом `Scripts/endterm/blender_props.py` и импортированы в `Content/Props`. Блюпринты берут меш из переменной `DisplayMesh`.
- Уровень и сцену меню строят скрипты `Scripts/endterm/build_level.py` и `build_menu.py`, поэтому их можно пересобрать с нуля.

## 6. Вероятные вопросы и короткие ответы
1. **Почему компоненты, а не всё в персонаже?** Их переиспользуют герой и враги, и каждый отвечает за одно (SRP).
2. **Как враг видит игрока?** `AIPerception` (Sight) в контроллере, событие `OnTargetPerceptionUpdated` пишет игрока в Blackboard `TargetActor`.
3. **Как BT переключается с патруля на бой?** Декоратор Blackboard «TargetActor is set» с abort Both прерывает патруль, когда цель появляется, и бой, когда цель стирается.
4. **Как генератор открывает дверь?** Через тег и интерфейс `BPI_Activatable`. Генератор не знает класс двери.
5. **Как работает победа?** Генераторы сообщают GameMode (`ReportObjectiveCompleted`). После 3/3 GameMode активирует актёров с тегом `Exit`. Лифт по overlap игрока вызывает `ReportPlayerReachedExit`, а GameMode через `EndGame` просит контроллер показать Victory.
6. **Почему пули не застревают в триггерах?** Трассировка идёт только по типам WorldStatic и Pawn.
7. **Как Restart?** `RestartGame` в контроллере заново открывает текущий уровень, а Main Menu открывает `L_MainMenu`.
8. **Чем отличаются враги?** Только значениями по умолчанию (HP, оружие, дистанция, скорость). Логика общая в `BP_EnemyBase`.
9. **Где навигация?** `NavMeshBoundsVolume` на весь уровень, RecastNavMesh с динамической генерацией (навмеш пересчитывается при изменениях в уровне).
10. **Пауза?** Esc/P → `TogglePause` в контроллере, на экранах победы и поражения пауза не открывается.

## 7. Перед защитой проверь
- Пройди игру целиком в собранной версии (`Packaged/Windows/Task0.exe`) и запиши видео.
- Громила с двумя стрелками рядом снимает ~100 HP за 8 секунд, если стоять на месте. Это задумано: нужно двигаться и брать аптечки.
- Старые уровни (`L_Sandbox`, `Lvl_ThirdPerson*`) и папка `Content/Blueprints` остались от прошлых заданий. В сборку они не попадают (cook только для `L_MainMenu` и `L_Endterm`).
