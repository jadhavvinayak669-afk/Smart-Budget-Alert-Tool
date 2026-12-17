# Architecture

One loopback FastAPI service serves local assets, thirteen history-safe paths and same-origin JSON. app/portal.py handles auth, sessions, versioned writes and error handling. app/finance.py validates account mutations and builds summaries using app/domain.py. app/db.py supplies SQLite transaction boundaries and the legacy reader. tests/legacy.py isolates the original contract.

Small personal ledgers fit in a single JSON document per account. Server session lookup determines its owner. Write transactions begin immediately, compare the submitted version, validate mutations and update one account atomically. Rejected operations never replace confirmed data. Full snapshots simplify immediate consistency at the cost of linear transfer size and a single SQLite writer. Normalise high-volume records before scaling.

The frontend uses native DOM components and delegated events around one snapshot. Earlier Alpine directives were tightly coupled to one table. A second reactive runtime would duplicate chart and dialog lifecycle work. No Node or React build is required. Chart.js, Lucide, Anime and fonts are local. The account environment variable LEDGER_HOME selects a storage directory, never a request parameter.

Only run on a trusted local machine. No TLS, remote hosting, encrypted database, external identity verification or unattended mobile listener. Treat local files and backups as sensitive. Structured logs contain route, status and duration only.
