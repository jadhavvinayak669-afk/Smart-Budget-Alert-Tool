# HTTP contract v1

Base http://127.0.0.1:8000/api. Same origin. UTF-8 application/json. No query parameters on any route. Reject unknown fields, query keys, coercion, duplicate JSON keys, numeric strings, fractional numbers, booleans as integers and null unless specified. IDs are positive integers through 9007199254740991, decimal path segments. Return Cache-Control no-store. GET / and /static/* serve the page separately.

## Resources

|Method and path|Body|Success JSON|Caller|
|---|---|---|---|
|GET /ledger|none|200 Ledger|Initial load, refresh and reconciliation|
|POST /budgets|BudgetCreate|201 Ledger|New budget|
|PUT /budgets/{id}|BudgetEdit|200 Ledger|Budget editor|
|POST /expenses|Entry plus Idempotency-Key header|201 Write or 200 Write replay|Add and retry|
|PUT /expenses/{id}|Entry|200 Ledger|Expense editor|
|DELETE /expenses/{id}|none|200 Ledger|Remove confirmation|
|POST /previews|Entry|200 Preview|Optional add draft|
|POST /demo/reset|{}|200 Ledger|Confirmed sample reset|
|GET /health|none|200 {"status":"ok"}|Availability check and smoke test|

## Input mocks and validation

Each line is an independent body, in order BudgetCreate, BudgetEdit, Entry (also preview and replacement). PUT fully replaces mutable fields. No PATCH.

```json
{"month":"2026-04","name":"Food","limit_paise":500000,"threshold_pct":80}
```
```json
{"name":"Food","limit_paise":500000,"threshold_pct":80}
```
```json
{"budget_id":1,"amount_paise":70000,"expense_date":"2026-04-18","note":""}
```

All shown keys required except threshold_pct on creation (80) and note on Entry (empty even on replacement). D1–D5 in [DOMAIN_RULES](DOMAIN_RULES.md) are normative. Strings name 1–40, note 0–160, month YYYY-MM, expense_date YYYY-MM-DD. Integers threshold_pct 1–100 and both money inputs 1–100000000. Missing parent 404, wrong month 422. Check D6 receipt before current aggregate cap. Concurrent identical POSTs yield one 201 and one 200. UUIDv4 canonical lowercase header required only on expense creation. Replay uses current data, original created_id and replayed true. Conflict if changed or deleted.

## Response types

Budget and Expense use the column names in DATA_MODEL directly. Omit name_key and all receipt columns. The receipt link supplies created_id. All Summary fields are calculated per response. The mode and today fields come from the process configuration and request clock.

Every field below is required including nulls. Arrays may be empty. No hidden pagination.

|Type|Exact fields and types|
|---|---|
|Ledger|mode "demo" or "live", today date string, budgets Budget[] ordered month descending then ID ascending, expenses Expense[] in D5 order|
|Budget|id integer, all BudgetCreate fields populated, plus Summary fields flattened|
|Expense|id integer and all Entry fields populated|
|Summary|spent_paise, remaining_paise (signed), over_paise, usage_bp and days_left integers. status safe / near / over. elapsed_bp, daily_paise and projected_paise nullable integers. pace ahead / equal / behind or null. guidance review / pause / daily or null|
|Write|created_id integer, replayed boolean, ledger Ledger|
|Preview|budget_id integer, remaining_paise signed integer, status same enum, over_paise integer|

One bp is 0.01 percentage point. D8 defines nulls and units. D10 codes select UX copy, with values from the same Budget. If cut, omit preview route and calls together, keep cut Summary fields null, retain days_left. No separate alert list. Status supplies the persistent warning and guidance supplies the action.

## Worked exchange

Reset gives the Ledger below with only IDs 1–3 and the first summary row in the table following it. Submit ₹700 using the Entry above and a fresh key. Expect created_id 4, replayed false and the second row. Preview next Entry returns the following.

```json
{"budget_id":1,"remaining_paise":-20000,"status":"over","over_paise":20000}
```

POST /expenses with Idempotency-Key: 89424eb3-1e12-4ad4-b290-8a07b34d8ce9

```json
{"budget_id":1,"amount_paise":100000,"expense_date":"2026-04-18","note":""}
```

201 Created

```json
{
  "created_id": 5,
  "replayed": false,
  "ledger": {
    "mode": "demo",
    "today": "2026-04-18",
    "budgets": [{
      "id": 1, "month": "2026-04", "name": "Food",
      "limit_paise": 500000, "threshold_pct": 80,
      "spent_paise": 520000, "remaining_paise": -20000,
      "over_paise": 20000, "usage_bp": 10400, "status": "over",
      "days_left": 13, "elapsed_bp": 6000, "pace": "ahead",
      "daily_paise": 0, "projected_paise": 866667, "guidance": "review"
    }],
    "expenses": [
      {"id":5,"budget_id":1,"amount_paise":100000,"expense_date":"2026-04-18","note":""},
      {"id":4,"budget_id":1,"amount_paise":70000,"expense_date":"2026-04-18","note":""},
      {"id":3,"budget_id":1,"amount_paise":75000,"expense_date":"2026-04-15","note":"Vegetables and fruit"},
      {"id":2,"budget_id":1,"amount_paise":95000,"expense_date":"2026-04-08","note":"Canteen lunches"},
      {"id":1,"budget_id":1,"amount_paise":180000,"expense_date":"2026-04-02","note":"Groceries"}
    ]
  }
}
```

Display “Food is ₹200 over budget. Review Food entries before spending more.” Show −₹200, 104%, 60% elapsed, ₹0/day and estimated ₹8,666.67. DELETE /expenses/5 returns the second state directly.

|Food snapshot at ₹5,000 and 80%|spent_paise|remaining_paise|over_paise|usage_bp|status|daily_paise|projected_paise|guidance|
|---|---|---|---|---|---|---|---|---|
|Open|350000|150000|0|7000|safe|11538|583333|daily|
|After ₹700 or correction|420000|80000|0|8400|near|6153|700000|daily|

Both retain days_left 13, elapsed_bp 6000 and pace ahead. Empty live mock with example date follows.

```json
{"mode":"live","today":"2026-04-18","budgets":[],"expenses":[]}
```

## All API failures

```json
{"error":{"code":"invalid","message":"Check the highlighted fields.","fields":{"amount_paise":"Enter ₹0.01 to ₹10,00,000."},"request_id":"req-17"}}
```

code, message and opaque request_id are strings. fields maps input names to one actionable string each, {} for global errors. Use [UX_SPEC](UX_SPEC.md) copy. Never leak tracebacks. No mutation on a reported rejection.

|HTTP|code|Condition|
|---|---|---|
|400|bad_json|Malformed or duplicate keys|
|403|forbidden|Live reset or untrusted origin|
|404|missing|Unknown path, parent or record|
|405|method|Unsupported method including category deletion|
|409|duplicate_name / key_reused / entry_deleted / total_limit|D2, D6 or D1 aggregate cap|
|415|media|Wrong body type|
|422|invalid|Invalid fields, dates, path ID, key or extra parameters|
|503|unavailable|Database busy or health read fails|
|500|internal|Unexpected failure|

## Assumption
- Optional route availability is frozen with the frontend at feature freeze.
