"""Генератор: roles/ + skills/ + models.yaml + AGENTS.md -> dist/<tool>/.

python adapters/generate.py [--tool claude|codex|antigravity|kimi]
Без внешних зависимостей.
"""
import argparse
import io
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.stdout.reconfigure(encoding="utf-8")
import miniyaml  # noqa: E402

KIT = Path(__file__).resolve().parent.parent
DIST = KIT / "dist"
HOME = Path.home()
TOOLS = ["claude", "codex", "antigravity", "kimi", "opencode"]

# Куда ставятся скиллы (нужно для ссылок на mr-template из промптов).
SKILLS_DIR = {
    "claude": "~/.claude/skills",
    "codex": "~/.codex/skills",
    "antigravity": "~/.gemini/config/skills",
    "kimi": "~/.kimi-code/skills",
    "opencode": "~/.config/opencode/skills",
}

# capability -> имена инструментов вендора. None = инструмент не ограничивается/наследуется.
CAPS = {
    "claude": {
        "read": ["Read", "Grep", "Glob"],
        "read-file": ["Read"],
        "edit": ["Edit"],
        "write": ["Write"],
        "shell": ["Bash"],
        "browser": [],  # e2e через node + playwright-core в shell
        "mcp:youtrack-read": ["mcp__youtrack__get_issue", "mcp__youtrack__get_issue_comments",
                              "mcp__youtrack__search_issues", "mcp__youtrack__get_article",
                              "mcp__youtrack__search_articles"],
        "mcp:youtrack-comment": ["mcp__youtrack__add_issue_comment"],
        "mcp:outline-read": ["mcp__outline__search_documents", "mcp__outline__get_document",
                             "mcp__outline__list_documents", "mcp__outline__ask_documents",
                             "mcp__outline__list_collections", "mcp__outline__get_collection"],
    },
    # Antigravity: имена из docs/subagents; поиск по коду — через run_command (rg).
    "antigravity": {
        "read": ["read_file", "run_command"],
        "read-file": ["read_file"],
        "edit": ["edit_file"],
        "write": ["write_file"],
        "shell": ["run_command"],
        "browser": [],
        "mcp:youtrack-read": [], "mcp:youtrack-comment": [], "mcp:outline-read": [],  # TODO: mcpServers в agent.md не проверен, MCP наследуется
    },
    # Kimi: имена по docs (Read, Grep, Glob, Bash, mcp__*); Edit/Write — TODO проверить в /agents.
    "kimi": {
        "read": ["Read", "Grep", "Glob"],
        "read-file": ["Read"],
        "edit": ["Edit"],
        "write": ["Write"],
        "shell": ["Bash"],
        "browser": [],
        "mcp:youtrack-read": ["mcp__youtrack__*"],
        "mcp:youtrack-comment": ["mcp__youtrack__*"],
        "mcp:outline-read": ["mcp__outline__*"],
    },
}


def load():
    models = miniyaml.loads((KIT / "models.yaml").read_text(encoding="utf-8"))
    common = (KIT / "roles" / "_common.md").read_text(encoding="utf-8").strip()
    roles = []
    for p in sorted((KIT / "roles").glob("*.md")):
        if p.name.startswith("_"):
            continue
        meta, body = miniyaml.frontmatter(p.read_text(encoding="utf-8"))
        meta.setdefault("capabilities", [])
        roles.append({"meta": meta, "body": body.replace("{{COMMON}}", common)})
    return models, roles


def tools_for(tool, caps):
    out = []
    for c in caps:
        for name in CAPS[tool][c]:
            if name not in out:
                out.append(name)
    return out


REVIEW_FORMAT = (KIT / "roles" / "_review-format.md").read_text(encoding="utf-8").strip()
DELEGATION = (KIT / "roles" / "_delegation.md").read_text(encoding="utf-8").strip()


def subst(text, tool):
    return (text.replace("{{REVIEW_FORMAT}}", REVIEW_FORMAT)
                .replace("{{E2E_DIR}}", (KIT / "tools" / "e2e").as_posix())
                .replace("{{SKILLS_DIR}}", SKILLS_DIR[tool]))


