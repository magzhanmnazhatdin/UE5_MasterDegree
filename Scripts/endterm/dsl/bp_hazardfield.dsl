(event `self.ReceiveBeginPlay`
  ; [0.3 0.5 0.8] Check for victims a few times a second instead of every frame
  (`KismetSystemLibrary.K2_SetTimer` self "DamageTick" (`self.TickInterval`) true)
  (`self.ApplyState`))

(event `/Game/Core/Interfaces/BPI_Activatable.SetActivated`
  (set `self.bActive` bActivated)
  (`self.ApplyState`))

(event `ApplyState`
  (`SceneComponent.SetVisibility` (`self.Surface`) (`self.bActive`) false)
  (`SceneComponent.SetVisibility` (`self.Glow`) (`self.bActive`) false))

(fn `DamageTick`
  ; [0.8 0.2 0.2] Hurt the player while standing in the powered field (the guards know where the grid is)
  (if (not (`self.bActive`))
    (return))
  (bind Player (`GameplayStatics.GetPlayerPawn` 0))
  (if (`Actor.IsOverlappingActor` Player self)
    (`GameplayStatics.ApplyDamage` Player (`self.DamagePerTick`) null self null)
    (if (`KismetSystemLibrary.IsValid` (`self.ZapSound`))
      (`GameplayStatics.PlaySoundAtLocation` (`self.ZapSound`) (`Actor.K2_GetActorLocation` Player) (struct) 1.0 1.0 0.0 null null null null))))
