#!/usr/bin/env python3
"""Put the three benchmark runs side by side, then add what the gateway itself recorded for bench-key:
the routing decision (tier, cause, signals) and the spend for each request, including classifier calls.
Needs LITELLM_BASE_URL and LITELLM_MASTER_KEY (admin read). Prints Markdown."""
import csv
import json
import os
import urllib.request

BASE, ADMIN = os.environ["LITELLM_BASE_URL"].rstrip("/"), os.environ["LITELLM_MASTER_KEY"]
MODES = [m for m in ("fixed", "rules", "model") if os.path.exists(f"docs/bench-{m}.csv")]


def admin_get(path):
    req = urllib.request.Request(BASE + path, headers={"Authorization": f"Bearer {ADMIN}"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


runs = {m: list(csv.DictReader(open(f"docs/bench-{m}.csv"))) for m in MODES}
print("## Who answered each prompt\n")
print("| prompt | deserves | " + " | ".join(f"{m}: model, ms" for m in MODES) + " |")
print("|---|---|" + "---|" * len(MODES))
for i, row in enumerate(runs[MODES[0]]):
    cells = [f"{runs[m][i]['answered_by'].split('/')[-1]}{'' if runs[m][i]['right_size'] == 'True' else ' ✗'}, {runs[m][i]['ms']}" for m in MODES]
    print(f"| {row['prompt']} | {row['deserves']} | " + " | ".join(cells) + " |")
print("\n| run | right-sized | total ms | answer spend $ | classifier spend $ |\n|---|---|---|---|---|")
for m in MODES:
    rs = runs[m]
    print(f"| {m} | {sum(r['right_size'] == 'True' for r in rs)}/{len(rs)} | {sum(int(r['ms']) for r in rs)} | "
          f"{sum(float(r['cost'] or 0) for r in rs):.6f} | {sum(float(r['classifier_cost'] or 0) for r in rs):.6f} |")

logs = admin_get("/spend/logs?summarize=false")
logs = logs if isinstance(logs, list) else logs.get("data", [])
mine = sorted((l for l in logs if (l.get("metadata") or {}).get("user_api_key_alias") == "bench-key"), key=lambda l: l["startTime"])
print("\n## What the gateway logged for bench-key (from /spend/logs, the data behind the Admin UI's Logs page)\n")
print("| time (UTC) | asked for | served by | tier | cause | signals | spend $ |\n|---|---|---|---|---|---|---|")
for l in mine:
    d = (l.get("metadata") or {}).get("routing_decision") or {}
    print(f"| {l['startTime'][11:19]} | {l.get('model_group')} | {l.get('model')} | {d.get('tier', '')} | {d.get('cause', '')} | "
          f"{', '.join(d.get('signals') or [])[:70]} | {float(l.get('spend') or 0):.7f} |")
keys = admin_get("/key/list?return_full_object=true").get("keys", [])
for k in keys:
    if k.get("key_alias") == "bench-key":
        print(f"\nbench-key has spent ${k['spend']:.6f} of its ${k['max_budget']} budget.")
