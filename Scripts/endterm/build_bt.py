"""Builds BB_Enemy and BT_Enemy through the editor's MCP BehaviorTreeToolset (run locally, not inside UE).

Tree:
  Selector Root
    Sequence Combat           [Decorator: Blackboard TargetActor is set, aborts lower priority]
      BTT_ApproachTarget        move until the target is inside the enemy's attack range
      BTT_Attack                face target and attack (burst or swing)
      Wait 1.2s (+-0.4)         attack cooldown
    Sequence Patrol
      BTT_FindPatrolPoint       random reachable point around HomeLocation -> PatrolLocation
      MoveTo PatrolLocation
      Wait 2.5s (+-1)
"""
import json, sys
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import mcp_call as m

m.init()
TS = "AIModuleToolset.BehaviorTreeToolset"
AI = "/Game/Characters/Enemies/AI"


def call(tool, args, ts=TS):
    r = m.call(ts, tool, args)
    c = r["result"]["content"][0]["text"]
    if r["result"].get("isError"):
        raise RuntimeError(f"{tool}: {c[:500]}")
    try:
        return json.loads(c).get("returnValue")
    except Exception:
        return c


def py(code):
    return call("execute_python", {"script": {"language": "Python", "content": code}}, "editor_toolset.toolsets.python_scripting.PythonScriptingTools")


py("""
for p in ['/Game/Characters/Enemies/AI/BB_Enemy','/Game/Characters/Enemies/AI/BT_Enemy']:
    if unreal.EditorAssetLibrary.does_asset_exist(p): unreal.EditorAssetLibrary.delete_asset(p)
""")
bb = call("CreateBlackboardData", {"folderPath": {"path": AI}, "assetName": "BB_Enemy"})
for key, kt in (("TargetActor", "BlackboardKeyType_Object"), ("HomeLocation", "BlackboardKeyType_Vector"), ("PatrolLocation", "BlackboardKeyType_Vector")):
    call("AddBlackboardKey", {"blackboard": bb, "keyName": key, "keyType": {"refPath": f"/Script/AIModule.{kt}"}})

bt = call("CreateBehaviorTree", {"folderPath": {"path": AI}, "assetName": "BT_Enemy"})
call("SetBlackboard", {"behaviorTree": bt, "blackboard": bb})
root = call("AddRootComposite", {"behaviorTree": bt, "compositeClass": {"refPath": "/Script/AIModule.BTComposite_Selector"}})
combat = call("AddComposite", {"parent": root, "compositeClass": {"refPath": "/Script/AIModule.BTComposite_Sequence"}})
patrol = call("AddComposite", {"parent": root, "compositeClass": {"refPath": "/Script/AIModule.BTComposite_Sequence"}})
deco = call("AddDecorator", {"owner": combat, "decoratorClass": {"refPath": "/Script/AIModule.BTDecorator_Blackboard"}})
task = lambda parent, cls: call("AddTask", {"parent": parent, "taskClass": {"refPath": cls}})
approach = task(combat, f"{AI}/BTT_ApproachTarget.BTT_ApproachTarget_C")
attack = task(combat, f"{AI}/BTT_Attack.BTT_Attack_C")
wait1 = task(combat, "/Script/AIModule.BTTask_Wait")
find = task(patrol, f"{AI}/BTT_FindPatrolPoint.BTT_FindPatrolPoint_C")
moveto = task(patrol, "/Script/AIModule.BTTask_MoveTo")
wait2 = task(patrol, "/Script/AIModule.BTTask_Wait")
inst = lambda node: call("GetNodeInstance", {"node": node})
deco_i, move_i, w1, w2 = inst(deco), inst(moveto), inst(wait1), inst(wait2)
call("SetNodeBlackboardKey", {"node": deco_i, "selectorPropertyName": "BlackboardKey", "keyName": "TargetActor"})
call("SetNodeBlackboardKey", {"node": move_i, "selectorPropertyName": "BlackboardKey", "keyName": "PatrolLocation"})
res = py(f"""
L=unreal.find_object
def vf(v):
    s=unreal.ValueOrBBKey_Float(); s.import_text('(DefaultValue=%f,Key=\"\")' % v); return s
def setf(o,k,v):
    cur=o.get_editor_property(k)
    o.set_editor_property(k, vf(v) if not isinstance(cur,(int,float)) else v)
d=L(None,'{deco_i['refPath']}'); d.set_editor_property('flow_abort_mode', unreal.BTFlowAbortMode.BOTH)
d.set_editor_property('node_name','Has Target?')
mv=L(None,'{move_i['refPath']}'); setf(mv,'acceptable_radius', 80.0); mv.set_editor_property('node_name','Walk To Patrol Point')
a=L(None,'{w1['refPath']}'); setf(a,'wait_time', 1.2); setf(a,'random_deviation', 0.4); a.set_editor_property('node_name','Attack Cooldown')
b=L(None,'{w2['refPath']}'); setf(b,'wait_time', 2.5); setf(b,'random_deviation', 1.0); b.set_editor_property('node_name','Look Around')
bt=unreal.load_asset('/Game/Characters/Enemies/AI/BT_Enemy')
unreal.EditorAssetLibrary.save_loaded_asset(bt, False)
'ok'
""")
print("done", res)
