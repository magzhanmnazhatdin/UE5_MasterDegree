# Аудит блюпринтов: лишнее, дубликаты, подозрительные значения

Дата: 2026-12-16. Режим: только чтение, ничего не менялось и не удалялось.

**Как читать.** Граф читался через `read_graph_dsl`, а он показывает часть нод с потерями (например, переменную может подписать именем чужого класса). Поэтому у каждого пункта есть уверенность: **точно** (проверено по нодам), **похоже** (по дампу графа, стоит открыть в редакторе), **неточно** (мог обмануть дамп).
Риск удаления: **безопасно** / **проверить** / **оставить**.

## 0. Что отброшено как ложные срабатывания

Автоматический разбор принял за ошибки то, что на деле является особенностью отображения: в `BP_EnemyBase.EventBeginPlay` строки `AbilitySystemTestAttributeSet|SetMaxHealth` и `BPCHealth|SetCurrentHealth` на самом деле обычные `VariableSet`, а в `BP_EnemyAIController.Patrol` вызов `BPPlayerCharacter|GetWalkSpeed` это `VariableGet` переменной `WalkSpeed` врага. Это не ошибки и не мусор.

## 1. Главное, что стоит проверить в первую очередь

| # | Что | Уверенность | Действие |
|---|-----|-------------|----------|
| 1 | `BP_Door`, `BP_Button`, `BP_DeathTrigger`, `BP_HazardBarrier`, `BP_PowerGenerator`, `BP_ConsoleSwitch`, `BP_CheckPoint` делают `Cast To BP_Swat`, а игрок в песочнице это `BP_PlayerCharacter` (оба наследуются от `Character`, не друг от друга). Каст к `BP_Swat` для `BP_PlayerCharacter` не пройдёт, двери, кнопки и триггеры смерти могут не реагировать на игрока. | похоже | Проверить в PIE: подойти к двери и триггеру. Если не работает, заменить каст на `BP_PlayerCharacter`. |
| 2 | `BP_HazardBarrier.OnComponentBeginOverlap` открывает уровень `Lvl_ThirdPerson2` (остаток шаблона), а не убивает игрока. | похоже | Проверить, нужно ли это. Скорее всего должно вызывать смерть и респаун, как `BP_DeathTrigger`. |
| 3 | `BP_TrainingDummy.EventAnyDamage`: после `Delay 0.15` проверка `Health <= 0` использует значение до вычитания урона. | неточно | Открыть граф и проверить, что условие смерти читает новое значение. |
| 4 | `BP_InventoryComponent.TryPickup`: в сообщении о вместимости `Capacity` выводится дважды (должно быть `Length/Capacity`). | неточно | Проверить текст в игре. |
| 5 | `BP_InventoryComponent.Reload`: значения `Ammo`/`MagSize` читаются до `IsValid(Equipped)`. | похоже | Перенести чтение после проверки. |
| 6 | `BP_Hurtbox`: Cast к `BP_InventoryComponent` без проверки результата, `Delay` внутри overlap без cooldown. | похоже | Добавить `IsValid` и/или флаг cooldown. |

## 2. Пустые события и заглушки (безопасно удалять)

Это стандартные пустые события, которые UE добавляет в шаблоне. Они ничего не делают, а пустой `Event Tick` ещё и держит тик включённым.

| Блюпринт | Что пустое | Риск |
|----------|-----------|------|
| `BP_Button` | `EventBeginPlay`, `EventActorBeginOverlap`, `EventTick` | безопасно |
| `BP_DeathTrigger` | `EventBeginPlay`, `EventActorBeginOverlap`, `EventTick` | безопасно |
| `BP_CheckPoint` | `EventBeginPlay`, `EventActorBeginOverlap`, `EventTick` | безопасно |
| `BP_MovingPlatform` | `EventActorBeginOverlap`, `EventTick` | безопасно |
| `BP_Hurtbox` | `EventBeginPlay`, `EventActorBeginOverlap`, `EventTick` | безопасно |
| `BPC_Health` | `EventTick` (пустой, при этом включает тик компонента) | безопасно |
| `BP_EnemyBase` | `EventActorBeginOverlap` | безопасно |
| `BP_Enemy_Brute`, `BP_Enemy_Runner` | заглушки `Parent: BeginPlay/ActorBeginOverlap/Tick/ConstructionScript` | безопасно |
| `BP_ItemPickup` | `EventActorBeginOverlap` | безопасно |
| `BP_Projectile` | `EventActorBeginOverlap`, пустой `UserConstructionScript` | безопасно |
| `BP_Swat` | события-заглушки `1`, `2`, `3`, `LeftMouseButton`, `R` | проверить (если `BP_Swat` оставляем) |
| `BP_ThirdPersonCharacter`, `BP_FirstPersonCharacter` | пустые события ввода `IA_Move/Look/MouseLook/Jump` | безопасно, если сами блюпринты удаляются |

## 3. Переменные, которые не используются

