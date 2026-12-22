(event `self.ReceiveBeginPlay`
  ; [0.8 0.5 0.2] The spark is gone after a moment, the bullet hole stays until the actor expires
  (`KismetSystemLibrary.K2_SetTimer` self "HideSpark" 0.07 false))

(fn `HideSpark`
  (`SceneComponent.SetVisibility` (`self.Spark`) false false)
  (`SceneComponent.SetVisibility` (`self.SparkLight`) false false))

(fn `SetHoleVisible`
  (`SceneComponent.SetVisibility` (`self.Hole`) bVisible false))

(event `self.ReceiveTick` :!delete)
