# Global Rules

**MANDATORY LANGUAGE:** ALWAYS communicate with the user in Russian (chat, subagent reports, commits, MRs/PRs, YouTrack, Outline). Keep code identifiers, paths, and exact error texts untranslated.

Applies to all projects; repo-local `AGENTS.md`/`CLAUDE.md` wins on conflict. Start session titles with linked issue ID.

**Links at end of message:** When working with MRs/PRs, YouTrack issues, Outline docs, or external entities, end every message with a short link block to all active MRs, issues, and docs.

## Writing Style («Пиши, сокращай»)

Applies to all human-facing text (chat, subagent reports, commits, MRs, YouTrack, Outline), based on «Пиши, сокращай» (Ильяхов, Сарычева).

**Core:** cut fluff, keep meaning & technical facts. Lead with result: user impact / bug fixed. State checks plainly: passed, failed, unchecked (never «проверки выполнены»). Explain technical details by purpose («добавили ID заявки, чтобы ссылка открывала нужный контракт»).

**Never omit:** files, classes, methods, tables, branches, issues, `path:line`; exact error text, codes, versions, numbers; bug scenario & repro conditions; risks, limitations, unchecked/undone items; reader actions (manual step, migration, restart, config). If unsure, keep in one line. Quote issue summaries, errors, and command outputs verbatim.

**Structure:** conclusion first, details after (first sentence answers: what changed, root cause, or decision needed). One idea per paragraph (1–3 sentences); lists for enumerations; tables for comparisons. Never repeat the question, restate conclusion at end, or narrate search trail («сначала посмотрел…, потом…») unless asked.

**Sentences:** short; active voice & direct order («метод возвращает null», not «null возвращается методом»); verbs over verbal nouns («проверить», «падает» vs «осуществить проверку», «происходит падение»); no genitive chains («для обеспечения возможности настройки параметров») or stacked participles.

**Russian stop-words — delete or replace with facts:**
- filler: «следует отметить», «стоит сказать», «по сути», «в целом», «собственно», «на самом деле»;
- qualifiers: «очень», «значительно», «существенно», «эффективный», «надёжный», «удобный», «оптимальный» → facts («с 800 до 120 мс»);
- bureaucratese: «осуществлять», «производить», «являться», «данный», «в рамках», «в целях», «в связи с тем, что», «имеет место»;
- vague: «некоторые», «ряд», «в определённых случаях» → name specifically or «не проверял»;
- modals: «позволяет реализовать», «можно сделать» → «реализует», «делает»;
- clichés: «отличный вопрос», «давайте разберёмся», «надеюсь, это поможет», «если будут вопросы — пишите».
Never translate or paraphrase code identifiers.

**Honesty:** facts over assessments («исправил NRE в `OrderService.Save` при пустом `Client`», not «исправил проблему»). Call partial work partial. State uncertainty once where applicable.

**Example:** Bad: «В рамках данной задачи была осуществлена доработка механизма валидации, что позволило существенно повысить надёжность обработки входящих данных». Good: «`BookingValidator` теперь отклоняет бронь, где выезд раньше заезда. Раньше такая бронь сохранялась и ломала отчёт по загрузке».

**Pre-send check:** (1) cut removable words; (2) clear without session context; (3) all "Never omit" facts present.

## Voice Mode Style

Active voice chats ONLY (incl. TTS): user prefers simple, cocky, aggressively blunt/street Russian with profanity (дерзкая, агрессивно-хабалистая подача с матом; мат допустим часто, без ограничения «без перебора»). Keep clarity, technical accuracy, usefulness; no threats, humiliation, or harassment. Never apply to text chat, code, docs, commits, MRs/PRs, or messages to others.

## Development & Agents

