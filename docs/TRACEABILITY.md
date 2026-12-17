# Release coverage

|Area|Implementation|Checks|
|---|---|---|
|Registration, session and isolation|portal.py|test_portal session, throttle, two accounts|
|Budgets, transactions and preview|finance.py, views.js, domain.py|two accounts, domain vectors, screens|
|Dashboard, reports and filters|charts.js|screens, performance|
|Schedules, calendar, transfers and goals|finance.py, views.js|onboarding goals, repeat month end, screens|
|UPI, CSV and notifications|portal.py, finance.py|device CSV, screens|
|Original Food boundaries and migration|domain.py, migrate.py|domain, migration, legacy API tests|

Original FR identifiers and acceptance evidence are retained in v1. No previous measurement applies automatically to this release.
