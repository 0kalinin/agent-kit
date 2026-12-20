# Claude Code Only

- **No Sonnet:** never pass `model: sonnet` to subagents. Cheap work goes to external executors via `delegate_task` (order in `models.yaml`); none available → native subagent on its frontmatter model (Opus), without `model`. Native subagents can't spawn agents, so step leads (level 2) run only via `delegate_task`. Details in `deliver-task` skill.
- Slash commands `/deliver-task`, `/e2e`, `/review-mr`, `/review-mr-external`, `/address-review` trigger the same pipelines explicitly.
