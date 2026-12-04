"""Минимальный парсер подмножества YAML (без внешних зависимостей).

Поддерживает: словари по отступам, скаляры, строки в кавычках, списки "- x",
однострочные [a, b] и {k: v}, комментарии (# в начале строки или после пробела вне кавычек).
"""


def _strip_comment(line):
    out, q = [], None
    for i, ch in enumerate(line):
        if q:
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"):
            break
        out.append(ch)
    return "".join(out).rstrip()


def _split_flow(s):
    parts, depth, q, cur = [], 0, None, []
    for ch in s:
        if q:
            cur.append(ch)
            if ch == q:
                q = None
            continue
        if ch in "\"'":
            q = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append("".join(cur).strip())
            cur = []
            continue
        cur.append(ch)
    if "".join(cur).strip():
        parts.append("".join(cur).strip())
    return parts


def scalar(s):
    s = s.strip()
    if not s:
        return None
    if s[0] in "\"'" and s[-1] == s[0] and len(s) >= 2:
        return s[1:-1]
    if s.startswith("[") and s.endswith("]"):
        return [scalar(x) for x in _split_flow(s[1:-1])]
    if s.startswith("{") and s.endswith("}"):
        d = {}
        for item in _split_flow(s[1:-1]):
            k, _, v = item.partition(":")
            d[k.strip()] = scalar(v)
        return d
    if s in ("true", "false"):
        return s == "true"
    if s in ("null", "~"):
        return None
    try:
        return int(s)
    except ValueError:
        return s


def loads(text):
    lines = []
    for raw in text.replace("\r", "").split("\n"):
        line = _strip_comment(raw)
        if line.strip():
            lines.append((len(line) - len(line.lstrip(" ")), line.strip()))
    value, _ = _parse(lines, 0, lines[0][0] if lines else 0)
    return value if value is not None else {}


def _parse(lines, i, indent):
    if i >= len(lines):
        return None, i
    if lines[i][1].startswith("- ") or lines[i][1] == "-":
        result = []
        while i < len(lines) and lines[i][0] == indent and lines[i][1].startswith("-"):
            result.append(scalar(lines[i][1][1:]))
            i += 1
        return result, i
    result = {}
    while i < len(lines) and lines[i][0] == indent:
        key, _, rest = lines[i][1].partition(":")
        key = key.strip()
        i += 1
        if rest.strip():
            result[key] = scalar(rest)
        elif i < len(lines) and lines[i][0] > indent:
            result[key], i = _parse(lines, i, lines[i][0])
        else:
            result[key] = None
    return result, i


def frontmatter(text):
    """Возвращает (meta: dict, body: str) для markdown с шапкой --- ... ---."""
    text = text.replace("\r", "")
    if not text.startswith("---\n"):
        return {}, text
    end = text.index("\n---\n", 4)
    return loads(text[4:end]), text[end + 5:]
