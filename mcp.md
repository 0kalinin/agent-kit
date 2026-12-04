# MCP-серверы

Секретов здесь нет: токены берутся из переменных окружения пользователя (`YOUTRACK_TOKEN`, `OUTLINE_API_KEY`, `GITLAB_TOKEN`). Значения не выводить и не коммитить.

| Сервер | Нужен ролям | Подключение |
|---|---|---|
| youtrack | requirements-analyst (чтение), mr-writer (чтение + комментарий) | HTTP `https://youtrack.quirco.com/mcp` |
| outline | requirements-analyst (чтение) | stdio `npx -y --package=outline-mcp-server@latest -c outline-mcp-server-stdio` |
| gitlab | — не используется: всё через `glab` (см. AGENTS.md) | — |

## Где прописано (на 2026-12-04)

| Инструмент | Файл | youtrack | outline |
|---|---|---|---|
| Claude Code | `~/.claude.json` → `mcpServers` | ✅ | ✅ |
| Codex | `~/.codex/config.toml` → `[mcp_servers.<name>]` | ✅ | ✅ (`outline`, `outline_stdio`) |
| Antigravity | `~/.gemini/config/mcp_config.json` и плагин `quirco` | ✅ | ✅ |
| Kimi Code | `~/.kimi-code/mcp.json` | ✅ | ✅ |

Субагенты во всех инструментах наследуют MCP главной сессии; отдельно для агента сервер не настраивается (в Claude — ограничение по `tools`).

## Имена инструментов (используются адаптерами)

| capability | Claude / Kimi | Codex / Antigravity |
|---|---|---|
| mcp:youtrack-read | `mcp__youtrack__get_issue`, `get_issue_comments`, `search_issues`, `get_article`, `search_articles` | наследуются |
| mcp:youtrack-comment | `mcp__youtrack__add_issue_comment` | наследуются |
| mcp:outline-read | `mcp__outline__search_documents`, `get_document`, `list_documents`, `ask_documents`, `list_collections`, `get_collection` | наследуются |
