"""Установка dist/<tool>/ в папку инструмента.

python install.py --tool claude|codex|antigravity|kimi [--dry-run] [--force]

Правила:
- файлы, которых нет, — создаются;
- файлы, поставленные agent-kit раньше и не изменённые руками, — обновляются;
- чужие или изменённые руками файлы — CONFLICT, пропускаются (перезапись только с --force);
- файлы, которые agent-kit ставил раньше, но их больше нет в dist, — удаляются;
- перед любой перезаписью или удалением — копия в backups/<дата-время>/<tool>/.
Учёт поставленных файлов — .state/<tool>.json (хэши).
"""
import argparse
import datetime
import hashlib
import json
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
KIT = Path(__file__).resolve().parent
HOME = Path.home()
TARGET = {
    "claude": HOME / ".claude",
    "codex": HOME / ".codex",
    "antigravity": HOME / ".gemini" / "config",
    "kimi": HOME / ".kimi-code",
    "opencode": HOME / ".config" / "opencode",
}
# Общие папки, которые читают несколько инструментов: agent-kit туда не пишет (конфликт форматов model/tools).
SHARED_FORBIDDEN = [HOME / ".agents" / "agents"]


def sha(p):
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def check_antigravity_duplicates(dst):
    """Предупреждает о посторонних AGENTS.md/GEMINI.md в rules/ и plugins/, съедающих общий бюджет правил."""
    dups = []
    for sub in ("rules", "plugins"):
        root = dst / sub
        if not root.exists():
            continue
        for name in ("AGENTS.md", "GEMINI.md"):
            dups.extend(sorted(root.rglob(name)))
    if dups:
        print("⚠ Найдены дополнительные файлы правил в Antigravity — они тратят общий бюджет 20 000 токенов (defaultRulesBudget) и могут вытеснить главный AGENTS.md:")
        for p in dups:
            print(f"  - {p} ({p.stat().st_size} B)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", required=True, choices=sorted(TARGET))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="перезаписать CONFLICT (с бэкапом)")
    a = ap.parse_args()

    src, dst = KIT / "dist" / a.tool, TARGET[a.tool]
    if not src.exists():
        sys.exit(f"нет {src} — сначала python adapters/generate.py --tool {a.tool}")
    for forbidden in SHARED_FORBIDDEN:
        assert not str(dst).startswith(str(forbidden)), "запись в общую папку запрещена"

    state_file = KIT / ".state" / f"{a.tool}.json"
    state = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    backup_root = KIT / "backups" / stamp / a.tool
    plan, new_state = [], {}

    files = sorted(p for p in src.rglob("*") if p.is_file())
    for p in files:
        rel = p.relative_to(src).as_posix()
        t = dst / rel
        h = sha(p)
        if not t.exists():
            plan.append(("CREATE", rel))
            new_state[rel] = h
        elif sha(t) == h:
            plan.append(("SAME", rel))
            new_state[rel] = h
        elif state.get(rel) == sha(t):
            plan.append(("UPDATE", rel))
            new_state[rel] = h
        elif a.force:
            plan.append(("OVERWRITE", rel))
            new_state[rel] = h
        else:
            plan.append(("CONFLICT", rel))
            if rel in state:
                new_state[rel] = state[rel]
    for rel in sorted(set(state) - {p.relative_to(src).as_posix() for p in files}):
        t = dst / rel
        if t.exists() and sha(t) == state[rel]:
            plan.append(("REMOVE", rel))
        elif t.exists():
            plan.append(("KEEP-MODIFIED", rel))

    for action, rel in plan:
        if action != "SAME":
            print(f"{action:13} {dst / rel}")
    counts = {}
    for action, _ in plan:
        counts[action] = counts.get(action, 0) + 1
    print("Итого:", ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    if any(x == "CONFLICT" for x, _ in plan):
        print("CONFLICT — чужие или изменённые руками файлы; не трогаю. Посмотреть разницу и, если согласны, запустить с --force.")
    if a.dry_run:
        print("--dry-run: ничего не изменено.")
        return

    for action, rel in plan:
        t = dst / rel
        if action in ("UPDATE", "OVERWRITE", "REMOVE") and t.exists():
            b = backup_root / rel
            b.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(t, b)
        if action in ("CREATE", "UPDATE", "OVERWRITE"):
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src / rel, t)
        elif action == "REMOVE":
            t.unlink()
    state_file.parent.mkdir(exist_ok=True)
    state_file.write_text(json.dumps(new_state, ensure_ascii=False, indent=1), encoding="utf-8")
    if backup_root.exists():
        print(f"Бэкап: {backup_root}")
    if a.tool == "antigravity":
        check_antigravity_duplicates(dst)
    print("Готово.")


if __name__ == "__main__":
    main()
