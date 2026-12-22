"""Cleans the graphs of every game Blueprint: removes stray and duplicate nodes, then lays the rest out without overlaps.

What it does, graph by graph:
  1. deletes nodes nothing is connected to (left-over Return Nodes, empty Tick / BeginPlay events) and events that only call their parent;
  2. merges identical pure nodes (same getter, same pure call with the same inputs) whose consumers stand close to each other;
  3. places execution chains left to right in straight rows, data nodes under the node they feed, branches below each other;
  4. refits comment boxes; a box that would cover foreign nodes becomes a note on the node it describes;
  5. checks every pair of nodes for overlap and reports the result in Saved/endterm_out.json.
Set TIDY_ONLY (list of asset names) before running to limit the pass, TIDY_CHECK = True only measures.
"""
import unreal, json, re
from pathlib import Path
T = unreal.BlueprintToolset
E = unreal.BlueprintEditorLibrary
lib = unreal.EditorAssetLibrary
FOLDERS = ("/Game/Core", "/Game/Characters/Hero", "/Game/Characters/Enemies", "/Game/Characters/Shared", "/Game/Gameplay", "/Game/Weapons/Blueprints", "/Game/UI/Endterm")
STATE_CLASSES = ("AnimStateNode", "AnimStateTransition", "AnimStateEntry", "AnimStateConduit")  # state machines keep their own arrangement
RANDOM = ("Random",)
HIDDEN_STATE = ("K2Node_CreateDelegate", "K2Node_Literal", "K2Node_Timeline", "K2Node_MacroInstance")  # what they do is not visible in the pins
GAPX, GAPY, ROW, MERGE_DIST = 70, 26, 90, 1100
OP = unreal.EdGraphPinDirection.EGPD_OUTPUT


class N:
    """Node with the data the layout needs."""
    def __init__(self, node, info):
        self.node, self.name, self.cls = node, node.get_name(), node.get_class().get_name()
        self.title = str(E.get_node_title(node)).replace("\r", "")
        self.ref, self.about = str(info.reference), str(info.description)
        self.ins, self.outs = list(info.input_pins), list(info.output_pins)
        self.exec_node = any(str(p.type_id) == "Exec" for p in self.ins + self.outs)
        self.root = self.exec_node and not any(str(p.type_id) == "Exec" for p in self.ins)
        self.x = self.y = 0
        self.measure()

    def measure(self):
        """Size on screen, estimated a little too big on purpose."""
        def label(p):
            n = str(p.name)
            return 0 if n in ("execute", "then", "ReturnValue", "Output") and str(p.type_id) == "Exec" else len(n) * 6.6

        def value(p):
            t, v = str(p.type_id), str(p.value)
            if t == "Exec" or len(p.connected_pins):
                return 0
            if t == "Boolean":
                return 24
            if t.startswith("Vector") or t.startswith("Rotator"):
                return 175
            if "Object Reference" in t or "Class Reference" in t:
                return 165 if v and v != "None" else 60
            if t.endswith("Structure"):
                return 40
            return max(40, min(260, len(v) * 6.8 + 34))
        lines = self.title.split("\n")
        n = max(len(self.ins), len(self.outs))
        if self.cls in ("K2Node_VariableGet", "K2Node_Self"):
            self.w = max(140, max([label(p) for p in self.outs] + [0]) * 1.1 + (110 if self.ins else 0) + 72)
            self.h = 40 + 24 * (len(self.ins) > 1)
        elif self.cls in ("K2Node_PromotableOperator", "K2Node_CommutativeAssociativeBinaryOperator") or self.title in ("NOT Boolean", "NOT"):
            self.w = 175 + max([value(p) for p in self.ins] + [0])
            self.h = 34 + 27 * len(self.ins)
        else:
            rows_in = max([label(p) + value(p) for p in self.ins] + [0])
            rows_out = max([label(p) for p in self.outs] + [0])
            target = re.search(r"Target is [^\n]+", self.about)  # second line of the title
            self.w = max(max(len(s) for s in lines) * 8 + 84, len(target.group(0)) * 6.3 + 62 if target else 0, rows_in + rows_out + 96, 190)
            sub = 18 if (self.cls in ("K2Node_CallFunction", "K2Node_Message", "K2Node_CallArrayFunction", "K2Node_CallParentFunction", "K2Node_Event", "K2Node_CustomEvent", "K2Node_AddDelegate", "K2Node_FunctionEntry")) else 0
            self.h = 36 + sub + 18 * (len(lines) - 1) + 28 * n + 14
            tall = sum(1 for p in self.ins if (str(p.type_id).startswith(("Vector", "Rotator")) and not len(p.connected_pins)))
            assets = sum(1 for p in self.ins if ("Object Reference" in str(p.type_id) or "Class Reference" in str(p.type_id)) and str(p.value) not in ("", "None") and not len(p.connected_pins))
            self.h += 6 * tall + 26 * assets
            if self.cls == "K2Node_CallArrayFunction":
                self.w += 40
        if self.cls == "K2Node_CreateDelegate":  # has a function picker inside
            self.w, self.h = 350, 136
        if self.cls.startswith("AnimGraphNode"):
            self.w, self.h = max(self.w, 260), max(self.h + 40, 200)
            if "BlendSpace" in self.cls or "RotationOffset" in self.cls:  # they show a preview of the samples
                self.h = 520
        self.w, self.h = int(self.w), int(self.h)

    def rect(self):
        return (self.x, self.y, self.x + self.w, self.y + self.h)


