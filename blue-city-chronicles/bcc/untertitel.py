"""Untertitel: weiß, fett, dezenter Schatten, unten mittig, wortgenau zum Voiceover."""
from .config import C


def bloecke(W, mx=None):
    """Teilt an Satzzeichen, höchstens max_woerter pro Einblendung, möglichst gleich lange Blöcke."""
    mx = mx or C['untertitel']['max_woerter']; teile, t = [], []
    bau = C['marke']['einstieg'].split()[0] == W[0]['text']            # Bau-Format: Blöcke enden auch am Schnitt
    for i, w in enumerate(W):
        t.append(w)
        if w['text'][-1] in '.?!:' or (w['text'][-1] == ',' and len(t) >= 3) or (bau and i + 1 < len(W) and W[i + 1]['shot'] != w['shot']):
            teile.append(t); t = []
    if t:
        teile.append(t)
    zus = []                                             # kurze Satzteile zusammenziehen
    for t in teile:
        if zus and zus[-1][-1]['text'][-1] == ',' and len(zus[-1]) + len(t) <= mx:
            zus[-1] = zus[-1] + t
        else:
            zus.append(t)
    aus = []
    for t in zus:
        n = -(-len(t) // mx); k = 0
        for i in range(n):
            g = (len(t) - k + n - i - 1) // (n - i); aus.append(t[k:k + g]); k += g
    return aus


def _zeit(t):
    return f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}'


def _umbruch(w):
    """Zwei möglichst gleich lange Zeilen, wenn es für eine zu lang ist."""
    s = ' '.join(w)
    if len(s) <= 23:
        return s
    i = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(' '.join(w[i:]))), default=None)
    return s if i is None else ' '.join(w[:i]) + '\\N' + ' '.join(w[i:])


def schreibe(pr):
    u, v = C['untertitel'], C['video']; W = pr.json('audio/zeitplan.json')['woerter']; B = bloecke(W, pr.d.get('untertitel_woerter')); L = []
    for i, b in enumerate(B):
        e = b[-1]['ende'] + .25
        if i + 1 < len(B):
            e = min(e, B[i + 1][0]['start']) if B[i + 1][0]['start'] - b[-1]['ende'] > .45 else B[i + 1][0]['start']
        L.append(dict(start=b[0]['start'], ende=round(e, 3), woerter=[w['text'] for w in b]))
    kopf = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {v['breite']}
PlayResY: {v['hoehe']}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Schatten,{u['schrift']},{u['groesse']},&H40000000,&H00000000,&H40000000,&H00000000,0,0,0,0,100,100,0,0,1,5,0,2,90,90,{u['abstand_unten'] - 4},1
Style: Text,{u['schrift']},{u['groesse']},&H00FFFFFF,&H00FFFFFF,&H70000000,&H00000000,0,0,0,0,100,100,0,0,1,1.6,0,2,90,90,{u['abstand_unten']},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    z = []
    for b in L:
        t = _umbruch(b['woerter'])
        z.append(f'Dialogue: 0,{_zeit(b["start"])},{_zeit(b["ende"])},Schatten,,0,0,0,,{{\\blur9\\fad(60,50)}}{t}')
        z.append(f'Dialogue: 1,{_zeit(b["start"])},{_zeit(b["ende"])},Text,,0,0,0,,{{\\fad(60,50)}}{t}')
    (pr.ordner / 'untertitel.ass').write_text(kopf + '\n'.join(z) + '\n'); pr.json('untertitel.json', L)
    srt = lambda t: f'{int(t // 3600):02d}:{int(t // 60) % 60:02d}:{int(t % 60):02d},{int(t * 1000) % 1000:03d}'
    (pr.ordner / 'untertitel.srt').write_text('\n'.join(f'{i + 1}\n{srt(b["start"])} --> {srt(b["ende"])}\n{" ".join(b["woerter"])}\n' for i, b in enumerate(L)))
    return L
