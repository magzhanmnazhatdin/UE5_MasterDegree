(fn `OnInteracted`
  ; [0.8 0.5 0.1] Throw the lever: lamp goes green and every tagged target is switched off
  (set `self.bOn` true)
  (`SceneComponent.K2_SetRelativeRotation` (`self.Handle`) (`KismetMathLibrary.MakeRotator` -115.0 0.0 0.0) false false)
  (`self.SetGlow` (`self.Lamp`) "/Game/Gameplay/Materials/MI_GlowGreen.MI_GlowGreen")
  (`self.ActivateTargets` false)
  (`/Game/Core/Framework/BFL_Messages.ShowMessage` (`self.OnMessage`) 3.0)
  (return true))
