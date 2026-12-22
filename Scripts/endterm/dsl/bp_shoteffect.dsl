(fn `Setup`
  ; [0.8 0.5 0.2] Flash at the muzzle and a thin beam to the point that was hit; the actor lives for a few frames
  (bind Rot (`KismetMathLibrary.FindLookAtRotation` Start End))
  (`self.K2_SetActorLocationAndRotation` Start Rot false false)
  (`SceneComponent.K2_SetWorldLocation` (`self.Beam`) (* (+ Start End) 0.5) false false)
  (`SceneComponent.SetWorldScale3D` (`self.Beam`) (`KismetMathLibrary.MakeVector` (/ (`KismetMathLibrary.Vector_Distance` Start End) 100.0) 0.012 0.012)))

(event `self.ReceiveTick` :!delete)
