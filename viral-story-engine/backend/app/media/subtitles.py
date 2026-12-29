"""Dynamische Untertitel als ASS: kurze Einblendungen, gesprochenes Wort hervorgehoben, Safe Zone für die TikTok-Oberfläche."""
from pathlib import Path

W, H = 1080, 1920
MARGIN_LEFT, MARGIN_RIGHT = 90, 150  # rechts liegen die Bedienelemente der App
KEEP_WITH_NEXT = {"der", "die", "das", "den", "dem", "ein", "eine", "einen", "und", "in", "im", "zu", "the", "a", "an", "and", "of", "to"}


def chunks(words: list[dict], max_words: int) -> list[list[dict]]:
    """Gruppiert Wörter: Satzende trennt immer, lange Pausen auch, ein Artikel steht möglichst nicht allein am Ende."""
    out: list[list[dict]] = []
    cur: list[dict] = []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        full = len(cur) >= max_words or sum(len(x["text"]) + 1 for x in cur) >= 22
        if full and nxt and len(cur) > 1 and w["text"].lower() in KEEP_WITH_NEXT:
            out.append(cur[:-1])
            cur = [w]
        elif full or not nxt or w["text"][-1] in ".!?…" or nxt["start"] - w["end"] > 0.45:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def _time(s: float) -> str:
    c = max(0, round(s * 100))
    return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"


def _clean(s: str) -> str:
    return s.replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", " ")


def build(words: list[dict], style: dict, target: Path, total: float) -> list[dict]:
    """words: [{text, start, end}] in Videozeit. Schreibt die ASS-Datei und liefert die Einblendungen."""
    size, y = style.get("size", 74), round(H * style.get("position", 0.66))
    groups = chunks(words, style.get("max_words", 3))
    base, accent = r"\1c&HF2F6F7&", r"\1c&H4AB2F6&"
    lines, cues = [], []
    for gi, g in enumerate(groups):
        start = g[0]["start"]
        end = min(g[-1]["end"] + 0.25, groups[gi + 1][0]["start"] if gi + 1 < len(groups) else total)
        end = max(end, start + 0.12)
        text = [_clean(w["text"].upper() if style.get("uppercase") else w["text"]) for w in g]
        cues.append({"start": round(start, 3), "end": round(end, 3), "text": " ".join(text)})
        pos = rf"\an5\pos({(MARGIN_LEFT + W - MARGIN_RIGHT) // 2},{y})"
        steps = [(w["start"], g[i + 1]["start"] if i + 1 < len(g) else end) for i, w in enumerate(g)] if style.get("highlight", True) else [(start, end)]
        for i, (a, b) in enumerate(steps):
            if b - a < 0.02:
                continue
            pop = r"\fscx92\fscy92\t(0,90,\fscx100\fscy100)" if i == 0 else ""
            body = " ".join((f"{{{accent}}}{t}{{{base}}}" if style.get("highlight", True) and j == i else t) for j, t in enumerate(text))
            lines.append(f"Dialogue: 0,{_time(a)},{_time(b)},Text,,0,0,0,,{{{pos}{base}{pop}}}{body}")
    target.write_text(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Text,Montserrat ExtraBold,{size},&H00F2F6F7,&H00F2F6F7,&H00140F09,&H78140F09,0,0,0,0,100,100,0,0,1,{max(3, size // 16)},2,5,{MARGIN_LEFT},{MARGIN_RIGHT},0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(lines) + "\n", encoding="utf-8")
    return cues
