# Implementation verification · 17 December 2026

Windows 11 x64 build 26300, CPython 3.12.10, SQLite 3.49.1. Local loopback service. Fixtures use temporary directories or the isolated April demo. Live user data was never used.

## Results

- **58 tests passed** in 3.69 s from an isolated extraction of the offline package into a path containing spaces. A fresh CPython 3.12 venv installed from the included wheelhouse with pip --isolated --no-index --no-cache-dir. pip check found no broken requirements. The smoke tests verify the complete wheel and vendor manifest, local asset references and accessible labels. The ZIP passed CRC checks. No database, machine-specific environment or Python runtime is bundled.
- Domain and HTTP tests cover exact boundaries, validation, period changes, previews, projection, retry races, replay after restart, rollback, stale keys, locked writes, schema refusal, reset and live mode separation. See tests/test_domain.py, tests/test_api.py and tests/test_smoke.py.
- E01 through the in-app browser showed 70% → 84% → 104% → 84% with the expected balances and restored the correction on reload. Enter submitted directly from the amount field. Deletion started on Cancel and returned focus to Add expense. Checked prior month creation, editing, duplicate category error, excess precision, exact 80%, one-paisa overage, Escape and reset. Console inspection showed no warning or error during these checks. Reset restored Food ₹3,500 spent, ₹1,500 remaining.
- Checked rendered layout at 1280 × 720, 360 × 800 and 320 × 740. Native accessibility tree exposed amount focus, inline errors, status updates and controls. This is partial accessibility evidence.
- Implementation uses original hand-drawn SVG icons. Motion polish is limited to the utilisation fill. Other values, history and dialogs update directly. No optional financial feature was cut.

## Browser verification after fixes

The in-app browser loaded instrumented test pages on loopback. The test-only content policy restricted connections and asset sources to the same origin, with data images allowed. This provides application-level isolation. Network adapters remained enabled.

|Check|Observed result|
|---|---|
|Cold process to rendered ledger|689, 597, 625, 581 and 587 ms. Median 597 ms, maximum 689 ms. All five below the 2,000 ms target in this environment.|
|No Anime script, 360 × 800|Reset, add ₹700, add ₹1,000 and delete the last entry restored 84% in 2.587 s of automated interaction.|
|Simulated reduced motion, 1280 × 720|Same sequence in 2.546 s. The test page returned a reduced-motion preference to the app. Both runs reached 70% → 84% → 104% → 84% and returned focus to Add expense. No warnings or errors in the inspected console before the intentional script block.|
|Double-size layout|CSS zoom 2 at 1280 × 720 previously broke the status into individual letters. Container-based layout now keeps Near limit legible. No page overflow at 84% or 104%.|
|Expanded text spacing|At 320 × 740, 0.12 em letter spacing, 0.16 em word spacing, 1.5 line height and 2 em paragraph bottom margins, the overage and amounts remained readable without horizontal page scrolling.|
|Keyboard and accessibility tree|Desktop Spent, Limit and Remaining labels now remain accessible when their visual duplicates are hidden. Tab exposed a visible focused month editor. Status messages are atomic. Expense moves return focus to Add when the source trigger disappears.|
|Scripts blocked|The original fallback disappeared when a policy blocked scripts. Static recovery guidance and a local service link now remain visible. Expected browser policy diagnostics for this deliberate block are excluded from the normal console check.|

Reproduce with `python -m tests.browser_check` from the installed venv. Use the printed URL and follow Next launch four times. Each navigation starts a fresh Python process on a different loopback port with a new temporary database. Timing starts immediately before process creation and ends when the test server receives the browser's timing request after page load, visible ₹1,500, enabled Add expense, font readiness and two animation frames. OS caches were warm and the browser was already running. Different origins and no-store responses avoid asset reuse. The harness uses a pending navigation rather than timing a human opening the URL. The fifth page links to the test variants. The automated interaction timings exclude narration and are not presentation timings.

## HTTP measurements

Run python -m tests.benchmark. One loopback client, fresh connection per observation, ten warmups and 100 timed iterations per route per workload, fixture restored outside timing. One server per workload with access logging off and warning-level logs. The 500-entry probe starts each iteration with 497 additional records. All requests succeeded. Nearest-rank p95 in milliseconds includes JSON reading.

|Route|Sample|500 entries|
|---|---:|---:|
|GET health|17.37|26.11|
|GET ledger|16.44|24.44|
|POST previews|19.92|25.16|
|POST expenses|27.83|30.65|
|PUT expense|26.49|33.55|
|DELETE expense|24.17|26.79|
|POST budgets|26.29|28.64|
|PUT budget|23.91|28.93|
|POST demo/reset|24.57|24.22|
|Pooled|24.57|29.42|

Run python -m tests.startup. Five fresh process launches to a complete ledger response took 0.416, 0.405, 0.387, 0.451 and 0.438 s with normal OS caching. This excludes browser paint and interaction readiness.

## Demo laptop sign-off

These are manual checks. No WCAG conformance or judging-laptop performance claim is made.

- [ ] Confirm event rules permit pre-staged libraries. Install from the ZIP on Windows x64 with CPython 3.12, then disconnect Wi-Fi and Ethernet. Start Demo.cmd and complete E01 from [TEST_PLAN](TEST_PLAN.md) with a fresh browser profile. Check Network for loopback-only traffic and Console for errors. Reopen after restart to confirm the correction.
- [ ] Record five production launches on that machine from process start to visible figures and usable Add expense. Require each below 2 s. Repeat the latency benchmark if the machine differs.
- [ ] In Edge with Windows Narrator, check field names, focus order, one announcement per save, inline errors and focus after moving or deleting entries. Test actual Windows reduced-motion settings, browser zoom at 200%, high contrast and the remaining Q01 criteria. Simulations and accessibility-tree inspection do not verify speech.
- [ ] Rehearse twice with the four speakers using [PLAN](PLAN.md). Keep Food under three minutes and the full presentation including Q&A within five minutes. Reset only the demo ledger before judging.
