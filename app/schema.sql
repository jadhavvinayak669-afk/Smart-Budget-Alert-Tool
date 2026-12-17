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
