<p align="center"><img src="docs/assets/logo.png" width="110" alt="FastAPI ML Deploy Starter logo"></p>

# FastAPI ML Deploy Starter

**From trained model to tested API.** An AI-agent skill for Claude Code, Codex, Cursor and Gemini CLI that turns a saved
scikit-learn, XGBoost or LightGBM model (joblib/pickle) into a production-ready FastAPI service in one go: input validation built
from the model itself, Docker (non-root, healthcheck, pinned versions), tests, health and readiness checks, JSON logs and
Prometheus metrics. Then it proves the result: the API must return exactly the predictions the model gives in your notebook,
reject bad input, and do the same inside the container.

**[Get it on Agensi ($9.99)](https://www.agensi.io/skills/fastapi-ml-deploy-starter-from-trained-model-to-tested-api)** · **[Results page](https://m-shahmeer-kz.github.io/fastapi-ml-deploy-starter/)**

This repository is the public showcase: true test results, the blind-test selection log, every outcome, the scoring script,
and an example of a generated service. The skill itself is sold on Agensi.

## Tested results

| Test | Result |
|---|---|
| **Blind test on 10 real GitHub models** (picked and sealed by a separate agent with fixed rules: XGBoost, LightGBM, pipelines, 4 with preprocessing outside the model file, scikit-learn 0.20 to 1.9; v1.0.1 frozen; scoring script written first; 2 fresh AI agents) | **0 of 120** sealed rows got a wrong prediction from a deployed API (80 identical, 40 explicit 422s for an ID column) |
| Models whose preprocessing lives outside the model file | **4/4** handled safely: 3 refused with what the user must provide, 1 deployed with the user's own saved scaler chained unchanged (20/20 identical) |
| Deployed services | **6/6** passed every check (26/26), Docker included |
| Strict score, rules written before the test | **7/10**: r3 and r4 give 20/20 identical predictions once their ID column is left out (the API rejects non-input fields on purpose); r9 was refused because its pipeline ignores Sex, Pclass and Age (verified) |
| **Buyer test**: LightGBM pipeline on the real UCI Adult data, custom transformer, older library versions, ID column, "?" categories; 6 expectations written first | v1.0.0: **6/6** met (20/20 held-back rows identical), but the agent had to work around 4 skill bugs; fixed in v1.0.1, which then needed no workarounds (26/26 incl. Docker, not blind) |

Details: [`results/blind/`](results/blind/) (selection log, outcomes, strict results, analysis after scoring, `score.py`) and
[`results/buyer_test/`](results/buyer_test/). Version hashes: `results/FREEZE_v*.txt`.
Version history: 1.0.0 → 1.0.1 fixed the 4 buyer-test bugs (full import scan of joblib files, input names from the first pipeline
step, OpenMP library in the Docker image for XGBoost/LightGBM, model path) and was blind-tested; 1.0.2 adds a repeatable
`--lib-version` and clearer guidance on ID columns, integer inputs and very old models (found in the blind test).
1.0.3 stops treating scikit-learn's internal `_loss` module as user code (HistGradientBoosting models on Python 3.10, found by CI).

## What your agent does with it

1. **Scan** the model file without loading it: imports that would run code (refused), your own custom classes (shipped with the service), the scikit-learn version it was saved with.
2. **Match the environment**: build a virtual env with the saved library versions and check the model loads.
3. **Inspect**: inputs, types and categories from the model and your sample data; 25 golden rows cross-checked against `model.predict`. Stops when preprocessing is not inside the model file.
4. **Generate**: `/predict`, `/predict/batch`, `/health`, `/ready`, `/model-info`, `/metrics`; strict request models; optional API key; size limits; JSON logs without input values; drift warnings; Dockerfile; pinned requirements; tests; README.
5. **Verify**: generated tests, a live server and the container: golden parity over HTTP, batch = single, bad inputs → 422, limits → 413, non-root, HEALTHCHECK, latency.
6. **Hand over**: N/N checks, how to run it, decisions made, what is not included.

See [`examples/loan-risk-api/`](examples/loan-risk-api/) for a generated service's README, spec, requirements, Dockerfile and verify report.

## Honest limits

- Preprocessing outside the model file must come from you: the skill never guesses it.
- Tabular scikit-learn-style models only (no deep learning, ONNX or LLMs). Models saved with scikit-learn older than 0.22 need Python 3.7.
- TLS, rate limiting and user accounts belong in a gateway in front of the service.

© 2026 Muhammad Shahmeer. All rights reserved. Blind-test models belong to their authors and are linked, not copied.
Not affiliated with FastAPI, scikit-learn, XGBoost or LightGBM.
