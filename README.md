# BudgetLedger V2 · Windows

Start **Live.cmd** on the prepared laptop and open http://127.0.0.1:8000/. Sign up using a local email identifier and password. Save the one-use recovery code outside this folder. Email is never sent. Sign in and complete onboarding to use a personal ledger. Use an independent account for the optional April sample.

## Offline installation

Extract the ZIP to a writable folder. Use 64-bit Python 3.12 for Windows with venv, pip, SQLite 3.37+ and scrypt support. Windows PowerShell commands from the extraction root follow. Replace python with the full path to python.exe if necessary.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-index --find-links wheelhouse -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Stop with Ctrl+C. Keep the loopback binding. The runtime needs no Node, remote service or external font request. Optional Edge QA scripts require Playwright separately. See [verification](docs/VERIFICATION.md).

## Moving existing data

V2 stores personal records in data/accounts.sqlite3. Original data/live.sqlite3 and data/demo.sqlite3 remain separate and unchanged. Back up the entire data folder with the service stopped. No old file is automatically claimed by a new user. If moving from a different folder, copy the legacy live.sqlite3 into data first. Never overwrite another ledger.

1. Start the app and register a new account. Save the recovery code and stop at onboarding without submitting.
2. Stop the server. Run `.\.venv\Scripts\python.exe -m app.migrate`. Enter that account's email and password at the prompts.
3. Restart the server and sign in. Review your imported categories and transactions. In Settings set your monthly spending limit and income plan. Unknown original payment methods are marked Unspecified and dates default to noon because v1 stored no time. The source file is retained. The importer refuses an already configured destination.

All account data is local and unencrypted at rest. Protect the directory and backups. Deletion affects the active account, not independent backups or v1 sources. There is no external support desk or cloud recovery. For technical details see [architecture](docs/ARCHITECTURE.md) and [UPI boundary](docs/API_CONTRACT.md).

## Food demonstration

Run **Demo.cmd** for a separate accounts database in data/presentation. Register a demo account and select Explore a separate sample ledger on onboarding. Existing sample accounts can reset via Settings. The sample has multiple categories and is explicitly labelled. Open Budgets, select Food's plus button, enter 700 and save. Enter 1000 on the next purchase. The category moves from 70% Safe to 84% Near limit to 104% Over budget by ₹200. Remove that last transaction to restore ₹800 remaining. Dashboard totals include other categories too.

## Structure

- app/portal.py and app/main.py serve authenticated pages, sessions and JSON. app/finance.py handles ledger writes and summaries. app/domain.py holds the exact threshold and pace rules. app/migrate.py imports legacy records.
- static/ contains the HTML shell, native JS components, chart rendering, CSS tokens and vendor notices. Local libraries include Manrope 5.3.2, Lucide 1.93.0, Chart.js 4.6.3, Anime 4.2.2 and Plex Mono.
- tests/ contains server regressions and optional browser workflows. docs/screens contains disposable-account screenshots. docs/v1 is historical. wheelhouse and checksums.sha256 support offline installation.
