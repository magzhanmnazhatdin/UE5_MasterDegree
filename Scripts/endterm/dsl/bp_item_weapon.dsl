(fn `GetWeaponHandler`
  (return (`Actor.GetComponentByClass` User "/Game/Core/Components/BPC_WeaponHandler.BPC_WeaponHandler_C")))

(fn `OnAdded`
  ; [0.3 0.5 0.8] Taking the item gives the weapon to the user
  (`/Game/Core/Components/BPC_WeaponHandler.AddWeapon` (`self.GetWeaponHandler` User) (`self.WeaponClass`)))

(fn `OnSelected`
  ; [0.3 0.5 0.8] Selecting the slot puts the weapon in the hands
  (`/Game/Core/Components/BPC_WeaponHandler.EquipWeapon` (`self.GetWeaponHandler` User) (`self.WeaponClass`)))

(fn `OnRemoved`
  ; [0.3 0.5 0.8] A dropped weapon leaves the hands; its ammo is remembered
  (`/Game/Core/Components/BPC_WeaponHandler.ReleaseWeapon` (`self.GetWeaponHandler` User) (`self.WeaponClass`)))
