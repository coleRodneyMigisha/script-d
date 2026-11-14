#!/usr/bin/env python3
"""Trello board for the script'd WBS: one card per work package, a checklist of its tasks, milestone cards.

Credentials are read from ~/.config/trello.env (TRELLO_KEY, TRELLO_TOKEN); nothing secret is stored in the repo.
The board id is kept in tools/trello-board.json after creation.

Usage (run from the repo root, with the virtualenv that has openpyxl):
    python3 tools/trello_board.py create          # build the board from PLAN.md + script-d_Schedule.xlsx
    python3 tools/trello_board.py tick T11 T12    # mark checklist items complete
    python3 tools/trello_board.py move 2.2 "In progress"   # move a work-package card to a list
"""
import datetime
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "tools" / "trello-board.json"
WORKSPACE = "SPM Project: Script'd"
BOARD_NAME = "script'd: SYE3104 project (WBS)"
LISTS = ["Backlog", "This week", "In progress", "Done", "Dropped / reserve", "Milestones"]
TZ = "+03:00"

cfg = dict(l.strip().split("=", 1) for l in open(os.path.expanduser("~/.config/trello.env")) if "=" in l)
AUTH = {"key": cfg["TRELLO_KEY"], "token": cfg["TRELLO_TOKEN"]}


def api(method, path, **params):
    q = urllib.parse.urlencode({**AUTH, **params})
    req = urllib.request.Request(f"https://api.trello.com/1{path}?{q}", method=method)
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read() or "null")


def due(d):
    return f"{d.date().isoformat()}T18:00:00{TZ}"


def read_plan():
    text = (ROOT / "PLAN.md").read_text()
    names = {m[1]: m[2].strip() for m in re.finditer(r"[├└]── (\d\.\d) (.+?)\s{2,}\(", text)}
    dic = {}
    for m in re.finditer(r"^\| (\d\.\d) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", text, re.M):
        dic[m[1]] = {"short": m[2].strip(), "accept": m[3].strip(), "est": m[4].strip()}
    ms = []
    sec = text[text.index("## 5. Milestones"):text.index("## 6.")]
    for m in re.finditer(r"^\| (M\d) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", sec, re.M):
        ms.append({"id": m[1], "name": m[2].strip(), "base": m[3].strip(), "exit": m[4].strip(), "fc": m[5].strip()})
    return names, dic, ms


def read_tasks():
    ws = openpyxl.load_workbook(ROOT / "deliverables" / "script-d_Schedule.xlsx")["Schedule"]
    tasks = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[0] or not str(r[0]).startswith("T") or not r[5]:
            continue
        tasks.append({"id": r[0], "wbs": str(r[1]), "name": r[3], "h": r[7], "date": r[17] or r[5],
                      "cp": r[10] == "Y", "done": (r[12] or 0) >= 1, "note": r[18] or ""})
    return tasks


DONE_IDS = {f"T{i:02d}" for i in range(1, 11)}          # status on 14 Nov 2026
PLACE = {"1.1": "Done", "1.2": "Done", "1.3": "In progress", "1.4": "In progress", "1.5": "In progress",
         "2.1": "In progress", "2.8": "Backlog", "3.2": "Dropped / reserve"}
DROPPED = {"T28", "T34", "T35"}


