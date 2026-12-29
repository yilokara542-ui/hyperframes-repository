"""Auswertung veröffentlichter Videos. Zeigt Zusammenhänge und sagt, wann die Datenlage zu dünn ist."""
import csv
import io
import re
from datetime import UTC, datetime
from statistics import median

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..errors import AppError, NotConfigured
from ..models import Story, VideoStat
from ..providers.http import request
from ..schemas import GENRES
from ..story.framework import sentences, word_count

MIN_GROUP = 3  # weniger Videos je Gruppe: keine Aussage
ALIASES = {
    "title": ("title", "titel", "video title", "videotitel", "beschreibung", "description", "caption"), "views": ("views", "aufrufe", "video views", "videoaufrufe", "total views"), "likes": ("likes", "gefällt mir", "gefällt mir-angaben"),
    "comments": ("comments", "kommentare"), "shares": ("shares", "geteilt", "teilen", "mal geteilt"), "saves": ("saves", "gespeichert", "favorites", "favoriten"), "length_s": ("length", "länge", "duration", "dauer", "videolänge", "length_s"),
    "avg_watch_s": ("average watch time", "avg watch time", "durchschnittliche wiedergabezeit", "avg_watch_s"), "completion_rate": ("completion rate", "watched full video", "vollständig angesehen", "abschlussrate", "completion_rate"), "retention_3s": ("retention 3s", "3s", "zuschauerbindung", "retention_3s"),
    "new_followers": ("new followers", "neue follower", "new_followers"), "published_at": ("published", "date", "datum", "post time", "veröffentlicht", "published_at"), "genre": ("genre",), "external_id": ("video id", "id", "video link", "link"),
}


def hook_type(text: str) -> str:
    first = (sentences(text) or [""])[0].lower()
    if "?" in first:
        return "Frage"
    if re.search(r"\b\d+\b", first):
        return "Zahl"
    if re.search(r"\b(du|dein|deine|dir|dich|you|your)\b", first):
        return "Direkte Ansprache"
    return "Aussage"


def number(v: str) -> float | None:
    """Versteht 1.234, 1,234, 12,5 %, 1,2 Mio, 3.4K, 0:42."""
    s = str(v).strip().lower().replace("\u00a0", " ")
    if not s or s in ("-", "–", "n/a"):
        return None
    if m := re.fullmatch(r"(?:(\d+):)?(\d+):(\d+)", s):
        return int(m[1] or 0) * 3600 + int(m[2]) * 60 + int(m[3])
    f = 1.0
    for unit, k in (("mio", 1e6), ("m", 1e6), ("tsd", 1e3), ("k", 1e3)):
        if re.search(rf"\d\s*{unit}\.?$", s):
            f, s = k, re.sub(rf"\s*{unit}\.?$", "", s)
            break
    s = re.sub(r"[^\d.,-]", "", s)
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif re.fullmatch(r"-?\d{1,3}([.,]\d{3})+", s) and f == 1:
        s = re.sub(r"[.,]", "", s)
    else:
        s = s.replace(",", ".")
    try:
        return float(s) * f
    except ValueError:
        return None


def _date(v: str) -> datetime | None:
    for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%d.%m.%Y", "%d.%m.%Y %H:%M", "%m/%d/%Y"):
        try:
            return datetime.strptime(v.strip(), fmt).replace(tzinfo=UTC)
        except ValueError:
            continue
    return None


