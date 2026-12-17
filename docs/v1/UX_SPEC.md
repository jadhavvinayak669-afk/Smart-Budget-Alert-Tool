# One ledger, three dialogs

## Reading and navigation

The header holds BudgetLedger, month, demo date when applicable and a secondary menu for creating budgets and resetting demo. The main region contains a short category register followed by the selected category's expense history. Each category name is a selection button with aria-pressed. Show all categories for the selected month, one expanded detail line and one primary Add expense action. History shows date, note, amount, Edit and Delete. Month input filters the snapshot locally. Select the first matching budget on month change. Keep current selection on writes unless a move or creation selects its destination.

1. Empty month → Create budget → name, monthly limit and editable warning prefilled 80 → Save budget. Show selected new row and “No expenses in {name} this month.” Edit budget reuses dialog with month read-only. If limit falls below spent, show overage immediately.
2. Selected current category → **Add expense** → **type amount** → **Enter**. Three interactions. Focus amount automatically. Category and date are prefilled, note optional. Default to server today, or last day of selected past month with date visible. Changing date across months clears category and lists destination budgets. If none, offer Cancel and Create budget in that month.
3. Edit opens the same form filled from the entry. Save replaces it. Announce source and destination balances for moves. Delete opens confirmation “Delete {amount} from {name} on {date}?” with Cancel and Delete. Reset uses that dialog with “Replace all demo entries with the April sample?” Cancel first. Never show reset in live mode.
4. Preview valid adds after 150 ms idle. Show “After this purchase · {signed balance} remaining · {status}”. Announce the latest settled result politely. Invalidate on every change, close or save, abort or ignore stale responses. No history update. On failure show “Preview unavailable. Save to check the balance.” Save remains available.

## States and copy

|State|Visible response|
|---|---|
|Initial loading|“Opening ledger…” with busy region. Disable writes until loaded.|
|Empty|“No budget for {month} yet.” Create budget replaces Add.|
|Populated|“{name} · {spent} of {limit} spent · {usage} used · {days} days left including today”. Use singular for one. Closed months show “Month ended”.|
|Partial|Keep confirmed rows while saving. “Saving…” Disable duplicate actions. Omit null insights. Missing fonts fall back locally.|
|Safe|“Safe · {remaining} left in {name}.”|
|Near limit|“Near limit · {remaining} left in {name}.” At equality with limit use “Near limit · ₹0 left in {name}.”|
|Over budget|“{name} is {over} over budget.” Keep signed balance separately.|
|Pace|“Ahead of pace”, “On pace” or “Behind pace” plus “{elapsed} of month elapsed”. Show “Estimated month-end spend {projection}” separately.|
|review / pause / daily|“Review {name} entries before spending more.” / “Budget used. Pause new purchases in {name}.” / “Keep {name} to {daily} per day for {days} days.”|
|Write confirmed|Prefix the new status sentence with “Expense saved.”, “Expense updated.”, “Expense deleted.”, “Budget saved.” or “Demo restored.” Replay uses “Already saved.” Add guidance once.|
|Offline server / uncertain result|“Cannot reach the local ledger. Last save unconfirmed. Retry.” Retain draft and same create key. For reads use “Ledger unavailable. Check the local server and retry.” Mark previous data “Last confirmed”. Check health on Retry, then reconcile per D6.|
|No JavaScript|“Enable JavaScript to edit the ledger.” Provide a local service health link. No unsaved form submission.|

### Validation and errors

Show inline at the affected field and a linked error summary. Keep draft on rejection. Substitute server bounds and existing names as text.

|Trigger or code|Message and action|
|---|---|
|required / name / note|“Enter {field}.” / “Use 1 to 40 characters for the category.” / “Use at most 160 characters for the note.”|
|control characters|“Remove control characters from {field}.”|
|amount syntax / range|“Use digits and up to two decimal places.” / “Enter ₹0.01 to ₹10,00,000.”|
|threshold_pct|“Enter a whole percentage from 1 to 100.”|
|month / expense_date|“Choose a month from January 2000 through {current month}.” / “Enter a valid date on or before {today}.”|
|budget_id / mismatch|“Choose a budget for {month}.”|
|invalid / extra or type / invalid key or ID|“Check the highlighted fields.” / “Check {field}.” / “Reload the ledger and check recent entries.”|
|duplicate_name|“{name} already exists in {month}. Edit that budget or change the name.”|
|total_limit|“This would exceed ₹10,00,00,000 in spending. Check the amount.”|
|key_reused / entry_deleted|“This save was already used. Check recent entries before adding again.” / “That expense was deleted. Start a new entry.”|
|missing|“That item is unavailable. Reload the ledger.”|
|forbidden|“This action is unavailable in this session. Check the local app and mode.”|
|bad_json / media / method|“Request unsupported. Reload the page and try again.”|
|unavailable / internal|“Ledger unavailable. Retry shortly.” / “Could not complete the request. Check the ledger. Reference {request_id}.”|

## Access and demonstration

Tab order follows header, selection, primary action, details and history. Use native labelled controls, table headers, Enter/Space activation, Escape to cancel and modal focus containment. Focus first invalid field on error with aria-invalid and aria-describedby. Focus Cancel for destructive prompts. Restore invoker or next row action after deletion, falling back to Add. Keep an active polite status region outside the replaced ledger and a separate assertive error region inside the active surface. Avoid announcing animation frames. Do not close a pending write as cancelled.

At 360 px stack each row into name/status, signed balance, spent/limit and bar. Keep Add in flow immediately after selection. At 1280 px align rows horizontally per DESIGN. No horizontal page scroll.

Rehearse [D7](DOMAIN_RULES.md) Food ₹5,000 at 80%. Start ₹3,500 / ₹1,500 left / 70% Safe. Add ₹700 → ₹4,200 / ₹800 / 84% Near limit. Add ₹1,000 → ₹5,200 / −₹200 / 104% Over budget by ₹200. Delete ₹1,000 → ₹800 left, Near limit. Never show both old and new warnings.

## Assumption
- English interface, INR even when the browser language differs.