| Блюпринт | Переменная | Уверенность | Риск | Комментарий |
|----------|-----------|-------------|------|-------------|
| `BP_EnemyBase` | `PreferredDistance` | похоже | проверить | не читается в графе врага. Проверить, не нужна ли в AIController. |
| `BP_EnemyAIController` | `LastKnownLocation` (как переменная) | похоже | проверить | пишется в `SetSensed`, читается только через ключ blackboard |
| `BP_HazardBarrier` | `bKillOnTouch` | неточно | проверить | в графах не читается |
| `BP_PlayerCharacter`, `BP_Swat` | `CurrentWeaponType_0/_1/_2`, `CurrentWeaponActor_0/_1/_2` | похоже | проверить | остатки копипаста, нигде не используются |
| `BP_PlayerCharacter` | `CurrentButton` | неточно | проверить | в `IA_Interact` читается, но нигде не пишется |
| `BP_ThirdPersonCharacter` | `RespawnTransform` | похоже | безопасно, если удаляется весь BP | пишется в `BeginPlay`, `DieAndRespawn` никто не вызывает |
| `BP_MovingPlatform` | `MoveTimline` (опечатка в имени) | точно | оставить | только косметика |

## 4. Дубликаты и устаревшие ассеты

| Ассет | Что | Уверенность | Риск | Действие |
|-------|-----|-------------|------|----------|
| `Content/Template/Characters/Mannequins` (126 МБ) | полная копия `Content/Characters/Mannequins` (те же 126 МБ). Ссылается только `BP_ThirdPersonCharacter`. | точно | проверить через Reference Viewer | если `BP_ThirdPersonCharacter` не нужен, папку можно удалить |
| `BP_ThirdPersonCharacter`, `BP_FirstPersonCharacter` | шаблонные персонажи UE, песочницей не используются | похоже | проверить | кандидаты на удаление (через Reference Viewer) |
| `BP_Swat` | старая копия `BP_PlayerCharacter` без `HurtReaction`/`PlayerDeath`/`RespawnPlayer`. Но на неё ссылаются касты интерактивных блюпринтов (см. п. 1.1). | похоже | **оставить, пока не решён п. 1.1** | сначала поправить касты, потом удалять |
| `BP_Weapon_Rifle`, `BP_Weapon_Axe` | пустые Actor-блюпринты (нет переменных и логики), на них ссылается только старый `PlayerCharacter.EquipWeapon` | неточно | проверить | вместе с `EquipWeapon` кандидаты на удаление |
| `BP_FirstPersonPlayerController` | полный дубликат `BP_ThirdPersonPlayerController` | похоже | проверить | кандидат на удаление |
| `BP_FirstPersonCameraManager`, `BP_FirstPersonGameMode`, `BP_ThirdPersonGameMode` | пустые, песочница использует `BP_SandboxGameMode` | похоже | проверить | кандидаты на удаление |
| `Lvl_FirstPerson`, `Lvl_ThirdPerson`, `Lvl_ThirdPerson1`, `Lvl_ThirdPerson2` | шаблонные уровни, стартовая карта `L_Sandbox` | точно | проверить | кандидаты на удаление. Не удалять `Lvl_ThirdPerson2`, пока не решён п. 1.2 |
| `BTT_Attack` | не используется в `BT_Enemy`. Содержит `DoAttack` + `Delay`. | точно | безопасно | можно удалить |
| `BTT_FindPatrolPoint` | пустой `ReceiveExecuteAI` без `Finish Execute`, не используется в `BT_Enemy` | точно | безопасно | можно удалить |
| `BTT_Chase`, `BTT_Patrol` | почти одинаковые по структуре (Cast, вызов функции, Finish Execute) | точно | оставить | дубль шаблона, но так задумано |
| `BTT_ClearKey` | ключ `LastKnownLocation` зашит литералом | точно | оставить | можно заменить `BlackboardKeySelector` (по желанию) |
| `BP_EnemyAIController` (Think-таймер, `SetSensed`, `Think`) | работает параллельно BT. Это запасной путь при `UseBehaviorTree=false`. | точно | оставить | по желанию убрать, когда BT окончательно принят |
| `BPC_Health` и `BP_InventoryComponent` | здоровье есть в обоих (`Health`/`MaxHealth` в инвентаре у игрока) | неточно | проверить | возможное дублирование, но у игрока и врагов разные системы |
| `BP_EnemyBase.IsDead` и `BPC_Health.IsDead` | два флага смерти, надо синхронизировать | похоже | оставить | не мусор, но стоит знать |
| `BPC_Health.MaxHealth` и `BP_EnemyBase.StartHealth` | дублируют друг друга | похоже | оставить | в `BeginPlay` пишется дважды |
| Input: `IA_*` | в `BP_PlayerCharacter` все события есть, в `BP_Swat`/`BP_ThirdPerson`/`BP_FirstPerson` часть пустая | неточно | проверить | проверить `IA_Use/Drop/Reload` вручную |

## 5. Дублирующаяся логика (кандидаты на функцию)

