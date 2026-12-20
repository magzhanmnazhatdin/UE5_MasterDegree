(event `self.Construct`
  ; [0.3 0.5 0.8] Menu needs the mouse cursor and UI-only input
  (bind PC (`GameplayStatics.GetPlayerController` 0))
  (`WidgetBlueprintLibrary.SetInputMode_UIOnlyEx` PC self "DoNotLock" false)
  (set `PlayerController.bShowMouseCursor` PC true))

(event `self.BTN_Play.OnClicked`
  (`GameplayStatics.PlaySound2D` (`self.ClickSound`) 1.0 1.0 0.0 null null true)
  (`GameplayStatics.OpenLevel` "L_Endterm" true ""))

(event `self.BTN_Quit.OnClicked`
  (`GameplayStatics.PlaySound2D` (`self.ClickSound`) 1.0 1.0 0.0 null null true)
  (`KismetSystemLibrary.QuitGame` (`GameplayStatics.GetPlayerController` 0) "Quit" false))
