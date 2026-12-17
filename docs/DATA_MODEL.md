# SQLite v2

accounts.sqlite3 uses three tables. users has a generated integer id, unique email, password salt and hash, unique recovery and optional device digests, integer version and JSON-valid book text. sessions contains token digest primary key, user foreign key with cascade deletion and expiry. attempts contains login identifier and Unix timestamp. See app/portal.py for exact definitions.

One book contains preferences, month-scoped budgets, dated entries, goals and their movements, schedules, UPI queue and references, rules and notification state. Embedded identifiers resolve exclusively within that book. Calculated summaries, due occurrences and alerts are derived on read. No automatic assignment of pre-authentication records. See README for the explicit v1 import.
