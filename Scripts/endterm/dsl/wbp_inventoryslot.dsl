(fn `ShowItem`
  ; [0.3 0.5 0.8] Number, icon and highlight of one slot
  (`TextBlock.SetText` (`self.TXT_Number`) (`KismetTextLibrary.Conv_IntToText` (+ SlotIndex 1) false true 1 324))
  (`Border.SetBrushColor` (`self.Frame`) (select `bool` bSelected :true (`self.SelectedColor`) :false (`self.NormalColor`)))
  (if (`KismetSystemLibrary.IsValid` Item)
    (`Image.SetBrushFromTexture` (`self.IMG_Icon`) (`/Game/Core/Items/BP_ItemBase.Icon` Item) false)
    (`Widget.SetVisibility` (`self.IMG_Icon`) "HitTestInvisible")
    (else
      (`Widget.SetVisibility` (`self.IMG_Icon`) "Hidden"))))
