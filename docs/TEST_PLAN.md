# V2 verification

Run python -m pytest -q in the venv. tests/test_portal.py covers the authenticated service, tests/test_domain.py the pure calculations and tests/test_api.py the preserved v1 regression harness. The old benchmark and startup scripts target that historical harness only.

Optional developer checks require the Playwright Python package and local Edge. Start another server with LEDGER_HOME set to a disposable folder on port 8013, then run python -m tests.screens 8013 in a separate PowerShell. This creates test accounts and updates docs/screens. Never point at a personal database. Edge blocks non-loopback requests in this suite. Check browser errors, six viewport sizes, both themes, desktop, phone, recovery, preview, CSV and keyboard workflows. Run python -m tests.performance to test fresh processes with the same temporary SQLite file.

E01 begins at Food ₹3,500. Add ₹700, then ₹1,000, then remove the last entry. Confirm ₹800 remains, and verify the read after restart. Verify actual device pairing only with separately approved mobile infrastructure. See VERIFICATION.md for evidence and remaining manual checks.
