# Behavioural acceptance

Each row is a release check for its priority. Apply [domain rules](DOMAIN_RULES.md) and [contract errors](API_CONTRACT.md) to every write. The matching T number in TEST_PLAN exercises each row.

|FR|Behaviour|Given|When|Then|
|---|---|---|---|---|
|FR-01|Create budget · Must|an empty month|a valid unique name and limit are saved without threshold|create at 80% with zero spent. Reject duplicate with 409 and invalid fields with 422.|
|FR-02|Update budget · Must|existing expenses|limit, name or threshold changes|retain entries and recompute status. Reject month changes and duplicate names without mutation.|
|FR-03|Record purchase · Must|Food selected today|the user opens Add, enters 700 and saves|show ₹4,200 and ₹800 left from one write. Invalid amounts or dates leave the dialog open.|
|FR-04|Warn immediately · Must|Food at 70%|writes reach 80%, 100% or one paisa over|return and announce Near limit, Near limit or Over budget respectively with signed balance and exact excess.|
|FR-05|Browse · Must|several periods|month or category changes|show only matching rows in descending date and ID order with days left. Show an empty message for no matches.|
|FR-06|Correct · Must|a saved entry|date or category changes|update both affected summaries atomically. Reject month mismatch or missing target with no changes.|
|FR-07|Remove · Must|Food over by ₹200|last ₹1,000 is removed|restore Near limit and ₹800 left. Cancel preserves state and missing ID returns 404.|
|FR-08|Retry safely · Must|an uncertain save|same key and body arrive twice|keep one expense including concurrent retries. Changed payload returns 409.|
|FR-09|Persist · Must|a committed write|page reloads or process restarts|recover the same entries. On failure show unavailable and never replace with sample.|
|FR-10|Reset sample · Must|demo mode|reset is confirmed twice|produce identical fixture each time. Live mode rejects reset and cancellation sends nothing.|
|FR-11|Compare pace · Should|an active budget|usage exceeds elapsed share|show Ahead and the time marker even when Safe. Equality is On pace. Hide for closed periods.|
|FR-12|Daily allowance · Should|a current month|balance changes|floor usable daily paise including today. Show zero when over and omit on closed months.|
|FR-13|Preview · Should|a valid add draft|amount changes rapidly|display only newest simulated balance and status without writing. Clear invalid drafts and permit save after preview failure.|
|FR-14|Project · Could|current spending|the date or total changes|label the rate estimate separately. Zero yields zero and closed months omit it.|
|FR-15|Guide · Could|an active category|pace or status changes|prioritise excess then depleted funds then daily guidance. Clear stale advice after correction.|
|FR-16|Handle failures · Must|a failed request|the operator checks service health and retries|show ready or unavailable, retain draft and last confirmed data and never announce an unconfirmed write.|

## Assumption
- Optional features ship only after the corresponding checks pass.