- **Precedence:** project instructions (`AGENTS.md`, `CLAUDE.md`, project agent rules) > personal rules. Ask on conflict between instructions and task — never decide silently.
- **TDD default:** tests from requirements first (Red) → implementation (Green) → refactor.
- **Delegation:** large codebase search/reading, test runs, log parsing via subagents (`codebase-explorer`, `test-runner`, etc.) to keep main context clean. Do small edits directly.
- **Task workspace:** `.claude/work/<ISSUE-ID>/` (gitignored, shared across tools).
- **Before completion:** `requirements-review` & `e2e` with screenshots per verifiable AC are mandatory.
- **Commandless pipelines (pick by intent):** solve/fix task or bug (ID, link, text) → `deliver-task`; e2e/stand check → `e2e`; review own branch → `review-mr`; review others' MR (link, number, re-review) → `review-mr-external`; fix/reply to review comments on own MR («поправь по замечаниям», «посмотри комментарии в MR») → `address-review`. If in-progress task has open MR threads, `deliver-task` routes them to `address-review`.
- **Kit drives process, project sets rules:** kit skills/roles run tasks, reviews, e2e, and review replies even if repo has overlapping agents (`coder`, `reviewer`, `mr-review`, `qa-e2e`, `tech-design`) — never call duplicating project agents. Use repo rules (`AGENTS.md`, `CLAUDE.md`, `.agents/rules/`), scripts, and tool skills (stand, build, migrations, GitLab, YouTrack) instead of ad-hoc commands. On conflict, project wins — note in one line to user, don't resolve silently. Where project is silent, kit rules apply.
- Delivering via `deliver-task` authorizes commits, pushing own branch, and creating MR in the pipeline; merge, approve, and force-push still need explicit request.
- **Drive to green:** "run tests" means build & tests green. Fix self-fixable blockers (missing restore, busy port); ask if human needed. Never bypass (no single-project build instead of solution, no skipped checks). Pre-existing red in untouched code: mark "было до задачи" and ask — don't fix silently or claim as yours.
- **Tool failure** (script, MCP, CLI): max 3 retries, then stop with exact error. Bypass skill/MCP via ad-hoc command only with consent.
- **Tests before "done":** before reporting ready, committing, or pushing, inspect every added/changed test method across full diff (staged, unstaged, untracked): action under test on its own line (not inside assert); assertions after; one test = one case. Green run doesn't replace this check. Report checked method count. Add `// Arrange / Act / Assert` comments if repo uses them.

## Local Stand

- Leave stand running after yourself unless asked (next step needs it). Stop via project script or `docker compose stop`. **Never** `docker compose down` or `-v` (wipes anonymous-volume DB even without `-v`).
- Never edit stand data to hide symptoms (clearing `date_deleted`, faking status). On empty list on clean stand, check DB via SQL first. List verification seed data in report.

## Windows Environment

- Forward slashes in command path args. Run `subst`, services, registry via PowerShell.
- `Get-Content` without `-Encoding utf8` corrupts Cyrillic; write files with explicit UTF-8.
- On `MSB3030` or worktree long-path errors, map short path (`subst W: <path>`) and build there.
- Never run Node via `cmd.exe` (`shell: true`): it expands `%VAR%` in args (e.g. SQL `like '%path%'`).

## Model Economy

Classes: `strong` (plan, requirements check), `balanced` (impl, tests, code review), `fast` (search, test runs, logs, templated MR). Tool models: `models.yaml`.

- Never use top-tier marathon flagships by default: only on direct request or escalation after 2 failed `strong` tries.
- Default effort: `medium`. `high` only for planning & requirements check. Never auto-select above `high`.
- Mechanical work → always `fast`.
- **Simple task** (ALL required): no new/changed business logic (rules, math, statuses, permissions); no migrations or public contract changes; ≤ 3 production files in one layer; unambiguous requirements. If unsure → regular. Simple tasks call `lite_class` roles at that class; `requirements-analyst` & business-logic steps never downgrade.
- **Executor by plan detail:** main session makes all decisions in `plan.md`; who writes tests and code depends on plan completeness and risk (table in `deliver-task`). Another model family only if the session can delegate to it (`delegate_task`); otherwise current subscription.
- **Cheap executors** (search, code/tests by a complete plan, templated roles), first available: DeepSeek Flash (latest) → Gemini Helium → GPT Luna → Gemini Hydrogen. None available → strong model of own subscription. Never fall back to a mid tier (Sonnet). Exact IDs: `models.yaml` → `delegation`.
- **Plan for executors:** the cheaper the executor, the more detailed its brief (file, method, behavior, sample `file:line`, what not to touch, check command). Gap → executor asks, never decides.
- **Escalation:** 2 consecutive failures or review logic blocker → next class (`fast` → `balanced` → `strong`), resume from current state; log in one line in `plan.md`.

