(event `self.ReceiveBeginPlay`
  (`self.ApplyPower`))

(event `/Game/Core/Interfaces/BPI_Activatable.SetActivated`
  (set `self.bPowered` bActivated)
  (`self.ApplyPower`))

(event `ApplyPower`
  ; [0.9 0.8 0.3] Emergency red when unpowered, bright work light when the zone has power
  (`LightComponent.SetLightColor` (`self.Light`) (select `bool` (`self.bPowered`) :true (`KismetMathLibrary.MakeColor` 1.0 0.92 0.8 1.0) :false (`KismetMathLibrary.MakeColor` 1.0 0.08 0.05 1.0)) true)
  (`LightComponent.SetIntensity` (`self.Light`) (select `bool` (`self.bPowered`) :true (`self.OnIntensity`) :false (`self.OffIntensity`)))
  (`PointLightComponent.SetAttenuationRadius` (`self.Light`) (select `bool` (`self.bPowered`) :true (`self.OnRadius`) :false 1200.0))
  (if (`self.bPowered`)
    (`PrimitiveComponent.SetMaterial` (`self.Fixture`) 0 "/Game/Gameplay/Materials/MI_GlowWhite.MI_GlowWhite")
    (else
      (`PrimitiveComponent.SetMaterial` (`self.Fixture`) 0 "/Game/Gameplay/Materials/MI_GlowRed.MI_GlowRed"))))
