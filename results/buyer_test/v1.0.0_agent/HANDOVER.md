# Loan Risk API: hand-over

## Before you use it: what the model predicts
`train.py` trains this model to predict **income above 50K** (`y = income == ">50K"`), not loan default or repayment.
The API returns `prediction: 1` when the model thinks income is **>50K**, and `0` when it thinks income is **<=50K**.
`probabilities` holds both classes. Your app team needs to know that "1" means higher income, not "risky".

Two other inputs need a decision from you before this is used for real lending decisions:
- **`race` and `sex` (and `native.country`, `marital.status`) are model inputs.** Using these for credit decisions is
  restricted in most jurisdictions. In the EU, AI used for creditworthiness assessment is high-risk under the AI Act.
  I did not change the model, because the deployment must give exactly the predictions you trained. Have this reviewed
  before you use the model to make decisions about people.
- **`data/holdout.csv` is not a true holdout.** `train.py` samples it from the full `data.csv` after training on 80% of
  that file, so roughly 80% of its rows were used in training. On it the model scores 0.8985 accuracy, but that
  number is optimistic. This does not affect the deployment checks, which only test that the API reproduces the
  model's own predictions.

## 1. Verdict
**26/26 checks passed, Docker included** (`.mldeploy/VERIFY.md`):
- 34 generated tests passed. 2 were skipped because they do not apply: there are no float inputs and no strict categories.
- 25/25 golden rows gave identical predictions over HTTP, both locally and in the container.
- Batch results match single-row results.
- 5/5 kinds of bad input were rejected with 422. A batch over the limit got 413.
- The request ID is echoed back, `/metrics` works, and the logs are JSON with no input values in them.
- The container runs as a non-root user (uid 10001), and its HEALTHCHECK reported healthy.

I also checked all 2000 holdout rows through the service's JSON path. Every prediction matched `model.predict`.

Latency: **p50 16.4 ms, p95 20.7 ms** per single request. That was one local client sending 100 requests one after
another, so it shows the cost of one request. It is not a load test. The image is about 1.2 GB.

The Docker test used a local Ubuntu-based Python 3.12 image, because Docker Hub is not reachable from this machine.
By default the Dockerfile builds on `python:3.12-slim`. That default was not built here.

## 2. How to run it
From `service/`:
```bash
pip install -r requirements.txt
uvicorn app.main:app --port 8000          # docs: http://localhost:8000/docs
docker build -t loan-risk . && docker run --rm -p 8000:8000 loan-risk
```
(`pytest -q` runs the test suite.) One call:
```bash
curl -s localhost:8000/predict -H 'content-type: application/json' -d '{"age": 51, "workclass": "Local-gov", "fnlwgt": 33863, "education": "Masters", "education.num": 14, "marital.status": "Married-civ-spouse", "occupation": "Prof-specialty", "relationship": "Husband", "race": "White", "sex": "Male", "capital.gain": 0, "capital.loss": 0, "hours.per.week": 45, "native.country": "United-States"}'
```
The response contains `prediction`, `probabilities` `{"0": ..., "1": ...}`, `model_version`, `request_id` and `warnings`.
For many rows, POST `{"rows": [...]}` to `/predict/batch`. It accepts up to 256 rows per request.

## 3. Decisions you should know about
- **Inputs:** there are 14 raw fields, all **required**, because the sample had no missing values. They use the original
  column names with dots, such as `education.num` and `hours.per.week`. You send `capital.gain` and `capital.loss`; the
  model computes its own `net_capital` from them. `applicant_id` and the target `income` are not inputs.
  Unknown fields, wrong types, NaN or Infinity get a 422.
- **Categories are lenient, not strict:** your OneHotEncoder uses `handle_unknown="ignore"`. An unseen value, such as a
  new country, is accepted, flagged in `warnings` (`unknown_category`) and counted in `/metrics`. The known values
  include `"?"`, which the training data uses for "unknown".
- **Out-of-range numbers** are accepted. A value outside the sample's range (for example `age` 17 to 90) is flagged
  in `warnings` and counted in `/metrics`. This is a simple early drift signal.
- **API key:** off until you set `API_KEY`. After that, clients must send the `X-API-Key` header for `/predict*` and
  `/model-info`. `/health`, `/ready` and `/metrics` stay open for probes, so expose them only internally.
- **Pinned versions:** Python 3.12, scikit-learn 1.5.2 (read from the model file) and lightgbm 4.5.0 (from your
  `requirements.txt`). numpy, pandas, scipy and joblib are pinned to the versions the model was tested with
  (numpy 1.26.4, pandas 3.0.6). Your requirements did not pin pandas, so I used the version that gave identical
  predictions. Upgrade only by re-saving the model and re-running verify. The service will not report ready if
  the model file's hash changes or its self-test predictions change.
- **Your custom code:** `src/features.py` (`NetCapital`) is copied into `service/src/` and ships with the image.
- **`/metrics`** (Prometheus) shows the request count, a latency histogram, the predictions per class, and counts of
  unknown categories and out-of-range values.

**Changes I made, and workarounds:**
- **Dockerfile:** I added `libgomp1`, the OpenMP runtime that LightGBM needs. Without it the container started but
  the model failed to load, so `/ready` stayed at 503.
- **Input detection:** your first pipeline step, `NetCapital`, does not record `feature_names_in_`. Because of that,
  the skill read the input columns from the inner ColumnTransformer, which expects `net_capital`. I ran inspect with
  the raw columns you actually send instead (the ones `train.py` uses). The golden cross-check confirmed that this
  matches `model.predict` on the original rows. For a cleaner fix later, have `NetCapital.fit` set
  `self.feature_names_in_ = np.asarray(X.columns)` and re-save the model, then re-run inspect, generate and verify.
- **Model file scan:** the skill's scan missed some imports in this file, including lightgbm. I ran my own complete
  scan and found only numpy, sklearn, lightgbm, collections and your `src.features.NetCapital`. Nothing dangerous.

## 4. What is not included
TLS, rate limiting, user accounts, autoscaling, monitoring dashboards, and retraining. Put an API gateway or reverse
proxy in front of the service for TLS and rate limiting. It runs on any container platform: Cloud Run, ECS or App
Runner, Azure Container Apps, Fly.io, Kubernetes, or a VM with Docker. Point the liveness probe at `/health` and the
readiness probe at `/ready`.

## Files
- `service/` is the deployable service: app, tests, Dockerfile, pinned requirements and README.
- `.mldeploy/` holds `spec.json`, `golden.json`, `VERIFY.md` and `verify.json`, plus `venv/` (about 500 MB, the
  matching Python 3.12 environment, which you can delete when you no longer need it).
