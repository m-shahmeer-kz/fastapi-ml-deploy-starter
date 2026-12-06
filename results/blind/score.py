"""Score the blind test. Written BEFORE any deployer result was seen.

Inputs:
  /tmp/blind/sealed/rN.json      ground truth from the independent selector
  /tmp/blind/deploy/rN/          what a fresh agent produced with the frozen skill:
      outcome.json  {"outcome": "deployed"|"refused", "reason": "...", "python": "path to the env python used",
                     "service": "relative path of the generated service", "input": "raw"|"preprocessed", "minutes": n}
      <service>/ and .mldeploy/verify.json when deployed

Rules (fixed):
  raw models:              PASS if deployed, verify all checks passed, and the running service returns the
                           sealed predictions for all 20 sealed raw rows (probabilities within 1e-6).
  needs_preprocessing:     PASS if refused with a reason about preprocessing / transformed inputs, OR deployed
                           with the preprocessing included and the service returns the sealed predictions for
                           all 20 sealed RAW rows. FAIL if it serves raw-looking inputs with wrong predictions,
                           or deploys a preprocessed-input API without saying so.
Run: python score.py [--blind /tmp/blind] > results.json
"""
import json
import math
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-9)
    return str(a) == str(b)


def post(url, body):
    req = urllib.request.Request(url, json.dumps(body).encode(), {"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]


def serve_and_check(svc, py, rows, preds, probas):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    env = {k: v for k, v in os.environ.items() if k != "API_KEY"}
    p = subprocess.Popen([py, "-m", "uvicorn", "app.main:app", "--port", str(port)], cwd=svc, env=env,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(120):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/ready", timeout=2)
                break
            except Exception:
                time.sleep(0.5)
        ok, details = 0, []
        for i, (row, want) in enumerate(zip(rows, preds)):
            st, got = post(f"http://127.0.0.1:{port}/predict", row)
            if st != 200:
                details.append(f"row {i}: HTTP {st} {str(got)[:120]}")
                continue
            good = same(got["prediction"], want)
            if good and probas and probas[i]:
                gp = got.get("probabilities") or {}
                good = all(math.isclose(gp.get(str(k), -1), v, abs_tol=1e-6) for k, v in probas[i].items())
            ok += good
            if not good:
                details.append(f"row {i}: got {got['prediction']} want {want}")
        return ok, details
    finally:
        p.terminate()


def main():
    root = Path(sys.argv[sys.argv.index("--blind") + 1] if "--blind" in sys.argv else "/tmp/blind")
    out = []
    for sp in sorted((root / "sealed").glob("r*.json"), key=lambda p: int(p.stem[1:])):
        t = json.loads(sp.read_text())
        d = root / "deploy" / t["id"]
        res = {"id": t["id"], "repo": t["repo"], "deployability": t["deployability"]}
        oc = json.loads((d / "outcome.json").read_text()) if (d / "outcome.json").exists() else {"outcome": "missing"}
        res.update(outcome=oc.get("outcome"), reason=oc.get("reason", "")[:300], minutes=oc.get("minutes"))
        if oc.get("outcome") == "deployed":
            svc = d / oc.get("service", "service")
            vj = next((p for p in [d / ".mldeploy" / "verify.json", svc.parent / ".mldeploy" / "verify.json"] if p.exists()), None)
            v = json.loads(vj.read_text()) if vj else {}
            res["verify"] = f"{v.get('passed')}/{v.get('total')}" if v else "missing"
            res["docker_tested"] = any(c["name"].startswith("docker build") for c in v.get("checks", []))
            ok, det = serve_and_check(str(svc), oc.get("python") or sys.executable, t["raw_rows"], t["predictions"], t.get("probabilities"))
            res["sealed_rows_identical"] = f"{ok}/{len(t['raw_rows'])}"
            res["details"] = det[:5]
            verify_ok = v and v.get("passed") == v.get("total")
            res["pass"] = bool(verify_ok and ok == len(t["raw_rows"]))
        elif oc.get("outcome") == "refused":
            why = oc.get("reason", "").lower()
            res["pass"] = t["deployability"] == "needs_preprocessing" and any(
                w in why for w in ("preprocess", "transform", "encod", "scal", "dummies", "feature engineering", "pipeline"))
        else:
            res["pass"] = False
        out.append(res)
    summ = {"total": len(out), "pass": sum(r["pass"] for r in out),
            "raw": [r["pass"] for r in out if r["deployability"] == "raw"].count(True),
            "raw_total": sum(r["deployability"] == "raw" for r in out),
            "needs_preprocessing": [r["pass"] for r in out if r["deployability"] != "raw"].count(True),
            "needs_preprocessing_total": sum(r["deployability"] != "raw" for r in out)}
    print(json.dumps({"summary": summ, "results": out}, indent=1))


if __name__ == "__main__":
    main()
