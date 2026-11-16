#!/usr/bin/env python3
"""Activity-on-node network diagram for script'd, drawn from the schedule table in PLAN.md (section 4).

Reads every task row (ID, task, hours, owner, predecessors, CP flag, milestone), runs the critical path method
(forward and backward pass, in effort hours, finish-to-start links, no lags), and writes network.html: an SVG on
paper, one sheet, flowing top to bottom (portrait). render.sh turns it into PNG and PDF.
Also prints the CPM table and any task whose CP flag in PLAN.md disagrees with the computed float.

Usage: python3 docs/network/build.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent

DROPPED = {"T28": "dropped 14 Nov (D-13)"}
RESERVE = {"T34", "T35"}
DATE_FIXED = {"T26": "date-fixed: 19 Nov"}
SHORT = {  # short names for the boxes (full names are in PLAN.md)
    "T01": "Review & print charter + scope", "T02": "Repo + evidence folder",
    "T03": "Lecturer approval meeting", "T04": "Apply feedback; file approval",
    "T05": "Stakeholder register", "T06": "Requirements: stories & criteria",
    "T07": "Review WBS + dictionary", "T08": "Review Gantt schedule",
    "T09": "Confirm budget", "T10": "Review risk, comms, quality",
    "T11": "Freeze baseline v1.0; send", "T12": "Design: ERD + marking rules",
    "T13": "Wireframes", "T14": "Flask skeleton, models, seed data",
    "T15": "Login & role-based access", "T16": "Course content (topics)",
    "T17": "Question bank by topic", "T18": "Assessment builder",
    "T19": "Report draft (a)–(d)", "T20": "Student view, answer, submit",
    "T21": "Marking guide entry", "T22": "Auto-marking engine + tests",
    "T23": "Results, override, CSV", "T24": "Results dashboard",
    "T25": "Accuracy test (30 scripts)", "T26": "Progress update #1",
    "T27": "Fix accuracy defects; re-run", "T28": "Keyword marking (optional)",
    "T29": "Report draft (e) so far", "T30": "Change review + impact",
    "T31": "Change decision; v1.1 if approved", "T32": "Hardening + access tests",
    "T33": "UI polish & accessibility", "T34": "Change window 1: build",
    "T35": "Change window 2: verify", "T36": "System test; fix critical",
    "T37": "Hypothetical change analysis", "T38": "User guide + README",
    "T39": "Progress update #2", "T40": "UAT script, accounts, sheets",
    "T41": "Final fixes; tag RC", "T42": "Report draft (e) + (f)",
    "T43": "UAT with lecturer + testers", "T44": "Fix UAT defects; tag v1.0",
    "T45": "Acceptance sign-off + handover", "T46": "Planned vs actual spend",
    "T47": "Lessons-learned register", "T48": "Archive index + evidence check",
    "T49": "Assemble final report", "T50": "Proofread; export PDF & files",
    "T51": "Defence preparation", "T52": "Submit; close logs",
}


def fmt(x):
    return f"{x:g}"


# ---------------------------------------------------------------- read PLAN.md
def read_tasks():
    rows = {}
    pat = re.compile(r"^\|[^|]*\|[^|]*\| (T\d\d) \| ([^|]+?) \| ([^|]+?) \| ([\d.]+) \| ([^|]+?) \| ([^|]+?) \| ([^|]*?) \| ([^|]*?) \|")
    for line in (ROOT / "PLAN.md").read_text().splitlines():
        m = pat.match(line)
        if not m:
            continue
        tid, phase, name, hrs, owner, deps, cp, ms = (g.strip() for g in m.groups())
        rows[tid] = dict(id=tid, phase=phase, name=name, d=float(hrs), owner=owner,
                         preds=[] if deps == "-" else deps.replace(" ", "").split(","),
                         plan_cp="Yes" in cp, ms=ms.replace("*", ""))
    assert len(rows) == 52, f"expected 52 tasks in PLAN.md, found {len(rows)}"
    wbs = {}
    for line in (ROOT / "PLAN.md").read_text().splitlines():
        m = re.match(r"\s*[│├└─ ]+(\d\.\d) .*\((.+)\)\s*$", line)
        if m:
            for a, b in re.findall(r"T(\d\d)(?:–T(\d\d))?", m.group(2)):
                for n in range(int(a), int(b or a) + 1):
                    wbs[f"T{n:02d}"] = m.group(1)
    for t in rows.values():
        t["wbs"] = wbs.get(t["id"], "1.5" if t["id"] in ("T26", "T39") else "")
    return rows


# ---------------------------------------------------------------- critical path method
def cpm(T):
    order = list(T)  # PLAN.md lists every task after its predecessors
    succ = {t: [s for s in order if t in T[s]["preds"]] for t in order}
    for t in order:
        v = T[t]
        v["es"] = max((T[p]["ef"] for p in v["preds"]), default=0.0)
        v["ef"] = v["es"] + v["d"]
    end = max(v["ef"] for v in T.values())
    for t in reversed(order):
        v = T[t]
        v["lf"] = min((T[s]["ls"] for s in succ[t]), default=end)
        v["ls"] = v["lf"] - v["d"]
    for t in order:
        v = T[t]
        v["tf"] = v["ls"] - v["es"]
        v["ff"] = min((T[s]["es"] for s in succ[t]), default=end) - v["ef"]
        v["crit"] = abs(v["tf"]) < 1e-9
        v["succ"] = succ[t]
    return end


# ---------------------------------------------------------------- layout (top to bottom, portrait)
NW, NH = 196, 112          # node box
LG, RG = 52, 50            # gap between lanes (columns) / between ranks (rows)
PAD_L, PAD_T = 64, 190     # sheet padding; header sits above PAD_T
PM_PHASES = ("INIT", "PLAN", "CLOSE", "M&C", "CHANGE")


def layout(T):
    """rank = vertical level (one per step along the longest chain); lane = column, critical path in lane 0."""
    order = list(T)
    rank = {"START": 0}
    for t in order:  # longest-path rank (ASAP)
        rank[t] = 1 + max((rank[p] for p in T[t]["preds"]), default=0)
    # pull non-critical tasks that feed later work down (ALAP), so their links stay short
    for t in reversed(order):
        v = T[t]
        if not v["crit"] and v["succ"]:
            rank[t] = min(rank[s] for s in v["succ"]) - 1
    rank["FINISH"] = 1 + max(rank[t] for t in order)

    lane = {"START": 0, "FINISH": 0}
    taken = {(rank["START"], 0), (rank["FINISH"], 0)}
    for t in order:
        if T[t]["crit"]:
            lane[t] = 0
            taken.add((rank[t], 0))
    for t in sorted((t for t in order if not T[t]["crit"]), key=lambda t: (rank[t], t)):
        near = [lane[p] for p in T[t]["preds"] if p in lane and not T[p]["crit"]]
        # project-management work to the left of the critical path, product work to the right
        want = near[0] if near else (-1 if T[t]["phase"] in PM_PHASES else 1)
        for l in sorted(range(-5, 6), key=lambda l: (abs(l - want), (l > 0) == (want < 0))):
            if l != 0 and (rank[t], l) not in taken:
                lane[t] = l
                taken.add((rank[t], l))
                break
    return rank, lane


# ---------------------------------------------------------------- drawing
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def wrap(text, n=27):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > n:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    lines.append(cur)
    return lines[:2]


def task_box(a, t, v, x, yy, legend=False):
    c3 = NW / 3
    cls = ["node"]
    if v.get("crit"):
        cls.append("crit")
    if t in RESERVE:
        cls.append("reserve")
    if t in DROPPED:
        cls.append("dropped")
    a(f'<g class="{" ".join(cls)}">')
    a(f'<rect x="{x}" y="{yy}" width="{NW}" height="{NH}" rx="4" class="box"/>')
    for yl in (yy + 24, yy + NH - 24):
        a(f'<line x1="{x}" x2="{x + NW}" y1="{yl}" y2="{yl}" class="grid"/>')
    for i in (1, 2):
        a(f'<line x1="{x + c3 * i}" x2="{x + c3 * i}" y1="{yy}" y2="{yy + 24}" class="grid"/>')
        a(f'<line x1="{x + c3 * i}" x2="{x + c3 * i}" y1="{yy + NH - 24}" y2="{yy + NH}" class="grid"/>')
    top = ("ES", "Dur", "EF") if legend else (fmt(v["es"]), fmt(v["d"]), fmt(v["ef"]))
    bot = ("LS", "TF", "LF") if legend else (fmt(v["ls"]), fmt(v["tf"]), fmt(v["lf"]))
    for i, val in enumerate(top):
        a(f'<text x="{x + c3 * i + c3 / 2}" y="{yy + 17}" class="num{" dur" if i == 1 else ""}">{val}</text>')
    for i, val in enumerate(bot):
        a(f'<text x="{x + c3 * i + c3 / 2}" y="{yy + NH - 7}" class="num{" tf" if i == 1 else ""}">{val}</text>')
    a(f'<text x="{x + 8}" y="{yy + 44}" class="tid">{"ID" if legend else t}</text>')
    a(f'<text x="{x + 44}" y="{yy + 44}" class="wbs">{"WBS · owner" if legend else "WBS " + v["wbs"] + " · " + esc(v["owner"].split(";")[0])}</text>')
    tag = "" if legend else v["ms"]
    if tag:
        a(f'<rect x="{x + NW - 34}" y="{yy + 31}" width="28" height="17" rx="8" class="mstag"/>'
          f'<text x="{x + NW - 20}" y="{yy + 44}" class="ms">{tag}</text>')
    for i, ln in enumerate(["Task (short name)"] if legend else wrap(SHORT[t])):
        a(f'<text x="{x + 8}" y="{yy + 62 + i * 15}" class="tname">{esc(ln)}</text>')
    a(f'<text x="{x + NW - 6}" y="{yy + NH - 30}" class="ff">{"FF" if legend else "FF " + fmt(v["ff"])}</text>')
    note = "" if legend else (DROPPED.get(t) or DATE_FIXED.get(t) or ("management reserve" if t in RESERVE else ""))
    if note:  # second line of the name area (every noted task has a one-line short name)
        a(f'<text x="{x + 8}" y="{yy + 79}" class="note side">{note}</text>')
    a("</g>")


def draw(T, end, header_h):
    rank, lane = layout(T)
    lmin, lmax = min(lane.values()), max(lane.values())
    W = PAD_L * 2 + (lmax - lmin + 1) * (NW + LG) - LG + 40
    y0 = PAD_T + header_h
    occupied = {(rank[k], lane[k]) for k in rank}

    def xy(k):
        return PAD_L + (lane[k] - lmin) * (NW + LG), y0 + rank[k] * (NH + RG)

    out = []
    a = out.append

    def crit_edge(s, t):
        cs = s == "START" or T[s]["crit"]
        ct = t == "FINISH" or T[t]["crit"]
        ef = T[s]["ef"] if s in T else 0
        es = T[t]["es"] if t in T else end
        return cs and ct and abs(es - ef) < 1e-9

    def route(s, t):
        (x1, y1), (x2, y2) = xy(s), xy(t)
        sx, sy, tx, ty = x1 + NW / 2, y1 + NH, x2 + NW / 2, y2
        r1, r2, l1, l2 = rank[s], rank[t], lane[s], lane[t]
        free = lambda l: all((r, l) not in occupied for r in range(r1 + 1, r2))
        nudge = 0 if l1 == l2 else (5 if l2 > l1 else -5)
        gy1, gy2 = sy + RG / 2 + nudge, ty - RG / 2 + nudge
        if l1 == l2 and free(l1):
            return [(sx, sy), (tx, ty)]
        if free(l2):
            return [(sx, sy), (sx, gy1), (tx, gy1), (tx, ty)]
        if free(l1):
            return [(sx, sy), (sx, gy2), (tx, gy2), (tx, ty)]
        gx = x2 - LG / 2 if l1 < l2 else x2 + NW + LG / 2
        if l1 == l2:
            gx = x2 + NW + LG / 2 if l1 >= 0 else x2 - LG / 2
        return [(sx, sy), (sx, gy1), (gx, gy1), (gx, gy2), (tx, gy2), (tx, ty)]

    edges = [("START", t) for t in T if not T[t]["preds"]]
    edges += [(p, t) for t in T for p in T[t]["preds"]]
    paths, circles, to_finish = [], [], []
    for s, t in edges:
        cls = "link crit" if crit_edge(s, t) else "link"
        if DROPPED.get(t) or DROPPED.get(s):
            cls += " dropped"
        paths.append((cls, route(s, t)))
    for t in T:  # end tasks: direct link if next to Finish, else an "F" connector just below the box
        if T[t]["succ"]:
            continue
        if rank[t] == rank["FINISH"] - 1 or T[t]["crit"]:
            paths.append(("link crit" if crit_edge(t, "FINISH") else "link", route(t, "FINISH")))
        else:
            x, yy = xy(t)
            cx, cy = x + NW / 2, yy + NH + 12
            paths.append(("link", [(cx, yy + NH), (cx, cy - 8)]))
            circles.append((cx, cy, "F"))
            to_finish.append(t)
    fx, fy = xy("FINISH")
    if to_finish:
        cx, cy = fx + 10, fy - 22
        circles.append((cx, cy, "F"))
        paths.append(("link", [(cx, cy + 11), (cx, fy + NH / 2), (fx + 38, fy + NH / 2)]))

    for cls, pts in sorted(paths, key=lambda p: "crit" in p[0]):
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        a(f'<path d="{d}" class="{cls}" marker-end="url(#{"ac" if "crit" in cls else "an"})"/>')
    for cx, cy, L in circles:
        a(f'<circle cx="{cx}" cy="{cy}" r="8" class="conn"/><text x="{cx}" y="{cy + 3.5}" class="connl tiny">{L}</text>')

    for k, label, sub in (("START", "Start", "Thu 12 Nov"), ("FINISH", "Finish", f"{fmt(end)} h")):
        x, yy = xy(k)
        a(f'<g class="node terminal"><rect x="{x + 38}" y="{yy + 16}" width="{NW - 76}" height="{NH - 32}" rx="40"/>'
          f'<text x="{x + NW / 2}" y="{yy + NH / 2 + 2}" class="tname big">{label}</text>'
          f'<text x="{x + NW / 2}" y="{yy + NH / 2 + 24}" class="tsub">{sub}</text></g>')
    for t, v in T.items():
        task_box(a, t, v, *xy(t))

    # lane captions above the first rank
    cap_y = y0 - 18
    xl = PAD_L + (0 - lmin) * (NW + LG)
    a(f'<text x="{xl + NW / 2}" y="{cap_y}" class="lane crit">critical path</text>')
    if lmin < 0:
        a(f'<text x="{PAD_L + ((-1 - lmin) * (NW + LG)) + NW / 2}" y="{cap_y}" class="lane">← project-management work</text>')
    if lmax > 0:
        a(f'<text x="{xl + NW + LG + NW / 2}" y="{cap_y}" class="lane">product work →</text>')
    H = y0 + (rank["FINISH"] + 1) * (NH + RG) + 30
    return W, H, "\n".join(out)


def header(T, end, W):
    """Title, notes and legend at the top of the sheet; returns (svg, height below PAD_T)."""
    cp = [t for t in T if T[t]["crit"]]
    out = []
    a = out.append
    x = PAD_L
    a(f'<text x="{x}" y="64" class="title">script\'d — project network diagram</text>')
    a(f'<text x="{x}" y="96" class="subtitle">Activity on node · logic and estimates from baseline v1.0 (PLAN.md section 4, frozen 14 Nov 2026) · '
      f'T28 dropped by the recovery plan (D-13) · drawn 16 Nov 2026</text>')
    a(f'<text x="{x}" y="120" class="subtitle">Critical path {fmt(end)} h (effort baseline 97.5 h, because one person does every task):</text>')
    half = len(cp) // 2
    a(f'<text x="{x}" y="144" class="subtitle strong">{" → ".join(cp[:half])} →</text>')
    a(f'<text x="{x}" y="166" class="subtitle strong">{" → ".join(cp[half:])}</text>')
    # legend
    ly = PAD_T + 10
    a(f'<text x="{x}" y="{ly}" class="lhead">How to read a box</text>')
    task_box(a, "", {}, x, ly + 14, legend=True)
    tx = x + NW + 30
    lines = [
        "ES / EF = earliest start / earliest finish",
        "LS / LF = latest start / latest finish",
        "Dur = estimate in hours (PLAN.md section 4)",
        "TF = total float = LS − ES: slip allowed without moving the finish",
        "FF = free float = earliest ES of successors − EF: slip that delays no other task",
        "Values are effort hours from the start; finish-to-start links, no lags.",
    ]
    for i, s in enumerate(lines):
        a(f'<text x="{tx}" y="{ly + 28 + i * 20}" class="ltext">{esc(s)}</text>')
    kx = tx + 560
    keys = [("crit", "Critical task (TF = 0) and critical link"), ("", "Task with float"),
            ("reserve", "Management reserve (T34–T35)"), ("dropped", "Dropped (D-13)")]
    for i, (c, s) in enumerate(keys):
        a(f'<g class="node {c}"><rect x="{kx}" y="{ly + 14 + i * 26}" width="34" height="18" rx="3" class="box"/></g>'
          f'<text x="{kx + 46}" y="{ly + 28 + i * 26}" class="ltext">{s}</text>')
    a(f'<circle cx="{kx + 17}" cy="{ly + 14 + 4 * 26 + 9}" r="11" class="conn"/>'
      f'<text x="{kx + 17}" y="{ly + 14 + 4 * 26 + 13.5}" class="connl">F</text>'
      f'<text x="{kx + 46}" y="{ly + 28 + 4 * 26}" class="ltext">Links to Finish</text>')
    a(f'<line x1="{x}" x2="{W - PAD_L}" y1="{ly + NH + 44}" y2="{ly + NH + 44}" class="bandrule"/>')
    return "\n".join(out), NH + 110


CSS = """
:root { --paper:#FBFAF6; --ink:#1B2A4A; --ink-soft:#4A5A7A; --pencil:#8A8F99; --rule:#BFD1E6; --red:#C0392B; --desk:#E8E3D8; }
html,body { margin:0; background:var(--desk); }
body { padding:24px; }
svg { display:block; background:var(--paper); box-shadow:0 1px 2px rgba(0,0,0,.08),0 8px 24px rgba(27,42,74,.12); }
text { font-family:"Lora",Georgia,serif; fill:var(--ink); }
.title { font-family:"Caveat",cursive; font-size:44px; font-weight:700; }
.subtitle { font-size:15px; fill:var(--ink-soft); }
.band { font-family:"Caveat",cursive; font-size:24px; font-weight:700; fill:var(--ink-soft); }
.bandrule { stroke:var(--rule); stroke-width:1.5; }
.box { fill:#fff; stroke:var(--ink); stroke-width:1.3; }
.grid { stroke:var(--ink); stroke-width:.8; opacity:.55; }
.node.crit .box { stroke:var(--red); stroke-width:2.6; fill:#FFF8F6; }
.node.crit .grid { stroke:var(--red); opacity:.6; }
.node.reserve .box { stroke-dasharray:6 3; fill:#F3F6FB; }
.node.dropped .box { stroke-dasharray:3 3; stroke:var(--pencil); fill:#F2F1EC; }
.node.dropped text { fill:var(--pencil); }
.num { font-size:13px; text-anchor:middle; font-variant-numeric:tabular-nums; }
.num.dur { font-weight:600; }
.num.tf { font-weight:600; }
.node.crit .num.tf { fill:var(--red); }
.tid { font-size:15px; font-weight:600; }
.node.crit .tid { fill:var(--red); }
.wbs { font-size:10.5px; fill:var(--ink-soft); }
.tname { font-size:12px; }
.tname.big { font-family:"Caveat",cursive; font-size:28px; font-weight:700; text-anchor:middle; }
.tsub { font-size:11px; text-anchor:middle; fill:var(--ink-soft); }
.ff { font-size:10.5px; text-anchor:end; fill:var(--ink-soft); }
.ms { font-size:10.5px; font-weight:600; text-anchor:middle; fill:#fff; }
.mstag { fill:var(--ink); }
.note { font-family:"Caveat",cursive; font-size:17px; text-anchor:middle; fill:var(--ink-soft); }
.note.side { text-anchor:start; font-size:16px; }
.connl.tiny { font-size:10px; }
.lane { font-family:"Caveat",cursive; font-size:20px; font-weight:700; text-anchor:middle; fill:var(--ink-soft); }
.lane.crit { fill:var(--red); }
.subtitle.strong { fill:var(--ink); }
.node.dropped .note { fill:var(--red); }
.node.terminal rect { fill:var(--ink); stroke:none; }
.node.terminal text { fill:#fff; }
.link { fill:none; stroke:var(--ink-soft); stroke-width:1.2; opacity:.75; }
.link.crit { stroke:var(--red); stroke-width:2.4; opacity:1; }
.link.dropped { stroke-dasharray:3 3; }
.conn { fill:#fff; stroke:var(--ink-soft); stroke-width:1.4; }
.conn.crit { stroke:var(--red); stroke-width:2.2; }
.connl { font-size:13px; font-weight:600; text-anchor:middle; }
.connl.small { font-size:12px; }
.lhead { font-family:"Caveat",cursive; font-size:24px; font-weight:700; }
.ltext { font-size:13px; }
.legendbox { fill:#fff; }
"""


def main():
    T = read_tasks()
    end = cpm(T)
    _, lane = layout(T)
    W = PAD_L * 2 + (max(lane.values()) - min(lane.values()) + 1) * (NW + LG) - LG + 40
    head, head_h = header(T, end, W)
    W, H, body = draw(T, end, head_h)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           '<defs>'
           '<marker id="an" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
           '<path d="M0,0 L10,5 L0,10 z" fill="#4A5A7A"/></marker>'
           '<marker id="ac" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
           '<path d="M0,0 L10,5 L0,10 z" fill="#C0392B"/></marker></defs>'
           f'{head}{body}</svg>')
    html = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>script'd network diagram</title>"
            "<link href='https://fonts.googleapis.com/css2?family=Caveat:wght@400;700&family=Lora:wght@400;600&display=swap' rel='stylesheet'>"
            f"<style>{CSS}@page {{ size:{W}px {H}px; margin:0; }} @media print {{ body {{ padding:0; }} svg {{ box-shadow:none; }} }}</style></head><body>{svg}</body></html>")
    (OUT / "network.html").write_text(html)
    (OUT / "size.txt").write_text(f"{W + 48} {H + 48}\n")

    cp = [t for t in T if T[t]["crit"]]
    print(f"Sheet {W} x {H} px; lanes {min(lane.values())}..{max(lane.values())}")
    print(f"Project length (critical path): {fmt(end)} h")
    print("Critical path:", " → ".join(cp))
    diff = [(t, T[t]["plan_cp"], T[t]["tf"]) for t in T if T[t]["plan_cp"] != T[t]["crit"]]
    if diff:
        print("\nCP column in PLAN.md disagrees with CPM float:")
        for t, p, tf in diff:
            print(f"  {t}: PLAN CP={'Yes' if p else '-'}, computed TF={fmt(tf)} h")
    (OUT / "cpm-table.md").write_text(cpm_markdown(T, end, cp, diff))


def cpm_markdown(T, end, cp, diff):
    L = ["# script'd: CPM table (generated by `docs/network/build.py`; do not edit by hand)", "",
         "Source: PLAN.md section 4 (baseline v1.0). Units: effort hours from the project start; finish-to-start links, no lags.",
         "TF = LS − ES (total float). FF = earliest ES of successors − EF (free float).", "",
         "| ID | Task | WBS | Dur | Predecessors | ES | EF | LS | LF | TF | FF | Critical |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t, v in T.items():
        note = " (dropped, D-13)" if t in DROPPED else " (reserve)" if t in RESERVE else ""
        L.append(f"| {t} | {SHORT[t]}{note} | {v['wbs']} | {fmt(v['d'])} | {', '.join(v['preds']) or 'Start'} | "
                 f"{fmt(v['es'])} | {fmt(v['ef'])} | {fmt(v['ls'])} | {fmt(v['lf'])} | {fmt(v['tf'])} | {fmt(v['ff'])} | "
                 f"{'**Yes**' if v['crit'] else '-'} |")
    L += ["", f"**Critical path ({fmt(end)} h):** {' → '.join(cp)}", ""]
    if diff:
        L += ["**Where the CP column in PLAN.md differs from the computed float:**", ""]
        for t, p, tf in diff:
            L.append(f"- {t}: PLAN marks CP {'Yes' if p else '-'}; computed TF = {fmt(tf)} h")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
