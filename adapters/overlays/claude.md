# Claude Code Only

- **Model downgrade:** For tasks classified as "simple" and run by native subagents, invoke `test-writer`, `implementer`, and `requirements-reviewer` with `model: sonnet`. On escalation, omit `model` (uses agent frontmatter model). Details in `deliver-task` skill.
- Slash commands `/deliver-task`, `/e2e`, `/review-mr`, `/review-mr-external`, `/address-review` trigger the same pipelines explicitly.
