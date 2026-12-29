"""Videoidee und Skript per Sprachmodell. Jede Antwort wird gegen die Markenregeln geprüft und notfalls korrigiert."""
import json
import os
import re
import subprocess
from .config import C, PROJEKTE
from .regeln import ROLLEN, pruefe_skript
from .storyboard import KATALOG, WELT, passt


def _frage(prompt):
    a = C['skript']['anbieter']
    if a == 'claude_cli':
        r = subprocess.run(['claude', '-p', '--output-format', 'text', '--tools', ''], input=prompt, capture_output=True, text=True, timeout=600, cwd='/tmp')
        if r.returncode:
            raise SystemExit(f'Claude-CLI meldet: {(r.stderr or r.stdout)[-600:]}\nAlternative: skript.anbieter in config.yaml ändern.')
        return r.stdout
    if a == 'anthropic_api':
        if not os.environ.get('ANTHROPIC_API_KEY'):
            raise SystemExit('ANTHROPIC_API_KEY fehlt (siehe .env.example)')
        import anthropic
        m = anthropic.Anthropic().messages.create(model=C['skript']['modell'], max_tokens=8000, messages=[{'role': 'user', 'content': prompt}])
        return ''.join(b.text for b in m.content if b.type == 'text')
    raise SystemExit('skript.anbieter steht auf "datei": bitte projekt.json selbst anlegen (Muster: projekte/001-ueber-den-wolken).')


def _json(t):
    m = re.search(r'[\[{].*[\]}]', t, re.S)
    if not m:
        raise ValueError('keine JSON-Antwort')
    return json.loads(m.group(0))


def fruehere():
    T = []
    for p in sorted(PROJEKTE.glob('*/projekt.json')):
        d = json.loads(p.read_text()); T.append(f'- {d.get("titel")} – {d.get("idee", "")}')
    return '\n'.join(T) or '- keine'


REGELN = f"""Du schreibst für den TikTok-Kanal BLUE CITY CHRONICLES (futuristische Städte, Megaprojekte, hypothetische Stadtentwicklungen).
Stil: professioneller deutscher Dokumentarfilm. Ruhig, präzise, bildhaft, spannend. Natürliches, grammatikalisch perfektes Deutsch. Kurze Sätze. Keine Witze, keine englischen Wörter."""


def schreibe(thema, seed):
    kat = '\n'.join(f'- {k}: {v[0]}' + {'alle': '', 'im Freien': ' (nicht unter Wasser oder auf dem Mars)'}.get(v[1], f' (NUR Umgebung "{v[1]}")') for k, v in KATALOG.items())
    prompt = f"""{REGELN}

THEMA: {thema}

Bereits veröffentlicht (nichts davon wiederholen, eigenständige Geschichte erzählen):
{fruehere()}

AUFBAU, genau fünf Szenen:
1 Hook (0–4 s): genau ein Satz, wörtlich beginnend mit „{C['marke']['einstieg']}“, höchstens 13 Wörter, endet mit Fragezeichen. Genau eine Einstellung.
2 Einleitung (4–15 s): Ausgangslage. 2–3 Einstellungen.
3 Entwicklung (15–35 s): wie die Stadt funktioniert, ein Problem führt zur nächsten Lösung. 5–7 Einstellungen.
4 Überraschung (35–50 s): das erstaunlichste Detail, das niemand erwartet. 3–5 Einstellungen.
5 Finale (50–60 s): Gesamtansicht und ein eigener Gedanke oder eine Frage, die nachhallt. Letzte Einstellung ist "finale". Keine Floskeln wie „Folge für mehr“.

REGELN:
- Insgesamt 110 bis 135 Wörter. Zahlen ausschreiben, außer Jahreszahlen.
- Jede Einstellung hat 4 bis 14 Wörter Text. Alle Texte hintereinander ergeben den durchgehenden Sprechertext, Satzzeichen inklusive. Schneide nur an Satz- oder Kommagrenzen.
- Der Text muss zu dem passen, was die Einstellung zeigt. Verwende nur diese Einstellungen, mindestens neun verschiedene, nie zweimal dieselbe direkt nacheinander:
{kat}
- umgebung ist eine von: {', '.join(f'{k} ({v})' for k, v in WELT.items())}
- zeit je Szene: morgen, mittag, abend oder nacht. Finale möglichst abend oder nacht. Höchstens zwei verschiedene Zeiten im Video.
- Die sichtbare Stadt sieht immer so aus: hohe Glastürme, dazwischen eine Hochstraße mit Bäumen, Brücken, eine Schwebebahn, ein Platz mit Brunnen. Unter Wasser und auf dem Mars liegen Hochstraße und Platz unter Glasgewölben, auf offenen Brücken ist dort niemand ohne Schutz. Behaupte nichts, was dem widerspricht. Die Einstellung "bruecke" zeigt Menschen im Freien: unter Wasser und auf dem Mars nicht verwenden, ebenso "kind".
- Technische Aussagen müssen plausibel sein. Erfinde keine realen Messwerte, Studien oder Orte. Halte unter "fakten" fest, was belegt ist und was Annahme ist.

Antworte ausschließlich mit JSON in dieser Form:
{{"titel": "...?", "idee": "ein Satz", "beschreibung": "TikTok-Beschreibung mit 3 bis 5 deutschen Hashtags", "umgebung": "...", "fakten": ["..."],
 "szenen": [{{"nr": 1, "rolle": "Hook", "zeit": "morgen", "einstellungen": [{{"shot": "enthuellung", "text": "..."}}]}}, ...]}}
Rollen in dieser Reihenfolge: {', '.join(ROLLEN)}."""
    frage = prompt
    for versuch in range(4):
        try:
            d = _json(_frage(frage)); f = pruefe_skript(d, list(KATALOG), list(WELT))
            f += [f'Einstellung {e["shot"]} passt nicht zur Umgebung {d["umgebung"]}' for s in d['szenen'] for e in s['einstellungen'] if e['shot'] in KATALOG and not passt(e['shot'], d['umgebung'])]
        except (ValueError, KeyError, TypeError) as x:
            d, f = None, [f'Antwort war kein gültiges JSON: {x}']
        if not f:
            d['thema'] = thema; d['seed'] = seed
            return d
        print(f'  Versuch {versuch + 1}: ' + '; '.join(f))
        frage = prompt + '\n\nDein letzter Entwurf:\n' + json.dumps(d, ensure_ascii=False) + '\n\nBehebe diese Verstöße und antworte wieder nur mit JSON:\n- ' + '\n- '.join(f)
    raise SystemExit('Kein regelkonformes Skript erhalten. Bitte Thema anders formulieren.')


def ideen(n=8):
    return _json(_frage(f"""{REGELN}

Entwickle {n} neue, originelle Videothemen. Jeder Titel beginnt wörtlich mit „{C['marke']['einstieg']}“ und ist eine Frage mit höchstens 13 Wörtern.
Umsetzbare Welten: {', '.join(WELT.values())}. Bereits vorhanden, nicht wiederholen:
{fruehere()}

Antworte nur mit einer JSON-Liste: [{{"titel": "...", "umgebung": "...", "idee": "worin liegt die Überraschung, ein Satz"}}]"""))
