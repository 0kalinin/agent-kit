# agent-kit

Мои субагенты, скиллы и личные правила для .NET-разработки — один источник для Claude Code, Codex, Antigravity (agy) и Kimi Code.
Правится всё здесь, в папки инструментов попадает через `generate` + `install`.

## 1. Подготовка (один раз на машину)

Нужно: git, Python 3.10+, Node.js, Google Chrome, `glab`, доступ к этому приватному репозиторию.

Переменные окружения Windows уровня User (значения в файлы не записывать):
`GITLAB_TOKEN`, `YOUTRACK_TOKEN`, `OUTLINE_API_KEY`.

```powershell
git clone https://github.com/0kalinin/agent-kit $HOME\Projects\agent-kit
cd $HOME\Projects\agent-kit\tools\e2e; npm ci
cd $HOME\Projects\agent-kit; python adapters\generate.py
```

Проверка GitLab (из папки любого репозитория на git.quirco.com — вне репозитория glab уходит на gitlab.com):

```powershell
glab api user --hostname git.quirco.com
```

Путь `~/Projects/agent-kit` — рекомендуемый: на него ссылается `CLAUDE.md`. Если кит лежит в другом месте, генератор подставит актуальный путь сам; после переноса — заново `generate` + `install`.

Дальше — раздел нужного инструмента. Каждую установку сначала запускать с `--dry-run`.
Если установщик пишет **CONFLICT** — в папке инструмента уже есть свой файл с таким именем: сравнить и, если согласен, повторить с `--force` (старый файл уйдёт в `backups/<дата>/`).

---

## 2. Claude Code

**Установка**

```powershell
cd $HOME\Projects\agent-kit
python install.py --tool claude --dry-run
python install.py --tool claude
```

Ставится в `~/.claude/`: `agents/` (13 агентов), `skills/` (deliver-task, e2e, review-mr, review-mr-external, address-review), `CLAUDE.md` = импорт `@~/Projects/agent-kit/AGENTS.md` + правила только для Claude.

**Донастроить**
1. MCP `youtrack` и `outline` на уровне пользователя — `~/.claude.json` → `mcpServers` (адреса и команды — в [`mcp.md`](mcp.md)).
2. Модель главной сессии — Opus. Агентам модели заданы в их файлах; Sonnet не используется. Дешёвую работу главная сессия отдаёт внешним исполнителям (DeepSeek Flash → Gemini Helium → GPT Luna → Gemini Hydrogen) через `delegate_task` в T3 Code, без них — Opus.
3. По желанию — разрешить без вопросов читающие команды (`git diff`, `git log`, `dotnet test`, `glab api`): `/fewer-permission-prompts` в проекте.

**Проверить** (в новой сессии): `/agents` — 13 агентов; в списке скиллов — 5 скиллов; `/memory` — подключён `~/Projects/agent-kit/AGENTS.md`; `/mcp` — youtrack и outline подключены.

---

## 3. Codex CLI

**Установка**

```powershell
codex update
cd $HOME\Projects\agent-kit
python install.py --tool codex --dry-run
python install.py --tool codex --force
```

Ставится в `~/.codex/`: `agents/*.toml` (13 агентов + варианты `*-lite` для простых задач), `skills/`, `AGENTS.md` (копия общих правил). `--force` нужен, потому что `~/.codex/AGENTS.md` уже есть — старый уйдёт в бэкап; его содержимое уже включено в общий `AGENTS.md` кита.

**Донастроить**
1. MCP — `~/.codex/config.toml` → `[mcp_servers.youtrack]`, `[mcp_servers.outline]`. Субагенты наследуют их от сессии.
2. Модель сессии — `config.toml`: `model = "gpt-6.1-sol"`, `model_reasoning_effort = "medium"`. Не использовать Astra по умолчанию.
3. После `codex update` проверить каталог: `codex debug models`. Если появилась `gpt-6.2-sol` — заменить `gpt-6.1-sol` в [`models.yaml`](models.yaml) и заново `generate` + `install`.
4. Учесть: режим песочницы для отдельного агента не задаётся, он берётся из сессии. «Только чтение» у ревьюеров держится на их инструкциях.

