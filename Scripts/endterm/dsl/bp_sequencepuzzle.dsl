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
    (`/Game/Core/Framework/BFL_Messages.ShowMessage` "Wrong sequence. Console reset." 2.5)
    (return))
  (for Console (`self.Consoles`)
    (if (== (`/Game/Gameplay/BP_SequenceConsole.ConsoleIndex` Console) ConsoleIndex)
      (`/Game/Gameplay/BP_SequenceConsole.SetScreen` Console "/Game/Props/Materials/MI_ScreenGreen.MI_ScreenGreen")
      (set `/Game/Gameplay/BP_InteractableBase.bEnabled` Console false)))
  (set `self.Progress` (+ (`self.Progress`) 1))
  (if (>= (`self.Progress`) (`KismetArrayLibrary.Array_Length` (`self.CorrectOrder`)))
    ; [0.2 0.7 0.3] Solved: open the targets and report the objective
    (set `self.bSolved` true)
    (for Target (`GameplayStatics.GetAllActorsWithTag` (`self.TargetTag`))
      (message `/Game/Core/Interfaces/BPI_Activatable.SetActivated` Target true))
    (`/Game/Core/Framework/BFL_Messages.ShowMessage` "Access granted" 3.0)))

(fn `ResetPuzzle`
  (set `self.Progress` 0)
  (for Console (`self.Consoles`)
    (if (`KismetSystemLibrary.IsValid` Console)
      (`/Game/Gameplay/BP_SequenceConsole.SetScreen` Console "/Game/Props/Materials/MI_ScreenCyan.MI_ScreenCyan")
      (set `/Game/Gameplay/BP_InteractableBase.bEnabled` Console true))))
