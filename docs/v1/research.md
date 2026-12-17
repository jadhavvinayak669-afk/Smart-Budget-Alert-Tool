# Evidence and decisions · 17 December 2026

Two batches of six search queries including the unsuccessful first capture. Further checks used direct source pages. Product documentation describes patterns, not measured outcomes. Time estimates below are team planning judgments.

|Source and problem|Adopt|Change and effort|
|---|---|---|
|[YNAB envelopes and zero-based planning](https://support.ynab.com/en_us/getting-started-ynab-basics-and-key-terms-BJCaIHaTZe) make earmarked cash visible and assign available income a job|Show an independent amount left per category|Skip income reconciliation and transfers. One monthly limit per row fits the first slice and cannot guarantee cash availability.|
|[Monarch flex bars](https://help.monarch.com/hc/en-us/articles/32125337244052-Using-Flex-Budgeting) flag spending that may outrun time|Compare fill with today's position|Separate pace from threshold text to preserve Safe at 70%. One SVG marker after integration.|
|[Spendee alerts](https://www.spendee.com/help/budgets/) surface approaching caps at several levels for custom budgets|Warn at a useful boundary|One configurable threshold plus strict overage in the write response avoids scheduling and notification permissions.|
|[Spendee daily allowance](https://www.spendee.com/budget-app/) translates a monthly balance into a choice today|Show days and daily amount|Floor to paise and include today. A single division reuses the balance.|
|[Spendee entry](https://www.spendee.com/expense-tracker/) and [category corrections](https://www.spendee.com/help/) reduce recording friction|Quick manual capture and editable category|Default category and date, reuse one dialog for corrections. Omit bank feeds and bulk editing.|

## Architecture comparison

|Choice|Setup and integration|Debugging, testing and maintenance|Offline and team fit|
|---|---|---|---|
|[Flask with Jinja and fetch](https://flask.palletsprojects.com/en/stable/patterns/javascript/)|Familiar Python and HTML, simple forms|Test client is useful. Live preview and multiple updates need manual DOM coordination or fragment conventions and explicit validation.|Local templates work well, especially for non-JS forms. Two rendering paths cost time here.|
|[FastAPI bodies](https://fastapi.tiangolo.com/tutorial/body/) and [static files](https://fastapi.tiangolo.com/tutorial/static-files/) with Alpine|One typed contract and small script, requires learning directives|Inspect one JSON response, test pure functions and HTTP separately. Watch coercion and stale reactive lists.|Local scripts plus Python wheels. Existing JS and SQL skills transfer. Selected.|
|React and Vite with FastAPI|Build setup and component conventions before first handoff|Extra build and state debugging for one page|Built output can work offline. Node tooling conflicts with constraints. Reject early.|

[Python sqlite3](https://docs.python.org/3/library/sqlite3.html) supports bound parameters. [SQLite transactions](https://www.sqlite.org/lang_transaction.html) allow a single writer and can return busy. Acquire the write lock before checking retries.

## Codex workflow and candidate review

[Instruction discovery](https://developers.openai.com/codex/guides/agents-md/) starts with global instructions then project root through working directory. At each level override wins over AGENTS.md then configured fallback. Closer instructions take precedence within that chain. Keep one short root file. [Repository skills](https://developers.openai.com/codex/skills/) live in .agents/skills/<name>/SKILL.md with name and description plus focused instructions. Review scripts before invocation. [MCP](https://developers.openai.com/codex/mcp/) connects external tools. Avoid adding server permissions or runtime dependencies for this sprint.

Only optional recommendation is the accessibility review in [Web Quality Skills](https://github.com/addyosmani/web-quality-skills), MIT, Codex marketplace support, [updates through August 2026](https://github.com/addyosmani/web-quality-skills/commits/main/). It adds focused keyboard and semantics checks without importing a design framework. Registration command from upstream is `codex plugin marketplace add addyosmani/web-quality-skills` for supported CLI versions. Registration alone does not install the plugin. Allow network access and review time outside the sprint only. Skip unless already available offline. No tooling was installed.

|Other candidate|Decision|
|---|---|
|[frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) and [OpenAI frontend-skill discussion](https://developers.openai.com/blog/designing-delightful-frontends-with-gpt-5-4)|Useful composition guidance. Independent maintenance and reuse terms for both exact skill copies were not established. No import.|
|[DESIGN.md](https://github.com/google-labs-code/design.md)|Apache-2.0 format for persistent design context. Use human-readable token tables and component rules here. No parser or format compliance claim.|
|[Playwright MCP](https://github.com/microsoft/playwright-mcp)|Browser automation could repeat flows but adds server and browser provisioning. Use the installed browser and DevTools.|

[OpenAI frontend guidance](https://developers.openai.com/blog/designing-delightful-frontends-with-gpt-5-4) flags generic composition and excess decoration. Review populated screenshots for repeated cards, unnecessary labels, visually equal actions and ornamental gradients. Require one aligned balance column, one primary action and a labelled pace comparison. For each change read the FR and fixture, change one owned surface, run relevant tests, inspect keyboard focus and both widths, compare Network JSON against visible values and check console and timing before merging. Use [WCAG 2.2](https://www.w3.org/TR/WCAG22/) for manual review.

## Distribution evidence

[Alpine](https://github.com/alpinejs/alpine) and [Anime](https://github.com/juliangarnier/anime) publish MIT sources, [Plex](https://github.com/IBM/plex) OFL 1.1 and [Lucide](https://github.com/lucide-icons/lucide) ISC with inherited notices to preserve. Use local browser distributions, WOFF2 and selected SVGs. Obtain Python distributions from [FastAPI](https://pypi.org/project/fastapi/), [Pydantic](https://pypi.org/project/pydantic/), [Uvicorn](https://pypi.org/project/uvicorn/) and [pytest](https://pypi.org/project/pytest/). See ARCHITECTURE for offline gates.

## Assumption
- Exact Windows wheels, transitive licences, installed browser and offline cache contents remain unverified until staging.
