"""Sammelt echte Aufrufzahlen von TikTok. Nur öffentliche Zahlen und Titel, keine Videos, keine Anmeldung.
python recherche.py name1 name2 ...     alle Videos je Account; Faktor = Aufrufe / Median des Accounts
Accounts vorher per Websuche finden (allowed_domains: tiktok.com), die Suchseiten von TikTok geben ohne Anmeldung keine passenden Zahlen her.
Ergebnisse landen in ./funde/ (nicht einchecken). Braucht: pip install yt-dlp curl_cffi"""
import sys, json, subprocess, statistics as st, datetime as D
from concurrent.futures import ThreadPoolExecutor as TP
from pathlib import Path
F = Path('funde'); F.mkdir(exist_ok=True)
tag = lambda t: D.datetime.fromtimestamp(int(t), D.timezone.utc).strftime('%Y-%m-%d') if t else '?'
def konto(n):
    r = subprocess.run([sys.executable, '-m', 'yt_dlp', '--flat-playlist', '--playlist-end', '60', '-J', f'https://www.tiktok.com/@{n}'], capture_output=True, text=True, timeout=110).stdout
    try: E = [e for e in json.loads(r)['entries'] if e.get('view_count')]
    except Exception: return n, []
    if len(E) < 6: return n, []
    m = st.median(e['view_count'] for e in E); return n, sorted([dict(id=e['id'], account=n, titel=(e.get('description') or e.get('title') or '')[:220], datum=tag(e.get('timestamp')), dauer=e.get('duration'), aufrufe=e['view_count'], likes=e.get('like_count') or 0, geteilt=e.get('repost_count') or 0, gespeichert=e.get('save_count') or 0, median=m, faktor=round(e['view_count'] / m, 1)) for e in E], key=lambda e: -e['faktor'])
if __name__ == '__main__':
    with TP(4) as p:
        for n, L in p.map(konto, sys.argv[1:]):
            (F / f'konto_{n}.json').write_text(json.dumps(L, ensure_ascii=False, indent=1)); print(f"\n@{n}: {len(L)} Videos, Median {L[0]['median'] / 1e3:.0f} Tsd." if L else f'\n@{n}: keine Daten')
            for v in L[:6] + ([None] + L[-3:] if len(L) > 10 else []): print('   …' if v is None else f"  x{v['faktor']:6.1f}  {v['aufrufe'] / 1e6:6.2f} Mio  {100 * v['likes'] / v['aufrufe']:4.1f}%  {v['dauer']}s  {v['datum']}  {v['titel'][:140]!r}")
