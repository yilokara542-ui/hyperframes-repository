"""Qualitätsprüfung: messbare Regeln, Gesamtwert und Originalitätscheck innerhalb der eigenen Bibliothek."""
import math
import re
from collections import Counter

from .framework import is_last_part, script_text, sentences, target_words, word_count

THRESHOLD = 75
SIMILAR = 0.45
SCORE_KEYS = ("hook", "tension", "originality", "clarity", "emotion", "visual", "twist", "cliffhanger")
WEAK_STARTS = ("stell dir vor", "hallo", "heute erzähle", "es war einmal", "willkommen", "imagine", "hello", "today i", "once upon")
# Kleine Sperrliste bekannter geschützter Figuren und Marken; das Sprachmodell bekommt dieselbe Regel zusätzlich als Vorgabe
PROTECTED = ("harry potter", "hogwarts", "voldemort", "spider-man", "spiderman", "batman", "superman", "iron man", "darth vader", "star wars", "jedi", "mickey", "minnie", "pikachu", "pokemon", "pokémon", "elsa", "shrek", "minion", "sherlock holmes", "james bond", "freddy krueger", "pennywise", "jigsaw", "squid game", "stranger things", "demogorgon", "slenderman", "huggy wuggy", "freddy fazbear", "naruto", "goku", "super mario", "barbie", "terminator", "hannibal lecter", "chucky", "momo challenge", "coraline")
_STOP = set("der die das den dem des ein eine einen einem einer und oder aber ist sind war du dein deine deinem deinen dir dich er sie es ich wir ihr nicht kein keine zu in im an am auf aus mit von vom für bei nach vor über unter um dass als wie wenn nur noch schon auch so sich the a an and or but is are was you your he she it i we they not no to of on at from with for by as that this his her its".split())


def check_rules(script: dict, params, part: int = 1) -> list[str]:
    """Harte Regeln, die ein Programm sicher erkennt. Leere Liste = alles in Ordnung."""
    beats = script.get("beats", [])
    if not beats:
        return ["Das Skript ist leer"]
    issues: list[str] = []
    order = [b["section"] for b in beats]
    text = script_text(script)
    if order[0] != "hook":
        issues.append("Das Skript beginnt nicht mit dem Hook")
    hook = beats[0]["text"].strip()
    first = sentences(hook)[0] if hook else ""
    if word_count(first) > 16:
        issues.append(f"Der erste Satz ist mit {word_count(first)} Wörtern zu lang für die ersten drei Sekunden")
    if hook.lower().startswith(WEAK_STARTS):
        issues.append("Der Einstieg ist eine Vorrede statt einer Situation")
    for need, name in (("setup", "Setup"), ("escalation", "Steigerung"), ("twist", "Twist")):
        if need not in order:
            issues.append(f"Es fehlt der Abschnitt {name}")
    if is_last_part(params.structure, part):
        if "payoff" not in order:
            issues.append("Es fehlt die Auflösung")
        if "cliffhanger" in order:
            issues.append("Ein Cliffhanger passt nicht zu einem abgeschlossenen Teil")
    elif order[-1] != "cliffhanger":
        issues.append("Der Teil endet nicht mit einer offenen Frage")
    n, goal = word_count(text), target_words(params.length_s, params.language)
    if abs(n - goal) > goal * 0.2:
        issues.append(f"{n} Wörter passen nicht zu {params.length_s} Sekunden, nötig sind rund {goal}")
    seen = Counter(re.sub(r"\W+", " ", s.lower()).strip() for s in sentences(text) if word_count(s) > 3)
    if any(c > 1 for c in seen.values()):
        issues.append("Mindestens ein Satz kommt doppelt vor")
    hits = protected_names(text + " " + script.get("title", ""))
    if hits:
        issues.append("Geschützte Figuren oder Marken: " + ", ".join(hits))
    return issues


def protected_names(text: str) -> list[str]:
    low = text.lower()
    return [p for p in PROTECTED if re.search(rf"(?<!\w){re.escape(p)}(?!\w)", low)]


def total_score(scores: dict, issues: list[str]) -> int:
    """Summe der acht Merkmale auf 100 umgerechnet, je Regelverstoß 4 Punkte Abzug, höchstens 20."""
    raw = sum(max(0, min(10, int(scores.get(k, 0)))) for k in SCORE_KEYS)
    return max(0, round(raw / 80 * 100) - min(20, 4 * len(issues)))


def _terms(text: str) -> Counter:
    words = [w for w in re.findall(r"[a-zäöüß]+", text.lower()) if len(w) > 2 and w not in _STOP]
    grams = [w[:6] for w in words]
    return Counter(grams + [f"{a}_{b}" for a, b in zip(grams, grams[1:])])


def similarity(a: str, b: str) -> float:
    """Kosinus-Ähnlichkeit über Wortstämme und Wortpaare, 0 bis 1."""
    x, y = _terms(a), _terms(b)
    dot = sum(v * y[k] for k, v in x.items() if k in y)
    norm = math.sqrt(sum(v * v for v in x.values())) * math.sqrt(sum(v * v for v in y.values()))
    return dot / norm if norm else 0.0


def shared_sentences(a: str, b: str) -> list[str]:
    key = lambda s: re.sub(r"\W+", " ", s.lower()).strip()  # noqa: E731
    known = {key(s) for s in sentences(b) if word_count(s) > 4}
    return [s for s in sentences(a) if key(s) in known]


def originality(text: str, pattern: str, library: list[dict]) -> dict:
    """Vergleicht mit den eigenen Geschichten. library: [{id, title, text, pattern}]. Fremde Quellen werden nicht durchsucht."""
    ranked = sorted(({"id": o["id"], "title": o["title"], "similarity": round(similarity(text, o["text"]), 2), "same_sentences": len(shared_sentences(text, o["text"])), "same_pattern": bool(pattern and o.get("pattern") and similarity(pattern, o["pattern"]) > 0.7)} for o in library), key=lambda r: -r["similarity"])
    top = ranked[:3]
    warnings = [f"Sehr ähnlich zu „{r['title']}“ ({round(r['similarity'] * 100)} %)" for r in top if r["similarity"] >= SIMILAR]
    warnings += [f"Dasselbe Handlungsmuster wie „{r['title']}“" for r in ranked if r["same_pattern"]][:3]
    names = protected_names(text)
    if names:
        warnings.append("Geschützte Namen gefunden: " + ", ".join(names))
    return {"ok": not warnings, "warnings": warnings, "nearest": top, "compared": len(library)}
