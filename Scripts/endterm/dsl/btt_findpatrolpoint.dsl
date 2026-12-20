(event `self.ReceiveExecuteAI`
  (params (OwnerController :type "AIController Object Reference") (ControlledPawn :type "Pawn Object Reference"))
  ; [0.3 0.6 0.3] Pick a random reachable point around the enemy's home
  (bind BB (`AIBlueprintHelperLibrary.GetBlackboard` OwnerController))
  (bind Home (`BlackboardComponent.GetValueAsVector` BB (`self.HomeKey`)))
  (bind (Enemy bIsEnemy) (cast `/Game/Characters/Enemies/BP_EnemyBase` ControlledPawn :!pure true))
  (bind (Point bFound) (`NavigationSystemV1.K2_GetRandomReachablePointInRadius` Home (select `bool` bIsEnemy :true (`/Game/Characters/Enemies/BP_EnemyBase.PatrolRadius` Enemy) :false 900.0)))
  (if bFound
    (`BlackboardComponent.SetValueAsVector` BB (`self.PatrolKey`) Point)
    (else
      (`BlackboardComponent.SetValueAsVector` BB (`self.PatrolKey`) Home)))
  (`self.FinishExecute` true))
