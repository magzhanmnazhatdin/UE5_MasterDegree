(event `InitForPawn`
  (params (NewPawn :type "Pawn Object Reference"))
  ; [0.3 0.5 0.8] Listen to the hero's components; the HUD only reacts, it never polls
  (bind (Hero bIsHero) (cast `/Game/Characters/Hero/BP_HeroCharacter` NewPawn :!pure true))
  (if (not bIsHero)
    (return))
  (bind HealthComp (`/Game/Characters/Hero/BP_HeroCharacter.Health` Hero))
  (bind Weapons (`/Game/Characters/Hero/BP_HeroCharacter.WeaponHandler` Hero))
  (add `/Game/Core/Components/BPC_Health.OnHealthChanged` HealthComp (`|CreateDelegate` :!event `HandleHealthChanged`))
  (add `/Game/Core/Components/BPC_WeaponHandler.OnWeaponChanged` Weapons (`|CreateDelegate` :!event `HandleWeaponChanged`))
  (add `/Game/Core/Components/BPC_WeaponHandler.OnAmmoChanged` Weapons (`|CreateDelegate` :!event `HandleAmmoChanged`))
  (add `/Game/Core/Components/BPC_Interaction.OnFocusChanged` (`/Game/Characters/Hero/BP_HeroCharacter.Interaction` Hero) (`|CreateDelegate` :!event `HandleFocusChanged`))
  (set `self.Inventory` (`/Game/Characters/Hero/BP_HeroCharacter.Inventory` Hero))
  (add `/Game/Core/Components/BPC_Inventory.OnInventoryChanged` (`self.Inventory`) (`|CreateDelegate` :!event `HandleInventoryChanged`))
  ; [0.2 0.6 0.3] Show the current state right away
  (`self.HandleInventoryChanged`)
  (`ProgressBar.SetPercent` (`self.PB_Health`) (`/Game/Core/Components/BPC_Health.GetHealthPercent` HealthComp))
  (`self.HandleWeaponChanged` (`/Game/Core/Components/BPC_WeaponHandler.GetCurrentWeapon` Weapons))
  (`TextBlock.SetText` (`self.TXT_Prompt`) ""))

(event `BindGameMode`
  (params (GameMode :type "GameModeBase Object Reference"))
  (bind (GM bIsOurs) (cast `/Game/Core/Framework/BP_EndtermGameMode` GameMode :!pure true))
  (if (not bIsOurs)
    (return))
  (add `/Game/Core/Framework/BP_EndtermGameMode.OnObjectiveProgress` GM (`|CreateDelegate` :!event `HandleObjectiveProgress`))
  (add `/Game/Core/Framework/BP_EndtermGameMode.OnExitOpened` GM (`|CreateDelegate` :!event `HandleExitOpened`))
  (`self.HandleObjectiveProgress` (`KismetArrayLibrary.Array_Length` (`/Game/Core/Framework/BP_EndtermGameMode.CompletedObjectives` GM)) (`/Game/Core/Framework/BP_EndtermGameMode.RequiredObjectives` GM))
  (`self.ShowMessage` "Restore power to the three generators" 5.0))

(event `HandleHealthChanged`
  (params (Health :type "Float (double-precision)") (MaxHealth :type "Float (double-precision)"))
  ; [0.8 0.2 0.2] Bar turns red when health is low
  (bind Pct (`KismetMathLibrary.SafeDivide` Health MaxHealth))
  (`ProgressBar.SetPercent` (`self.PB_Health`) Pct)
  (if (< Pct (`self.LastHealthPercent`))
    (`Widget.SetVisibility` (`self.DamageFlash`) "HitTestInvisible")
    (`KismetSystemLibrary.K2_SetTimer` self "HideDamageFlash" 0.12 false))
  (set `self.LastHealthPercent` Pct)
  (`ProgressBar.SetFillColorAndOpacity` (`self.PB_Health`) (`KismetMathLibrary.LinearColorLerp` (struct :`R` 0.92 :`G` 0.22 :`B` 0.2 :`A` 1.0) (struct :`R` 0.35 :`G` 0.9 :`B` 0.45 :`A` 1.0) Pct)))

(event `HandleWeaponChanged`
  (params (Weapon :type "Actor Object Reference"))
  (bind (W bIsWeapon) (cast `/Game/Weapons/Blueprints/BP_WeaponBase` Weapon :!pure true))
  (if (not bIsWeapon)
    (`TextBlock.SetText` (`self.TXT_Weapon`) "UNARMED")
    (`Widget.SetVisibility` (`self.TXT_Ammo`) "Collapsed")
    (return))
  (`TextBlock.SetText` (`self.TXT_Weapon`) (`/Game/Weapons/Blueprints/BP_WeaponBase.WeaponName` W))
  (if (`/Game/Weapons/Blueprints/BP_WeaponBase.bIsMelee` W)
    (`Widget.SetVisibility` (`self.TXT_Ammo`) "Collapsed")
    (else
      (`Widget.SetVisibility` (`self.TXT_Ammo`) "HitTestInvisible")))
  (`self.HandleAmmoChanged` (`/Game/Weapons/Blueprints/BP_WeaponBase.AmmoInClip` W) (`/Game/Weapons/Blueprints/BP_WeaponBase.ReserveAmmo` W)))

