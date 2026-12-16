# Endterm: враги, AI и боёвка (UE 5.8, только Blueprints)

Краткая сводка. Подробные описания, значения и ответы на вопросы защиты: `Docs/DEFENSE_GUIDE.md` (часть B и часть C). Этот файл заменяет прежнюю версию, которая устарела.

## Что сделано
Папка `Content/Blueprints/Combat/`:
- `BPC_Health`: компонент здоровья (`TakeDamage`, диспетчеры `OnHealthChanged` / `OnDeath`).
- `BP_EnemyBase` (Character): параметры, `DoAttack`, `AttackHit`, `PlayHurt`, `Die`, выбор анимации в `UpdateLocomotion`.
- `BP_Enemy_Brute` (медленный, 250 HP, тяжёлый удар) и `BP_Enemy_Runner` (быстрый, 60 HP, рывок, отступление, рэгдолл). Различаются только значениями переменных.

Папка `Content/Blueprints/Combat/AI/`:
- `BB_Enemy` (Blackboard), `BP_EnemyAIController` (AIPerception: зрение, `SetSensed`, `Chase`, `Patrol`, `TryAttack`, `Retreat`, запасной таймер `Think`).
- `BT_Enemy`: Selector с тремя ветками (видит игрока, идёт в последнюю известную точку, патруль), задачи `BTT_Chase`, `BTT_Patrol`, `BTT_ClearKey`. В контроллере `UseBehaviorTree = true`, `BehaviorTreeAsset = BT_Enemy`.
- Не используются, но лежат в папке: `BTT_Attack`, `BTT_FindPatrolPoint`.

Игрок: `BP_PlayerCharacter` / `BP_InventoryComponent`: урон `EventAnyDamage` -> `TakeHit`, hit-реакции (Mixamo-клипы в `Content/Characters/Swat/Animations/HitReactions`, исходные FBX в `SourceAssets/Animations`), смерть рэгдоллом и респаун через 3 с.

Уровень `L_Sandbox`: `NavMeshBoundsVolume_0` (18000 x 18000 x 2000, динамическая генерация), **1 Brute и 1 Runner**, NavMesh, предметы и манекены для ДЗ №7.

## Что важно знать
- Капсула врага блокирует канал `Visibility` (`UserConstructionScript`), иначе трассы оружия проходят сквозь врага.
- `Chase` и `Patrol` не вмешиваются, пока враг мёртв, атакует или в hurt (иначе BT каждые 0.3 с прерывал бы атаку).
- Трассы выстрела и удара топором рисуются отладочными линиями на 2 секунды.
- `State` врага это переменная типа Name (enum инструментами не создаётся), логика идёт по флагам.

## Не проверено / открыто
- Полный бой в игре (PIE) в последнем проходе не запускался.
- `BT_Enemy` и `BTT_*` ещё не закоммичены в git (ждут подтверждения владельца).
- Двери и интерактивные BP кастуют к `BP_Swat`, игрок это `BP_PlayerCharacter` (к Endterm не относится).
- Список неиспользуемых нод/ключей и мёртвых нод: `Docs/AUDIT_UNUSED.md`.