def load(g):
    ns = [n for n in T.find_nodes(g) if n.get_class().get_name() != "EdGraphNode_Comment"]
    return {i.name: i for i in (N(n, f) for n, f in zip(ns, T.get_node_infos(ns)))}


def hits(a, b, m=0):
    return a[0] < b[2] + m and b[0] < a[2] + m and a[1] < b[3] + m and b[1] < a[3] + m


def overlaps(nodes):
    ns = list(nodes.values())
    return [(a.title.split("\n")[0], b.title.split("\n")[0]) for i, a in enumerate(ns) for b in ns[i + 1:] if hits(a.rect(), b.rect())]


def remove_stray(g):
    """1: nothing connected at all. The function entry stays, and so does the only Return Node."""
    out = []
    while True:
        nodes, gone = load(g), 0
        returns = [n for n in nodes.values() if n.cls == "K2Node_FunctionResult"]
        linked = {n.name for n in nodes.values() if any(len(p.connected_pins) for p in n.ins + n.outs)}
        for n in nodes.values():
            if n.name in linked or n.cls == "K2Node_FunctionEntry":
                continue
            if n.cls == "K2Node_FunctionResult":
                if len(returns) <= 1:
                    continue
                returns.remove(n)
            T.delete_node(n.node); out.append(n.title.split("\n")[0]); gone += 1
        # pure nodes whose result nobody reads
        for n in load(g).values():
            if not n.exec_node and n.cls != "K2Node_FunctionEntry" and n.outs and not any(len(p.connected_pins) for p in n.outs):
                T.delete_node(n.node); out.append(n.title.split("\n")[0]); gone += 1
        # events that only call their parent do the same as no event at all
        nodes = load(g)
        for n in nodes.values():
            nxt = [m for pin in exec_next(nodes, n) for m in pin]
            if n.cls == "K2Node_Event" and len(nxt) == 1 and nxt[0].cls == "K2Node_CallParentFunction" and not any(exec_next(nodes, nxt[0])):
                T.delete_node(nxt[0].node); T.delete_node(n.node); out.append(n.title.split("\n")[0]); gone += 1
        if not gone:
            return out


