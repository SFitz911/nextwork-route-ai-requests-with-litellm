#!/usr/bin/env python3
"""Budget guardrail check: make a key that may only use `big` with a budget of a fraction of a cent, keep calling until
the gateway says no, then delete the key. Needs LITELLM_BASE_URL and LITELLM_MASTER_KEY. The key exists only in memory."""
import json
import os
import time
import urllib.error
import urllib.request

BASE, ADMIN = os.environ["LITELLM_BASE_URL"].rstrip("/"), os.environ["LITELLM_MASTER_KEY"]
LIMIT = float(os.environ.get("BUDGET", "0.0008"))
QUESTION = "List the trade-offs of caching API responses at the edge, one line each."


def post(path, body, key=ADMIN):
    req = urllib.request.Request(BASE + path, json.dumps(body).encode(),
                                 {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=240) as resp:
            return resp.status, json.load(resp), resp.headers.get("x-litellm-response-cost")
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read() or b"{}"), None


_, made, _ = post("/key/generate", {"key_alias": "capped-key", "models": ["big"], "max_budget": LIMIT})
capped = made["key"]
print(f"capped-key: only 'big', max_budget ${LIMIT}")
try:
    for n in range(1, 40):
        status, body, cost = post("/v1/chat/completions", {"model": "big", "messages": [{"role": "user", "content": QUESTION}]}, capped)
        if status != 200:
            err = body.get("error", body)
            print(f"call {n}: HTTP {status} refused, type={err.get('type')}: {str(err.get('message'))[:200]}")
            break
        print(f"call {n}: HTTP 200, {body['usage']['completion_tokens']} tokens out, cost ${float(cost or 0):.6f}")
        time.sleep(1.5)    # spend is recorded asynchronously, so give the counter a moment
    else:
        print("never refused: the guardrail did not trigger")
finally:
    status, _, _ = post("/key/delete", {"keys": [capped]})
    print(f"capped-key deleted (HTTP {status})")
