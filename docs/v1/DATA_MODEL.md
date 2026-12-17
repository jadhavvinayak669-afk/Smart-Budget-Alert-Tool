# SQLite schema contract · version 1

```mermaid
erDiagram
  BUDGET ||--o{ EXPENSE : contains
  EXPENSE o|--o| RECEIPT : identifies
  BUDGET {
    INTEGER id PK
    TEXT month
    TEXT name_key
  }
  EXPENSE {
    INTEGER id PK
    INTEGER budget_id FK
  }
  RECEIPT {
    TEXT request_key PK
    INTEGER expense_id FK
  }
```

DDL specification for [D1–D7](DOMAIN_RULES.md). STRICT tables require SQLite 3.37+. Canonical month and date strings sort lexically.

```sql
CREATE TABLE budget (
  id INTEGER PRIMARY KEY CHECK(id > 0),
  month TEXT NOT NULL CHECK(month GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]'),
  name TEXT NOT NULL CHECK(length(name) BETWEEN 1 AND 40),
  name_key TEXT NOT NULL CHECK(length(name_key)>0),
  limit_paise INTEGER NOT NULL CHECK(limit_paise BETWEEN 1 AND 100000000),
  threshold_pct INTEGER NOT NULL DEFAULT 80 CHECK(threshold_pct BETWEEN 1 AND 100),
  UNIQUE(month,name_key)
) STRICT;
CREATE TABLE expense (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  budget_id INTEGER NOT NULL REFERENCES budget(id) ON DELETE RESTRICT,
  amount_paise INTEGER NOT NULL CHECK(amount_paise BETWEEN 1 AND 100000000),
  expense_date TEXT NOT NULL CHECK(expense_date GLOB '????-??-??'),
  note TEXT NOT NULL DEFAULT '' CHECK(length(note)<=160)
) STRICT;
CREATE INDEX expense_history ON expense(budget_id,expense_date DESC,id DESC);
CREATE TABLE receipt (
  request_key TEXT PRIMARY KEY,
  body_hash TEXT NOT NULL CHECK(length(body_hash)=64),
  expense_id INTEGER UNIQUE REFERENCES expense(id) ON DELETE SET NULL
) STRICT;
```

Use positive generated IDs. Only reset assigns fixed fixture IDs. Unique budget index also supports month selection. Unique expense link allows at most one receipt per created expense. Seed entries have none. Null link is a deleted intent. Hash SHA-256 of UTF-8 compact JSON array [budget_id,amount_paise,expense_date,note] after defaults and trimming, unescaped Unicode, no spaces between elements. No derived financial columns. name_key supports D2 uniqueness. Enforce actual date, parent month, cap and Unicode rules in application. Domain counts Unicode code points.

## Lifecycle

- Enable foreign_keys on every connection before BEGIN, set busy timeout 1000 ms. Use explicit transaction control. Bind every external value to placeholders and keep SQL structure fixed.
- On new file create schema, seed only in demo and set PRAGMA user_version=1 atomically. Reopen v1 without reseeding. Reject unknown versions or existing unrecognised tables, preserve file. Future upgrades require closed-file backup and tested numbered migration in a transaction.
- GET ledger and preview use a consistent read transaction. For writes BEGIN IMMEDIATE, validate current resources and receipts, check prospective sums excluding edited row, apply all changes, build snapshot and commit. Roll back on any exception including commit failure. Missing original on deletion gives 404.
- Reset only selected demo file. Within the write transaction clear receipt, expense, budget in order, clear only expense's sqlite_sequence entry and insert [D7](DOMAIN_RULES.md) with explicit IDs. Return ledger. Failed reset restores prior session. Never accept a path from the client.

## Assumption
- Local disk is writable. Check bundled SQLite version before starting.
