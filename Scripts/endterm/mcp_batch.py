"""Run a list of MCP tool calls from a JSON/py spec file.

Spec: a Python file defining CALLS = [(toolset, tool, args_dict), ...]. A string arg value "@file:<path>" is
replaced by the file's text (used for DSL documents). Short toolset aliases: BT, DSL, ADSL, PY.
Stops on the first error unless --keep-going.
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mcp_call as m

ALIAS = {"BT": "BlueprintToolsets.BlueprintToolset", "DSL": "BlueprintToolsets.BlueprintDslToolset",
         "ADSL": "AnimBlueprintToolset.AnimBlueprintDslToolset",
         "PY": "editor_toolset.toolsets.python_scripting.PythonScriptingTools",
         "W": "UMGEditor.WidgetBlueprintEditorSubsystem", "ASSET": "EditorToolset.AssetToolset",
         "BTREE": "AIModuleToolset.BehaviorTreeToolset", "ACTOR": "EditorToolset.ActorToolset",
         "LEVEL": "EditorToolset.LevelToolset"}
BASE = os.path.dirname(os.path.abspath(__file__))


def resolve(v):
    if isinstance(v, str) and v.startswith("@file:"):
        p = v[6:]
        if not os.path.isabs(p):
            p = os.path.join(BASE, p)
        return open(p, encoding="utf-8").read()
    if isinstance(v, dict):
        return {k: resolve(x) for k, x in v.items()}
    if isinstance(v, list):
        return [resolve(x) for x in v]
    return v


def summarize(res):
    try:
        r = res["result"]
        if r.get("isError"):
            return False, r["content"][0]["text"][:3000]
        sc = r.get("structuredContent")
        rv = sc.get("returnValue", sc) if sc else r["content"][0]["text"]
        if isinstance(rv, dict) and "dsl" in rv:
            rv = {k: v for k, v in rv.items() if k != "dsl"}
        return True, json.dumps(rv, ensure_ascii=False)[:1500]
    except Exception:
        return False, json.dumps(res, ensure_ascii=False)[:3000]


def main():
    spec = {}
    exec(open(sys.argv[1], encoding="utf-8").read(), spec)
    keep = "--keep-going" in sys.argv
    m.init()
    for i, (ts, tool, args) in enumerate(spec["CALLS"]):
        ok, msg = summarize(m.call(ALIAS.get(ts, ts), tool, resolve(args)))
        print(f"[{i}] {'OK ' if ok else 'ERR'} {tool}: {msg}")
        if not ok and not keep:
            sys.exit(1)


if __name__ == "__main__":
    main()
