# Endterm: враги, AI и боёвка (UE 5.8, только Blueprints)

## Что сделано
Папка `Content/Blueprints/Combat/`:
- `BPC_Health` — компонент здоровья (MaxHealth, CurrentHealth, `TakeDamage`, диспетчеры OnHealthChanged / OnDeath).
- `BP_EnemyBase` (Character) — базовый враг: скорости, дальность/урон/задержки атаки, состояние (`State`: Idle/Attacking/Hurt/Dead), анимации Idle/Walk/Run/Attack/Hurt/Death, функции `DoAttack`, `PlayHurt`, `Die`.
- `BP_Enemy_Brute` — медленный, 250 HP, тяжёлый удар с долгим замахом, красный, крупнее.
- `BP_Enemy_Runner` — быстрый, 60 HP, рывок при атаке (LaunchCharacter), после удара отступает, смерть рэгдоллом, зелёный.

Папка `Content/Blueprints/Combat/AI/`:
- `BB_Enemy` — Blackboard (TargetActor, CanSeePlayer, LastKnownLocation, HomeLocation, PatrolLocation, EnemyState).
- `BP_EnemyAIController` — AIPerception (зрение), патруль вокруг дома → обнаружение → преследование → атака; логика реализована в Blueprint (функции Think/Chase/Patrol/Retreat/TryAttack), пишет значения в Blackboard.

Игрок: `BP_PlayerCharacter` / `BP_InventoryComponent` — получает урон от врагов (AnyDamage → TakeHit), реакция на удар (наклон), смерть рэгдоллом и респаун через 3 с.
Уровень `L_Sandbox`: NavMeshBoundsVolume (runtime generation = Dynamic), 2 Brute и 2 Runner.

## Как проверить
Открыть `L_Sandbox`, Play. Враги патрулируют, при виде игрока (до 1800 uu) бегут к нему и атакуют. Игрок бьёт врагов выстрелом/топором (ApplyDamage) — у врага проигрывается hurt-анимация, при 0 HP — смерть (анимация или рэгдолл), движение/атаки останавливаются, коллизия отключается, труп удаляется через 10 с.

## Что осталось вручную / ограничения
- **Behavior Tree** через MCP создать нельзя (редактор зависает на диалоге). Blackboard готов. Вручную: Content Browser → AI → Behavior Tree (`BT_Brute`, `BT_Runner`), выбрать `BB_Enemy`, собрать Selector/Sequence; в контроллере задать `BehaviorTreeAsset` и включить `UseBehaviorTree`. Пока вместо BT работает Blueprint-логика (таймер Think).
- Hurt-анимации игрока: три Mixamo-клипа в `Content/Characters/Swat/Animations/HitReactions` (Hit_Short_Reaction, Hit_Reaction_Run, Hit_Long_Reaction_Stand, исходные FBX в `SourceAssets/Animations`). `HurtReaction(Amount)` в BP_PlayerCharacter выбирает клип (бег → Run, урон ≥ 25 → Long, иначе Short) и играет его динамическим монтажом в слоте DefaultSlot из ABP_Swat; пока клип играет, новый не запускается.
- `State` — переменная типа Name (enum через инструменты создать нельзя).
- Запись геймплея и ссылки для сдачи — на вас.

## Аудит проекта
- Скомпилированы все 33 Blueprint/ABP/WBP из `Content/` (с «warnings as errors»): ошибок и предупреждений нет, править было нечего.
- PIE-проверка боя: враг замечает игрока, преследует, атакует; игрок теряет HP (Runner −12), умирает и респаунится; видимость капсулы врага Block (попадания оружия по Visibility проходят).
- Раскладку старых графов выровнял автоматически (только позиции нод, логика и связи не менялись): было до 3820 пересечений в графе, стало 0, в нескольких больших EventGraph остались единичные (по эвристике). Все Blueprint после этого перекомпилированы без ошибок.
- Ретаргет hurt/death-анимаций Manny → Swat не сделан; у игрока процедурный наклон + рэгдолл. Ручной путь: Content Browser → правый клик на MM_HitReact_* → Retarget Animations (RTG_Manny_To_Swat) → монтаж → вызвать в `HurtReaction`.
