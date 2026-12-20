(fn `AddItem`
  ; [0.3 0.5 0.8] Key items (fuses, keycards) the player carries
  (`KismetArrayLibrary.Array_AddUnique` (`self.Items`) Item))

(fn `HasItem`
  (return (`KismetArrayLibrary.Array_Contains` (`self.Items`) Item)))

(fn `RemoveItem`
  (return (`KismetArrayLibrary.Array_RemoveItem` (`self.Items`) Item)))
