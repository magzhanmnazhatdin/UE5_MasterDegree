#!/bin/bash
# Writes every DSL source into its Blueprint (order matters: callees first), compiles and saves. usage: write_all.sh [name filter]
cd "$(dirname "$0")"
C=/Game/Core/Components F=/Game/Core/Framework G=/Game/Gameplay U=/Game/UI/Endterm I=/Game/Core/Items E=/Game/Characters/Enemies
while read -r a f; do
  [ -z "$a" ] && continue; [[ -n "$1" && ! "$f" =~ $1 ]] && continue
  r=$(./dslw.sh "$a" "dsl/$f.dsl" 2>&1)
  if echo "$r" | grep -q "^\[2\] OK" && echo "$r" | grep -q "CompileBlueprint: \[\]"; then echo "ok  $f"; else echo "ERR $f"; echo "$r" | cut -c1-1200; fi
done <<LIST
$C/BPC_Health bpc_health
/Game/Weapons/Blueprints/BP_WeaponBase bp_weaponbase
$C/BPC_WeaponHandler bpc_weaponhandler
$F/BFL_Messages bfl_messages
$I/BP_ItemBase bp_itembase
$I/BP_Item_Health bp_item_health
$I/BP_Item_Ammo bp_item_ammo
$I/BP_Item_Weapon bp_item_weapon
$C/BPC_Inventory bpc_inventory
$C/BPC_Interaction bpc_interaction
$G/BP_InteractableBase bp_interactablebase
$G/BP_ItemPickup bp_itempickup
$G/BP_Generator bp_generator
$G/BP_Switch bp_switch
$G/BP_SequencePuzzle bp_sequencepuzzle
$G/BP_SequenceConsole bp_sequenceconsole
$G/BP_MessageTrigger bp_messagetrigger
$G/BP_Door bp_door
$G/BP_HazardField bp_hazardfield
$G/BP_ExitLift bp_exitlift
$G/BP_PowerLight bp_powerlight
$G/BP_ShotEffect bp_shoteffect
$G/BP_ImpactEffect bp_impacteffect
$E/AI/BP_EnemyController bp_enemycontroller
$E/BP_EnemyBase bp_enemybase
/Game/Characters/Hero/BP_HeroCharacter bp_hero
$U/WBP_InventorySlot wbp_inventoryslot
$U/WBP_HUD wbp_hud
$U/WBP_EndScreen wbp_endscreen
$U/WBP_Pause wbp_pause
$U/WBP_MainMenu wbp_mainmenu
$F/BP_EndtermPlayerController bp_playercontroller
$F/BP_EndtermGameMode bp_gamemode
$F/BP_MenuGameMode bp_menugamemode
LIST
[ -z "$1" ] && ./tidy.sh   # writing a graph again also resets its layout
