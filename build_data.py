"""Snapshot FPL data for the planner page. Your FPL team ID goes in a file called .team, next to this one. Run with fplagent's venv."""
import json, os, sys, datetime
sys.path.insert(0, os.environ.get("FPLAGENT", os.path.expanduser("~/fplagent")))
from app import fpl_api
MID = int(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".team")).read())
b = fpl_api.bootstrap(force=True)
fx = fpl_api.fixtures(force=True)
nxt = next(e for e in b["events"] if e["is_next"])
G0 = nxt["id"]
teams = [{"id": t["id"], "s": t["short_name"], "n": t["name"]} for t in b["teams"]]
pl = []
for e in b["elements"]:
    if e["status"] == "u" and e["minutes"] == 0:
        continue
    pl.append([e["id"], e["web_name"], e["team"], e["element_type"], e["now_cost"], float(e["form"]),
               float(e["ep_next"] or 0), e["total_points"], e["minutes"], e["status"],
               e["chance_of_playing_next_round"], (e["news"] or "")[:80]])
fix = [[f["event"], f["team_h"], f["team_a"], f["team_h_difficulty"], f["team_a_difficulty"]]
       for f in fx if f["event"] and f["event"] >= G0]
ev = [[e["id"], e["deadline_time"]] for e in b["events"] if e["id"] >= G0]
hist = fpl_api.entry_history(MID, force=True)
picks = fpl_api.entry_picks(MID, G0 - 1, force=True)
tr = fpl_api.get(f"entry/{MID}/transfers/", force=True)
now = {e["id"]: e["now_cost"] for e in b["elements"]}
sell = {}
for p in picks["picks"]:
    pid = p["element"]
    tin = [t for t in tr if t["element_in"] == pid and t["event"] != 14]
    if tin:
        buy = max(tin, key=lambda t: t["event"])["element_in_cost"]
    else:
        h = fpl_api.element_summary(pid)["history"]
        buy = h[0]["value"] if h else now[pid]
    n = now[pid]
    sell[pid] = [buy, n if n <= buy else buy + (n - buy) // 2]
# free transfers from history (FT carry over WC/FH weeks)
chips = {c["event"]: c["name"] for c in hist["chips"]}
ft = 1
for i, r in enumerate(hist["current"]):
    if i == 0: continue
    if chips.get(r["event"]) in ("wildcard", "freehit"):
        continue  # official rule: saved transfers are kept after a WC/FH week, none is added
    ft = min(max(ft - r["event_transfers"], 0) + 1, 5)
ent = fpl_api.entry(MID, force=True)
data = {
    "built": datetime.datetime.now().strftime("%d %b %Y %H:%M"),
    "g0": G0, "teams": teams, "pl": pl, "fix": fix, "ev": ev,
    "me": {"name": ent["name"], "rank": ent["summary_overall_rank"], "pts": ent["summary_overall_points"],
           "bank": picks["entry_history"]["bank"], "ft": ft,
           "squad": [p["element"] for p in picks["picks"]], "sell": sell,
           "chips": [[c["name"], c["event"]] for c in hist["chips"]],
           "hist": [[r["event"], r["points"], r["overall_rank"]] for r in hist["current"]]},
}
s = json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("<", "\\u003c")
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json"), "w").write(s)
print(len(s), "bytes; G0", G0, "ft", ft, "bank", data["me"]["bank"])
