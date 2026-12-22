(fn `GetGameController`
  (bind (PC _ok) (cast `/Game/Core/Framework/BP_EndtermPlayerController` (`GameplayStatics.GetPlayerController` 0) :!pure true))
  (return PC))

(fn `ShowMessage`
  ; [0.3 0.5 0.8] One place for "tell the player something": gameplay code never looks for the controller or the HUD itself
  (if (`KismetSystemLibrary.IsValid` (`self.GetGameController`))
    (`/Game/Core/Framework/BP_EndtermPlayerController.ShowMessage` (`self.GetGameController`) Message Duration)))

(fn `ShowHitMarker`
  (if (`KismetSystemLibrary.IsValid` (`self.GetGameController`))
    (`/Game/Core/Framework/BP_EndtermPlayerController.ShowHitMarker` (`self.GetGameController`) bKill)))
