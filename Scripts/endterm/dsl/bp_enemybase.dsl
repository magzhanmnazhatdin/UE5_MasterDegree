(fn `UserConstructionScript`
  ; [0.5 0.5 0.5] Each enemy type only fills in data; the components and logic live here
  (if (`KismetSystemLibrary.IsValid` (`self.BodyMesh`))
    (`SkinnedMeshComponent.SetSkinnedAssetAndUpdate` (`self.Mesh`) (`self.BodyMesh`) true))
  (if (`KismetSystemLibrary.IsValid` (`self.BodyMaterialA`))
    (`PrimitiveComponent.SetMaterial` (`self.Mesh`) 0 (`self.BodyMaterialA`))
    (`PrimitiveComponent.SetMaterial` (`self.Mesh`) 1 (`self.BodyMaterialB`)))
  (`SceneComponent.SetWorldScale3D` (`self.Mesh`) (`KismetMathLibrary.Conv_DoubleToVector` (`self.MeshScale`)))
  (`/Game/Core/Components/BPC_Health.SetMaxHealthValue` (`self.Health`) (`self.EnemyMaxHealth`))
  (if (`KismetSystemLibrary.IsValidClass` (`self.StartWeapon`))
    (`/Game/Core/Components/BPC_WeaponHandler.SetStartingWeapon` (`self.WeaponHandler`) (`self.StartWeapon`))))

(event `self.ReceiveBeginPlay`
  ; [0.2 0.6 0.3] Die through the health component, walk slowly until a target is found
  (add `/Game/Core/Components/BPC_Health.OnDied` (`self.Health`) (`|CreateDelegate` :!event `HandleDeath`))
  (`self.SetChasing` false))

(event `self.ReceiveAnyDamage`
  (params (Damage :type "Float (single-precision)") (DamageType :type "DamageType Object Reference") (InstigatedBy :type "Controller Object Reference") (DamageCauser :type "Actor Object Reference"))
  ; [0.8 0.2 0.2] Flinch and turn towards whoever shot us
  (bind Attacker (`GameplayStatics.GetPlayerController` 0))
  (if (or (`self.bIsDead`) (!= InstigatedBy Attacker))
    (return))
  (bind (PC bIsPC) (cast `/Game/Core/Framework/BP_EndtermPlayerController` Attacker :!pure true))
  (if bIsPC
    (`/Game/Core/Framework/BP_EndtermPlayerController.ShowHitMarker` PC false))
  (if (> (`KismetArrayLibrary.Array_Length` (`self.HitReactMontages`)) 0)
    (`self.PlayAnimMontage` (`KismetArrayLibrary.Array_Random` (`self.HitReactMontages`)) 1.0 "None"))
  (bind (AI bIsOurs) (cast `/Game/Characters/Enemies/AI/BP_EnemyController` (`self.GetController`) :!pure true))
  (if (and bIsOurs (`KismetSystemLibrary.IsValid` InstigatedBy))
    (`/Game/Characters/Enemies/AI/BP_EnemyController.SetTarget` AI (`Controller.K2_GetPawn` InstigatedBy))))

(fn `SetChasing`
  (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (select `bool` bChasing :true (`self.ChaseSpeed`) :false (`self.WalkSpeed`))))

(fn `IsInAttackRange`
  (if (not (`KismetSystemLibrary.IsValid` Target))
    (return false))
  ; [0.6 0.3 0.7] Close enough and nothing in between: enemies do not shoot at walls
  (if (> (`Actor.GetDistanceTo` self Target) (`self.AttackRange`))
    (return false))
  (return (`Controller.LineOfSightTo` (`self.GetController`) Target (0.0 0.0 0.0) false)))

(fn `PerformAttack`
  ; [0.6 0.3 0.7] Ranged enemies fire a short burst, melee enemies swing once
  (if (or (`self.bIsDead`) (not (`self.IsInAttackRange` Target)))
    (return false))
  (set `self.BurstLeft` (`self.BurstCount`))
  (`self.FireBurstShot`)
  (return true))

(fn `FireBurstShot`
  (if (or (`self.bIsDead`) (<= (`self.BurstLeft`) 0))
    (return))
  (set `self.BurstLeft` (- (`self.BurstLeft`) 1))
  (`/Game/Core/Components/BPC_WeaponHandler.FireOnce` (`self.WeaponHandler`))
  (if (> (`self.BurstLeft`) 0)
    (`KismetSystemLibrary.K2_SetTimer` self "FireBurstShot" 0.16 false)))

(fn `HandleDeath`
  ; [0.8 0.2 0.2] Ragdoll, stop thinking, tell the game mode, clean up later
  (if (`self.bIsDead`)
    (return))
  (set `self.bIsDead` true)
  (`KismetSystemLibrary.K2_ClearTimer` self "FireBurstShot")
  (`self.DetachFromControllerPendingDestroy`)
  (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision")
  (`PrimitiveComponent.SetCollisionProfileName` (`self.Mesh`) "Ragdoll" true)
  (`PrimitiveComponent.SetSimulatePhysics` (`self.Mesh`) true)
  (`PrimitiveComponent.AddImpulse` (`self.Mesh`) (* (`Actor.GetActorForwardVector` self) -4000.0) "pelvis" true)
  (bind Weapon (`/Game/Core/Components/BPC_WeaponHandler.GetCurrentWeapon` (`self.WeaponHandler`)))
  (if (`KismetSystemLibrary.IsValid` Weapon)
    (`Actor.K2_DestroyActor` Weapon))
  (if (`KismetSystemLibrary.IsValid` (`self.DeathSound`))
    (`GameplayStatics.PlaySoundAtLocation` (`self.DeathSound`) (`Actor.K2_GetActorLocation` self) (struct) 1.0 1.0 0.0 null null null null))
  (bind (PC bIsOurs) (cast `/Game/Core/Framework/BP_EndtermPlayerController` (`GameplayStatics.GetPlayerController` 0) :!pure true))
  (if bIsOurs
    (`/Game/Core/Framework/BP_EndtermPlayerController.ShowHitMarker` PC true))
  (message `/Game/Core/Interfaces/BPI_GameFlow.ReportEnemyKilled` (`GameplayStatics.GetGameMode`) self)
  (`self.SetLifeSpan` 12.0))

(event `self.ReceiveTick` :!delete)
