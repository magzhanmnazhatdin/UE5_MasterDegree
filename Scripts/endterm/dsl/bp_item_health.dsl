(fn `UseItem`
  ; [0.2 0.6 0.3] Heal the user; refused when health is full, so the medkit is not wasted
  (return (message `/Game/Core/Interfaces/BPI_PickupReceiver.ReceiveHealth` User (`self.Amount`))))
