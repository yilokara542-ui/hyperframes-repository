import json
import os
import re
from pathlib import Path
import yaml

WURZEL = Path(__file__).resolve().parent.parent
ASSETS = WURZEL / 'assets'
PROJEKTE = WURZEL / 'projekte'


def _env():
    p = WURZEL / '.env'
    if p.exists():
        for z in p.read_text().splitlines():
            if '=' in z and not z.lstrip().startswith('#'):
                k, v = z.split('=', 1); os.environ.setdefault(k.strip(), v.strip().strip('"'))


_env()
C = yaml.safe_load((WURZEL / 'config.yaml').read_text())


class Projekt:
    """Ein Videoprojekt: Ordner mit projekt.json und allen Zwischenergebnissen."""

    def __init__(self, name):
        treffer = sorted(p for p in PROJEKTE.glob('*') if p.is_dir() and (p.name == name or p.name.split('-')[0] == str(name).zfill(3)))
        if not treffer:
            raise SystemExit(f'Projekt "{name}" nicht gefunden. Vorhanden: {", ".join(p.name for p in sorted(PROJEKTE.glob("*")))}')
        self.ordner = treffer[0]; self.pfad = self.ordner / 'projekt.json'
        self.d = json.loads(self.pfad.read_text()) if self.pfad.exists() else {}
        if self.d.get('serie'):
            from .serie import einstellen
            einstellen(C)

    @staticmethod
    def neu(titel):
        nr = 1 + max([int(p.name[:3]) for p in PROJEKTE.glob('[0-9][0-9][0-9]-*')] or [0])
        t = titel.lower().replace(C['marke']['einstieg'].lower(), '')
        for a, b in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss')):
            t = t.replace(a, b)
        o = PROJEKTE / f'{nr:03d}-{re.sub("[^a-z0-9]+", "-", t).strip("-")[:40].strip("-")}'
        (o / 'audio').mkdir(parents=True)
        return Projekt(o.name)

    def sichern(self):
        self.pfad.write_text(json.dumps(self.d, ensure_ascii=False, indent=2))

    def shots(self):
        """Flache Liste aller Einstellungen mit Szenennummer."""
        return [dict(e, szene=s['nr'], rolle=s['rolle'], zeit=e.get('zeit') or s.get('zeit') or self.d.get('zeit', 'morgen'))
                for s in self.d['szenen'] for e in s['einstellungen']]

    def text(self):
        return '\n\n'.join(' '.join(e['text'].strip() for e in s['einstellungen'] if e['text'].strip()) for s in self.d['szenen'])

    def json(self, name, daten=None):
        p = self.ordner / name
        if daten is None:
            return json.loads(p.read_text())
        p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(daten, ensure_ascii=False, indent=1))
        return daten
