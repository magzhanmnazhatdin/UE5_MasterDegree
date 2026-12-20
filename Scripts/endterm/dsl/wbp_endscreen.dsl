(event `self.Construct`
  ; [0.3 0.5 0.8] Show run statistics taken from the game mode
  (bind (GM bIsOurs) (cast `/Game/Core/Framework/BP_EndtermGameMode` (`GameplayStatics.GetGameMode`) :!pure true))
  (if bIsOurs
    (bind Secs (`KismetMathLibrary.FTrunc` (`/Game/Core/Framework/BP_EndtermGameMode.GetElapsedTime` GM)))
    (bind TimeStr (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (/ Secs 60)) (`KismetStringLibrary.Concat_StrStr` "m " (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.Percent_IntInt` Secs 60)) "s"))))
    (`TextBlock.SetText` (`self.TXT_Stats`) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` "Time  " (`KismetStringLibrary.Concat_StrStr` TimeStr (`KismetStringLibrary.Concat_StrStr` "      Enemies defeated  " (`KismetStringLibrary.Conv_IntToString` (`/Game/Core/Framework/BP_EndtermGameMode.EnemiesKilled` GM)))))))))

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
