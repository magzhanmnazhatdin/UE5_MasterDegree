(fn `OnInteracted`
  ; [0.8 0.5 0.1] Put the item into the interactor's inventory and remove it from the world
  (bind (Inventory bHasInventory) (cast `/Game/Core/Components/BPC_Inventory` (`Actor.GetComponentByClass` Interactor "/Game/Core/Components/BPC_Inventory.BPC_Inventory_C") :!pure true))
  (if (not bHasInventory)
    (return false))
  (`/Game/Core/Components/BPC_Inventory.AddItem` Inventory (`self.ItemId`))
  (`self.ShowMessage` (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` "Picked up: " (`KismetTextLibrary.Conv_TextToString` (`self.ItemName`)))) 3.0)
  ; hide now, destroy a moment later, so the code that called us can finish safely
  (`self.SetActorHiddenInGame` true)
  (`self.SetActorEnableCollision` false)
  (`self.SetLifeSpan` 0.5)
  (return true))
