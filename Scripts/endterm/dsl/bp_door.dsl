(event `self.ReceiveBeginPlay`
  (if (`self.bStartOpen`)
    (`self.SetActivatedImpl` true)))

(event `/Game/Core/Interfaces/BPI_Activatable.SetActivated`
  (`self.SetActivatedImpl` bActivated))

(event `SetActivatedImpl`
  (params (bShouldOpen :type "Boolean"))
  ; [0.3 0.5 0.8] Slide the panel up (open) or down (closed); lamp shows the state
  (if (== bShouldOpen (`self.bOpen`))
    (return))
  (set `self.bOpen` bShouldOpen)
  (if bShouldOpen
    (`PrimitiveComponent.SetMaterial` (`self.Lamp`) 0 "/Game/Gameplay/Materials/MI_GlowGreen.MI_GlowGreen")
    (else
      (`PrimitiveComponent.SetMaterial` (`self.Lamp`) 0 "/Game/Gameplay/Materials/MI_GlowRed.MI_GlowRed")))
  (if (`KismetSystemLibrary.IsValid` (`self.MoveSound`))
    (`GameplayStatics.PlaySoundAtLocation` (`self.MoveSound`) (`Actor.K2_GetActorLocation` self) (struct) 1.0 1.0 0.0 null null null null))
  (`KismetSystemLibrary.MoveComponentTo` (`self.Panel`) (`KismetMathLibrary.MakeVector` 0.0 0.0 (select `bool` bShouldOpen :true (+ 150.0 (`self.OpenHeight`)) :false 150.0)) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0) true true (`self.OpenTime`) false))
