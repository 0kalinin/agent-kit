# Только для Claude Code

- **Понижение модели:** для задач, классифицированных как «простая», `test-writer`, `implementer` и `requirements-reviewer` вызываются с `model: sonnet`. При эскалации — вызывать без `model` (модель из frontmatter агента). Подробности — скилл `deliver-task`.
- Команды `/deliver-task`, `/e2e`, `/review-mr`, `/review-mr-external`, `/address-review` — то же, что пайплайн без команд, только явно.
