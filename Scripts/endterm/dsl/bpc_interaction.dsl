(event `self.ReceiveBeginPlay`
  ; [0.3 0.5 0.8] Look for interactables ten times a second instead of every frame
  (`KismetSystemLibrary.K2_SetTimer` self "UpdateFocus" 0.1 true))

(fn `UpdateFocus`
  (bind (OwnerPawn bIsPawn) (cast `Pawn` (`self.GetOwner`) :!pure true))
  (if (not (and bIsPawn (`Pawn.IsPlayerControlled` OwnerPawn)))
    (return))
  ; [0.6 0.3 0.7] Sphere trace from the camera along the view direction
  (bind Cam (`GameplayStatics.GetPlayerCameraManager` 0))
  (bind CamLoc (`PlayerCameraManager.GetCameraLocation` Cam))
  (bind TraceEnd (+ CamLoc (* (`KismetMathLibrary.GetForwardVector` (`PlayerCameraManager.GetCameraRotation` Cam)) (+ (`self.TraceDistance`) 400.0))))
  (bind (Hit bHit) (`KismetSystemLibrary.SphereTraceSingle` CamLoc TraceEnd (`self.TraceRadius`) "TraceTypeQuery1" false (`|MakeArray` OwnerPawn :!type "Actor Object Reference") "None" true))
  (bind (_bh _io _t _d _loc ImpactPoint _n _in _pm HitActor) (`GameplayStatics.BreakHitResult` Hit))
  ; [0.3 0.7 0.3] Accept the hit only if it is interactable, close to the pawn and currently usable
  (bind Candidate (select `bool` (and bHit (`KismetSystemLibrary.DoesImplementInterface` HitActor "/Game/Core/Interfaces/BPI_Interactable.BPI_Interactable_C") (<= (`KismetMathLibrary.Vector_Distance` ImpactPoint (`Actor.K2_GetActorLocation` OwnerPawn)) (`self.TraceDistance`))) :true HitActor :false null))
  (bind Usable (message `/Game/Core/Interfaces/BPI_Interactable.CanInteract` Candidate OwnerPawn))
  ; [0.3 0.7 0.3] Nothing under the crosshair: offer the closest thing within arm's reach
  (if Usable
    (set `self.NewFocus` Candidate)
    (else
      (set `self.NewFocus` (`self.FindNearby`))))
  (if (!= (`self.NewFocus`) (`self.FocusedActor`))
    (set `self.FocusedActor` (`self.NewFocus`))
    (bind Prompt (message `/Game/Core/Interfaces/BPI_Interactable.GetInteractPrompt` (`self.FocusedActor`)))
    (`self.OnFocusChanged` (`self.FocusedActor`) Prompt)))

(fn `FindNearby`
  ; [0.3 0.7 0.3] Closest usable interactable around the owner, so an item on the floor does not need precise aiming
  (bind (Around _any) (`KismetSystemLibrary.SphereOverlapActors` (`Actor.K2_GetActorLocation` (`self.GetOwner`)) (`self.NearbyRadius`) (`|MakeArray` "ObjectTypeQuery1" "ObjectTypeQuery2" :!type "EObjectTypeQuery Enum") null (`|MakeArray` (`self.GetOwner`) :!type "Actor Object Reference")))
  (`KismetArrayLibrary.Array_Clear` (`self.UsableNearby`))
  (for Other Around
    (if (message `/Game/Core/Interfaces/BPI_Interactable.CanInteract` Other (`self.GetOwner`))
      (`KismetArrayLibrary.Array_Add` (`self.UsableNearby`) Other)))
  (bind (_dist Closest) (`GameplayStatics.FindNearestActor` (`Actor.K2_GetActorLocation` (`self.GetOwner`)) (`self.UsableNearby`)))
  (return Closest))

(fn `TryInteract`
  (if (not (`KismetSystemLibrary.IsValid` (`self.FocusedActor`)))
    (return false))
  (message `/Game/Core/Interfaces/BPI_Interactable.Interact` (`self.FocusedActor`) (`self.GetOwner`))
  (`self.UpdateFocus`)
  (return true))

(event `self.ReceiveTick` :!delete)
