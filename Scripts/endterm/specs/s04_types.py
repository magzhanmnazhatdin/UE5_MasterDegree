def bp(p): return {"refPath": p + "." + p.split("/")[-1]}
WH="/Game/Core/Components/BPC_WeaponHandler"
WB="/Game/Weapons/Blueprints/BP_WeaponBase"
CALLS=[
 ("BT","ChangeVariableType",{"blueprint":bp(WH),"variableName":"Weapons","typeText":"Array of /Game/Weapons/Blueprints/BP_WeaponBase Object Reference"}),
 ("BT","ChangeVariableType",{"blueprint":bp(WH),"variableName":"StartingWeapons","typeText":"Array of /Game/Weapons/Blueprints/BP_WeaponBase Class Reference"}),
 ("BT","SetFunctionParamType",{"graph":{"refPath":bp(WH)["refPath"]+":AddWeapon"},"paramName":"WeaponClass","paramType":"/Game/Weapons/Blueprints/BP_WeaponBase Class Reference","bInputParam":True}),
 ("BT","SetVariableInstanceEditable",{"blueprint":bp(WH),"variableName":"StartingWeapons","bInstanceEditable":True}),
 ("BT","SetVariableInstanceEditable",{"blueprint":bp("/Game/Core/Components/BPC_Health"),"variableName":"MaxHealth","bInstanceEditable":True}),
]