**Проверить**: в сессии Codex попросить «перечисли доступных субагентов» — должны быть `requirements-analyst`, `implementer`, `implementer-lite` и т.д.; модели — в `~/.codex/agents/*.toml`.

---

## 4. Antigravity CLI (agy)

**Установка**

```powershell
cd $HOME\Projects\agent-kit
python install.py --tool antigravity --dry-run
python install.py --tool antigravity --force
```

Ставится в `~/.gemini/config/`: `agents/<имя>/agent.md` (13 агентов + `*-lite`), `skills/`, `AGENTS.md` (общие правила + блок только для agy). `--force` — из-за существующего `AGENTS.md`.

**Донастроить**
1. Войти в аккаунт: `agy` должен быть залогинен (без входа `agy agents` ничего не показывает).
2. Удалить `~/.gemini/config/GEMINI.md`, если он есть: в нём старая копия тех же правил, они будут загружаться дважды.
3. MCP — `~/.gemini/config/mcp_config.json` (или плагин): `youtrack`, `outline`. Если YouTrack пишет об ошибке OAuth — настроить авторизацию по токену.
4. Модель главной сессии: `agy --model gemini-4-neon-medium`. Агентам задаётся только уровень (`pro` / `flash` / `inherit`), конкретную модель и effort для агента указать нельзя. Не использовать Carbon и Argon по умолчанию.
5. Проверить, во что раскрываются уровни `pro` и `flash` (один короткий запуск агента). Если в устаревшие модели — в [`models.yaml`](models.yaml) заменить их на `inherit`.

**Проверить**: в сессии agy — `/agents`; должны быть все агенты кита. Если агент зависает — вероятно, неизвестное agy имя инструмента в его `tools` (сопоставление — в `adapters/generate.py`, `CAPS["antigravity"]`).

---

## 5. Kimi Code

**Установка**

```powershell
cd $HOME\Projects\agent-kit
python install.py --tool kimi --dry-run
python install.py --tool kimi
```

Ставится в `~/.kimi-code/`: `agents/*.md` (13 агентов), `skills/`, `AGENTS.md`. В общие папки `~/.agents/agents/` и `.agents/agents/` кит не пишет — их читает и agy, а форматы несовместимы.

**Донастроить**
1. MCP — `~/.kimi-code/mcp.json` → `mcpServers`: `youtrack`, `outline`.
2. Модель — `~/.kimi-code/config.toml`: `default_model = "kimi-code/k3.1-pro"`, effort `high` (уровня `medium` в Kimi нет). Не использовать `k3`, `k3-256k`, `k3.1-pro-highspeed`.
3. Модель для отдельного агента в Kimi не задаётся — все агенты работают на модели сессии, понижения для простых задач нет.
4. Вызов агентов без подтверждения: `default_permission_mode = "auto"` или разрешающее правило для инструмента `Agent`.

**Проверить**: в сессии Kimi — `/agents`; нет ли предупреждений о неизвестных инструментах (`Edit`, `Write` — если есть, поправить `CAPS["kimi"]` в `adapters/generate.py`).

---

## 5б. OpenCode

**Установка**

```powershell
cd $HOME\Projects\agent-kit
python install.py --tool opencode --dry-run
python install.py --tool opencode --force
```

Ставится в `~/.config/opencode/`: `agents/*.md` (13 агентов на платных `deepseek/*`), `skills/`, `AGENTS.md` (общие правила + блок только для OpenCode). `--force` — из-за прежних копий `AGENTS.md` и скиллов. Свои агенты (`lead`, `coder` …), `opencode.jsonc` и `commands/` кит не трогает.

**Донастроить**
1. Модель главной сессии и `default_agent` — в `opencode.jsonc`. Для рабочего кода — платный `deepseek/deepseek-flash`, не `*-free`: бесплатные модели могут обучаться на присланном коде.
2. В T3 Code — overlay из раздела «DeepSeek через OpenCode в T3 Code».

**Проверить**: в сессии OpenCode список агентов (Tab / `@`) — есть агенты кита; модели — в `~/.config/opencode/agents/*.md`.

---

