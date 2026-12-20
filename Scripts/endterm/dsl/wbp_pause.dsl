(event `self.BTN_Resume.OnClicked`
  (`GameplayStatics.PlaySound2D` (`self.ClickSound`) 1.0 1.0 0.0 null null true)
  (bind (PC bIsOurs) (cast `/Game/Core/Framework/BP_EndtermPlayerController` (`self.GetOwningPlayer`) :!pure true))
  (if bIsOurs
    (`/Game/Core/Framework/BP_EndtermPlayerController.TogglePause` PC)))

(event `self.BTN_Restart.OnClicked`
  (`GameplayStatics.PlaySound2D` (`self.ClickSound`) 1.0 1.0 0.0 null null true)
  (bind (PC bIsOurs) (cast `/Game/Core/Framework/BP_EndtermPlayerController` (`self.GetOwningPlayer`) :!pure true))
  (if bIsOurs
    (`/Game/Core/Framework/BP_EndtermPlayerController.RestartGame` PC)))

(event `self.BTN_MainMenu.OnClicked`
  (`GameplayStatics.PlaySound2D` (`self.ClickSound`) 1.0 1.0 0.0 null null true)
  (bind (PC bIsOurs) (cast `/Game/Core/Framework/BP_EndtermPlayerController` (`self.GetOwningPlayer`) :!pure true))
  (if bIsOurs
    (`/Game/Core/Framework/BP_EndtermPlayerController.GoToMainMenu` PC)))