def import_csv(db: Session, raw: bytes) -> dict:
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    try:
        dialect = csv.Sniffer().sniff(text[:4000], delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    rows = list(csv.reader(io.StringIO(text), dialect))
    if len(rows) < 2:
        raise AppError("Die Datei enthält keine Daten.", "Die erste Zeile muss die Spaltennamen enthalten.")
    head = [h.strip().lower() for h in rows[0]]
    cols = {k: next((head.index(a) for a in names if a in head), None) for k, names in ALIASES.items()}
    if cols["title"] is None or cols["views"] is None:
        raise AppError("Titel oder Aufrufe wurden nicht gefunden.", "Gebraucht werden mindestens die Spalten „Titel“ und „Aufrufe“. Gefunden: " + ", ".join(rows[0])[:200])
    new = changed = skipped = 0
    for r in rows[1:]:
        cell = lambda k, r=r: r[cols[k]].strip() if cols[k] is not None and cols[k] < len(r) else ""  # noqa: E731
        if not cell("title") or number(cell("views")) is None:
            skipped += 1
            continue
        data = {k: int(number(cell(k)) or 0) for k in ("views", "likes", "comments", "shares", "saves", "new_followers")}
        data |= {k: number(cell(k)) for k in ("length_s", "avg_watch_s", "completion_rate", "retention_3s")}
        for k in ("completion_rate", "retention_3s"):
            if data[k] is not None and data[k] <= 1 and "%" not in cell(k):
                data[k] *= 100
        g = cell("genre").lower()
        data |= {"published_at": _date(cell("published_at")), "genre": next((k for k, v in GENRES.items() if g in (k, v.lower())), "")}
        a, _ = _upsert(db, cell("external_id"), cell("title"), data)
        new, changed = new + a, changed + (not a)
    db.flush()
    return {"new": new, "updated": changed, "skipped": skipped}


def _upsert(db: Session, ext: str, title: str, data: dict) -> tuple[bool, VideoStat]:
    row = db.scalar(select(VideoStat).where(VideoStat.external_id == ext[:80])) if ext else db.scalar(select(VideoStat).where(VideoStat.title == title[:300]))
    fresh = row is None
    if fresh:
        row = VideoStat(title=title[:300], external_id=ext[:80])
        db.add(row)
    for k, v in data.items():
        if v not in (None, "") or fresh:
            setattr(row, k, v)
    story = db.get(Story, row.story_id) if row.story_id else db.scalars(select(Story).where(Story.title == title[:200])).first()
    if story:
        link(row, story)
    db.flush()
    return fresh, row


def link(row: VideoStat, story: Story) -> None:
    row.story_id, row.genre = story.id, story.genre
    beats = (story.script or {}).get("beats")
    row.hook = beats[0]["text"] if beats else row.hook
    row.length_s = row.length_s or story.duration_s


def import_tiktok(db: Session) -> dict:
    """Offizielle TikTok Display API, Endpunkt /v2/video/list/ mit Berechtigung video.list."""
    token = get_settings().tiktok_access_token
    if not token:
        raise NotConfigured("TikTok ist noch nicht verbunden.", "Dafür brauchst du eine freigegebene App im TikTok-Entwicklerportal mit der Berechtigung „video.list“ und trägst TIKTOK_ACCESS_TOKEN ein. Bis dahin: Zahlen von Hand oder als CSV eintragen.")
    fields, cursor, new, changed = "id,title,video_description,duration,create_time,view_count,like_count,comment_count,share_count", None, 0, 0
    for _ in range(10):
        body = {"max_count": 20} | ({"cursor": cursor} if cursor else {})
        d = request("TikTok", "POST", "https://open.tiktokapis.com/v2/video/list/", params={"fields": fields}, headers={"Authorization": f"Bearer {token}"}, json=body).json()["data"]
        for v in d.get("videos", []):
            a, _r = _upsert(db, str(v["id"]), v.get("title") or v.get("video_description") or "Ohne Titel", {"views": v.get("view_count", 0), "likes": v.get("like_count", 0), "comments": v.get("comment_count", 0), "shares": v.get("share_count", 0), "length_s": v.get("duration"), "published_at": datetime.fromtimestamp(v["create_time"], UTC)})
            new, changed = new + a, changed + (not a)
        if not d.get("has_more"):
            break
        cursor = d.get("cursor")
    return {"new": new, "updated": changed, "skipped": 0}


def _rank(x: list[float]) -> list[float]:
    s = sorted(x)
    return [(s.index(v) + len(s) - 1 - s[::-1].index(v)) / 2 for v in x]


def spearman(x: list[float], y: list[float]) -> float | None:
    if len(x) < 5:
        return None
    a, b = _rank(x), _rank(y)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    d = (sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b)) ** 0.5
    return round(sum((p - ma) * (q - mb) for p, q in zip(a, b)) / d, 2) if d else None


def _bucket(sec: float | None) -> str:
    return "" if not sec else next((n for lim, n in ((45, "bis 45 s"), (75, "46–75 s"), (105, "76–105 s"), (135, "106–135 s")) if sec <= lim), "über 135 s")


