# Verify: Churn API

**26/26 checks passed**

- PASS model file hash matches spec
- PASS all requirements pinned (==) ([])
- PASS Dockerfile: non-root user + HEALTHCHECK
- PASS generated tests: 35 passed, 1 skipped in 4.46s
- PASS local server ready (2.1s)
- PASS local: GET /health 200 (200)
- PASS local: GET /ready 200 ({"status":"ready","model_version":"459db9b83893"})
- PASS local: parity: 25/25 golden rows identical over HTTP (0)
- PASS local: batch == single for all golden rows (200)
- PASS local: bad inputs rejected with 422: 7/7 (7)
- PASS local: batch over limit -> 413 (413)
- PASS local: request id echoed
- PASS local: metrics exposed (200)
- PASS JSON logs, no input values in logs (140 lines)
- PASS docker build (80s)
- PASS container ready (2.0s)
- PASS container runs as non-root (uid 10001)
- PASS docker: GET /health 200 (200)
- PASS docker: GET /ready 200 ({"status":"ready","model_version":"459db9b83893"})
- PASS docker: parity: 25/25 golden rows identical over HTTP (0)
- PASS docker: batch == single for all golden rows (200)
- PASS docker: bad inputs rejected with 422: 7/7 (7)
- PASS docker: batch over limit -> 413 (413)
- PASS docker: request id echoed
- PASS docker: metrics exposed (200)
- PASS docker HEALTHCHECK healthy (healthy)

Latency local: p50 99.73 ms, p95 122.41 ms (100 single requests, one client)

Latency image_mb: 1762

Latency docker: p50 103.02 ms, p95 137.12 ms (100 single requests, one client)
