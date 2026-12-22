(event `self.ReceiveBeginPlay`
  ; [0.2 0.6 0.3] Start at full health and listen to the engine damage event of the owner
  (set `self.Health` (`self.MaxHealth`))
  (set `self.bIsDead` false)
  (add `Actor.OnTakeAnyDamage` (`self.GetOwner`) (`|CreateDelegate` :!event `HandleDamage`))
  (`self.OnHealthChanged` (`self.Health`) (`self.MaxHealth`)))

(fn `HandleDamage`
  ; [0.8 0.2 0.2] Ignore damage after death, clamp health and announce changes
  (if (or (`self.bIsDead`) (<= Damage 0.0))
    (return))
  ; [0.5 0.5 0.5] No friendly fire: enemies cannot hurt each other
  (bind (OwnerPawn bIsPawn) (cast `Pawn` (`self.GetOwner`) :!pure true))
  (if (and bIsPawn (`KismetSystemLibrary.IsValid` InstigatedBy))
    (if (== (`Controller.IsPlayerController` InstigatedBy) (`Pawn.IsPlayerControlled` OwnerPawn))
      (return)))
  (set `self.Health` (`KismetMathLibrary.FClamp` (- (`self.Health`) Damage) 0.0 (`self.MaxHealth`)))
  (`self.OnHealthChanged` (`self.Health`) (`self.MaxHealth`))
  (if (<= (`self.Health`) 0.0)
    (set `self.bIsDead` true)
    (`self.OnDied` DamageCauser)))

(fn `Heal`
  ; [0.2 0.6 0.3] Healing is refused when dead or already full
  (if (or (`self.bIsDead`) (>= (`self.Health`) (`self.MaxHealth`)))
    (return false))
  (set `self.Health` (`KismetMathLibrary.FMin` (+ (`self.Health`) Amount) (`self.MaxHealth`)))
  (`self.OnHealthChanged` (`self.Health`) (`self.MaxHealth`))
  (return true))

(fn `GetHealthPercent`
  (return (`KismetMathLibrary.SafeDivide` (`self.Health`) (`self.MaxHealth`))))

(event `self.ReceiveTick` :!delete)

(fn `SetMaxHealthValue`
  (params (NewMaxHealth :type "Float (double-precision)"))
  ; [0.5 0.5 0.5] Owners configure their health before BeginPlay (e.g. from the construction script)
  (if (> NewMaxHealth 0.0)
    (set `self.MaxHealth` NewMaxHealth)
    (set `self.Health` NewMaxHealth)))