# ---------- разрешение моделей ----------
def resolve(models, tool, meta, lite=False):
    """Возвращает строку модели для роли (обычная или lite) и effort."""
    cfg = models["tools"][tool]
    cls = meta.get("lite_class") if lite else meta["model_class"]
    if lite and not cls:
        return None
    if lite and str(cfg.get("native_downgrade", "true")).lower() == "false":
        return None
    ov = (cfg.get("role_overrides") or {}).get(meta["name"], {})
    if tool == "claude":
        model = ov.get("lite" if lite else "model") or cfg["classes"][cls]["model"]
        return {"model": model, "effort": None, "class": cls}
    c = cfg["classes"][cls]
    effort = meta.get("effort") or "medium"
    if tool == "codex":
        # Обычный вызов — effort роли (high только у планирования/проверки требований); lite — effort класса.
        if lite:
            effort = c.get("effort", "medium")
        return {"model": c["model"], "effort": effort, "class": cls}
    if tool == "antigravity":
        return {"model": c["tier"], "effort": None, "class": cls}
    return {"model": c.get("model", "inherit"), "effort": None, "class": cls}


# ---------- внешние исполнители ----------
def external_table(tool, models):
    d, own = models["delegation"], models["tools"][tool]["family"]
    rows = ["| Для чего | Провайдер (`providerInstanceId`) | Модель | `options` | Файл роли |", "|---|---|---|---|---|"]
    for key, label in (("explore", "поиск (`codebase-explorer`)"), ("write_simple", "тесты и код, «простая» или простой шаг"),
                       ("worker", "`requirements-analyst`, `mr-writer`, `e2e-tester`"), ("write", "тесты и код, «обычная»"),
                       ("step_lead", "руководитель шага крупной задачи"), ("review", "`code-reviewer`")):
        for c in d[key]:
            # Руководитель шага может быть и своего семейства: важна сила модели, а не независимость.
            if c["family"] != own or key == "step_lead":
                p = d["providers"][c["family"]]
                rows.append(f"| {label} | {p['instance']} | {c['model']} | {c['options']} | `{p['role_file']}` |")
    return "\n".join(rows)


def has_lite_agents(tool):
    return tool in ("codex", "antigravity")


# ---------- рендер агентов ----------
def render_claude_agent(m, r, models):
    meta = r["meta"]
    res = resolve(models, "claude", meta)
    tools = ", ".join(tools_for("claude", meta["capabilities"]))
    head = f"---\nname: {meta['name']}\ndescription: {meta['description']}\ntools: {tools}\nmodel: {res['model']}\n---\n"
    return {f"agents/{meta['name']}.md": head + subst(r["body"], "claude")}


def _toml_ml(s):
    assert "'''" not in s, "в промпте не должно быть '''"
    return "'''\n" + s.strip() + "\n'''"


def _toml_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render_codex_agent(m, r, models):
    meta, out = r["meta"], {}
    for lite in (False, True):
        res = resolve(models, "codex", meta, lite)
        if not res:
            continue
        name = meta["name"] + ("-lite" if lite else "")
        desc = meta["description"] if not lite else f"Вариант {meta['name']} для простых задач (класс {res['class']}). " + meta["description"]
        body = subst(r["body"], "codex")
        if meta.get("read_only"):
            body = "Режим: только чтение. Не изменяй файлы репозитория (кроме своего отчёта в `.claude/work/`).\n\n" + body
        out[f"agents/{name}.toml"] = (
            f"# Сгенерировано agent-kit из roles/{meta['name']}.md — не править вручную.\n"
            f"name = {_toml_str(name)}\ndescription = {_toml_str(desc)}\n"
            f"model = {_toml_str(res['model'])}\nmodel_reasoning_effort = {_toml_str(res['effort'])}\n"
            f"developer_instructions = {_toml_ml(body)}\n")
    return out


def render_agy_agent(m, r, models):
    meta, out = r["meta"], {}
    for lite in (False, True):
        res = resolve(models, "antigravity", meta, lite)
        if not res:
            continue
        name = meta["name"] + ("-lite" if lite else "")
        desc = meta["description"] if not lite else f"Вариант {meta['name']} для простых задач. " + meta["description"]
        tools = tools_for("antigravity", meta["capabilities"])
        head = (f"---\nname: {name}\ndescription: {_toml_str(desc)}\nmodel: {res['model']}\n"
                f"subagent: true\nmainAgent: false\ntools: [{', '.join(tools)}]\n---\n")
        out[f"agents/{name}/agent.md"] = head + subst(r["body"], "antigravity")
    return out


