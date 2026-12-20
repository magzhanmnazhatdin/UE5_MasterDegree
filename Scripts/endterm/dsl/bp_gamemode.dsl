(event `self.ReceiveBeginPlay`
  ; [0.3 0.5 0.8] Remember when the run started, for the victory screen timer
  (set `self.StartTime` (`GameplayStatics.GetTimeSeconds`)))

(event `/Game/Core/Interfaces/BPI_GameFlow.ReportObjectiveCompleted`
  ; [0.2 0.6 0.3] Count each objective once; when all are done the exit opens
  (if (or (`self.bGameOver`) (`KismetArrayLibrary.Array_Contains` (`self.CompletedObjectives`) ObjectiveId))
    (return))
  (`KismetArrayLibrary.Array_Add` (`self.CompletedObjectives`) ObjectiveId)
  (`self.OnObjectiveProgress` (`KismetArrayLibrary.Array_Length` (`self.CompletedObjectives`)) (`self.RequiredObjectives`))
  (if (>= (`KismetArrayLibrary.Array_Length` (`self.CompletedObjectives`)) (`self.RequiredObjectives`))
    (`self.OpenExit`)))

(event `/Game/Core/Interfaces/BPI_GameFlow.ReportPlayerReachedExit`
  (if (`self.bExitOpen`)
    (`self.EndGame` true)))

(event `/Game/Core/Interfaces/BPI_GameFlow.ReportPlayerDied`
  ; [0.8 0.2 0.2] Give the death animation a moment before the Game Over screen
  (`KismetSystemLibrary.K2_SetTimer` self "LoseGame" (`self.EndDelay`) false))

(event `/Game/Core/Interfaces/BPI_GameFlow.ReportEnemyKilled`
  (set `self.EnemiesKilled` (+ (`self.EnemiesKilled`) 1)))

(fn `OpenExit`
  ; [0.2 0.6 0.3] Activate every actor tagged as the exit (doors, lights, markers)
  (if (`self.bExitOpen`)
    (return))
  (set `self.bExitOpen` true)
  (bind Tagged (`GameplayStatics.GetAllActorsWithTag` (`self.ExitTag`)))
  (for Target Tagged
    (message `/Game/Core/Interfaces/BPI_Activatable.SetActivated` Target true))
  (`self.OnExitOpened`))

(fn `LoseGame`
  (`self.EndGame` false))

(fn `EndGame`
  ; [0.6 0.3 0.7] Only the first ending counts; the controller shows the matching screen
  (if (`self.bGameOver`)
    (return))
  (set `self.bGameOver` true)
  (`self.OnGameEnded` bVictory)
  (bind (PC bIsOurs) (cast `/Game/Core/Framework/BP_EndtermPlayerController` (`GameplayStatics.GetPlayerController` 0) :!pure true))
  (if bIsOurs
    (`/Game/Core/Framework/BP_EndtermPlayerController.HandleGameEnded` PC bVictory)))

(fn `GetElapsedTime`
  (return (- (`GameplayStatics.GetTimeSeconds`) (`self.StartTime`))))
