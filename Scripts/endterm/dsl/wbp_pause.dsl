(event `self.BTN_Resume.OnClicked`
  ; [0.3 0.5 0.8] The buttons only forward to the player controller
  (`/Game/Core/Framework/BP_EndtermPlayerController.TogglePause` (`/Game/Core/Framework/BFL_Messages.GetGameController`)))

(event `self.BTN_Restart.OnClicked`
  (`/Game/Core/Framework/BP_EndtermPlayerController.RestartGame` (`/Game/Core/Framework/BFL_Messages.GetGameController`)))

(event `self.BTN_MainMenu.OnClicked`
  (`/Game/Core/Framework/BP_EndtermPlayerController.GoToMainMenu` (`/Game/Core/Framework/BFL_Messages.GetGameController`)))
