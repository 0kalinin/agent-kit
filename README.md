# agent-kit

Независимый от вендора набор субагентов, скиллов и личных правил для .NET-разработки (TDD → ревью → e2e → MR).
Из одного источника генерируются конфиги для Claude Code, Codex CLI, Antigravity CLI (agy) и Kimi Code.

## Состав

| Путь | Что это |
|---|---|
| `AGENTS.md` | Личные правила — источник правды для всех инструментов |
| `roles/*.md` | Нейтральные роли: frontmatter (`model_class`, `effort`, `lite_class`, `pipeline`, `capabilities`) + промпт |
| `roles/_common.md` | Общие правила, подставляются в роли вместо `{{COMMON}}` |
| `skills/` | `deliver-task` (+ `mr-template.md`), `e2e`, `review-mr` (своя ветка), `review-mr-external` (ревью чужого MR) |
| `models.yaml` | Классы `strong` / `balanced` / `fast` → модели каждого инструмента, ограничения, TODO |
| `mcp.md` | Какие MCP нужны и где прописаны (без секретов) |
| `adapters/` | `generate.py` (рендер под инструменты), `miniyaml.py`, `overlays/` (правила только для одного инструмента) |
| `tools/e2e/` | Общий e2e-harness: `playwright-core` + установленный Chrome |
| `install.py` | Установка `dist/<tool>` в папку инструмента: `--dry-run`, бэкап, без перезаписи чужих файлов |

## Куда ставится

| Инструмент | Агенты | Скиллы | Правила |
|---|---|---|---|
| claude | `~/.claude/agents/*.md` | `~/.claude/skills/` | `~/.claude/CLAUDE.md` = `@~/Projects/agent-kit/AGENTS.md` + overlay |
| codex | `~/.codex/agents/*.toml` (+ `*-lite`) | `~/.codex/skills/` | `~/.codex/AGENTS.md` (копия) |
| antigravity | `~/.gemini/config/agents/<name>/agent.md` (+ `*-lite`) | `~/.gemini/config/skills/` | `~/.gemini/config/AGENTS.md` (копия + overlay) |
| kimi | `~/.kimi-code/agents/*.md` | `~/.kimi-code/skills/` | `~/.kimi-code/AGENTS.md` (копия) |

В общие папки `.agents/agents/` и `~/.agents/agents/` agent-kit ничего не пишет: их читают и agy, и Kimi, а форматы `model`/`tools` у них несовместимы.

## Установка на новой машине

```
git clone https://github.com/0kalinin/agent-kit ~/Projects/agent-kit
cd ~/Projects/agent-kit/tools/e2e && npm ci && cd ../..
python adapters/generate.py
python install.py --tool claude --dry-run   # посмотреть план
python install.py --tool claude             # поставить
```
Первая установка поверх существующих файлов даёт CONFLICT — сравнить и, если согласны, `--force` (с бэкапом в `backups/`).

## Как обновить роль или правило

1. Правишь `roles/<role>.md`, `skills/…`, `AGENTS.md` или `models.yaml`.
2. `python adapters/generate.py`
3. `python install.py --tool <x> --dry-run`, затем без `--dry-run` для каждого нужного инструмента.
4. Коммит в agent-kit.

Файлы в папках инструментов руками не править — install увидит изменения и пометит их CONFLICT.

## Модели

Политика — в `AGENTS.md` («Экономия моделей»), конкретика и известные ограничения — в `models.yaml`. Названия моделей быстро меняются: перед обновлением сверяться с `codex debug models`, `agy models`, `~/.kimi-code/config.toml`.

## Ревью чужого MR (`review-mr-external`)

Разделение проверено на 4 закрытых MR против замечаний людей (2026-12-04): качество как у ревью целиком на сильной модели, но расход сильной модели почти тот же — основное время уходит на чтение кода, а его не отдать слабой модели без потерь. Поэтому:
- ядро (`mr-reviewer`, strong) не понижается никогда;
- `review-rules-pass` (balanced) — второй независимый взгляд по правилам кода, добавляет полноты;
- требования (`requirements-analyst`, balanced) — с дословными цитатами, ядро ходит в первоисточник только при сомнении;
- оформление и публикация (`review-finalizer` balanced, `review-publisher` fast) — механика.
Если в проекте свои правила ревью или скрипты GitLab — скилл использует их.
