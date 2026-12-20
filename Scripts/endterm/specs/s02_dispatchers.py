def bp(p): return {"refPath": p + "." + p.split("/")[-1]}
H="/Game/Core/Components/BPC_Health"; WH="/Game/Core/Components/BPC_WeaponHandler"; IC="/Game/Core/Components/BPC_Interaction"
def disp(path, name, params):
    calls=[("BT","AddEventDispatcher",{"blueprint":bp(path),"name":name})]
    g={"refPath": bp(path)["refPath"]+":"+name}
    for pn,pt in params:
        calls.append(("BT","AddFunctionParam",{"graph":g,"paramName":pn,"paramType":pt,"bInputParam":True}))
    return calls
CALLS = []
CALLS += [("BT","RemoveFunctionGraph",{"graph":{"refPath":"/Game/Characters/Shared/Animations/ABP_Humanoid.ABP_Humanoid:ProbeDispatcher"}})]
CALLS += disp(H,"OnHealthChanged",[("Health","Float"),("MaxHealth","Float")])
CALLS += disp(H,"OnDied",[("Killer","Actor Object Reference")])
CALLS += disp(WH,"OnWeaponChanged",[("Weapon","Actor Object Reference")])
CALLS += disp(WH,"OnAmmoChanged",[("AmmoInClip","Integer"),("ReserveAmmo","Integer")])
CALLS += disp(IC,"OnFocusChanged",[("NewFocus","Actor Object Reference"),("Prompt","Text")])
