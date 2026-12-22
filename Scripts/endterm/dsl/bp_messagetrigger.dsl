(event `self.ReceiveActorBeginOverlap`
  (params (OtherActor :type "Actor Object Reference"))
  ; [0.3 0.5 0.8] Show a one-time hint when the player walks in
  (if (or (`self.bTriggered`) (!= OtherActor (`GameplayStatics.GetPlayerPawn` 0)))
    (return))
  (set `self.bTriggered` true)
  (`/Game/Core/Framework/BFL_Messages.ShowMessage` (`self.Message`) (`self.Duration`)))
