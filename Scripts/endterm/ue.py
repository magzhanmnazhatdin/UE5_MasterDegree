"""Run a Python file (or inline code) inside the Unreal editor through the MCP server.

usage: python ue.py <script.py> [more.py ...]      runs each file, prints Saved/endterm_out.json or the traceback
       python ue.py -c "<code>"                     runs inline code; the last expression is returned
"""
import json, sys
sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
import mcp_call as m

RUNNER = """import traceback
out = []
for p in PATHS:
    try:
        exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), {'__name__': '__main__'})
        try:
            out.append(open('D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json', encoding='utf-8').read())
        except Exception:
            out.append('ok')
    except Exception:
        out.append(traceback.format_exc())
'\\n'.join(out)"""


def run(code):
    m.init()
    res = m.call("editor_toolset.toolsets.python_scripting.PythonScriptingTools", "execute_python",
                 {"script": {"language": "Python", "content": code}})
    try:
        r = res["result"]
        if r.get("isError"):
            return r["content"][0]["text"]
        rv = r.get("structuredContent", {}).get("returnValue")
        return rv if rv is not None else r["content"][0]["text"]
    except Exception:
        return json.dumps(res)[:8000]


if __name__ == "__main__":
    if sys.argv[1] == "-c":
        print(run(sys.argv[2]))
    else:
        paths = []
        for p in sys.argv[1:]:
            p = p.replace("\\", "/")
            if not p.startswith("D:") and not p.startswith("/"):
                p = "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm/" + p
            paths.append(p)
        print(run("PATHS = " + json.dumps(paths) + "\n" + RUNNER))