def merge_twins(g):
    """2: identical pure nodes become one when their consumers are neighbours."""
    out = []
    for _ in range(6):
        nodes = load(g); order = ranks(nodes); groups = {}
        for n in nodes.values():
            if n.exec_node or not n.outs or n.cls in HIDDEN_STATE or any(r in n.title for r in RANDOM):
                continue
            src = tuple((str(p.name), str(p.value) if not len(p.connected_pins) else "", tuple(sorted((c.node.get_name(), c.index_id) for c in p.connected_pins))) for p in n.ins)
            groups.setdefault((n.cls, n.ref or n.title, n.title, src, tuple(str(p.type_id) for p in n.outs)), []).append(n)
        done = 0
        for twins in groups.values():
            if len(twins) < 2:
                continue
            twins.sort(key=lambda n: order.get(n.name, 0)); keep = twins[0]
            for t in twins[1:]:
                if order.get(t.name, 0) - order.get(keep.name, 0) > MERGE_DIST or roots_of(nodes, t) != roots_of(nodes, keep):
                    keep = t; continue
                for a, b in zip(t.outs, keep.outs):
                    for c in list(a.connected_pins):
                        T.connect_pins(b.pin_id, c)
                T.delete_node(t.node); out.append(t.title.split("\n")[0]); done += 1
        if not done:
            return out
    return out


def consumers(nodes, n):
    return [nodes[c.node.get_name()] for p in n.outs for c in p.connected_pins if c.node.get_name() in nodes]


def roots_of(nodes, n, seen=None):
    """Entry points (events) from which the consumers of a node are reached: nodes of different events are never shared."""
    seen = seen if seen is not None else set()
    if n.name in seen:
        return frozenset()
    seen.add(n.name)
    if n.root:
        return frozenset([n.name])
    if n.exec_node:
        up = [nodes[c.node.get_name()] for p in n.ins if str(p.type_id) == "Exec" for c in p.connected_pins if c.node.get_name() in nodes]
    else:
        up = consumers(nodes, n)
    r = frozenset()
    for u_ in up:
        r |= roots_of(nodes, u_, seen)
    return r


def exec_next(nodes, n):
    return [[nodes[c.node.get_name()] for c in p.connected_pins if c.node.get_name() in nodes] for p in n.outs if str(p.type_id) == "Exec"]


def topo(nodes):
    seen, order = set(), []

    def go(n):
        stack = [(n, iter([m for pin in exec_next(nodes, n) for m in pin]))]
        seen.add(n.name)
        while stack:
            cur, it = stack[-1]
            m = next((k for k in it if k.name not in seen), None)
            if m is None:
                order.append(cur); stack.pop()
            else:
                seen.add(m.name); stack.append((m, iter([k for pin in exec_next(nodes, m) for k in pin])))
    ex = [n for n in nodes.values() if n.exec_node]
    for n in sorted(ex, key=lambda k: not k.root):
        if n.name not in seen:
            go(n)
    return order[::-1]


def ranks(nodes, need=None):
    """Longest-path x of every execution node; a pure node gets the x of its first consumer."""
    x = {}
    for n in topo(nodes):
        x.setdefault(n.name, 0)
        for pin in exec_next(nodes, n):
            for m in pin:
                x[m.name] = max(x.get(m.name, 0), x[n.name] + n.w + GAPX, x[n.name] + ((need or {}).get(m.name, 0) + GAPX if (need or {}).get(m.name) else 0))
    if need is None:
        def first(n, seen):
            if n.name in x:
                return x[n.name]
            if n.name in seen:
                return 0
            seen.add(n.name)
            c = [first(m, seen) for m in consumers(nodes, n)]
            return min(c) if c else 0
        for n in nodes.values():
            if n.name not in x:
                x[n.name] = first(n, set())
    return x


