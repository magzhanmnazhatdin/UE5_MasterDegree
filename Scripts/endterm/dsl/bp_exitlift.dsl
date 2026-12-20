(event `/Game/Core/Interfaces/BPI_Activatable.SetActivated`
  ; [0.2 0.7 0.3] Powered by the game mode once all objectives are done: beacon turns green
  (set `self.bActive` bActivated)
  (if bActivated
    (`PrimitiveComponent.SetMaterial` (`self.Beacon`) 0 "/Game/Gameplay/Materials/MI_GlowGreen.MI_GlowGreen")
    (else
      (`PrimitiveComponent.SetMaterial` (`self.Beacon`) 0 "/Game/Gameplay/Materials/MI_GlowRed.MI_GlowRed")))
  (`LightComponent.SetLightColor` (`self.Light`) (select `bool` bActivated :true (`KismetMathLibrary.MakeColor` 0.1 1.0 0.3 1.0) :false (`KismetMathLibrary.MakeColor` 1.0 0.1 0.05 1.0)) true))

(event `self.ReceiveActorBeginOverlap`
  (params (OtherActor :type "Actor Object Reference"))
  ; [0.6 0.3 0.7] The player stepping onto an active lift wins the game
  (if (and (`self.bActive`) (== OtherActor (`GameplayStatics.GetPlayerPawn` 0)))
    (message `/Game/Core/Interfaces/BPI_GameFlow.ReportPlayerReachedExit` (`GameplayStatics.GetGameMode`))))
