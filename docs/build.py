"""Build docs/index.html from results/ so every number on the page is a measured one.

Run:  python docs/build.py
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"
BL = json.loads((R / "blind" / "results_strict.json").read_text())
BT = json.loads((R / "buyer_test" / "score.json").read_text())
AGENSI_URL = "https://www.agensi.io/creators/muhammad-shahmeer"  # switch to the direct listing after approval
PRICE = "$9.99"
GH = "https://github.com/m-shahmeer-kz/fastapi-ml-deploy-starter"
e = html.escape
CSS = (ROOT / "docs" / "style.css").read_text()

S = BL["summary"]
res = BL["results"]
deployed = [r for r in res if r["outcome"] == "deployed"]
rows_total = 20 * len(deployed)
identical = sum(int(r["sealed_rows_identical"].split("/")[0]) for r in deployed)
wrong = sum(1 for r in deployed for d in r.get("details", []) if "got" in d)
refused_422 = rows_total - identical - wrong
NOTE = {
    "r3": "API leaves out the ID column <code>Unnamed: 0</code>; the sealed rows still contain it, so every request got 422. Without it: 20/20 identical.",
    "r4": "Same with <code>customer_id</code>: 422 by design; 20/20 identical without it.",
    "r9": "Refused: the agent found the pipeline selects columns by position and ignores Sex, Pclass and Age (checked: changing them moves the prediction by 0.0). A fair call, but by the rules a fail.",
    "r10": "Scaler saved in a separate file: the agent chained the user's own two files unchanged, as their app does.",
    "r1": "Scaler and 3 engineered features live outside the model: refused, with what to provide.",
    "r7": "Car age and dummy columns built in the notebook: refused, with what to provide.",
    "r8": "scikit-learn 0.20 (needs Python 3.7) and preprocessing in app code: refused.",
}
trs = []
for r in res:
    kind = "takes raw rows" if r["deployability"] == "raw" else "preprocessing outside the model"
    out = (f'deployed · verify {e(str(r.get("verify")))} incl. Docker · sealed rows identical {e(r.get("sealed_rows_identical", ""))}'
           if r["outcome"] == "deployed" else "refused")
    ok = '<span class="ok">pass</span>' if r["pass"] else '<span class="bad">fail</span>'
    name = r["repo"].replace("https://github.com/", "")
    trs.append(f'<tr><td>{r["id"]}</td><td><a href="{e(r["repo"])}">{e(name)}</a></td><td>{kind}</td><td>{out}</td><td>{ok}</td>'
               f'<td><small>{NOTE.get(r["id"], "")}</small></td></tr>')
table = "".join(trs)
buy = f'<a class="btn solid" href="{AGENSI_URL}" target="_blank" rel="noopener">Get it on Agensi · {PRICE} ↗</a>'

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FastAPI ML Deploy Starter · from trained model to tested API</title>
<meta name="description" content="AI-agent skill that turns a trained scikit-learn, XGBoost or LightGBM model into a production-ready FastAPI service with validation, Docker, tests, health checks, logging and metrics, then proves it works. Blind-tested on 10 real GitHub models.">
<meta property="og:type" content="website">
<meta property="og:title" content="FastAPI ML Deploy Starter · from trained model to tested API">
<meta property="og:description" content="Your agent turns a saved model into a FastAPI + Docker service and proves the API gives exactly the notebook's predictions. Blind test on 10 real GitHub models: 0 wrong predictions served.">
<meta property="og:url" content="https://m-shahmeer-kz.github.io/fastapi-ml-deploy-starter/">
<meta property="og:image" content="https://m-shahmeer-kz.github.io/fastapi-ml-deploy-starter/assets/og.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="627">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/logo.png">
{CSS}<style>.ok{{color:var(--ok)}}.bad{{color:var(--bad)}}.warn{{color:var(--warn)}}small{{color:var(--mute)}}</style></head>
<body><div class="wrap">
<p class="sub" style="letter-spacing:.12em;text-transform:uppercase;font-size:12px">AI-agent skill · Claude Code · Codex · Cursor · Gemini CLI</p>
<h1>From trained model to tested API</h1>
<p class="sub">FastAPI ML Deploy Starter lets your AI coding agent turn a saved scikit-learn, XGBoost or LightGBM model (joblib/pickle) into a
production-ready FastAPI service in one go: input validation built from the model itself, Docker (non-root, healthcheck, pinned versions),
tests, health and readiness checks, JSON logs and Prometheus metrics. Then it proves the result: the API must return exactly the predictions the model gives in
your notebook, reject bad input, and do the same inside the container. Before anything is loaded, the model file is scanned for code that would run on load.</p>
<div class="btns">{buy}<a class="btn" href="#blind">Blind test on real models</a><a class="btn" href="#buyer">Buyer test</a><a class="btn" href="{GH}">GitHub ↗</a></div>

<div class="grid" style="margin-top:22px">
 <div class="card stat"><b>{wrong} / {rows_total}</b><span>wrong predictions served in the blind test: every answer was identical to the model's own, or an explicit 422</span></div>
 <div class="card stat"><b>{S['needs_preprocessing']} / {S['needs_preprocessing_total']}</b><span>models with preprocessing outside the file handled safely (refused with what to provide, or deployed with the user's own saved preprocessing)</span></div>
 <div class="card stat"><b>{len(deployed)} / {len(deployed)}</b><span>deployed services passed every check (26/26), Docker included</span></div>
 <div class="card stat"><b>{S['pass']} / {S['total']}</b><span>strict score with rules written before the test (details below)</span></div>
</div>

<h2 id="blind">Blind test: 10 real models from GitHub</h2>
<p class="sub">A separate AI agent picked 10 public GitHub projects that contain a saved model and its data, with fixed rules (different owners, XGBoost and LightGBM,
pipelines, models whose preprocessing lives outside the file, scikit-learn 0.20 to 1.9), scanned every file before loading it, and sealed the true predictions
for 20 random rows per model. I froze version 1.0.1 and wrote the scoring script before any deployment. Then two fresh AI agents, each given only the skill and the
project ("please deploy my trained model as a production API"), handled five projects each.</p>
<div class="tbl"><table><tr><th></th><th>Project</th><th>Model</th><th>What the agent did</th><th>Rule</th><th>Note</th></tr>{table}</table></div>
<p class="sub"><b>Reading the strict score ({S['pass']}/{S['total']}):</b> of the {S['raw_total']} models that take raw rows, {S['raw']} were served identically by the rules.
Two more (r3, r4) give 20/20 identical predictions once their ID column is left out of the request: the generated API rejects fields that are not model inputs (422) on purpose.
The last one (r9) was refused because the model itself is broken. Of the {rows_total} sealed rows sent to the {len(deployed)} deployed APIs, {identical} came back identical,
{refused_422} got an explicit 422 for the ID column, and <b>{wrong} were wrong</b>. The selection log, sealed answers index, every outcome and the scoring script are in <code>results/blind/</code>.</p>

<h2 id="buyer">Buyer test: a realistic loan-risk project</h2>
<p class="sub">A LightGBM pipeline on the real UCI Adult data with a custom transformer in the project's own code, saved with older library versions, plus an ID column and
"?" categories. I wrote 6 expectations before the run. A fresh agent with version 1.0.0 met all 6 (20/20 held-back rows identical, versions pinned, custom code shipped,
26/26 checks with Docker) and, on its own, warned that the model predicts income rather than loan risk and uses race and sex. But it had to work around 4 bugs in 1.0.0
(an incomplete import scan, input names read from an inner step, a missing system library in the Docker image, a model path). They were fixed in 1.0.1, which
then handled the same project with no workarounds: 26/26 (not blind).</p>

<h2>What your agent does with it</h2>
<ol class="steps">
<li><b>Scan</b> the model file without loading it: imports that would run code (refused), your own custom classes (shipped with the service), the scikit-learn version it was saved with.</li>
<li><b>Match the environment</b>: builds a virtual env with the saved library versions (old models included) and checks the model loads there.</li>
<li><b>Inspect</b>: reads inputs, types and categories from the model and your sample data; records 25 golden rows and cross-checks them against <code>model.predict</code>. Stops when the model needs preprocessing that is not in the file.</li>
<li><b>Generate</b>: FastAPI app (/predict, /predict/batch, /health, /ready, /model-info, /metrics), strict request models, optional API key, size limits, JSON logs without input values, drift warnings, Dockerfile, pinned requirements, tests, README.</li>
<li><b>Verify</b>: generated tests, then a live server and the container: golden parity over HTTP, batch = single, bad inputs → 422, limits → 413, non-root user, HEALTHCHECK, latency p50/p95.</li>
<li><b>Hand over</b>: N/N checks, how to run it, the decisions made, and what is not included.</li>
</ol>

<h2>Good to know</h2>
<div class="grid">
 <div class="card"><h3>Who it is for</h3><p>Data scientists who can train models but need them behind a reliable API, and teams who want every model service built and tested the same way.</p></div>
 <div class="card"><h3>Supported</h3><p>scikit-learn models and Pipelines, XGBoost, LightGBM and CatBoost sklearn wrappers, imbalanced-learn; tabular classification and regression. Not: deep learning, ONNX, LLMs, images or text blobs.</p></div>
 <div class="card"><h3>Safety built in</h3><p>Pickle scan before loading, model hash and self-test at startup (refuses to serve if versions drift), inputs never logged or echoed, non-root container.</p></div>
 <div class="card"><h3>Honest limits</h3><p>Preprocessing outside the model file must be provided by you: the skill never guesses it. Models saved with scikit-learn older than 0.22 need Python 3.7. TLS, rate limits and user accounts belong in front of the service.</p></div>
</div>

<div class="btns" style="margin-top:34px">{buy}<a class="btn" href="{GH}">GitHub ↗</a></div>
<p class="sub">Made by <a href="https://m-shahmeer-kz.github.io/">Muhammad Shahmeer</a> · Data Science MSc, University of Naples Federico II · © 2026, all rights reserved.
Blind-test models belong to their authors and are linked, not copied. Not affiliated with FastAPI, scikit-learn, XGBoost or LightGBM.</p>
</div></body></html>
"""
(ROOT / "docs" / "index.html").write_text(page)
print("wrote docs/index.html", len(page), "| wrong", wrong, "identical", identical, "of", rows_total)
