# BudgetLedger V2

- Start with docs/PLAN.md, docs/PRD.md, docs/TRACEABILITY.md and docs/DESIGN.md. docs/v1 is historical evidence only.
- Keep one local FastAPI worker. app/main.py exposes app/portal.py. Never mount the legacy test API.
- Keep account selection on the server. Bind SQL parameters, check session and ledger version before writing, and never accept a client ownership ID.
- Keep integer paise, IST dates and app/domain.py threshold semantics. Protect v1 data and test migrations only on disposable copies.
- Implement mutations in app/finance.py. Keep app.js for navigation, dialogs and HTTP, views.js for screens, charts.js for visualisation, styles.css for both themes.
- Escape dynamic strings, retain native labelled controls and keyboard focus, and pair colour with text. Use the violet summary ribbon, consistent category colours, Manrope and Plex Mono.
- Use local licensed assets only. No decorative fake statistics. Respect reduced motion and the 200 ms cap.
- Use .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log on Windows.
- Use .\.venv\Scripts\python.exe -m pytest -q with temporary databases. Follow docs/TEST_PLAN.md for optional Edge checks.
- Test new, sample and returning accounts, CAS conflicts, cross-account isolation, six viewport sizes, both themes, offline assets and accessibility.
- Record actual results and open checks. Do not ship user data or credentials in the ZIP.
