# Financial and calendar rules

## D1 · Inputs and units

INR only. Transport money as integer paise. Accept UI digits with optional point and one or two digits after it. Trim outer whitespace, split digits, pad fractional part on right and concatenate using integer parsing. Reject signs, grouping, exponents, blanks and excess precision without rounding. Require 1–100,000,000 paise per limit or expense. Cap total per budget at 10,000,000,000 paise to keep sums, percentages and projections within exact transport bounds. Reject overflow before writing. Format by integer quotient and two-digit remainder, group rupees from right by three then pairs regardless of browser locale. Suppress .00, retain .05, use −₹1,23,456.78 for negatives. No float conversion of money even for animation.

## D2 · Category identity

One category per monthly budget. Trim and collapse name whitespace, require 1–40 Unicode code points, compare NFKC then casefold within month. Same name in another month is independent. Rename affects that month's entries by reference. Month immutable. Threshold T is whole 1–100 percent, default 80 on create. No category deletion route even if empty. Never cascade expenses.

## D3 · Expense facts

Require an existing budget, positive amount and actual Gregorian date matching its month, no later than server today. Note defaults to empty, trim to 160 code points maximum (reject excess). Reject control characters in names and notes. Keep original expense ID on edit. Derive all amounts from current entries, never from submitted totals.

## D4 · Canonical summary and truth table

Let L be limit, S sum of expenses or zero, R = L − S and O = max(0, −R). Compute one pure status using integer comparisons in this order. Display usage in basis points floor(10000 S / L), trim trailing percentage zeros. For tiny excess displaying 100% show “>100%” when O > 0. For positive usage below one basis point show “<0.01%”. Never compare rounded percentages.

|Condition|Code and label|Test S in paise for L=500000, T=80|
|---|---|---|
|S > L|over · Over budget|500001, 520000|
|S ≤ L and 100 S ≥ T L|near · Near limit|400000, 420000, 500000|
|100 S < T L|safe · Safe|0, 399999|

At 100% show ₹0 left and no excess. At T=100 only equality is near. Zero L fails before calculation.

## D5 · Periods

Capture server date once per request in fixed IST UTC+05:30. Support January 2000 through the current month. Use [first day, next first day) including Gregorian leap rules. Backdating into another month requires selecting that month's budget. Validate destination before moving, remove original contribution and add replacement in one transaction, even for same-budget edits. Return both summaries. Sort entries newest date then highest ID. Refresh on tab return or month rollover, defer while a write is pending. Older months remain editable.

## D6 · Repeat requests

For an interrupted create, retain the draft and key in memory until resolved. If the page reloads, inspect recent entries before creating another intent. Do not silently generate a replacement key for an uncertain save. After a confirmed validation rejection the user may correct and submit a new intent.

Generate a UUIDv4 per expense-create intent. Lock before checking the durable key. Compare canonical validated fields including trimmed note and defaults. Replay identical submissions with current ledger and original ID even after edit. Changed valid payload or deleted original conflicts. Keep receipts until demo reset. Failed transactions consume no key. Disable submit in flight. After ambiguous results retry unchanged with same key, reconcile other mutations via ledger before resubmitting. Reset invalidates drafts and starts a new session.

## D7 · Reproducible mode

Live starts empty and never auto-imports. Demo uses separate disk file and fixed today 2026-04-18, visible on screen. First demo initialization and explicit full reset use exactly this set. No append import. Reopening retains edits.

|ID|April date|Food note|Amount|
|---|---|---|---|
|1|02|Groceries|₹1,800|
|2|08|Canteen lunches|₹950|
|3|15|Vegetables and fruit|₹750|

Budget ID 1, Food, April 2026, ₹5,000, T=80. Add on April 18 in order.

|Action|Spent|Remaining|Usage|Status|Over|Daily|Estimated final|
|---|---|---|---|---|---|---|---|
|Open|₹3,500|₹1,500|70%|Safe|₹0|₹115.38|₹5,833.33|
|+₹700|₹4,200|₹800|84%|Near limit|₹0|₹61.53|₹7,000|
|+₹1,000|₹5,200|−₹200|104%|Over budget|₹200|₹0|₹8,666.67|
|Delete last|₹4,200|₹800|84%|Near limit|₹0|₹61.53|₹7,000|

## D8 · Time and estimates

N = calendar days, d = day number. Treat today as one observation for pace and still available for spending. Days left k = N − d + 1. Marker floor(10000 d / N) basis points. Compare S N with L d exactly for ahead, equal or behind. A uniform rate is a reference, so irregular bills can be ahead while Safe. Safe daily paise = floor(max(R,0)/k). Project S N / d rounded half up to paise by quotient and remainder (increment if twice remainder ≥ d). Estimate assumes unchanged average and may be volatile early. First day uses d=1, k=N. Last uses d=N, k=1. Zero spent yields zero projection. Closed months have k=0 and null time metrics. April fixture has k=13 and 60% elapsed.

## D9 · Preview

Run D3–D5 and D8 with one hypothetical addition against a read snapshot. No key, reservation or persistence. Recompute on save. Add only.

## D10 · Recovery

Current month only. Over gives review-excess guidance, R=0 gives pause, otherwise near or ahead gives daily cap, including zero if less than a paisa per day. Otherwise no suggestion. See UX_SPEC for wording.

## D11 · Trust

Only committed results replace visible data. Render text literally. Never infer success from elapsed time or preview.

## Assumption
- One local timezone and one operator. A new tab after a reset must reload before writing.
