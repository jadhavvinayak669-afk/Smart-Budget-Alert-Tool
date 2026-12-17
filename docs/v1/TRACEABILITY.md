# Release coverage

All routes use /api. Owners and cut order follow [PLAN](PLAN.md). See [FR acceptance](FUNCTIONAL_REQUIREMENTS.md), [rules](DOMAIN_RULES.md) and [tests](TEST_PLAN.md). Ledger fields also flow through every committed write. FR-04 applies to all writes, including edits and deletes.

|Requirement|Story|Primary endpoint|Rule|UI|Test|Accountable|Priority|
|---|---|---|---|---|---|---|---|
|FR-01 Create budget|US-1|POST /budgets|D1|Budget form|T01|Backend|Must|
|FR-02 Update budget|US-1|PUT /budgets/{id}|D2|Budget form|T02|Backend|Must|
|FR-03 Record purchase|US-2|POST /expenses|D3|Add dialog|T03|Frontend|Must|
|FR-04 Warn immediately|US-2|POST /expenses|D4|Balance and live region|T04|Business Logic / QA|Must|
|FR-05 Browse|US-3|GET /ledger|D5|Month and category|T05|Frontend|Must|
|FR-06 Correct|US-3|PUT /expenses/{id}|D5|Edit dialog|T06|Backend|Must|
|FR-07 Remove|US-3|DELETE /expenses/{id}|D4|Confirm removal|T07|Frontend|Must|
|FR-08 Retry safely|US-2|POST /expenses|D6|Pending and retry|T08|Backend|Must|
|FR-09 Persist|US-4|GET /ledger|D7|Startup|T09|Leader / Integration|Must|
|FR-10 Reset sample|US-4|POST /demo/reset|D7|Demo menu|T10|Leader / Integration|Must|
|FR-11 Compare pace|US-5|GET /ledger|D8|Pace marker|T11|Business Logic / QA|Should|
|FR-12 Daily allowance|US-5|GET /ledger|D8|Daily line|T12|Business Logic / QA|Should|
|FR-13 Preview|US-6|POST /previews|D9|Draft line|T13|Frontend|Should|
|FR-14 Project|US-7|GET /ledger|D8|Estimate|T14|Business Logic / QA|Could|
|FR-15 Guide|US-7|GET /ledger|D10|Recovery line|T15|Frontend|Could|
|FR-16 Handle failures|US-2|GET /health|D11|Availability banner|T16|Leader / Integration|Must|

Q01–Q03 apply across visible workflows, Q04–Q05 across startup and routes. E01 covers FR-03, 04, 05, 07, 09, 10 and retained insights. FR-16 covers transport errors across all endpoints.

## Residual risk register

|Risk and detection|Fallback|Owner|
|---|---|---|
|Missing Windows wheel or licence at first gate|Use verified local venv or wheel cache. If Python stack unavailable flag a blocker. Do not depend on a network install.|L|
|Alpine or optional assets unavailable|Prefer verified local copies. If Alpine unavailable use a single vanilla render function with same JSON, document exception and cut polish. System fonts or hand-drawn SVG require visual recheck.|F|
|Demo file mixed with personal file|Refuse reset outside explicit demo mode and fail startup on ambiguous configuration. Use disposable demo path only.|L|
|Concurrent retry or busy lock|Use D6 retry after busy resolves. Close extra tabs, reconcile before another action.|B|
|Full snapshot misses p95 on large histories|Keep measured small-workload scope explicit. Future month-scoped reads must refresh both moved budgets.|B|
|Calendar drift or unstable early estimate|Use fixed demo clock, verify live IST separately and cut projection first among insights.|Q|
|Integration slips or effects break focus|Apply cut sequence, return to last verified static flow, retest all Must IDs.|L|
|Local process stops during pitch|Restart demo mode without reset, reload and verify last committed entry before retry.|L|
|Accessibility or timing evidence incomplete|Prioritise core keyboard fixes and record unverified gates. Avoid conformance claims.|Q|

## Assumptions and open decisions
- Team to identify the demo laptop and confirm event permission for pre-staged third-party distributions.
- One local operator and small histories are the intended scope. No product decision blocks implementation after separate authorization.
