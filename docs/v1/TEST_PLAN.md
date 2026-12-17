# Verification plan

Run against disposable database paths and an injected clock. Recreate D7 before each independent scenario. Record build, environment, actual result, evidence and pass/fail per ID. All targets are unmeasured. Required checks block release. Trim optional features that fail.

|ID|Procedure and expected result|
|---|---|
|T01|Create Food April without threshold → 201, 80%, zero Safe. Repeat with spaces and changed case → 409. Same name in March succeeds. Reject empty, control or 41-character name.|
|T02|Rename and lower fixture limit to ₹3,000 → 200, ₹500 over with same entries. At T=70 original limit yields near. Reject threshold 0, 101, 80.5, duplicate, changed month and unknown ID. DELETE budget → 405. Direct parent removal with children fails.|
|T03|Use three actions to add ₹700. Assert 201 and updated snapshot without GET. Test both inputs at ₹0.01 and ₹10,00,000. Reject 0, negative, one paisa above maximum, 1.005, 1e3, commas, NaN, JSON floats, strings or boolean. Verify ₹0.10 + ₹0.20 = ₹0.30. Reject 161-character note. At aggregate ceiling reject another paisa with 409.|
|T04|Unit vectors below. Check announcements and values from actual write response including exact equality and one paisa over.|
|T05|Filter by month and category, verify descending order including tied dates and empty result. At 18:29 then 18:30 UTC on 31 March verify IST rollover. Test new month on return.|
|T06|Move ₹700 from Food to March Travel ₹1,000 on March 31 → Food 70%, Travel 70%, days 0. Change amount and note in place. Reject April date against March, future, Feb 30, unknown expense or parent. Force failure before commit and verify both unchanged.|
|T07|Cancel removal then delete ID 5 → 200 and recovered summary. Repeat → 404. Verify focus and replay conflict.|
|T08|Send identical key and create body concurrently then after restart → one 201, rest 200 replayed with same ID. Edit then replay returns current ledger. Changed body and deleted target → 409. Missing key → 422. Force rollback and retry succeeds.|
|T09|Reload and restart after edit, compare stored rows. Reopen empty live DB, no sample. Unknown schema refuses startup without modifications.|
|T10|Cancel then confirm reset twice, compare D7 and IDs, next ID 4. Force reset rollback. Live reset 403 and personal rows unchanged.|
|T11|April day 18 compare ₹2,999.99, ₹3,000, ₹3,000.01 → behind, equal, ahead at 6000 bp. Check marker and absence on history.|
|T12|₹800 divided over 13 days gives ₹61.53. At zero or negative balance show ₹0. February 1 in 2024 gives 29 days, 2025 gives 28. Final day allowance equals positive remainder.|
|T13|Preview ₹1,000 at 84% → −₹200 over state, unchanged DB and receipts. Delay first of two drafts, verify latest wins. Clear invalid, close, fail preview and save independently.|
|T14|₹5,200 on April 18 → ₹8,666.67 estimate. One paisa on day 2 of January → 16 paise. Day 1 April ₹100 → ₹3,000. Last day equals actual. Zero → zero. Past → null.|
|T15|D7 advice daily → daily → review → daily. Test exact cap pause, behind and safe no advice, closed period none.|
|T16|Stop service then retry with draft. Busy lock → 503, failed health read → 503, healthy → 200. Reject malformed JSON 400, foreign write 403, unsupported type 415, extra fields 422. Inject 500. Match error envelope and redacted request log. Render HTML-like notes literally and SQL punctuation as data.|

## T04 · boundary inputs for later parametrisation

|Limit paise|Threshold|Spent paise|Expected status|Remaining paise|Over paise|
|---|---|---|---|---|---|
|500000|80|0|safe|500000|0|
|500000|80|399999|safe|100001|0|
|500000|80|400000|near|100000|0|
|500000|80|400001|near|99999|0|
|500000|80|499999|near|1|0|
|500000|80|500000|near|0|0|
|500000|80|500001|over|-1|1|
|500000|100|499999|safe|1|0|
|500000|100|500000|near|0|0|
|3|80|2|safe|1|0|
|3|80|3|near|0|0|

## Non-functional gates

- **Q01 Access** Use Windows Narrator and Edge. Walk create, add, edit, move, delete and reset using only keyboard. Check names, roles, headers, logical order, visible unobscured focus, modal containment and return, linked errors, one final announcement per save and no colour-only meaning. Inspect computed contrast ≥4.5 for normal text, ≥3 for large text and meaningful controls. Check target sizes, text spacing overrides and reduced motion. Record applicable [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/) criteria including A and any failures. Automated checks alone cannot establish conformance.
- **Q02 Layout** Capture 360×800 and 1280×720, 200% text zoom and 320 CSS px reflow. Include empty, busy, errors, long names and maximum amounts under en-US and de-DE. Assert −₹1,23,456.78, no overlap or horizontal page scroll. Apply DESIGN review gates.
- **Q03 Offline** Disable external adapters, keep loopback, clear browser cache, start from local dependencies and run E01. Network must show only loopback and local font/icon/script loads. Preserve console across reloads, require zero errors and unhandled rejections. Separately omit Anime import and test static flow. Disable JS and verify guidance.
- **Q04 Cold start** Record Windows build, CPU, browser and package pins. With prepared venv, stopped process, browser open on blank tab and empty browser cache, time from process launch through first enabled Add and painted D7 values using timestamped screen recording and immediate local navigation on readiness. Repeat five fresh processes, report all times and maximum. Require each <2 s. Record OS cache conditions.
- **Q05 Latency** On same laptop use a local standard-library HTTP harness, monotonic clock before send through complete response, one client, no reload worker. Warm up ten calls then measure 100 successful calls per shipped method/path with D7 baseline restored outside timing, fresh keys and valid edits. Record errors separately and fail unexpected errors. Report sorted sample 95 per route and pooled nearest-rank p95, all <100 ms. Repeat on 500 entries as a separate scaling probe.

## E01 · timed end-to-end

Start stopwatch, reset April Food ₹5,000 threshold 80%. See ₹3,500 spent, ₹1,500 remaining, 70% Safe. Add ₹700 → ₹4,200, ₹800, 84% Near limit. Add ₹1,000 → ₹5,200, −₹200, 104% Over budget by ₹200. Delete newest → ₹4,200, ₹800, Near limit. Stop before 180 seconds. Compare each D7 metric, inspect one write response per mutation and no extra status reads. Refresh, restart and confirm corrected result.

## Assumption
- Performance gates apply to the small demo workload on the actual presentation laptop.