def report(db: Session) -> dict:
    V = db.scalars(select(VideoStat).order_by(VideoStat.views.desc())).all()
    rate = lambda v, k: getattr(v, k) / v.views * 100 if v.views else 0  # noqa: E731

    def groups(f) -> list[dict]:
        g: dict[str, list] = {}
        for v in V:
            if name := f(v):
                g.setdefault(name, []).append(v)
        med = lambda xs: round(median(xs), 2) if xs else None  # noqa: E731
        rows = [{"name": n, "count": len(xs), "views": int(median(x.views for x in xs)), "share_rate": med([rate(x, "shares") for x in xs]), "save_rate": med([rate(x, "saves") for x in xs]), "completion": med([x.completion_rate for x in xs if x.completion_rate is not None]), "enough": len(xs) >= MIN_GROUP} for n, xs in g.items()]
        return sorted(rows, key=lambda r: (-r["enough"], -r["views"]))

    dims = {"genre": groups(lambda v: GENRES.get(v.genre, "")), "length": groups(lambda v: _bucket(v.length_s)), "hook": groups(lambda v: hook_type(v.hook) if v.hook else "")}
    short = lambda v: {"id": v.id, "title": v.title, "views": v.views, "share_rate": round(rate(v, "shares"), 2), "completion": v.completion_rate}  # noqa: E731
    best = lambda key, n=5: [short(v) for v in sorted((v for v in V if key(v) is not None and v.views), key=key, reverse=True)[:n]]  # noqa: E731
    links = []
    for name, f in (("Videolänge", lambda v: v.length_s), ("Teilen-Rate", lambda v: rate(v, "shares") if v.views else None), ("Speicher-Rate", lambda v: rate(v, "saves") if v.views else None), ("Abschlussrate", lambda v: v.completion_rate), ("Zuschauer nach 3 s", lambda v: v.retention_3s), ("Wörter im ersten Satz", lambda v: word_count(sentences(v.hook)[0]) if v.hook and sentences(v.hook) else None)):
        pair = [(f(v), v.views) for v in V if f(v) is not None]
        r = spearman([a for a, _ in pair], [b for _, b in pair]) if pair else None
        if r is not None:
            links.append({"name": name, "r": r, "n": len(pair), "text": ("kaum ein Zusammenhang" if abs(r) < 0.3 else ("mehr" if r > 0 else "weniger") + " geht oft mit mehr Aufrufen einher") + (", bei wenigen Videos aber unsicher" if len(pair) < 15 else "")})
    tips = []
    for key, label, form in (("genre", "Genre", "Das Genre „{a}“ lag im Mittel vor „{b}“."), ("length", "Länge", "Videos mit {a} lagen im Mittel vor Videos mit {b}."), ("hook", "Hook", "Hooks vom Typ „{a}“ lagen im Mittel vor „{b}“.")):
        ok = [r for r in dims[key] if r["enough"]]
        if len(ok) >= 2 and ok[0]["views"] > ok[-1]["views"] * 1.25:
            tips.append({"area": label, "text": form.format(a=ok[0]["name"], b=ok[-1]["name"]) + f" Grundlage: {ok[0]['count']} und {ok[-1]['count']} Videos.", "test": "Prüfe es mit einem A/B-Test, bei dem sich nur dieses Merkmal ändert."})
    low = [v for v in V if v.retention_3s is not None]
    if len(low) >= MIN_GROUP and median(v.retention_3s for v in low) < 60:
        tips.append({"area": "Einstieg", "text": f"Im Mittel sind nach 3 Sekunden nur noch {median(v.retention_3s for v in low):.0f} % da. Hier geht viel Publikum verloren.", "test": "Teste bei der nächsten Geschichte zwei Hooks gegeneinander."})
    if len(V) < 10:
        tips.append({"area": "Datenlage", "text": f"Bisher {len(V)} Videos. Für belastbare Aussagen brauchst du etwa 15 bis 20.", "test": "Trage weitere Videos ein, auch die schwachen."})
    return {
        "count": len(V), "median_views": int(median(v.views for v in V)) if V else 0, "dimensions": dims, "links": links, "tips": tips,
        "top_shared": best(lambda v: rate(v, "shares")), "top_completed": best(lambda v: v.completion_rate),
        "caution": "Diese Zahlen zeigen Zusammenhänge, keine Ursachen. Uhrzeit, Thema, Kanalwachstum und Zufall wirken mit. Kein Muster garantiert Reichweite.",
    }
