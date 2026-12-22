(event `self.ReceiveBeginPlay`
  ; [0.3 0.5 0.8] Register the keyboard/mouse mappings for this player
  (`EnhancedInputSubsystemInterface.AddMappingContext` (subsystem `EnhancedInputLocalPlayerSubsystem`) "/Game/Input/IMC_Default.IMC_Default" 0 (struct))
  (`EnhancedInputSubsystemInterface.AddMappingContext` (subsystem `EnhancedInputLocalPlayerSubsystem`) "/Game/Input/IMC_MouseLook.IMC_MouseLook" 0 (struct))
  (`self.SetUIMode` false null))

(event `self.ReceivePossess`
  (params (PossessedPawn :type "Pawn Object Reference"))
  ; [0.2 0.6 0.3] Create the HUD once and point it at the new pawn and the game mode
  (if (not (`KismetSystemLibrary.IsValid` (`self.HUDWidget`)))
    (set `self.HUDWidget` (`|CreateWidget` (`self.HUDClass`) self))
    (`UserWidget.AddToViewport` (`self.HUDWidget`) 0))
  (`/Game/UI/Endterm/WBP_HUD.InitForPawn` (`self.HUDWidget`) PossessedPawn)
  (`/Game/UI/Endterm/WBP_HUD.BindGameMode` (`self.HUDWidget`) (`GameplayStatics.GetGameMode`)))

(event `EnhancedInput|/Game/Input/Actions/IA_Pause`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Pause.IA_Pause"))
  (:`Started`
    (`self.TogglePause`)))

(fn `HandleGameEnded`
  ; [0.6 0.3 0.7] Replace the HUD with the Victory or Game Over screen and freeze the world
  (if (`KismetSystemLibrary.IsValid` (`self.HUDWidget`))
    (`Widget.RemoveFromParent` (`self.HUDWidget`)))
  (if (`KismetSystemLibrary.IsValid` (`self.PauseWidget`))
    (`Widget.RemoveFromParent` (`self.PauseWidget`)))
  (set `self.EndScreenWidget` (`|CreateWidget` (`self.EndScreenClass`) self))
  (`/Game/UI/Endterm/WBP_EndScreen.SetResult` (`self.EndScreenWidget`) bVictory)
  (`UserWidget.AddToViewport` (`self.EndScreenWidget`) 10)
  (`self.SetUIMode` true (`self.EndScreenWidget`))
  (`GameplayStatics.PlaySound2D` (select `bool` bVictory :true (`self.VictorySound`) :false (`self.DefeatSound`)) 1.0 1.0 0.0 null null true)
  (`GameplayStatics.SetGamePaused` true))

(fn `TogglePause`
  ; [0.5 0.5 0.5] No pausing on top of an end screen
  (if (`KismetSystemLibrary.IsValid` (`self.EndScreenWidget`))
    (return))
  (if (`GameplayStatics.IsGamePaused`)
    (if (`KismetSystemLibrary.IsValid` (`self.PauseWidget`))
      (`Widget.RemoveFromParent` (`self.PauseWidget`)))
    (`GameplayStatics.SetGamePaused` false)
    (`self.SetUIMode` false null)
    (else
      (set `self.PauseWidget` (`|CreateWidget` (`self.PauseClass`) self))
      (`UserWidget.AddToViewport` (`self.PauseWidget`) 5)
      (`GameplayStatics.SetGamePaused` true)
      (`self.SetUIMode` true (`self.PauseWidget`)))))

(fn `SetUIMode`
  (set `self.bShowMouseCursor` bUI)
  (if bUI
    (`WidgetBlueprintLibrary.SetInputMode_GameAndUIEx` self Focus "DoNotLock" false false)
    (else
      (`WidgetBlueprintLibrary.SetInputMode_GameOnly` self false))))

(fn `RestartGame`
  (`GameplayStatics.OpenLevel` (`KismetStringLibrary.Conv_StringToName` (`GameplayStatics.GetCurrentLevelName` true)) true ""))

(fn `GoToMainMenu`
  (`GameplayStatics.OpenLevel` (`self.MainMenuLevel`) true ""))

(event `self.ReceiveTick` :!delete)

(fn `ShowMessage`
  ; [0.3 0.5 0.8] Gameplay actors talk to the controller, never to widgets directly
  (if (`KismetSystemLibrary.IsValid` (`self.HUDWidget`))
    (`/Game/UI/Endterm/WBP_HUD.ShowMessage` (`self.HUDWidget`) Message Duration)))

(fn `ShowHitMarker`
  (if (`KismetSystemLibrary.IsValid` (`self.HUDWidget`))
    (`/Game/UI/Endterm/WBP_HUD.ShowHitMarker` (`self.HUDWidget`) bKill)))
