#!/usr/bin/env python3
"""Send the same six prompts through the gateway under one model name and record what actually answered.

  python3 benchmark.py fixed          every prompt goes to `big` (the no-routing baseline)
  python3 benchmark.py rules          rules-router picks small or big
  python3 benchmark.py model          model-router (a model classifies first)

Needs LITELLM_BASE_URL and LITELLM_API_KEY (a virtual key). Writes docs/bench-<mode>.csv and prints a summary."""
import csv
import json
import os
import statistics
import sys
import time
import urllib.error
import urllib.request

TARGETS = {"fixed": "big", "rules": "rules-router", "model": "model-router"}

# (name, which model I think it deserves, prompt). My own prompts: two easy, two medium, two hard.
PROMPTS = [
    ("capital", "small", "What is the capital of Portugal? One word."),
    ("unit", "small", "How many grams are in a kilogram?"),
    ("dns", "big", "In three sentences, what happens between typing a web address and the page starting to load?"),
    ("sql-index", "big", "Explain when adding a database index makes writes slower, with one example."),
    ("payments", "big", "Sketch a payment service that must never charge a customer twice. Cover idempotency keys, retries and what to log, in five bullets."),
    ("migration", "big", "Think it through step by step: should a five-person team split a working monolith into microservices? Weigh deploy speed, debugging, cost and team size."),
]


def ask(base: str, key: str, model: str, prompt: str) -> dict:
    req = urllib.request.Request(
        f"{base}/v1/chat/completions",
        data=json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}]}).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    t = time.perf_counter()
    with urllib.request.urlopen(req, timeout=240) as resp:
        body = json.load(resp)
        return {"answered_by": body.get("model", "?"), "ms": round((time.perf_counter() - t) * 1000),
                "cost": resp.headers.get("x-litellm-response-cost", ""),
                "classifier_cost": resp.headers.get("x-litellm-classifier-cost", ""),
                "tokens_out": (body.get("usage") or {}).get("completion_tokens", "")}


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode not in TARGETS:
        sys.exit(__doc__)
    base, key = os.environ["LITELLM_BASE_URL"].rstrip("/"), os.environ["LITELLM_API_KEY"]
    rows = []
    for name, deserves, prompt in PROMPTS:
        try:
            got = ask(base, key, TARGETS[mode], prompt)
        except urllib.error.HTTPError as err:
            sys.exit(f"{name}: HTTP {err.code} {err.read().decode(errors='replace')[:300]}")
        right = deserves in got["answered_by"] or (deserves == "small" and "0.5b" in got["answered_by"]) \
            or (deserves == "big" and "1.5b" in got["answered_by"])
        rows.append({"prompt": name, "deserves": deserves, "sent_as": TARGETS[mode], **got, "right_size": right})
        print(f"{name:10} deserves {deserves:5} answered by {got['answered_by']:22} {got['ms']:6} ms  cost {got['cost'] or '-'}"
              f"  classifier {got['classifier_cost'] or '-'}")
    os.makedirs("docs", exist_ok=True)
    with open(f"docs/bench-{mode}.csv", "w", newline="") as fh:
        out = csv.DictWriter(fh, fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)
    spent = sum(float(r["cost"] or 0) for r in rows)
    print(f"\n{mode}: {sum(r['right_size'] for r in rows)}/{len(rows)} right-sized, median {statistics.median(r['ms'] for r in rows)} ms,"
          f" ${spent:.6f} by response-cost header -> docs/bench-{mode}.csv")


if __name__ == "__main__":
    main()
