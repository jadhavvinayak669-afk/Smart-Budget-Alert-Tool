# Account API

All requests use loopback. GET /api/health is public. GET /api/state requires an HttpOnly session cookie and returns the current book, version, email, paired flag, today, computed budgets, months, due dates and alerts. Every POST uses application/json and X-Ledger header value 1. Send same-origin browser requests. A failure returns an error string with HTTP 400 validation, 401 missing credentials, 403 cross-origin, 409 version conflict, 429 throttling or 503 unavailable. Never automatically repeat a disputed write.

|POST /api/ suffix|Body fields|
|---|---|
|register, login|email, password, optional remember boolean on login|
|recover|email, code, replacement password|
|logout|empty object|
|password, delete|current plus new password or confirm equal to DELETE|
|pair, unpair|current password, issuance returns code once|
|setup, settings|name, income, limit, target, theme and on setup allocations array of budget objects|
|sample, theme|empty additional fields or theme|
|budget|optional id, name, month, limit, threshold, color, icon|
|copy, transfer|month for copy or id, to, amount for transfer|
|entry, preview|optional id, kind Income or Expense, category budget ID or income source, date, time, amount, merchant, method, note, tags, optional frequency, bill, review, allow|
|remove, dismiss|id of entry or queued import|
|csv|rows array with category names instead of IDs, maximum 500|
|goal, move|name, target, date, saved, color, icon or goal id, amount, optional withdraw|
|bill|name, amount, frequency, date, category name|
|archive|collection budgets, bills or goals and id, toggles state|
|rule, automatic|keyword and category or auto boolean|
|preferences, read|mute array of notification types or ids array|

From setup onward include the latest version in every body. Each accepted mutation returns the updated full snapshot. Preview never increments the version. Use YYYY-MM-DD, YYYY-MM and HH:MM. All money fields are integer paise. The old unowned endpoints are test fixtures only.

## Paired UPI ingestion

POST /api/ingest requires the same custom header plus Authorization Bearer followed by the device token. It returns a queued boolean. No cookie or version is needed. Example schema follows.

```json
{"reference":"stable-provider-reference","merchant":"merchant text","amount":19500,"date":"2026-04-18","time":"12:30"}
```

Only reference is mandatory. Reusing one conflicts with validation. Default is review. Automatic posting requires an explicit preference, a complete amount, date, time and merchant, one active matching budget and no suspected duplicate. Exact saved merchant rules take priority over keyword rules. Ambiguous or incomplete entries stay in Transactions. No note is assumed. Only a trusted local client may use this interface. Do not expose the loopback HTTP port on a network. A phone would require separate notification permission, secure transport and a paired adapter, none bundled here. No Razorpay or bank feed.