def render_kimi_agent(m, r, models):
    meta = r["meta"]
    tools = tools_for("kimi", meta["capabilities"])
    head = f"---\nname: {meta['name']}\ndescription: {_toml_str(meta['description'])}\ntools: [{', '.join(tools)}]\n---\n"
    return {f"agents/{meta['name']}.md": head + subst(r["body"], "kimi")}


def render_opencode_agent(m, r, models):
    meta = r["meta"]
    res = resolve(models, "opencode", meta)
    deny = (["edit"] if meta.get("read_only") else []) + ["subagent"]
    perms = "".join(f'  - action: {a}\n    resource: "*"\n    effect: deny\n' for a in deny)
    head = (f"---\ndescription: {_toml_str(meta['description'])}\nmode: subagent\nmodel: {res['model']}\n"
            f"permissions:\n{perms}---\n")
    return {f"agents/{meta['name']}.md": head + subst(r["body"], "opencode")}


RENDER = {"claude": render_claude_agent, "codex": render_codex_agent,
          "antigravity": render_agy_agent, "kimi": render_kimi_agent, "opencode": render_opencode_agent}


# ---------- скиллы ----------
def pipelines(meta):
    p = meta.get("pipeline") or "deliver"
    return p if isinstance(p, list) else [p]


def review_table(tool, models, roles):
    rows = ["| Агент | Модель |", "|---|---|"]
    for r in roles:
        if "review" in pipelines(r["meta"]):
            x = resolve(models, tool, r["meta"])
            rows.append(f"| {r['meta']['name']} | {x['model']}" + (f" ({x['effort']})" if x.get("effort") else "") + " |")
    if tool == "kimi":
        rows.append("\nВ Kimi Code все агенты работают на модели главной сессии.")
    return "\n".join(rows)


def model_table(tool, models, roles):
    rows = ["| Агент | обычная | простая |", "|---|---|---|"]
    for r in roles:
        meta = r["meta"]
        if "deliver" not in pipelines(meta):
            continue
        n = resolve(models, tool, meta)
        l = resolve(models, tool, meta, lite=True)
        fmt = lambda x: x["model"] + (f" ({x['effort']})" if x.get("effort") else "")
        if meta["name"] == "requirements-analyst":
            rows.append(f"| {meta['name']} | {fmt(n)} (не понижается никогда) | {fmt(n)} |")
            continue
        if l and tool not in ("kimi", "opencode"):
            simple = f"**{meta['name']}-lite** → {fmt(l)}" if has_lite_agents(tool) else f"**`model: {l['model']}`**"
        else:
            simple = fmt(n)
        rows.append(f"| {meta['name']} | {fmt(n)} | {simple} |")
    return "\n".join(rows)


DOWNGRADE = {
    "claude": ("В Claude нативного понижения нет: Sonnet не используется. Дешёвую работу отдавай внешнему исполнителю (таблица выше); недоступен — нативный агент на своей модели (Opus), параметр `model` не передавай.",
               "без параметра `model`"),
    "codex": ("Понижение — вызвать вариант `<агент>-lite` вместо `<агент>` (у него модель и effort класса lite). Для «обычной» — основной агент.",
              "основной агент без `-lite`"),
    "antigravity": ("Понижение — вызвать вариант `<агент>-lite` (уровень модели ниже). Для «обычной» — основной агент. Уровни pro/flash — см. models.yaml (проверка раскрытия уровней).",
                    "основной агент без `-lite`"),
    "opencode": ("В OpenCode модель субагента задана в его файле, а `fast` и `balanced` — одна модель: отдельного понижения для «простой» нет. Модель не передавай при вызове и никогда не подставляй `*-free`. Классификацию сложности всё равно записывай в plan.md.",
                 "агент без параметра модели"),
    "kimi": ("В Kimi Code модель субагента выбрать нельзя: все агенты работают на модели главной сессии. Классификацию сложности всё равно записывай в plan.md — она нужна для отчёта и эскалации.",
             "главная сессия на модели из models.yaml"),
}


