(event `self.ReceiveBeginPlay`
  ; [0.3 0.5 0.8] Fixed number of slots; the starting items fill the first ones
  (`KismetArrayLibrary.Array_Resize` (`self.Slots`) (`self.Capacity`))
  (for Item (`self.StartingItems`)
    (`self.StoreItem` Item (`KismetArrayLibrary.Array_Find` (`self.Slots`) null)))
  (`self.SelectSlot` 0))

(fn `TryAddItem`
  ; [0.2 0.6 0.3] A full inventory refuses the item: it stays in the world and the player is told why
  (if (not (`KismetArrayLibrary.Array_Contains` (`self.Slots`) null))
    (`/Game/Core/Framework/BFL_Messages.ShowMessage` "Inventory is full. Drop something first  [G]" 3.0)
    (return false))
  (`self.StoreItem` Item (`KismetArrayLibrary.Array_Find` (`self.Slots`) null))
  (`/Game/Core/Framework/BFL_Messages.ShowMessage` (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` "Picked up: " (`KismetTextLibrary.Conv_TextToString` (`/Game/Core/Items/BP_ItemBase.DisplayName` Item)))) 2.0)
  (if (`/Game/Core/Items/BP_ItemBase.bSelectOnPickup` Item)
    (`self.SelectSlot` (`KismetArrayLibrary.Array_Find` (`self.Slots`) Item)))
  (return true))

(fn `StoreItem`
  (`KismetArrayLibrary.Array_Set` (`self.Slots`) Index Item false)
  (`/Game/Core/Items/BP_ItemBase.OnAdded` Item (`self.GetOwner`))
  (`self.OnInventoryChanged`))

(fn `ClearSlot`
  ; [0.8 0.5 0.2] The item is told first (a weapon leaves the hands), then the slot becomes empty
  (`/Game/Core/Items/BP_ItemBase.OnRemoved` (`KismetArrayLibrary.Array_Get` (`self.Slots`) Index) (`self.GetOwner`))
  (`KismetArrayLibrary.Array_Set` (`self.Slots`) Index null false)
  (`self.OnInventoryChanged`))

(fn `GetSelectedItem`
  (return (`KismetArrayLibrary.Array_Get` (`self.Slots`) (`self.SelectedIndex`))))

(fn `FindSlot`
  ; [0.5 0.5 0.5] Slot that holds an item with this id, or -1
  (for (Item SlotIndex) (`self.Slots`)
    (if (`KismetSystemLibrary.IsValid` Item)
      (if (== (`/Game/Core/Items/BP_ItemBase.ItemId` Item) ItemId)
        (return SlotIndex))))
  (return -1))

(fn `RemoveItem`
  ; [0.3 0.5 0.8] Quest objects take what they need (the generator takes the fuse)
  (bind Index (`self.FindSlot` ItemId))
  (if (< Index 0)
    (return false))
  (`self.ClearSlot` Index)
  (return true))

(fn `SelectSlot`
  ; [0.6 0.3 0.7] Keys 1-6 and the mouse wheel end up here; the item decides what being selected means
  (if (not (`KismetArrayLibrary.Array_IsValidIndex` (`self.Slots`) Index))
    (return))
  (set `self.SelectedIndex` Index)
  (if (`KismetSystemLibrary.IsValid` (`self.GetSelectedItem`))
    (`/Game/Core/Items/BP_ItemBase.OnSelected` (`self.GetSelectedItem`) (`self.GetOwner`)))
  (`self.OnInventoryChanged`))

(fn `CycleSlot`
  ; [0.6 0.3 0.7] Mouse wheel
  (`self.SelectSlot` (`self.FindNextFilled` Direction)))

(fn `FindNextFilled`
  ; [0.5 0.5 0.5] Next (or previous) slot that holds something, wrapping around; the current one when there is no other
  (set `self.CycleIndex` (`self.SelectedIndex`))
  (for Item (`self.Slots`)
    (set `self.CycleIndex` (`KismetMathLibrary.Percent_IntInt` (+ (`self.CycleIndex`) (`self.Capacity`) (select `bool` (> Direction 0.0) :true 1 :false -1)) (`self.Capacity`)))
    (if (`KismetSystemLibrary.IsValid` (`KismetArrayLibrary.Array_Get` (`self.Slots`) (`self.CycleIndex`)))
      (return (`self.CycleIndex`))))
  (return (`self.SelectedIndex`)))

(fn `UseSelected`
  ; [0.2 0.6 0.3] The item knows how to be used; we only remove it when it was spent
  (bind Item (`self.GetSelectedItem`))
  (if (not (`KismetSystemLibrary.IsValid` Item))
    (`/Game/Core/Framework/BFL_Messages.ShowMessage` "This slot is empty" 1.5)
    (return))
  (if (`/Game/Core/Items/BP_ItemBase.UseItem` Item (`self.GetOwner`))
    (`/Game/Core/Framework/BFL_Messages.ShowMessage` (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` "Used: " (`KismetTextLibrary.Conv_TextToString` (`/Game/Core/Items/BP_ItemBase.DisplayName` Item)))) 1.5)
    (`self.ClearSlot` (`self.SelectedIndex`))
    (else
      (`/Game/Core/Framework/BFL_Messages.ShowMessage` (`/Game/Core/Items/BP_ItemBase.CannotUseMessage` Item) 2.0))))

(fn `DropSelected`
  ; [0.8 0.5 0.2] The item goes back into the world and can be picked up again
  (bind Item (`self.GetSelectedItem`))
  (if (not (`KismetSystemLibrary.IsValid` Item))
    (`/Game/Core/Framework/BFL_Messages.ShowMessage` "Nothing to drop: this slot is empty" 1.5)
    (return))
  (bind Dropped (`|SpawnActorFromClass` (`self.PickupClass`) (`KismetMathLibrary.MakeTransform` (`self.GetDropLocation`) (struct) (1.0 1.0 1.0)) "AlwaysSpawn" "OverrideRootScale" null null))
  (`/Game/Gameplay/BP_ItemPickup.SetItem` Dropped Item)
  (`/Game/Core/Framework/BFL_Messages.ShowMessage` (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` "Dropped: " (`KismetTextLibrary.Conv_TextToString` (`/Game/Core/Items/BP_ItemBase.DisplayName` Item)))) 1.5)
  (`self.ClearSlot` (`self.SelectedIndex`)))

(fn `GetDropLocation`
  ; [0.5 0.5 0.5] On the floor in front of the owner, or at the feet when a wall is in the way
  (bind Origin (`Actor.K2_GetActorLocation` (`self.GetOwner`)))
  (bind Ahead (+ Origin (* (`Actor.GetActorForwardVector` (`self.GetOwner`)) 110.0)))
  (bind (WallHit bWall) (`KismetSystemLibrary.LineTraceSingle` Origin Ahead "TraceTypeQuery1" false (`|MakeArray` (`self.GetOwner`) :!type "Actor Object Reference") "None" true))
  (bind Spot (select `bool` bWall :true Origin :false Ahead))
  (bind (FloorHit bFloor) (`KismetSystemLibrary.LineTraceSingle` Spot (- Spot (0.0 0.0 400.0)) "TraceTypeQuery1" false (`|MakeArray` (`self.GetOwner`) :!type "Actor Object Reference") "None" true))
  (bind (_bh _io _t _d _loc ImpactPoint) (`GameplayStatics.BreakHitResult` FloorHit))
  (return (select `bool` bFloor :true ImpactPoint :false Origin)))

(event `self.ReceiveTick` :!delete)