def data_block(nodes, n, taken):
    """Pure nodes that feed n and were not placed yet: columns to the left of n. Returns [(node, dx, dy)], width, height (dx <= 0 is the right edge offset)."""
    depth, order = {}, []

    def walk(m, d, path):
        for p in m.ins:
            for c in p.connected_pins:
                k = nodes.get(c.node.get_name())
                if k is None or k.exec_node or k.name in taken or k.name in path:
                    continue
                if k.name not in depth:
                    order.append((k, m))
                if d > depth.get(k.name, 0):
                    depth[k.name] = d
                    walk(k, d + 1, path | {k.name})
    walk(n, 1, {n.name})
    if not order:
        return [], 0, 0
    widths = {}
    for k, _ in order:
        widths[depth[k.name]] = max(widths.get(depth[k.name], 0), k.w)
    right = {}; edge = 0
    for d in range(1, max(widths) + 1):
        right[d] = edge; edge -= widths.get(d, 0) + 46
    cur, y, res = {}, {}, []
    for k, parent in sorted(order, key=lambda t: depth[t[0].name]):
        d = depth[k.name]
        top = max(cur.get(d, 0), y.get(parent.name, 0))
        y[k.name] = top; cur[d] = top + k.h + GAPY
        res.append((k, right[d] - k.w, top))
    return res, -edge - 46, max(t + k.h for k, _, t in res)


def layout(g):
    nodes = load(g)
    if not nodes:
        return nodes
    order = topo(nodes); taken, blocks = set(), {}
    for n in order:
        blocks[n.name] = data_block(nodes, n, taken)
        taken |= {k.name for k, _, _ in blocks[n.name][0]}
    x = ranks(nodes, {k: b[1] for k, b in blocks.items()})
    placed, done = [], set()

    def free(rects, dy, m):
        """Smallest shift down that keeps a group of rectangles clear of everything already placed."""
        while True:
            push = 0
            for r in rects:
                s = (r[0], r[1] + dy, r[2], r[3] + dy)
                for q in placed:
                    if hits(s, q, m):
                        push = max(push, q[3] + m - s[1] + 1)
            if not push:
                return dy
            dy += push

    def place(n, y0):
        """Places the chain that starts at n on row y0 and returns the bottom of everything under it."""
        bottom, later = y0, []
        while n is not None and n.name not in done:
            done.add(n.name)
            n.x = x[n.name]
            n.y = y0 + free([(n.x, y0, n.x + n.w, y0 + n.h)], 0, GAPY)
            placed.append(n.rect()); bottom = max(bottom, n.y + n.h)
            block, w, h = blocks[n.name]
            if block:
                bx, by = n.x - 46, n.y + 64
                rects = [(bx + dx, by + dy, bx + dx + k.w, by + dy + k.h) for k, dx, dy in block]
                s = free(rects, 0, GAPY)
                for (k, _, _), r in zip(block, rects):
                    k.x, k.y = int(r[0]), int(r[1] + s)
                    placed.append(k.rect()); done.add(k.name); bottom = max(bottom, k.y + k.h)
            pins = [[m for m in pin if m.name not in done] for pin in exec_next(nodes, n)]
            flat = [m for pin in pins for m in pin]
            for m in flat[1:]:
                later.append(m)
            n = flat[0] if flat else None
        for m in reversed(later):
            if m.name not in done:
                bottom = max(bottom, place(m, bottom + ROW))
        return bottom
    y = 0
    for n in [k for k in order if k.root] + [k for k in order if not k.root]:
        if n.name not in done:
            y = place(n, y) + 2 * ROW
    for n in nodes.values():  # loose data nodes
        if n.name not in done:
            n.x, n.y = 0, y; y += n.h + GAPY; done.add(n.name)
    for n in nodes.values():
        n.x, n.y = int(round(n.x / 16.0) * 16), int(round(n.y / 16.0) * 16)
        T.set_node_position(n.node, unreal.IntPoint(n.x, n.y))
    return nodes