(event `HandleAmmoChanged`
  (params (AmmoInClip :type Integer) (ReserveAmmo :type Integer))
  (`TextBlock.SetText` (`self.TXT_Ammo`) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` AmmoInClip) (`KismetStringLibrary.Concat_StrStr` " / " (`KismetStringLibrary.Conv_IntToString` ReserveAmmo))))))

(event `HandleInventoryChanged`
  ; [0.3 0.5 0.8] One small widget per slot, created the first time and only refreshed afterwards
  (for (Item SlotIndex) (`/Game/Core/Components/BPC_Inventory.Slots` (`self.Inventory`))
    (if (>= SlotIndex (`KismetArrayLibrary.Array_Length` (`self.SlotWidgets`)))
      (bind NewSlot (`|CreateWidget` (`self.SlotClass`) (`self.GetOwningPlayer`)))
      (`HorizontalBox.AddChildToHorizontalBox` (`self.HB_Slots`) NewSlot)
      (`KismetArrayLibrary.Array_Add` (`self.SlotWidgets`) NewSlot))
    (`/Game/UI/Endterm/WBP_InventorySlot.ShowItem` (`KismetArrayLibrary.Array_Get` (`self.SlotWidgets`) SlotIndex) Item SlotIndex (== SlotIndex (`/Game/Core/Components/BPC_Inventory.SelectedIndex` (`self.Inventory`)))))
  ; [0.6 0.3 0.7] Name of the selected item and what can be done with it
  (bind Selected (`/Game/Core/Components/BPC_Inventory.GetSelectedItem` (`self.Inventory`)))
  (if (`KismetSystemLibrary.IsValid` Selected)
    (`TextBlock.SetText` (`self.TXT_SelectedItem`) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` (`KismetTextLibrary.Conv_TextToString` (`/Game/Core/Items/BP_ItemBase.DisplayName` Selected)) "     [F] use   [G] drop")))
    (else
      (`TextBlock.SetText` (`self.TXT_SelectedItem`) "Empty slot"))))

(event `HandleFocusChanged`
  (params (NewFocus :type "Actor Object Reference") (Prompt :type Text))
  ; [0.6 0.3 0.7] Interaction hint under the crosshair
  (if (`KismetSystemLibrary.IsValid` NewFocus)
    (`TextBlock.SetText` (`self.TXT_Prompt`) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` "[E]  " (`KismetTextLibrary.Conv_TextToString` Prompt))))
    (else
      (`TextBlock.SetText` (`self.TXT_Prompt`) ""))))

(event `HandleObjectiveProgress`
  (params (Completed :type Integer) (Required :type Integer))
  (`TextBlock.SetText` (`self.TXT_Objective`) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` "Restore power: " (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` Completed) (`KismetStringLibrary.Concat_StrStr` " / " (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` Required) " generators"))))))
  (if (> Completed 0)
    (`self.ShowMessage` "Generator online" 2.5)))

(event `HandleExitOpened`
  (`TextBlock.SetText` (`self.TXT_Objective`) "Power restored. Reach the extraction lift!")
  (`self.ShowMessage` "EXTRACTION LIFT IS ONLINE" 4.0))

(event `ShowMessage`
  (params (Message :type Text) (Duration :type "Float (double-precision)"))
  ; [0.5 0.5 0.5] Centered notification that clears itself
  (`TextBlock.SetText` (`self.TXT_Message`) Message)
  (`KismetSystemLibrary.K2_SetTimer` self "ClearMessage" Duration false))

(event `ClearMessage`
  (`TextBlock.SetText` (`self.TXT_Message`) ""))

(event `HideDamageFlash`
  (`Widget.SetVisibility` (`self.DamageFlash`) "Hidden"))

(event `ShowHitMarker`
  (params (bKill :type Boolean))
  ; [0.8 0.2 0.2] White cross on a hit, red cross on a kill
  (if bKill
    (`TextBlock.SetColorAndOpacity` (`self.TXT_HitMarker`) (struct :`SpecifiedColor` (struct :`R` 1.0 :`G` 0.1 :`B` 0.05 :`A` 1.0)))
    (else
      (`TextBlock.SetColorAndOpacity` (`self.TXT_HitMarker`) (struct :`SpecifiedColor` (struct :`R` 1.0 :`G` 1.0 :`B` 1.0 :`A` 1.0)))))
  (`Widget.SetVisibility` (`self.TXT_HitMarker`) "HitTestInvisible")
  (`KismetSystemLibrary.K2_SetTimer` self "HideHitMarker" (select `bool` bKill :true 0.35 :false 0.12) false))

(event `HideHitMarker`
  (`Widget.SetVisibility` (`self.TXT_HitMarker`) "Hidden"))
