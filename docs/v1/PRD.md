# BudgetLedger · Product brief

A monthly statement can reveal overspending too late. Let a person check a category before a purchase, record it and see the exact consequence while correction is still easy.

**Persona** A student managing a monthly food allowance with manual entries on a phone or laptop. The amount left matters more than a chart of past purchases.

|Story|As the spender I want to…|MoSCoW|
|---|---|---|
|US-1|Set or adjust a monthly cap and warning point|Must|
|US-2|Record spending and immediately see the remaining amount and warning|Must|
|US-3|Find and correct mistakes across months and categories|Must|
|US-4|Recover my ledger on restart and demonstrate safely in a separate sample|Must|
|US-5|Compare spending with time and choose a daily allowance|Should|
|US-6|Try a purchase before saving it|Should|
|US-7|See a simple forecast and a recovery suggestion|Could|

Won’t build authentication, bank integrations, multi-currency support, cloud synchronisation, machine learning, income allocation, rollover, scheduled alerts or category deletion. [PLAN](PLAN.md) governs cuts.

## Acceptance on the demonstration laptop

Within 180 seconds from sample opening, show Food ₹5,000 at 80% warning, ₹3,500 spent, ₹1,500 left, 70% Safe. Add ₹700 to show ₹4,200, ₹800 left, 84% Near limit. Add ₹1,000 to show ₹5,200, −₹200 remaining, 104% Over budget by ₹200. Delete that entry to restore 84% and clear overage. Each add takes three interactions. No reload, duplicate or follow-up read. Verify refresh persistence separately.

Score evidence equally out of five per area. Explain the threshold versus time distinction, execute the corrections, show exact integer tests and a single response, then relate ₹800 left to tomorrow's choices. Reserve Q&A within five minutes. [TEST_PLAN](TEST_PLAN.md) defines quality gates.

## Assumptions
- Users enter real purchases themselves. Category limits describe intentions, not verified account funds.
- Demo time is fixed by [DOMAIN_RULES](DOMAIN_RULES.md).
