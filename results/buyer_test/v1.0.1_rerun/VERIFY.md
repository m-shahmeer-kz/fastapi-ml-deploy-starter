# Verify: Loan Risk API

**26/26 checks passed**

- PASS model file hash matches spec
- PASS all requirements pinned (==) ([])
- PASS Dockerfile: non-root user + HEALTHCHECK
- PASS generated tests: 34 passed, 2 skipped, 1 warning in 2.32s
- PASS local server ready (1.6s)
- PASS local: GET /health 200 (200)
- PASS local: GET /ready 200 ({"status":"ready","model_version":"b0677f807161"})
- PASS local: parity: 25/25 golden rows identical over HTTP (0)
- PASS local: batch == single for all golden rows (200)
- PASS local: bad inputs rejected with 422: 5/5 (5)
- PASS local: batch over limit -> 413 (413)
- PASS local: request id echoed
- PASS local: metrics exposed (200)
- PASS JSON logs, no input values in logs (138 lines)
- PASS docker build (48s)
- PASS container ready (1.5s)
- PASS container runs as non-root (uid 10001)
- PASS docker: GET /health 200 (200)
- PASS docker: GET /ready 200 ({"status":"ready","model_version":"b0677f807161"})
- PASS docker: parity: 25/25 golden rows identical over HTTP (0)
- PASS docker: batch == single for all golden rows (200)
- PASS docker: bad inputs rejected with 422: 5/5 (5)
- PASS docker: batch over limit -> 413 (413)
- PASS docker: request id echoed
- PASS docker: metrics exposed (200)
- PASS docker HEALTHCHECK healthy (healthy)

Latency local: p50 16.95 ms, p95 23.92 ms (100 single requests, one client)

Latency image_mb: 1197

Latency docker: p50 16.42 ms, p95 24.52 ms (100 single requests, one client)
