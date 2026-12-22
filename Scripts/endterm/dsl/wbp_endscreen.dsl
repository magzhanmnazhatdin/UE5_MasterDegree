(event `self.Construct`
  ; [0.3 0.5 0.8] Show run statistics taken from the game mode
  (bind (GM bIsOurs) (cast `/Game/Core/Framework/BP_EndtermGameMode` (`GameplayStatics.GetGameMode`) :!pure true))
  (if bIsOurs
    (bind Secs (`KismetMathLibrary.FTrunc` (`/Game/Core/Framework/BP_EndtermGameMode.GetElapsedTime` GM)))
    (bind TimeStr (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (/ Secs 60)) (`KismetStringLibrary.Concat_StrStr` "m " (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.Percent_IntInt` Secs 60)) "s"))))
    (`TextBlock.SetText` (`self.TXT_Stats`) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` "Time  " (`KismetStringLibrary.Concat_StrStr` TimeStr (`KismetStringLibrary.Concat_StrStr` "      Enemies defeated  " (`KismetStringLibrary.Conv_IntToString` (`/Game/Core/Framework/BP_EndtermGameMode.EnemiesKilled` GM)))))))))

(fn `SetResult`
  ; [0.6 0.3 0.7] One screen for both endings: only the words and the colour differ
  (`TextBlock.SetText` (`self.TXT_Title`) (select `bool` bVictory :true "EXTRACTED" :false "SIGNAL LOST"))
  (`TextBlock.SetText` (`self.TXT_Subtitle`) (select `bool` bVictory :true "SECTOR 7 IS BACK ONLINE. MISSION COMPLETE." :false "YOU WERE TAKEN DOWN IN THE DARK."))
  (`TextBlock.SetColorAndOpacity` (`self.TXT_Title`) (select `bool` bVictory :true (`self.VictoryColor`) :false (`self.DefeatColor`))))

(event `self.BTN_Restart.OnClicked`
  (`/Game/Core/Framework/BP_EndtermPlayerController.RestartGame` (`/Game/Core/Framework/BFL_Messages.GetGameController`)))

(event `self.BTN_MainMenu.OnClicked`
  (`/Game/Core/Framework/BP_EndtermPlayerController.GoToMainMenu` (`/Game/Core/Framework/BFL_Messages.GetGameController`)))
