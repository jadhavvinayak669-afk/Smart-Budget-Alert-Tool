# Local architecture

```mermaid
flowchart LR
  U[Browser] -->|GET page and assets| F[FastAPI on loopback]
  A[Alpine on page] -->|JSON| F
  A -. visual effects .-> M[Optional Anime]
  F --> V[Pydantic input]
  V --> H[Route transaction]
  H --> Q[sqlite3]
  Q --> DB[(One selected SQLite file)]
  H --> D[Pure domain functions]
  H -->|Ledger| A
```

## Proposed paths and handoffs

|Owner|Future paths|Boundary|
|---|---|---|
|Leader / Integration|app/main.py, app/demo.py, static/vendor/, requirements.txt, tests/test_smoke.py|Factory, settings, clock injection, health, reset route, asset notices, composition and release|
|Backend|app/api.py, app/db.py, app/schema.sql, app/models.py, tests/test_api.py|Strict DTOs, routes, queries, constraints, transaction helper and ledger assembly|
|Business Logic / QA|app/domain.py, tests/test_domain.py, tests/test_demo.py|Pure summary from limit, threshold, sum, month and today. Return D4/D8/D10 fields. Fixture and regression oracle|
|Frontend|static/index.html, static/app.js, static/styles.css|Single Alpine scope, local month/category selection, dialogs, request sequencing, formatting and optional effects|

Leader mounts /static and GET / for index, includes /api routes and maps exceptions. Keep data/live.sqlite3 and data/demo.sqlite3 outside static and version control. Use one sync connection per request within one synchronous handler, close even on error. No shared connection. Backend exposes ledger reader accepting existing connection and date for reset and preview. Leader provides demo inserts using that connection. Frontend starts from [API examples](API_CONTRACT.md), then replaces mocks at first slice.

## Crossing a threshold

1. Alpine parses ₹700 into 70000 paise, creates a key, locks Save and sends one same-origin POST. Cancel pending preview.
2. Capture date. Validate JSON strictly, begin immediate transaction, check receipt, budget, month and aggregate ceiling. Insert row and receipt.
3. Read entries and grouped sums in that transaction. Domain compares 420000 × 100 with 500000 × 80. Assemble and validate snapshot with near, ₹800 remaining and zero excess.
4. Commit before sending 201. Alpine swaps the ledger, retains valid selection, announces once and restores focus. Motion can follow. Discard older reads via request sequence. Never infer state from HTTP timing.

## Failure and operation

Read BUDGETLEDGER_MODE once at startup. Unset or live selects live, demo selects the isolated fixture database and fixed clock. Fail closed on other values or identical resolved file paths. Use the same mode for reset authorization, ledger metadata and date validation. Never infer demo mode from a request.

Bind 127.0.0.1:8000 only. Require application/json on body routes, reject foreign Origin on writes, no CORS, verify Host and disable interactive API docs with remote assets. Bind SQL values, render user strings via text, avoid raw HTML. Convert validation, lock, integrity and unexpected failures to contract errors. Roll back before returning. Log one JSON line per request to stdout with UTC timestamp, request ID, method, route template, status, duration_ms, mode and error code. No bodies, keys, notes or raw exceptions in responses. GET /api/health checks schema version and a small table read, never creates or resets data.

## Offline gate

Use Windows x64 CPython 3.12 with sqlite3, datetime fixed offset and local venv. Stage compatible pinned FastAPI, Pydantic v2, base Uvicorn, pytest and all transitive wheels for the same interpreter, including compiled pydantic-core. Test HTTP via standard library against temporary local server. No extra test client needed. Check package metadata, licences and hashes before use. Install later from local wheelhouse with pip --no-index --find-links wheelhouse -r requirements.txt. No network fallback.

Load local Alpine 3 browser build deferred after state registration. Optional Anime 4 standalone browser build via guarded adapter. Copy only used Lucide SVGs, Plex Sans and Mono WOFF2 with ₹ coverage, licence texts and notices. No remote imports, analytics, CDNs or service workers. Cache disabled test in TEST_PLAN.

## Assumption
- Python packages and library distributions may be staged under event rules. All application files will be original.