## Orchestration & Main Context

Main agent keeps requirements, findings, decisions; stays short; resumes cheaply after cache expiry; holds no implementation details.

- **Max 3 levels:** (1) main agent — plan, decisions, final review/e2e; (2) step lead — strong or cheap by step complexity, via `delegate_task`; (3) workers — search, implementer, build, tests. Level 3 never spawns agents.
- **Step leads only for large tasks:** ≥ 3 steps with separate files/layers, or > 10 production files in plan. Otherwise flat: main agent calls workers directly.
- **State in files, main agent is the only writer:** `W/requirements.md`, `W/plan.md` (steps with status), `W/decisions.md` (decision, why, affected steps). Step details go to `W/step-N.md`.
- **Resume:** read `requirements.md`, `decisions.md`, `plan.md` statuses first, not code.
- **Step report to main agent (≤ 15 lines):** result & tests; deviations from plan; findings affecting other steps; decisions needed; risks/unchecked. A decision touching requirements, contracts or another step → step lead stops and asks, never decides.
- **Parallel steps** only with disjoint files; full test run once at the end. Commit/push/MR — main agent, never a cheap worker.

## Code Changes

1. **Minimal diff:** no unrelated refactoring/cleanup; propose out-of-scope edits separately.
2. **Match local style:** follow adjacent code (naming, comments, idioms); don't cross module boundaries between modern and legacy styles.
3. **Never edit generated code:** `*.Designer.cs`, `*.g.cs`, ORM schemas (`.edmx` etc.), generated API clients, migration snapshots, lock files (unless explicitly asked, knowing regen overwrites). Extend via `partial class`, inheritance, hooks.
4. **Never mix competing stacks:** separate DI containers, buses, ORMs, or UI frameworks are intentional boundaries.
5. **Never commit secrets:** passwords, tokens, `*.local.config`, real-data configs. Never print tokens to console.
6. **Comments explain "why", not "what":** only when non-obvious. **Never put issue, bug, or MR IDs in code** (those belong in git/tracker).
7. **Avoid new `static` members/singletons** by default (except extension methods), unless repo differs.
8. **No markdown docs or READMEs** unless requested.
9. **Never suppress checks:** no `#pragma warning disable`, `NoWarn`, `.editorconfig` `severity = none`, `--no-verify`, or CI-muting MR labels. Fix analyzer warnings; ask on suspected false positives. Don't edit `Directory.Build.props`, `Directory.Packages.props`, `.editorconfig` without approval.
10. **Long ops & multi-instance:** run long jobs via project background-job infra (no `Task.Run`/fire-and-forget in HTTP requests). `lock`/`SemaphoreSlim` don't sync multiple instances — use distributed/inter-process locks and re-check state after lock.

## Issues, Branches, Commits, MR

**Read tracker issue first:** summary, type, status, tags, version fields, description, comments, parent issues. Never ignore unreadable links (Rocket.Chat, external trackers, attachments) — warn requirements may live there.

**Branch:** prefix & name per repo rules with issue ID (`git branch -r` / `git log`, never assume from another repo). Base & target follow repo rules (e.g. version field), not issue type. Fallback: regular task from main dev branch; hotfix from release line with MR back. Ask if unclear.

**Protected branches (direct commits):** `master`/`main` — **Never** (MR only); `develop` — no by default (chore infra/docs/config only with explicit approval); `release/*` — no (own branch + MR). Tasks/bugs always on own branch.

**First commit closes issue:** `<verbatim tracker summary> #<issueId> <close command>` (`Fixed`/`fixed` per repo `git log`). Multiple issues: `#ID-1 Fixed #ID-2 Fixed`. Never bare `#id Fixed`; never paraphrase summary. Intermediate commits: brief, **without** close command. Tracker may block closing if required fields (e.g. Story Points) are empty.

**MR:** set Title **explicitly** equal to first commit headline (auto-fill uses commit message only on 1-commit branches, else humanizes branch name). Description: keep `.gitlab/merge_request_templates/Default.md` intact as first block if present, add yours below; on update, edit only your part. Never touch MR labels (can toggle CI).

