(event `self.ReceiveBeginPlay`
  ; [0.3 0.5 0.8] Own every console so they can report back to us
  (for Console (`self.Consoles`)
    (if (`KismetSystemLibrary.IsValid` Console)
      (`Actor.SetOwner` Console self)))
  (`self.ResetPuzzle`))

(fn `SubmitInput`
  ; [0.6 0.3 0.7] Right console: light it and advance. Wrong console: everything resets
  (if (`self.bSolved`)
    (return))
  (bind Expected (`KismetArrayLibrary.Array_Get` (`self.CorrectOrder`) (`self.Progress`)))
  (if (!= ConsoleIndex Expected)
    (`self.ResetPuzzle`)
    (bind (PC bIsOurs) (cast `/Game/Core/Framework/BP_EndtermPlayerController` (`GameplayStatics.GetPlayerController` 0) :!pure true))
    (if bIsOurs
      (`/Game/Core/Framework/BP_EndtermPlayerController.ShowMessage` PC "Wrong sequence. Console reset." 2.5))
    (return))
  (for Console (`self.Consoles`)
    (if (== (`/Game/Gameplay/BP_SequenceConsole.ConsoleIndex` Console) ConsoleIndex)
      (`/Game/Gameplay/BP_InteractableBase.SetGlow` Console (`/Game/Gameplay/BP_SequenceConsole.Screen` Console) "/Game/Gameplay/Materials/MI_GlowGreen.MI_GlowGreen")
      (set `/Game/Gameplay/BP_InteractableBase.bEnabled` Console false)))
  (set `self.Progress` (+ (`self.Progress`) 1))
  (if (>= (`self.Progress`) (`KismetArrayLibrary.Array_Length` (`self.CorrectOrder`)))
    ; [0.2 0.7 0.3] Solved: open the targets and report the objective
    (set `self.bSolved` true)
    (for Target (`GameplayStatics.GetAllActorsWithTag` (`self.TargetTag`))
      (message `/Game/Core/Interfaces/BPI_Activatable.SetActivated` Target true))
    (bind (PC2 bIsOurs2) (cast `/Game/Core/Framework/BP_EndtermPlayerController` (`GameplayStatics.GetPlayerController` 0) :!pure true))
    (if bIsOurs2
      (`/Game/Core/Framework/BP_EndtermPlayerController.ShowMessage` PC2 "Access granted" 3.0))))

(fn `ResetPuzzle`
  (set `self.Progress` 0)
  (for Console (`self.Consoles`)
    (if (`KismetSystemLibrary.IsValid` Console)
      (`/Game/Gameplay/BP_InteractableBase.SetGlow` Console (`/Game/Gameplay/BP_SequenceConsole.Screen` Console) "/Game/Gameplay/Materials/MI_GlowCyan.MI_GlowCyan")
      (set `/Game/Gameplay/BP_InteractableBase.bEnabled` Console true))))
