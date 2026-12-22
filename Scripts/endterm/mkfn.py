"""usage: python mkfn.py <assetPath> <FnName> [in:Name:Type ...] [out:Name:Type ...] -> creates function graph + params via MCP"""
import sys, json
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import mcp_call as m
m.init()
A, F = sys.argv[1], sys.argv[2]
R = A + "." + A.split("/")[-1]
def call(tool, args):
    r = m.call("BlueprintToolsets.BlueprintToolset", tool, args)
    txt = json.dumps(r)
    if '"isError": true' in txt:
        print("ERR", tool, txt[:400])
    return r
call("AddFunctionGraph", {"blueprint": {"refPath": R}, "graphName": F})
for p in sys.argv[3:]:
    d, n, t = p.split(":", 2)
    call("AddFunctionParam", {"graph": {"refPath": f"{R}:{F}"}, "paramName": n, "paramType": t, "bInputParam": d == "in"})
print("ok", F)