## 6. Подготовка проекта (один раз на репозиторий)

Агентам нужен раздел «Для агентов» в `AGENTS.md` или `CLAUDE.md` проекта: команды сборки и тестов (с фильтром), как поднять стенд и его адрес, где лежат тестовые учётки (ссылка, не сами данные), конвенции веток, коммитов и MR, миграции, чем гонять e2e.

Руками делать не обязательно: при первой задаче `deliver-task` проверит раздел, покажет дифф недостающего и сохранит после «ок», а также добавит `.claude/work/` в `.gitignore`.

## 7. Как пользоваться

Обычными фразами, в сессии в папке проекта — одинаково во всех инструментах:

| Фраза | Что запускается |
|---|---|
| «почини баг SW-123», «сделай LOG-45» | `deliver-task`: требования → план → тесты → код → два ревью → e2e со скриншотами → MR |
| «прогони e2e по SW-123» | `e2e`: проверка на стенде, обновление MR |
| «проверь мою ветку перед MR» | `review-mr`: два ревью без исправлений |
| «сделай ревью <ссылка на MR>» | `review-mr-external`: черновик → твоё одобрение → финальный текст → второе одобрение → публикация |
| «поправь по ревью», «посмотри комментарии в моём MR» | `address-review`: решение по каждому треду → твоё одобрение → тест и исправление всего класса проблемы → ответы в тредах после второго одобрения |

Рабочие файлы — `.claude/work/<ID>/`, для ревью — `.claude/work/MR-<IID>/`. В Claude то же доступно командами: `/deliver-task SW-123`, `/review-mr-external 2400`.
Если в проекте есть свои агенты для того же (например, `mr-review`), процесс всё равно ведёт кит, а правила, скрипты и скиллы-инструменты проекта он использует внутри; при противоречии правил выигрывает проект.

### Кто пишет код

Главная сессия пишет подробный план и по таблице в `deliver-task` выбирает исполнителя. Если сессия умеет делегировать другому семейству моделей (T3 Code, `delegate_task`) и план полный, тесты и код пишет внешняя модель. Не умеет — всё делают субагенты текущей подписки. Кандидаты — `delegation` в [`models.yaml`](models.yaml). У внешнего инструмента кит тоже должен быть установлен: делегат читает файл роли из его папки.

### DeepSeek через OpenCode в T3 Code

Платный DeepSeek V4.1 Flash ищет по коду и пишет простые задачи. Настроить один раз: **Settings → Providers → OpenCode → Environment variables** → `OPENCODE_CONFIG` = полный путь к [`tools/opencode-t3/opencode.jsonc`](tools/opencode-t3/opencode.jsonc), **Server URL** оставить пустым, затем **Refresh provider status**. Без этого делегат работает как `lead` и отдаёт работу субагентам на бесплатных моделях. Обычный OpenCode вне T3 этот файл не читает.

## 8. Обновление

Правишь файлы кита: `roles/`, `skills/`, `AGENTS.md`, `models.yaml`. Затем:

```powershell
cd $HOME\Projects\agent-kit
python adapters\generate.py
python install.py --tool claude
python install.py --tool kimi
git add -A; git commit -m "<что изменил>"; git push
```

(и `--tool codex`, `--tool antigravity` — для тех, что установлены). На другой машине: `git pull`, затем `generate` и `install`.
Файлы в папках инструментов руками не править — установщик пометит их CONFLICT.

## Что где лежит

| Путь | Что |
|---|---|
| `AGENTS.md` | личные правила — источник правды |
| `roles/` | роли агентов; `_common.md` — общие правила агентов |
| `skills/` | deliver-task (+ `mr-template.md`), e2e, review-mr, review-mr-external, address-review |
| `models.yaml` | классы `strong` / `balanced` / `fast` → модели каждого инструмента, ограничения, TODO |
| `mcp.md` | какие MCP нужны и где прописаны |
| `adapters/` | генератор, `overlays/` — правила только для одного инструмента |
| `tools/e2e/` | общий e2e-набор (playwright-core + Chrome) |
| `install.py` | установка с `--dry-run`, бэкапом, без перезаписи чужих файлов |