def render_skill(tool, path, text, models, roles):
    if path.name == "SKILL.md":
        meta, body = miniyaml.frontmatter(text)
        how, restore = DOWNGRADE[tool]
        body = (body.replace("{{DELEGATION}}", DELEGATION)
                    .replace("{{EXTERNAL_TABLE}}", external_table(tool, models))
                    .replace("{{MODEL_TABLE:review}}", review_table(tool, models, roles))
                    .replace("{{MODEL_TABLE}}", model_table(tool, models, roles))
                    .replace("{{DOWNGRADE_HOW}}", how).replace("{{RESTORE_HOW}}", restore))
        if tool not in ("claude", "kimi"):
            body = body.replace("$ARGUMENTS", "<ID из запроса>")
        head = f"---\nname: {meta['name']}\ndescription: {meta['description']}\n"
        if tool == "claude":
            raw = [l for l in text.replace("\r", "").split("\n---\n", 1)[0].split("\n") if l.startswith("argument-hint:")]
            head += "".join(l + "\n" for l in raw)
        return head + "---\n" + subst(body, tool)
    return subst(text, tool)


# (warn_bytes, hard_limit_bytes) для итогового файла глобальных инструкций
INSTRUCTION_LIMITS = {
    "antigravity": (20_000, 24_000),  # 24 KB hard per-file truncation cap
    "codex":       (18_000, 32_768),  # 32 KiB combined global+project cap
    "claude":      (20_000, None),    # @-included AGENTS.md
    "kimi":        (20_000, None),
    "opencode":    (20_000, None),
}


# ---------- инструкции ----------
def render_instructions(tool, models):
    agents = (KIT / "AGENTS.md").read_text(encoding="utf-8")
    kit_ref = "@" + ("~/" + KIT.relative_to(HOME).as_posix() if KIT.is_relative_to(HOME) else KIT.as_posix()) + "/AGENTS.md"
    if tool == "claude":
        overlay = (KIT / "adapters" / "overlays" / "claude.md").read_text(encoding="utf-8")
        return {"CLAUDE.md": f"{kit_ref}\n\n{overlay}"}
    titles = {"antigravity": "Antigravity", "opencode": "OpenCode"}
    if tool in titles:
        overlay = (KIT / "adapters" / "overlays" / f"{tool}.md").read_text(encoding="utf-8")
        agents = agents.rstrip() + f"\n\n## {titles[tool]} Only\n\n" + overlay
    header = "<!-- Generated by agent-kit from AGENTS.md — edit in agent-kit, then run generate + install. -->\n"
    return {"AGENTS.md": header + agents}


def check_instruction_size(tool, files):
    if tool == "claude":
        label = "CLAUDE.md (+AGENTS.md)"
        combined = files["CLAUDE.md"] + "\n" + (KIT / "AGENTS.md").read_text(encoding="utf-8")
    else:
        label = "AGENTS.md"
        combined = files["AGENTS.md"]
    size_bytes = len(combined.encode("utf-8"))
    line_count = len(combined.splitlines())
    warn_bytes, hard_limit = INSTRUCTION_LIMITS[tool]
    status = f"{label}: {size_bytes} B, {line_count} lines"
    if hard_limit and size_bytes > hard_limit:
        sys.exit(f"❌ {tool}: {status} превышает жёсткий лимит {hard_limit} B — сожмите AGENTS.md/overlay.")
    if warn_bytes and size_bytes > warn_bytes:
        print(f"  ⚠ {tool}: {status} превышает рекомендуемый порог {warn_bytes} B")
    return status


def generate(tool):
    models, roles = load()
    out = DIST / tool
    if out.exists():
        shutil.rmtree(out)
    files = {}
    for r in roles:
        files.update(RENDER[tool](tool, r, models))
    for p in sorted((KIT / "skills").rglob("*")):
        if p.is_file():
            rel = "skills/" + p.relative_to(KIT / "skills").as_posix()
            files[rel] = render_skill(tool, p, p.read_text(encoding="utf-8"), models, roles)
    files.update(render_instructions(tool, models))
    for rel, content in files.items():
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(content, encoding="utf-8", newline="\n")
    instr_info = check_instruction_size(tool, files)
    leftovers = [rel for rel, c in files.items() if "{{" in c]
    print(f"{tool}: {len(files)} файлов -> {out} ({instr_info})" + (f"  ⚠ незаполненные шаблоны: {leftovers}" if leftovers else ""))
    return files


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", choices=TOOLS)
    a = ap.parse_args()
    for t in ([a.tool] if a.tool else TOOLS):
        generate(t)
