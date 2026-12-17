# BudgetLedger V2 verification

Executed on Windows x64, CPython 3.12 and headless Microsoft Edge. Test accounts and databases only. Legacy v1 evidence is archived separately.

- 66 pytest cases passed in 11.37 s. This count includes legacy regression cases. Current HTTP cases include cookie and account isolation, altered object IDs, expiry, forced invalidation, recovery replay, throttling, cross-origin rejection, pairing and revocation, optional automatic imports, transaction duplicates, a discarded simulation, goals, schedules, stale version rejection and migration with byte-identical source.
- Edge workflow used fresh accounts, one empty and one sample. Verified registration, recovery display, onboarding, snapshots, thresholds, recovery, goal contribution, posting a due bill once, reload, analytics time filters, Food drill-down, a non-persisted simulation and an income mutation. Regular in-app browser checks also exercised login and protected routing.
- Ten authenticated screens × six sizes × two themes. Checked 360×800, 390×844, 768×1024, 1366×768, 1440×900 and 1920×1080 for document overflow. The automated run reported no page or console errors. Browser requests outside the local server were denied. Saved [screens](screens/) include registration-adjacent views, desktop, phone, dark, empty, populated and drawer states. Screens represent different moments in the workflow.
- Found and corrected equal-minute ordering, a low-contrast badge, the migration target binding and overly dark chart grid lines. See DESIGN.md for solid colour contrast.
- Authenticated startup including cold process launch, fresh Edge context navigation, restored ₹800 remaining, available Add transaction, font readiness and two animation frames took 815, 652, 854, 822 and 696 ms. Five restarts used one disposable file. The browser process and OS caches were warm. Measured 100 requests per route after ten warmups with one local client. State p95 5.46 ms, preview p95 5.23 ms. No extrapolation to large histories.

## Remaining checks and limits

- Check Windows Narrator, native high contrast, 200% browser zoom, keyboard-only interaction on every route and the presentation laptop with adapters disabled. Browser automation does not establish WCAG conformity. Desktop and mobile screenshots are samples, not visual certification of every control state.
- Android permission capture, device transport and live bank data are outside the package. Test the paired HTTP client with a trusted adapter before using actual notifications. The included tests use synthetic input.
- Recurring reminders are derived on request, with 31 days of past occurrences and 366 days ahead. No jobs run while closed. One personal ledger per login. Full snapshots target modest histories. A shared computer needs OS-level file protection. No external security assessment was performed.
- CSV input uses exported headers and a single line per entry. Create matching monthly budgets before import. Repeated matching rows abort a batch. Automated tests cover the server batch and rollback, not every spreadsheet dialect or manual file picker.
