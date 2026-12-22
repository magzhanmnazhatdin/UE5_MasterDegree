(fn `ApplyDisplayMesh`
  ; [0.5 0.5 0.5] Show the model of the item that lies here
  (if (`KismetSystemLibrary.IsValid` (`self.Item`))
    (`StaticMeshComponent.SetStaticMesh` (`self.Mesh`) (`/Game/Core/Items/BP_ItemBase.WorldMesh` (`self.Item`)))
    (`SceneComponent.K2_SetRelativeTransform` (`self.Mesh`) (`/Game/Core/Items/BP_ItemBase.WorldMeshTransform` (`self.Item`)) false false))
  ; items never block anybody, only the camera trace sees them
  (`PrimitiveComponent.SetCollisionResponseToChannel` (`self.Mesh`) "ECC_Pawn" "ECR_Ignore"))

(fn `SetItem`
  ; [0.3 0.5 0.8] Called by the inventory for a dropped item
  (set `self.Item` NewItem)
  (`self.ApplyDisplayMesh`))

(fn `GetInteractPrompt`
  (return (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` "Take " (`KismetTextLibrary.Conv_TextToString` (`/Game/Core/Items/BP_ItemBase.DisplayName` (`self.Item`)))))))

(fn `OnInteracted`
  ; [0.2 0.6 0.3] The item leaves the world only if the inventory had a free slot
  (bind Inventory (`Actor.GetComponentByClass` Interactor "/Game/Core/Components/BPC_Inventory.BPC_Inventory_C"))
  (if (not (`KismetSystemLibrary.IsValid` Inventory))
    (return false))
  (if (not (`/Game/Core/Components/BPC_Inventory.TryAddItem` Inventory (`self.Item`)))
    (return false))
  ; hide now, destroy a moment later, so the code that called us can finish safely
  (`self.SetActorHiddenInGame` true)
  (`self.SetActorEnableCollision` false)
  (`self.SetLifeSpan` 0.5)
  (return true))
