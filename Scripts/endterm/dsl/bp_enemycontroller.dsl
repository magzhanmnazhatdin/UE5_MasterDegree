(event `self.ReceivePossess`
  (params (PossessedPawn :type "Pawn Object Reference"))
  ; [0.3 0.5 0.8] Start the behavior tree; the spawn point is the patrol centre
  (`AIController.RunBehaviorTree` self (`self.Tree`))
  (bind BB (`AIBlueprintHelperLibrary.GetBlackboard` self))
  (`BlackboardComponent.SetValueAsVector` BB (`self.HomeKey`) (`Actor.K2_GetActorLocation` PossessedPawn))
  (`BlackboardComponent.SetValueAsVector` BB (`self.PatrolKey`) (`Actor.K2_GetActorLocation` PossessedPawn))
  (add `AIPerceptionComponent.OnTargetPerceptionUpdated` (`self.Perception`) (`|CreateDelegate` :!event `HandlePerception`)))

(event `HandlePerception`
  (params (Actor :type "Actor Object Reference") (Stimulus :type "AIStimulus Structure"))
  ; [0.6 0.3 0.7] Only the player matters. Seen: attack. Lost: search the last known spot, then give up
  (if (!= Actor (`GameplayStatics.GetPlayerPawn` 0))
    (return))
  (bind (Age ExpirationAge Strength StimLoc ReceiverLoc Tag bSensed) (`break AIStimulus` Stimulus))
  (if bSensed
    (`KismetSystemLibrary.K2_ClearTimer` self "ForgetTarget")
    (`self.SetTarget` Actor)
    (else
      (`BlackboardComponent.SetValueAsVector` (`AIBlueprintHelperLibrary.GetBlackboard` self) (`self.PatrolKey`) StimLoc)
      (`KismetSystemLibrary.K2_SetTimer` self "ForgetTarget" (`self.LoseSightTime`) false))))

(fn `SetTarget`
  (bind (Enemy bIsEnemy) (cast `/Game/Characters/Enemies/BP_EnemyBase` (`self.K2_GetPawn`) :!pure true))
  (if (or (not bIsEnemy) (not (`KismetSystemLibrary.IsValid` NewTarget)) (!= NewTarget (`GameplayStatics.GetPlayerPawn` 0)))
    (return))
  (if (`/Game/Characters/Enemies/BP_EnemyBase.bIsDead` Enemy)
    (return))
  (`BlackboardComponent.SetValueAsObject` (`AIBlueprintHelperLibrary.GetBlackboard` self) (`self.TargetKey`) NewTarget)
  (`AIController.K2_SetFocus` self NewTarget)
  (`/Game/Characters/Enemies/BP_EnemyBase.SetChasing` Enemy true))

(fn `ForgetTarget`
  ; [0.5 0.5 0.5] Back to patrolling at walking speed
  (`BlackboardComponent.ClearValue` (`AIBlueprintHelperLibrary.GetBlackboard` self) (`self.TargetKey`))
  (`AIController.K2_ClearFocus` self)
  (bind (Enemy bIsEnemy) (cast `/Game/Characters/Enemies/BP_EnemyBase` (`self.K2_GetPawn`) :!pure true))
  (if bIsEnemy
    (`/Game/Characters/Enemies/BP_EnemyBase.SetChasing` Enemy false)))
