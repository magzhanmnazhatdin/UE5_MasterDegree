"""Minimal client for the editor's Unreal MCP server, so large DSL documents can be sent from files.

usage: python mcp_call.py <toolset> <tool> <args.json | -> [--dsl-file path --dsl-key dsl]
"""
import json, sys, time, urllib.request

URL = "http://127.0.0.1:8000/mcp"
_sid = None


def _post(payload):
    global _sid
    data = json.dumps(payload).encode()
    req = urllib.request.Request(URL, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json, text/event-stream")
    if _sid:
        req.add_header("Mcp-Session-Id", _sid)
    with urllib.request.urlopen(req, timeout=600) as r:
        sid = r.headers.get("Mcp-Session-Id")
        if sid:
            _sid = sid
        body = r.read().decode("utf-8", "replace")
    if not body.strip():
        return None
    if body.lstrip().startswith("{"):
        return json.loads(body)
    msgs = [json.loads(l[5:]) for l in body.splitlines() if l.startswith("data:") and l[5:].strip()]
    return msgs[-1] if msgs else None


def init():
    _post({"jsonrpc": "2.0", "id": 1, "method": "initialize",
           "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                      "clientInfo": {"name": "endterm-script", "version": "1.0"}}})
    _post({"jsonrpc": "2.0", "method": "notifications/initialized"})


def call(toolset, tool, arguments):
    res = _post({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                 "params": {"name": "call_tool",
                            "arguments": {"toolset_name": toolset, "tool_name": tool, "arguments": arguments}}})
    return res


def main():
    toolset, tool, args_src = sys.argv[1], sys.argv[2], sys.argv[3]
    args = json.load(sys.stdin) if args_src == "-" else json.loads(open(args_src, encoding="utf-8").read()) if args_src.endswith(".json") else json.loads(args_src)
    if "--dsl-file" in sys.argv:
        key = sys.argv[sys.argv.index("--dsl-key") + 1] if "--dsl-key" in sys.argv else "dsl"
        args[key] = open(sys.argv[sys.argv.index("--dsl-file") + 1], encoding="utf-8").read()
    init()
    res = call(toolset, tool, args)
    full = "--full" in sys.argv
    try:
        sc = res["result"].get("structuredContent")
        if sc is None:
            txt = res["result"]["content"][0]["text"]
            print(txt[:20000] if full else txt[:4000])
            return
        rv = sc.get("returnValue", sc)
        if isinstance(rv, dict) and "dsl" in rv and not full:
            rv = {k: v for k, v in rv.items() if k != "dsl"}
        print(json.dumps(rv, ensure_ascii=False)[:20000])
    except Exception:
        print(json.dumps(res, ensure_ascii=False)[:8000])


if __name__ == "__main__":
    main()
