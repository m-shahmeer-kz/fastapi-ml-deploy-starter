# Verify: Insurance Charges API

**26/26 checks passed**

- PASS model file hash matches spec
- PASS all requirements pinned (==) ([])
- PASS Dockerfile: non-root user + HEALTHCHECK
- PASS generated tests: 35 passed, 1 skipped, 1 warning in 2.28s
- PASS local server ready (1.6s)
- PASS local: GET /health 200 (200)
- PASS local: GET /ready 200 ({"status":"ready","model_version":"3fee3c59d857"})
- PASS local: parity: 25/25 golden rows identical over HTTP (0)
- PASS local: batch == single for all golden rows (200)
- PASS local: bad inputs rejected with 422: 7/7 (7)
- PASS local: batch over limit -> 413 (413)
- PASS local: request id echoed
- PASS local: metrics exposed (200)
- PASS JSON logs, no input values in logs (140 lines)
- PASS docker build (47s)
- PASS container ready (1.6s)
- PASS container runs as non-root (uid 10001)
- PASS docker: GET /health 200 (200)
- PASS docker: GET /ready 200 ({"status":"ready","model_version":"3fee3c59d857"})
- PASS docker: parity: 25/25 golden rows identical over HTTP (0)
- PASS docker: batch == single for all golden rows (200)
- PASS docker: bad inputs rejected with 422: 7/7 (7)
- PASS docker: batch over limit -> 413 (413)
- PASS docker: request id echoed
- PASS docker: metrics exposed (200)
- PASS docker HEALTHCHECK healthy (healthy)

Latency local: p50 10.75 ms, p95 13.0 ms (100 single requests, one client)

Latency image_mb: 1114

Latency docker: p50 10.78 ms, p95 13.81 ms (100 single requests, one client)
