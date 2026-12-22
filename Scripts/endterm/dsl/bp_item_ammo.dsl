(fn `UseItem`
  ; [0.2 0.6 0.3] Refill the gun in hand first, then the others; refused when nothing needs ammo
  (return (message `/Game/Core/Interfaces/BPI_PickupReceiver.ReceiveAmmo` User (`self.Amount`))))
