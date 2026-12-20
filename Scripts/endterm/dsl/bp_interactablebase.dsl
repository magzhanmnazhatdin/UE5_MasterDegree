(fn `CanInteract`
  ; [0.3 0.5 0.8] Usable while enabled, and only once for single-use objects
  (return (and (`self.bEnabled`) (not (and (`self.bSingleUse`) (`self.bUsed`))))))

(fn `GetInteractPrompt`
  (return (`self.Prompt`)))

(event `/Game/Core/Interfaces/BPI_Interactable.Interact`
  ; [0.2 0.6 0.3] Template method: the base checks and records use, children decide what happens
  (if (not (and (`self.bEnabled`) (not (and (`self.bSingleUse`) (`self.bUsed`)))))
    (return))
  (if (`self.OnInteracted` Interactor)
    (set `self.bUsed` true)
    (if (`KismetSystemLibrary.IsValid` (`self.UseSound`))
      (`GameplayStatics.PlaySoundAtLocation` (`self.UseSound`) (`Actor.K2_GetActorLocation` self) (struct) 1.0 1.0 0.0 null null null null))))

(fn `OnInteracted`
  ; [0.5 0.5 0.5] Overridden by each interactable type
  (return true))

(fn `ActivateTargets`
  ; [0.6 0.3 0.7] Switch on/off every actor that shares our target tag (doors, lights, hazards)
  (if (== (`self.TargetTag`) "None")
    (return))
  (for Target (`GameplayStatics.GetAllActorsWithTag` (`self.TargetTag`))
    (message `/Game/Core/Interfaces/BPI_Activatable.SetActivated` Target bActivate)))

(fn `ShowMessage`
  (bind (PC bIsOurs) (cast `/Game/Core/Framework/BP_EndtermPlayerController` (`GameplayStatics.GetPlayerController` 0) :!pure true))
  (if bIsOurs
    (`/Game/Core/Framework/BP_EndtermPlayerController.ShowMessage` PC Message Duration)))

(fn `SetGlow`
  (`PrimitiveComponent.SetMaterial` Target 0 Material))

(fn `ApplyDisplayMesh`
  ; [0.5 0.5 0.5] Each interactable type picks its prop mesh through data, not by editing the shared component
  (if (`KismetSystemLibrary.IsValid` (`self.DisplayMesh`))
    (`StaticMeshComponent.SetStaticMesh` (`self.Mesh`) (`self.DisplayMesh`))
    (`SceneComponent.K2_SetRelativeTransform` (`self.Mesh`) (`self.MeshTransform`) false false)))

(fn `UserConstructionScript`
  (`self.ApplyDisplayMesh`))
