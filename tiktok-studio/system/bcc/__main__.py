"""Dein Hund will … – Bedienung.

  python -m bcc neu                               Idee, Geschichte, Bauplan und Video vollautomatisch
  python -m bcc neu "Trampolin über den Wolken"   dasselbe mit eigenem Wunsch
  python -m bcc skript ["Wunsch"]                 nur Geschichte und Bauplan (dann vorschau oder weiter)
  python -m bcc vorschau 3                        Kontaktbögen mit drei Bildern je Einstellung in ein bis zwei Minuten
  python -m bcc verbessern 3                      eine weitere Sichtprüfung mit automatischer Nachbesserung
  python -m bcc weiter 3                          Projekt fortsetzen (nach Abbruch oder nach manuellem Voiceover)
  python -m bcc ideen [Anzahl]                    neue Wünsche entwickeln und bewerten
  python -m bcc pruefen 3                         nur Qualitätskontrolle und Export
  python -m bcc umgebung                          technische Umgebung prüfen
  python -m bcc stadt "Thema"                     altes Format „Was passiert, wenn eine Stadt plötzlich …“
"""
import sys
from .config import C, PROJEKTE, WURZEL, Projekt


def _skript(thema):
    from . import skript, storyboard
    print('1/6 Idee und Skript', flush=True)
    d = skript.schreibe(thema, 1 + len(list(PROJEKTE.glob('*/projekt.json')))); pr = Projekt.neu(d['titel']); pr.d = d; pr.sichern(); storyboard.schreibe(pr)
    (pr.ordner / 'audio/sprechertext.txt').write_text(pr.text()); print(f'  Projekt {pr.ordner.name}\n\n{pr.text()}\n', flush=True)
    return pr


def _bau(thema):
    from . import skript_bau, storyboard
    print('1/6 Idee, Geschichte und Bauplan', flush=True); pr = skript_bau.schreibe(thema or None); storyboard.schreibe(pr); (pr.ordner / 'audio/sprechertext.txt').write_text(pr.text().replace('\n\n', ' ')); print(f'  Projekt {pr.ordner.name}\n\n{pr.text()}\n', flush=True); return pr


def _vorschau_bau(pr):
    from . import skript_bau, stimme
    if (pr.ordner / 'audio/woerter_roh.json').exists():
        stimme.zeitplan(pr)
    else:
        pr.json('audio/zeitplan.json', skript_bau.schaetze_zeitplan(pr.d))
    print('Kontaktbögen: ' + ', '.join(map(str, skript_bau.bogen(pr.ordner))))


def _pruefe_skript(pr):
    if pr.d.get('serie'):
        from .serie import pruefe_episode
        f = pruefe_episode(pr.d)
        if f:
            raise SystemExit('Episode verletzt Serienregeln:\n- ' + '\n- '.join(f))
        return
    if pr.d.get('format') == 'bau':
        from .blender.bauwelt import LICHT, UMGEBUNGEN
        from .blender.teile import FORMEN, PALETTE
        from .regeln import pruefe_bau
        f = pruefe_bau(pr.d, FORMEN, UMGEBUNGEN, LICHT, [*PALETTE, 'eis', 'insel', 'felsberg', 'mond', 'sandinsel', 'glas', 'scheibe', 'pool', 'dampf', 'staub', 'gischt'])
        if f:
            raise SystemExit('Skript verletzt Regeln:\n- ' + '\n- '.join(f))
        return
    from .regeln import pruefe_skript
    from .storyboard import KATALOG, WELT
    f = pruefe_skript(pr.d, list(KATALOG), list(WELT))
    if f:
        raise SystemExit('Skript verletzt Markenregeln:\n- ' + '\n- '.join(f))


def _weiter(pr, vorschau=False):
    from . import pruefung, rendern, schnitt, stimme, storyboard, ton, untertitel
    _pruefe_skript(pr)
    print('2/6 Voiceover', flush=True); z = stimme.erzeuge(pr); storyboard.schreibe(pr, z['shots'])
    print('3/6 Untertitel', flush=True); untertitel.schreibe(pr)
    print('4/6 3D-Bilder', flush=True); rendern.rendere(pr, vorschau)
    if vorschau:
        return print(f'Vorschaubilder: {pr.ordner}/bilder')
    print('5/6 Ton und Schnitt', flush=True); ton.mische(pr); v = schnitt.baue(pr)
    print('6/6 Qualitätskontrolle', flush=True); pruefung.freigabe(pr, v)


def _umgebung():
    import os
    import shutil
    import subprocess
    ja = lambda x: 'ja' if x else 'NEIN'
    print(f'Python            {sys.version.split()[0]} (benötigt 3.13)')
    try:
        import bpy
        print(f'Blender-Modul     {bpy.app.version_string}')
        pr = bpy.context.preferences.addons['cycles'].preferences; G = []
        for t in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
            try:
                pr.compute_device_type = t; pr.get_devices(); G += [f'{t}: {d.name}' for d in pr.devices if d.type == t]
            except Exception:
                pass
        print(f'Grafikkarte       {", ".join(G) or "keine gefunden, es wird auf dem Prozessor gerendert"}')
    except ImportError as e:
        print(f'Blender-Modul     FEHLT ({e})')
    f = shutil.which('ffmpeg'); filt = subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True).stdout if f else ''
    print(f'FFmpeg            {ja(f)}, Untertitel (libass): {ja(" ass " in filt)}\nProzessorkerne    {os.cpu_count()}\nSkript-Anbieter   {C["skript"]["anbieter"]} (Claude-CLI gefunden: {ja(shutil.which("claude"))}, ANTHROPIC_API_KEY: {ja(os.environ.get("ANTHROPIC_API_KEY"))})\nElevenLabs-Key    {ja(os.environ.get("ELEVENLABS_API_KEY"))} (ohne Key: Voiceover über Claude-Connector)')


def main():
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help', 'hilfe'):
        return print(__doc__)
    b, r = a[0], ' '.join(a[1:]).strip()
    if b in ('stadt', 'verbessern', 'weiter', 'vorschau', 'pruefen') and not r:
        raise SystemExit(f'Bitte {"ein Thema" if b == "stadt" else "eine Projektnummer"} angeben.')
    if b == 'neu':
        _weiter(_bau(r))
    elif b == 'skript':
        _bau(r)
    elif b == 'stadt':
        _weiter(_skript(r))
    elif b == 'weiter':
        _weiter(Projekt(r))
    elif b == 'verbessern':
        from . import skript_bau, storyboard
        pr = Projekt(r); pr.d = skript_bau.sichtpruefung(pr.d); pr.sichern(); storyboard.schreibe(pr)
    elif b == 'vorschau':
        pr = Projekt(r); _vorschau_bau(pr) if pr.d.get('format') == 'bau' else _weiter(pr, True)
    elif b == 'pruefen':
        from . import pruefung
        pr = Projekt(r); pruefung.freigabe(pr, pr.ordner / 'pruefling.mp4')
    elif b == 'ideen':
        from .skript_bau import ideen
        L = ideen(int(r or 8))
        for i in L:
            print(f'- {i["punkte"]}/60 {i["titel"]}\n    {i["kette"]}')
        with open(WURZEL / 'ideen.md', 'a') as f:
            f.write(''.join(f'- [ ] {i["titel"]} ({i["punkte"]}/60) – {i["kette"]}\n' for i in L))
    elif b == 'umgebung':
        _umgebung()
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