def create():
    if STATE.exists():
        sys.exit(f"Board already created: {json.loads(STATE.read_text())['url']}")
    names, dic, ms = read_plan()
    tasks = read_tasks()
    org = next(o for o in api("GET", "/members/me/organizations", fields="displayName") if o["displayName"] == WORKSPACE)
    board = api("POST", "/boards", name=BOARD_NAME, idOrganization=org["id"], defaultLists="false",
                defaultLabels="false", prefs_permissionLevel="org",
                desc="Work breakdown structure of the script'd project (SYE3104). One card per work package; "
                     "the checklist holds its tasks with due dates (recovery plan D-13, Mon–Sat calendar D-14). "
                     "Source: PLAN.md section 3 and deliverables/script-d_Schedule.xlsx.")
    lists = {}
    for pos, n in enumerate(LISTS):
        lists[n] = api("POST", "/lists", name=n, idBoard=board["id"], pos=str((pos + 1) * 1000))["id"]
    labels = {n: api("POST", "/labels", name=n, color=c, idBoard=board["id"])["id"] for n, c in
              [("Project management", "blue"), ("Application", "green"), ("Change management", "orange"),
               ("Critical path", "red"), ("Milestone", "purple")]}
    branch = {"1": "Project management", "2": "Application", "3": "Change management"}
    for code in sorted(dic):
        own = [t for t in tasks if t["wbs"] == code]
        open_dates = [t["date"] for t in own if not t["done"] and t["id"] not in DROPPED]
        place = PLACE.get(code) or ("This week" if open_dates and min(open_dates) <= datetime.datetime(2026, 11, 21)
                                    else "Backlog")
        lab = [labels[branch[code[0]]]] + ([labels["Critical path"]] if any(t["cp"] for t in own) else [])
        desc = (f"**WBS {code}: {names.get(code, dic[code]['short'])}**\n\n"
                f"**Done when:** {dic[code]['accept']}\n\n**Estimate:** {dic[code]['est']} h\n\n"
                f"Tasks are in the checklist (★ = critical path). Dates follow the recovery plan (PLAN.md section 4.3).")
        extra = {"due": due(max(t["date"] for t in own))} if own else {}
        card = api("POST", "/cards", idList=lists[place], name=f"{code} {dic[code]['short']}", desc=desc,
                   idLabels=",".join(lab), pos="bottom", **extra)
        if code in ("1.1", "1.2"):
            api("PUT", f"/cards/{card['id']}", dueComplete="true")
        cl = api("POST", "/checklists", idCard=card["id"], name="Tasks")
        for t in sorted(own, key=lambda t: (t["date"], t["id"])):
            label = f"{t['id']} {t['name']} ({t['h']:g} h)" + (" ★" if t["cp"] else "")
            if t["id"] in DROPPED:
                label = f"DROPPED (D-13): {label}"
            api("POST", f"/checklists/{cl['id']}/checkItems", name=label, due=due(t["date"]),
                checked="true" if (t["id"] in DONE_IDS or t["done"]) else "false")
        if code in ("1.4", "1.5"):
            api("POST", f"/checklists/{cl['id']}/checkItems",
                name="Daily, Mon–Sat: risk review (start of day), status + issue log and evidence (end of day)")
    for m in ms:
        fc = re.search(r"(\w{3} \d+ Nov)", m["fc"])
        d = datetime.datetime.strptime(fc[1] + " 2026", "%a %d %b %Y")
        card = api("POST", "/cards", idList=lists["Milestones"], name=f"{m['id']} {m['name']}",
                   desc=f"**Exit criteria:** {m['exit']}\n\n**Baseline date:** {m['base']}\n\n**Actual / forecast:** {m['fc']}",
                   idLabels=labels["Milestone"], due=due(d), pos="bottom")
        if m["fc"].startswith("**Actual") and m["id"] == "M0":
            api("PUT", f"/cards/{card['id']}", dueComplete="true")
    STATE.write_text(json.dumps({"id": board["id"], "url": board["url"], "lists": lists}, indent=2) + "\n")
    print(board["url"])


def board_state():
    return json.loads(STATE.read_text())


def tick(ids):
    b = board_state()
    for cl in api("GET", f"/boards/{b['id']}/checklists"):
        for it in cl["checkItems"]:
            m = re.match(r"(?:DROPPED \(D-13\): )?(T\d\d)\b", it["name"])
            tid = m[1] if m else None
            if tid in ids and it["state"] != "complete":
                api("PUT", f"/cards/{cl['idCard']}/checkItem/{it['id']}", state="complete")
                print("ticked", tid)


def move(code, list_name):
    b = board_state()
    card = next(c for c in api("GET", f"/boards/{b['id']}/cards", fields="name") if c["name"].startswith(code + " "))
    api("PUT", f"/cards/{card['id']}", idList=b["lists"][list_name], pos="bottom")
    if list_name == "Done":
        api("PUT", f"/cards/{card['id']}", dueComplete="true")
    print("moved", card["name"], "->", list_name)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "create":
        create()
    elif cmd == "tick":
        tick(set(sys.argv[2:]))
    elif cmd == "move":
        move(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
