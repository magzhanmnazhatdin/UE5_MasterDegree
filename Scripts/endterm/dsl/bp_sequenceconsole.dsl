(fn `UserConstructionScript`
  (`self.ApplyDisplayMesh`)
  (`TextRenderComponent.K2_SetText` (`self.Label`) (`self.Symbol`)))

(fn `OnInteracted`
  ; [0.8 0.5 0.1] Consoles know nothing about the solution; the puzzle actor that owns them checks the order
  (bind (Puzzle bIsPuzzle) (cast `/Game/Gameplay/BP_SequencePuzzle` (`self.GetOwner`) :!pure true))
  (if (not bIsPuzzle)
    (return false))
  (`/Game/Gameplay/BP_SequencePuzzle.SubmitInput` Puzzle (`self.ConsoleIndex`))
  (return true))

(fn `SetScreen`
  ; [0.5 0.5 0.5] Slot 1 of the console prop is its monitor
  (`PrimitiveComponent.SetMaterial` (`self.Mesh`) 1 ScreenMaterial))