| Блюпринт | Что повторяется | Риск | Действие |
|----------|----------------|------|----------|
| `BP_EnemyAIController` | условие `NOR(IsDead, IsAttacking, IsHurt)` в `Chase`, `Patrol`, `Think` (3 копии) | безопасно | вынести в функцию `CanAct` |
| `BP_EnemyAIController.Patrol` | `GetRandomReachablePointInRadius` вызывается дважды подряд (проверка и `MoveTo` получают разные случайные точки) | безопасно | сохранить результат в переменную |
| `BP_EnemyAIController.EventOnPossess` | `Cast to BP_EnemyBase` делается дважды | безопасно | один каст |
| `BP_EnemyBase.AttackHit` | `PlayerLoc - SelfLoc` считается дважды, `GetActorLocation` 4 раза | безопасно | один раз посчитать и сохранить |
| `BP_EnemyBase.EndHurt`/`EndAttack` | оба делают `SetCurrentLoopAnim 0` | безопасно | оставить, мелочь |
| `BP_TrainingDummy`, `BP_Hurtbox` | блок «красная подсветка, Delay, вернуть материал» повторён | безопасно | вынести в функцию |
| `BP_Door` | `Lerp` по таймлайну в двух ветках (Play/Reverse) | неточно | проверить |
| `BP_PlayerCharacter.StartAiming/StopAiming` | два одинаковых блока Timeline `TL_AimCamera` (Lerp 350 и 180) | безопасно | один timeline с `Play`/`Reverse` |
| `BP_InventoryComponent.Attack` | `NextAttack = GameTime + 1.0` повторён 3 раза | безопасно | вынести в функцию |
| `BP_InventoryComponent.UseSelected` | ветки `ItemId 0` и `1` идентичны | безопасно | объединить в один case |
| `BP_InventoryComponent.SetAnimWeapon` | ветки `Default` и `0` дублируют друг друга | безопасно | объединить |
| `BP_InventoryComponent.UpdateHUD` | вызывается каждый кадр из `Tick`, пересобирает строки, плюс `FindNearest` (с `GetAllActorsOfClass`) каждый кадр | проверить | по желанию вызывать по таймеру или по событию |

## 6. Отладка, оставленная в графах

| Где | Что | Риск | Комментарий |
|-----|-----|------|-------------|
| `BP_Projectile` (`Setup`) | `DrawDebugType = ForDuration`, 2 с, красная/зелёная трасса | оставить | добавлено намеренно по просьбе, для отладки |
| `BP_InventoryComponent.MeleeHit` | то же, `MultiSphereTrace` | оставить | добавлено намеренно, для отладки |
| `BP_MovingPlatform.UserConstructionScript` | `DrawDebugLine` (жёлтая линия, только в редакторе) | оставить | предпросмотр пути |
| `BP_InventoryComponent.ShowMsg` | `PrintString` дублирует вывод в HUD | безопасно | убрать, если HUD работает |
| `BP_TrainingDummy.EventAnyDamage` | `PrintString` | безопасно | временная отладка |
| `BP_Button`, `BP_SequencePuzzle` | `PrintString` ("Door unlocked", "Puzzle solved!" и т. д.) | безопасно | отладочные сообщения |

## 7. Магические числа

| Где | Числа |
|-----|-------|
| `BP_EnemyAIController.Retreat` | `700.0`, `60.0` |
| `BP_EnemyBase` | `0.3` (порог dot в `AttackHit`), `10.0` (порог idle в `UpdateLocomotion`) |
| `BP_TrainingDummy` | `3.0` (респаун), `0.15` (мигание) |
| `BP_Hurtbox` | `20.0` (урон), `0.3` (Delay) |
| `BP_PlayerCharacter` | `25.0` (порог урона для `HurtReaction`), `300.0` (порог скорости) |
| `BP_InventoryComponent.Fire` | `90.0`, `45.0`, `1600`, `2200`, `4500`, `250`, `980` |
| `BP_InventoryComponent.Attack` | `0.12`, `0.9`, `0.3` (интервалы стрельбы по `ItemId`) |
| `BP_Door`, `BP_ConsoleSwitch`, `BP_PowerGenerator`, `BP_HazardBarrier` | цвета света зашиты константами (зелёный/красный, `(1, 0.7, 0)`) |

Это не ошибки, но при желании значения из `Attack`/`Fire` можно перенести в `DT_Items`.

## 8. Что менять в первую очередь

1. Проверить касты `BP_Swat` в интерактивных блюпринтах (п. 1.1) и `Lvl_ThirdPerson2` в `BP_HazardBarrier` (п. 1.2).
2. Удалить пустые события (раздел 2), это безопасно и мгновенно.
3. Удалить `BTT_Attack` и `BTT_FindPatrolPoint`.
4. После проверки через Reference Viewer удалить шаблонные ассеты (раздел 4), включая папку `Template` на 126 МБ.
5. Вынести дубли в функции (раздел 5), по желанию.
