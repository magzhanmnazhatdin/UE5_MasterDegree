(fn `ApplyTo`
  (return (message `/Game/Core/Interfaces/BPI_PickupReceiver.ReceiveWeapon` Receiver (`self.WeaponClass`))))

(fn `UserConstructionScript`
  ; [0.5 0.5 0.5] Show the real weapon instead of the base box
  (`SceneComponent.SetVisibility` (`self.Mesh`) false false)
  (`SkinnedMeshComponent.SetSkinnedAssetAndUpdate` (`self.WeaponPreview`) (`self.PreviewMesh`) true))
