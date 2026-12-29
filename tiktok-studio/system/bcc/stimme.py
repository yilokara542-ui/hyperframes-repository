"""Deutsches Voiceover mit fester Markenstimme und Zeitmarken je Wort."""
import base64
import difflib
import json
import os
import re
import requests
from .config import C


def _norm(w):
    return re.sub(r'[^\wäöüß]', '', w.lower())


def _elevenlabs(pr):
    s = C['stimme']; text = pr.text(); bau = pr.d.get('format') == 'bau'
    if bau:                                              # Tempo entsteht beim Sprechen, nicht durch Beschleunigen
        text = ' '.join((s['regie_bau'] + ' ' if i % 3 == 0 else '') + t for i, t in enumerate(text.split('\n\n')))
    r = requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{s["voice_id"]}/with-timestamps', params={'output_format': 'mp3_44100_192'},
                      headers={'xi-api-key': os.environ['ELEVENLABS_API_KEY']}, timeout=300,
                      json={'text': text, 'model_id': s['modell_bau'] if bau else s['modell'], 'voice_settings': dict(stability=s['einstellungen_bau']['stability'], similarity_boost=s['einstellungen_bau']['similarity']) if bau else s['einstellungen'], 'seed': s['seed']})
    if r.status_code != 200:
        raise SystemExit(f'ElevenLabs meldet {r.status_code}: {r.text[:400]}')
    d = r.json(); (pr.ordner / 'audio/stimme.mp3').write_bytes(base64.b64decode(d['audio_base64']))
    a = d['alignment']; W = []; wort = ''; t0 = t1 = 0; regie = False
    for c, x, y in zip(a['characters'], a['character_start_times_seconds'], a['character_end_times_seconds']):
        regie = regie or c == '['                        # Regieanweisungen werden nicht gesprochen
        if regie:
            regie = c != ']'; continue
        if c.isspace():
            if wort:
                W.append(dict(text=wort, start=t0, end=t1)); wort = ''
        else:
            if not wort:
                t0 = x
            wort += c; t1 = y
    if wort:
        W.append(dict(text=wort, start=t0, end=t1))
    pr.json('audio/woerter_roh.json', {'words': W})


def erzeuge(pr):
    a = C['stimme']['anbieter']; da = (pr.ordner / 'audio/stimme.mp3').exists() and (pr.ordner / 'audio/woerter_roh.json').exists()
    if not da:
        if a == 'datei' or not os.environ.get('ELEVENLABS_API_KEY'):
            (pr.ordner / 'audio/sprechertext.txt').write_text(pr.text())
            raise SystemExit(f'''Voiceover fehlt. Zwei Wege:
  1. ELEVENLABS_API_KEY in .env eintragen, dann läuft dieser Schritt automatisch.
  2. In Claude mit dem ElevenLabs-Connector erzeugen (Stimme {C["stimme"]["voice_id"]}) und ablegen als
     {pr.ordner}/audio/stimme.mp3 und {pr.ordner}/audio/woerter_roh.json
  Sprechertext: {pr.ordner}/audio/sprechertext.txt''')
        _elevenlabs(pr)
    return zeitplan(pr)


def zeitplan(pr):
    """Ordnet jedem Skriptwort seine Zeit zu und berechnet daraus die Länge jeder Einstellung."""
    roh = [w for w in pr.json('audio/woerter_roh.json')['words'] if w.get('type', 'word') == 'word']
    E = pr.shots(); soll = [(w, i) for i, e in enumerate(E) for w in e['text'].split() if _norm(w)]
    m = difflib.SequenceMatcher(None, [_norm(w) for w, _ in soll], [_norm(w['text']) for w in roh], autojunk=False)
    Z = [None] * len(soll)
    for b in m.get_matching_blocks():
        for k in range(b.size):
            Z[b.a + k] = roh[b.b + k]
    treffer = sum(z is not None for z in Z) / len(Z)
    if treffer < .9:
        raise SystemExit(f'Voiceover passt nicht zum Skript (nur {treffer:.0%} der Wörter erkannt). audio/ leeren und neu erzeugen.')
    W = []
    for k, (w, i) in enumerate(soll):
        if Z[k]:
            s, e = Z[k]['start'], Z[k]['end']
        else:                                            # Lücke zwischen den Nachbarn verteilen
            v = next((Z[j]['end'] for j in range(k - 1, -1, -1) if Z[j]), 0.); n = next((Z[j]['start'] for j in range(k + 1, len(Z)) if Z[j]), v + .4)
            s, e = v, max(n, v + .1)
        W.append(dict(text=w, start=round(s, 3), ende=round(e, 3), shot=i))
    fps = C['video']['fps']; v = C['video']; l = W[-1]['ende']
    ende = max(l + pr.d.get('nachlauf', v['nachlauf_bau']), v['ziel_sekunden_bau']) if pr.d.get('format') == 'bau' else l + pr.d.get('nachlauf', v['nachlauf'])      # letztes Bild läuft weiter, Video immer über einer Minute
    ab = [0.] + [round(max(0, next(w['start'] for w in W if w['shot'] == i) - .10) * fps) / fps for i in range(1, len(E))] + [round(ende * fps) / fps]
    S = [dict(shot=e.get('shot', f'{i + 1:02d}'), start=round(ab[i], 4), ende=round(ab[i + 1], 4)) for i, e in enumerate(E)]
    pr.json('audio/zeitplan.json', dict(fps=fps, treffer=treffer, woerter=W, shots=S, dauer=ab[-1]))
    return pr.json('audio/zeitplan.json')
