(event `self.ReceiveActorBeginOverlap`
  (params (OtherActor :type "Actor Object Reference"))
  ; [0.2 0.6 0.3] Anything that can receive pickups may take it; we vanish only if it was accepted
  (if (not (`KismetSystemLibrary.DoesImplementInterface` OtherActor "/Game/Core/Interfaces/BPI_PickupReceiver.BPI_PickupReceiver_C"))
    (return))
  (if (`self.ApplyTo` OtherActor)
    (if (`KismetSystemLibrary.IsValid` (`self.PickupSound`))
      (`GameplayStatics.PlaySoundAtLocation` (`self.PickupSound`) (`Actor.K2_GetActorLocation` self) (struct) 1.0 1.0 0.0 null null null null))
    (bind (PC bIsOurs) (cast `/Game/Core/Framework/BP_EndtermPlayerController` (`GameplayStatics.GetPlayerController` 0) :!pure true))
    (if bIsOurs
      (`/Game/Core/Framework/BP_EndtermPlayerController.ShowMessage` PC (`self.PickupMessage`) 2.0))
    (`self.K2_DestroyActor`)))

(fn `ApplyTo`
  ; [0.5 0.5 0.5] Overridden by each pickup type
  (return false))

(fn `ApplyDisplayMesh`
  (if (`KismetSystemLibrary.IsValid` (`self.DisplayMesh`))
    (`StaticMeshComponent.SetStaticMesh` (`self.Mesh`) (`self.DisplayMesh`))
    (`SceneComponent.K2_SetRelativeTransform` (`self.Mesh`) (`self.MeshTransform`) false false)))

(fn `UserConstructionScript`
  (`self.ApplyDisplayMesh`))
