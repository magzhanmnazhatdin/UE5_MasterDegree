(fn `OnInteracted`
  ; [0.8 0.5 0.1] A generator may need an item (fuse) from the player's inventory
  (if (`self.bOnline`)
    (return false))
  (if (!= (`self.RequiredItem`) "None")
    (bind (Inventory bHasInventory) (cast `/Game/Core/Components/BPC_Inventory` (`Actor.GetComponentByClass` Interactor "/Game/Core/Components/BPC_Inventory.BPC_Inventory_C") :!pure true))
    (if (not (and bHasInventory (`/Game/Core/Components/BPC_Inventory.HasItem` Inventory (`self.RequiredItem`))))
      (`self.ShowMessage` (`self.MissingItemMessage`) 3.0)
      (return false))
    (`/Game/Core/Components/BPC_Inventory.RemoveItem` Inventory (`self.RequiredItem`)))
  ; [0.2 0.7 0.3] Online: green light, power the zone, report the objective
  (set `self.bOnline` true)
  (`self.SetGlow` (`self.StatusLight`) "/Game/Gameplay/Materials/MI_GlowGreen.MI_GlowGreen")
  (`LightComponent.SetLightColor` (`self.Glow`) (`KismetMathLibrary.MakeColor` 0.1 1.0 0.3 1.0) true)
  (`self.ActivateTargets` true)
  (message `/Game/Core/Interfaces/BPI_GameFlow.ReportObjectiveCompleted` (`GameplayStatics.GetGameMode`) (`self.ObjectiveId`))
  (return true))
