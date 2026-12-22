(event `self.ReceiveExecuteAI`
  (params (OwnerController :type "AIController Object Reference") (ControlledPawn :type "Pawn Object Reference"))
  ; [0.8 0.2 0.2] The enemy decides how it attacks (burst or swing); the task only triggers it
  (bind Target (`BlackboardComponent.GetValueAsObject` (`AIBlueprintHelperLibrary.GetBlackboard` OwnerController) (`self.TargetKey`)))
  (bind (TargetActor bIsActor) (cast `Actor` Target :!pure true))
  (bind (Enemy bIsEnemy) (cast `/Game/Characters/Enemies/BP_EnemyBase` ControlledPawn :!pure true))
  (if (or (not bIsActor) (not bIsEnemy))
    (`self.FinishExecute` false)
    (return))
  (`AIController.K2_SetFocus` OwnerController TargetActor)
  (`self.FinishExecute` (`/Game/Characters/Enemies/BP_EnemyBase.PerformAttack` Enemy TargetActor)))
