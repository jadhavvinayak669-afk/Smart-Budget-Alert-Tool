<div align="center">

# BudgetLedger

**Smart Budget Alert Tool**

See where your money went. Check what you can still afford.

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/API-FastAPI-00796B?style=flat-square&logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/Storage-SQLite-234D70?style=flat-square&logo=sqlite&logoColor=white)
![Local first](https://img.shields.io/badge/Local--first-INR%20%C2%B7%20IST-6037DA?style=flat-square)

[Quick start](#quick-start) · [Try the demo](#try-the-demo) · [Phone setup](#phone-setup) · [Features](#features) · [Developer guide](#developer-guide)

<img src="docs/screens/guide-dashboard.png" width="31%" alt="Mobile dashboard with ₹17,030 available and both tools below the summary">
<img src="docs/screens/guide-replay.png" width="31%" alt="Spending Replay showing the ₹16,300 spike on April 2">
<img src="docs/screens/guide-rescue.png" width="31%" alt="Budget Rescue showing a ₹1,869 shortfall after an ₹18,000 expense">

*Dashboard · Spending Replay · Budget Rescue*<br>
*Screenshots from the built-in April 2026 sample ledger.*

</div>

## What can I spend today?

You have **₹17,030** left in your monthly budget. An **₹899** broadband bill is coming up. Can you handle an **₹18,000** emergency and still keep **₹500 a day** for the rest of the month?

BudgetLedger lets you answer that question before you record a purchase. It runs on your computer, keeps separate accounts in SQLite, and works offline after setup. The optional phone demo uses an internet connection.

| Dashboard tool | What to try | What you learn |
| --- | --- | --- |
| **Spending Replay** | Press **Play**, drag the date slider, or jump to **Biggest day**. | See cumulative spending against an even daily pace. Inspect the purchases behind a spike and compare them with current category limits. |
| **Budget Rescue** | Choose a repair, trip, or emergency. Adjust the daily amount you want to keep. | See the shortfall, the maximum extra cost you can cover, and how much you would need to defer. |
| **What if?** | Enter an amount and category under **Your insights**. | Check the impact on that category, the overall budget, and the daily allowance before saving. |

All three previews leave the ledger unchanged. Replay follows the selected dashboard month. Rescue uses the current ledger month, including today.

## Quick start

**Windows · PowerShell · 64-bit Python 3.12** with `venv`, `pip`, SQLite 3.37+ and `scrypt` support. The bundled wheels target Windows x64 and Python 3.12. The local app needs no Node.js build or cloud account.

### 1. Get the dashboard version

```powershell
git clone --branch feature/phone-demo https://github.com/jadhavvinayak669-afk/Smart-Budget-Alert-Tool.git
cd Smart-Budget-Alert-Tool
```

Already have the source? Open PowerShell in the directory containing `Live.cmd`. Use the current branch files for the integrated dashboard tools. The bundled offline ZIP predates these additions.

### 2. Install from the bundled wheels

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-index --find-links wheelhouse -r requirements.txt
```

If the Windows Python launcher is unavailable, use `python -m venv .venv` after verifying `python --version` reports 3.12.

### 3. Choose a ledger

| Start | Best for | Database |
| --- | --- | --- |
| [Demo.cmd](Demo.cmd) | Presentations and sample transactions | `data/presentation/accounts.sqlite3` |
| [Live.cmd](Live.cmd) | Your own budget and transactions | `data/accounts.sqlite3` |
| [PhoneDemo.cmd](PhoneDemo.cmd) | Temporary phone access after [additional setup](#phone-setup) | Same presentation database as Demo |

Run **one** of the local launchers, for example:

```powershell
.\Demo.cmd
```

Open **[BudgetLedger on localhost](http://127.0.0.1:8000/)**. Leave the terminal open while using the app. Press **Ctrl+C** to stop the local server.

1. Create an account with a local email identifier and password. No email is sent.
2. Save the one-use recovery code somewhere private outside the project folder.
3. For the walkthrough, choose **Explore a separate sample ledger**. For personal use, start with **Live.cmd** and enter your plan and category limits.
4. Record income separately. Your monthly income plan is a preference and does not create a deposit.

> [!TIP]
> The standard launchers use port **8000**. If you started the presentation server manually on **8001**, use [localhost:8001/dashboard](http://localhost:8001/dashboard) instead. A localhost link works on the computer running the server.

## Try the demo

The sample clock is fixed at **18 April 2026**, so you can repeat the same demonstration on any date. Start with a fresh sample before making changes.

### ① Find the spending spike

Open **Dashboard → Spending Replay → Biggest day**. On **2 April**, rent of ₹14,500 and groceries of ₹1,800 add up to **₹16,300**. Drag the slider from April 1 to April 2 to see the jump.

### ② Test an emergency

Switch to **Budget Rescue → Emergency**. Leave unpaid bills and the savings target protected.

| Calculation | Sample result |
| --- | ---: |
| Spending limit less recorded expenses | ₹45,000 − ₹27,970 = **₹17,030** |
| Cash after expenses and savings target | ₹75,000 − ₹27,970 − ₹25,000 = **₹22,030** |
| Lower of those two balances, less broadband | ₹17,030 − ₹899 = **₹16,131** |
| Shortfall after the ₹18,000 emergency | **₹1,869** |
| Maximum extra spend with ₹500 reserved for each of 13 days | **₹9,631** |
| Amount to defer to keep that daily allowance | **₹8,369** |

Move **Keep per day** to see the trade-off. The estimate assumes no future income and reserves unpaid bills from the current month. Close the panel to return to the dashboard.

### ③ Trigger a real category alert

Open **Budgets → Food → +**. Save two sample expenses in sequence. Food has a ₹5,000 limit and an 80% warning threshold.

| Action | Spent | Usage | Status |
| --- | ---: | ---: | --- |
| Start | ₹3,500 | 70% | 🟢 Safe |
| Add ₹700 | ₹4,200 | 84% | 🟠 Near limit · ₹800 left |
| Add ₹1,000 | ₹5,200 | 104% | 🔴 Over budget by ₹200 |

Open **Notifications**, then remove the last expense in **Transactions** to return to 84%. **Settings → Reset sample** restores the starting sample and discards your sample edits.

## Phone setup

The dashboard adapts to small screens. For a temporary presentation from a phone, the optional launcher creates a password-protected HTTPS tunnel through ngrok.

1. Install the core environment above. With internet access, run the following from the project directory.

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements-phone.txt
   .\PhoneDemo.cmd
   ```

2. Use a Python installation with Tkinter. The helper can download the ngrok agent on first use. If prompted, enter your [ngrok authtoken](https://dashboard.ngrok.com/get-started/your-authtoken) in the masked local dialog. Keep the token private.
3. Scan the QR code displayed on the laptop. Use the **demo** username and temporary password shown in that window. Then sign in to your presentation account.
4. Open **Dashboard**. Both tools sit immediately below **Available budget**.
5. Keep the laptop awake. Close the QR window to stop sharing. Start a new session to generate a fresh password and QR code.

> [!WARNING]
> The tunnel exposes the presentation service through a public internet address. Use sample data only. Keep the tunnel password, QR code, recovery code, and token out of Git and screenshots. The app's login is separate from the tunnel password. Never expose the personal ledger or bind the local server to all network interfaces.

## Features

| Area | What you can do |
| --- | --- |
| **Dashboard** | Compare income, expenses, net cash flow, savings rate, spending pace and category totals. Switch months or open either dashboard tool. |
| **Transactions** | Record income and expenses, preview purchases, edit entries, search across periods, filter by date, category, type or payment method, and import or export CSV. |
| **Budgets** | Set category limits and warning percentages, copy last month, reallocate unused funds, and archive or restore categories. |
| **Analytics** | Compare periods, inspect daily spending, identify high-spend merchants and view budget versus actual amounts. |
| **Savings goals** | Track contributions, withdrawals, deadlines, monthly requirements and estimated completion. Goal movements are separate from expenses. |
| **Recurring payments** | Set daily, weekly, monthly or yearly reminders. Pause schedules and confirm completed payments. Opening a page never posts a bill. |
| **Calendar** | Select a day to distinguish recorded activity from upcoming or unpaid bills. |
| **Notifications** | Review budget warnings, milestones, bills, unusual purchases and imports. Mark alerts read or mute individual types. |
| **Settings & profile** | Change the plan, theme or password, manage pairing and recovery, or delete the active account. |
| **UPI review** | Pair a trusted client, define merchant rules and review ambiguous payment records. Automatic posting requires explicit opt-in and a unique match. |

**UPI integration is an ingestion API.** A separate client with permission to read notifications is required. The repository includes no bank connection, payment execution or Android notification reader. See the [API contract](docs/API_CONTRACT.md).

<details>
<summary><strong>Explore the desktop interface</strong> · Budgets, analytics, goals and calendar</summary>

| Budgets | Analytics |
| --- | --- |
| ![Category budgets and warning thresholds](docs/screens/budgets.png) | ![Analytics and spending charts](docs/screens/analytics.png) |
| **Savings goals** | **Calendar** |
| ![Savings progress and deadlines](docs/screens/goals.png) | ![Calendar with spending and scheduled activity](docs/screens/calendar.png) |

[Browse all sample screens](docs/screens/)

</details>

## How the numbers work

- **Budget remaining** equals the monthly spending limit minus expenses. **Net cash flow** equals recorded income minus expenses.
- **Warnings** begin at the configured threshold. Spending exactly 100% remains near the limit. The first paisa above it triggers an over-budget alert.
- **Daily allowance** divides the positive remaining amount by days left, including today, rounded down to the paisa.
- **Projected spending** scales spending so far by the number of days in the month divided by elapsed days. Large one-time purchases can distort this estimate.
- **Unusual purchases** exceed twice the merchant's previous average after at least three earlier expenses.

The API stores money as integer paise. Enter rupees without commas, with up to two decimal places. Dates follow Indian Standard Time (UTC+05:30). See [financial rules](docs/DOMAIN_RULES.md) for rounding, forecasts and edge cases.

## Privacy, backups and migration

The default service listens on loopback. Passwords are hashed with scrypt. The server checks the session and ledger version before account writes. Browser sessions use HttpOnly cookies. The phone launcher adds an HTTPS host check and secure cookies.

**SQLite records are unencrypted at rest.** Restrict access to the project and backups. If the project is inside a synced folder, your sync provider may copy the database. Git ignore rules only affect Git. Stop the servers before backing up the entire `data/` directory. Account deletion does not erase backups or legacy files.

<details>
<summary><strong>Import a legacy v1 ledger</strong></summary>

1. Back up the original files. Place a copy of the original `live.sqlite3` in `data/` without overwriting another ledger.
2. Run **Live.cmd** and register a new account. Save the recovery code and stop at onboarding without submitting the form.
3. Stop the server. Run `.\.venv\Scripts\python.exe -m app.migrate` and enter that account's credentials when prompted.
4. Restart **Live.cmd**. Review the categories and transactions, then update your monthly spending limit and income plan in Settings.

The importer retains the source and refuses a configured destination. Legacy entries default to noon and use **Unspecified** for unknown payment methods. The old `demo.sqlite3` stays separate.

</details>

## Developer guide

```mermaid
flowchart LR
    A[Desktop browser] --> C[FastAPI]
    B[Phone browser] -->|Optional HTTPS tunnel| D[Presentation server]
    D --> E[(Presentation SQLite)]
    C -->|Live launcher| F[(Personal SQLite)]
    C -->|Demo launcher| E
```

| Layer | Implementation |
| --- | --- |
| Application | [app/main.py](app/main.py) exposes the FastAPI app in [portal.py](app/portal.py). Uvicorn runs one worker. |
| Ledger | [finance.py](app/finance.py) handles account changes and summaries. [domain.py](app/domain.py) defines thresholds and pace. [db.py](app/db.py) manages SQLite transactions. |
| Interface | [app.js](static/app.js), [views.js](static/views.js), [charts.js](static/charts.js) and [styles.css](static/styles.css) provide navigation, dialogs, charts and themes. |
| Dashboard tools | [spotlight.js](static/spotlight.js) powers the dashboard panel and standalone [preview](static/spotlight.html). Both work on read-only snapshots. |
| Phone demo | [phone_demo.py](phone_demo.py) manages the tunnel, password challenge, login check and local QR window. |
| Assets | [Local libraries, fonts and license notices](static/vendor/) include Chart.js, Lucide, Anime.js, Manrope and IBM Plex. |

### Run and test

```powershell
# Start the personal ledger manually
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

```powershell
# Server and domain tests use temporary databases
.\.venv\Scripts\python.exe -m pytest -q

# Optional browser checks require Microsoft Edge and Playwright
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m tests.spotlight_browser
```

The [browser test](tests/spotlight_browser.py) exercises the integrated dashboard, historical replay, rescue scenarios, empty state, six viewport widths and both themes. It checks that previews leave account data unchanged. Screenshots go to `data/qa/`.

### Troubleshooting

| Symptom | What to check |
| --- | --- |
| Localhost refuses to connect | Keep the launcher open and use its printed port. Live and Demo both default to 8000. Run one at a time. |
| Offline pip cannot find a wheel | Confirm 64-bit Python 3.12 on Windows. Recreate the virtual environment with the matching interpreter. |
| Phone shows a login prompt twice | First enter the temporary tunnel credentials. Then sign in to the presentation ledger. |
| Your account or entries seem missing | Confirm you opened the correct database. Live and Demo use separate account stores. |
| Dashboard tools are missing | Check out the branch containing the dashboard integration, restart from that checkout and refresh the browser. |
| A change reports a version conflict | Refresh and review the latest ledger before submitting again. |

### Further reading

[Architecture](docs/ARCHITECTURE.md) · [Data model](docs/DATA_MODEL.md) · [API](docs/API_CONTRACT.md) · [Product requirements](docs/PRD.md) · [Design](docs/DESIGN.md) · [Test plan](docs/TEST_PLAN.md) · [Verification](docs/VERIFICATION.md)

[Back to top ↑](#budgetledger)
