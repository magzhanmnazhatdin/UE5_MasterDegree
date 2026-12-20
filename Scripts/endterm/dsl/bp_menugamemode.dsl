(event `self.ReceiveBeginPlay`
  ; [0.3 0.5 0.8] The menu level only shows the main menu; the widget sets up UI input itself
  (`GameplayStatics.SetGamePaused` false)
  (bind Menu (`|CreateWidget` (`self.MenuClass`) (`GameplayStatics.GetPlayerController` 0)))
  (`UserWidget.AddToViewport` Menu 0))