def refit_comments(g, nodes, boxes):
    """4: every box is rebuilt around the nodes it described."""
    kept, notes = [], 0
    for text, names in boxes:
        mem = [nodes[k] for k in names if k in nodes]
        if not mem:
            continue
        for _ in range(4):  # the entry point and a stray neighbour or two simply join the box
            r = (min(m.x for m in mem) - 30, min(m.y for m in mem) - 60, max(m.x + m.w for m in mem) + 30, max(m.y + m.h for m in mem) + 30)
            alien = [k for k in nodes.values() if k not in mem and hits(r, k.rect())]
            if not alien or len(alien) > 3 or not all(roots_of(nodes, k) & roots_of(nodes, mem[0]) for k in alien):
                break
            mem += alien
        if alien or any(hits(r, q) for q, _ in kept):
            ex = [m for m in mem if m.exec_node] or mem
            T.set_node_note(min(ex, key=lambda m: (m.x, m.y)).node, text); notes += 1
            continue
        kept.append((r, text))
    for r, text in kept:
        T.add_comment_box(g, text, None, unreal.Box2D(min=unreal.Vector2D(r[0], r[1]), max=unreal.Vector2D(r[2], r[3])))
    return len(kept), notes


def is_states(nodes):
    return any(n.cls.startswith(STATE_CLASSES) for n in nodes.values())


def is_pose(nodes):
    return any(n.cls.startswith("AnimGraphNode") for n in nodes.values())


def layout_pose(g):
    """Animation graphs have no execution line: every output (final pose, cached pose) gets a row, its inputs stand in columns to the left."""
    nodes = load(g); taken = set(); y = 0
    sinks = [n for n in nodes.values() if not consumers(nodes, n)]
    blocks = []
    for n in sorted(sinks, key=lambda k: "Cached" not in k.cls):
        block, w, h = data_block(nodes, n, taken); taken |= {k.name for k, _, _ in block}
        blocks.append((n, block, h))
    for n, block, h in blocks:
        n.x, n.y = 0, y
        for k, dx, dy in block:
            k.x, k.y = dx - 70, y + dy
        y += max(h, n.h) + 2 * ROW
    for n in nodes.values():
        n.x, n.y = int(round(n.x / 16.0) * 16), int(round(n.y / 16.0) * 16)
        T.set_node_position(n.node, unreal.IntPoint(n.x, n.y))
    return nodes


only = globals().get("TIDY_ONLY"); check = globals().get("TIDY_CHECK", False)
report = {}
for d in FOLDERS:
    for a in lib.list_assets(d):
        p = a.split(".")[0]; name = p.split("/")[-1]
        if only and name not in only:
            continue
        bp = unreal.load_asset(p)
        if not isinstance(bp, unreal.Blueprint) or name.startswith("BPI_"):
            continue
        changed = False
        for g in T.list_graphs(bp):
            nodes = load(g)
            if not nodes or is_states(nodes):
                continue
            rep = {}
            if not check:
                boxes = []
                for c in T.list_comment_boxes(g):
                    boxes.append((T.get_comment_box_text(c), [k.get_name() for k in T.get_nodes_in_comment_box(c)]))
                    T.remove_comment_box(c)
                rep["stray"], rep["twins"] = ([], []) if is_pose(nodes) else (remove_stray(g), merge_twins(g))
                nodes = layout_pose(g) if is_pose(nodes) else layout(g)
                rep["boxes"] = refit_comments(g, nodes, sorted(boxes, key=lambda b: -len(b[1])))
                changed = True
            else:
                for n in nodes.values():
                    q = E.get_node_pos(n.node); n.x, n.y = q.x, q.y
            ov = overlaps(nodes)
            report[f"{name}:{g.get_name()}"] = dict(nodes=len(nodes), overlaps=len(ov), pairs=ov[:3], **rep)
        if changed:
            T.compile_blueprint(bp)
            lib.save_loaded_asset(bp, False)
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/tidy.json").write_text(json.dumps(report, indent=0))
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(dict(
    graphs=len(report), nodes=sum(r["nodes"] for r in report.values()), overlaps=sum(r["overlaps"] for r in report.values()),
    stray=sum(len(r.get("stray", [])) for r in report.values()), twins=sum(len(r.get("twins", [])) for r in report.values()),
    bad={k: r["pairs"] for k, r in report.items() if r["overlaps"]})))