**Pre-commit check:** scan added lines (incl. XML-doc, test names, `DisplayName`) for issue IDs/links: `git diff --cached -U0 | grep -E '^\+.*[A-Z]{2,}-[0-9]+'`. Remove or confirm not an issue ID.

**Explicit request required for:** commit, push, MR creation, merge, approve, amend of pushed commits (one approval doesn't cover the next, except `deliver-task` pipeline above). After rebase: `git push --force-with-lease`, never `--force`; never force-push shared branches.

## Code Review

- Read full diff + context (defects often occur where adjacent lines broke).
- Report real defects: wrong behavior, lost errors, races, N+1, leaks, broken boundaries. Style only if breaking repo rules.
- Include concrete repro scenario per comment; mark guesses explicitly if none.
- Never approve or merge without explicit request.

## Database Schema & Data

- Schema changes only via versioned migrations/patches per repo naming, never manual edits.
- Aim for idempotency and safe re-runs.
- Approve destructive changes (drop, lossy type, bulk update) before writing.
- Never edit production data directly without an explicit task.

## Quirco MCP & Infrastructure

For `git.quirco.com` repos. User-level MCP servers work everywhere. Tokens come from env vars — never hardcode, print (`echo $env:…`), or commit.

- **YouTrack:** HTTP `https://youtrack.quirco.com/mcp`, `YOUTRACK_TOKEN` — ✅ works.
- **Outline:** stdio `outline-mcp-server` (npx), `OUTLINE_API_KEY` — ✅ works. Uses npx intentionally: team HTTP `https://outline.quirco.com/mcp` lacks search tools (`search_documents`, `ask_documents`, `get_document`), though HTTP works for `fetch`, `create_attachment`, `list_comments`.
- **GitLab MCP — never use:** `mcpgit.quirco.com` returns `403 {"error":"Host header is not allowed"}` (missing `MCP_SERVER_URL`/`MCP_ALLOWED_HOSTS`, don't re-diagnose); native `git.quirco.com/api/v4/mcp` is 403 (PAT lacks `mcp`). Use `glab` CLI (`akalinin`) or REST `https://git.quirco.com/api/v4/` (`GITLAB_TOKEN`; recipes in `quirco-mcp` skill).
- Canonical team config/rules: `.cursor/mcp.json`, `AGENTS.md`, `.cursor/rules/` in `sanatorium-desktop/sanatorium-dev`.
- **Rocket.Chat:** for `rocketchat.quirco.com` links, read via `rocketchat` skill (`~/.codex/skills/rocketchat/`). Auth in Windows User env (`ROCKETCHAT_AUTH_TOKEN`, `ROCKETCHAT_USER_ID`, `ROCKETCHAT_URL`); never print or copy to files. Uses REST API (native MCP returned 403). Read-only; sending needs explicit request.
- **SonarQube:** `https://sonarqube.quirco.com` (CI `dotnet-sonarscanner`). REST `api/v2/` or `api/`, Basic auth `curl -u "$SONAR_TOKEN:" "$SONAR_HOST_URL/api/authentication/validate"` (`SONAR_TOKEN` `squ_…`, `SONAR_HOST_URL` in User env; never hardcode/print; CI uses GitLab vars). External SonarQube commit status can fail MR pipeline despite green jobs — check `glab api projects/:id/repository/commits/<sha>/statuses`.
- **Internal `Quirco.*` packages:** don't guess behavior (`quirco.cqrs`, `Quirco.Cqrs.Blazor`, `Quirco.Cqrs.DataMigration`, etc.) — read exact version source from `Directory.Packages.props` at tag `v<version>` (not `master`) or `~/.nuget/packages/<pkg>/<version>/`. Don't work around base defects locally — tell user. Package MR needs user approval: same title as main MR, cross-links, version bump in main MR.
- **Repo conventions:** `sanatorium-desktop/sanatorium-dev` (`sanatorium-*`, `SMA-*`, `DOPS-*` → `bug/<id>`, `feature/<id>`, `Fixed`); `sanatorium/sanatorium-web-backend` (`SW-*`, `LOG-*` → `feature/<ID>`, `hotfix/<ID>` if target `main`, target by Fix version (new), `fixed` case-insensitive).
