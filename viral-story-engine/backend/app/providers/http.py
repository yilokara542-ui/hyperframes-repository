"""Gemeinsame HTTP-Hilfe mit verständlichen Fehlern und Wiederholung bei Überlastung."""
import logging
import time

import httpx

from ..errors import ProviderError

log = logging.getLogger(__name__)


def request(service: str, method: str, url: str, *, attempts: int = 3, timeout: float = 180, **kw) -> httpx.Response:
    for i in range(attempts):
        try:
            r = httpx.request(method, url, timeout=timeout, **kw)
        except httpx.TimeoutException as e:
            # Bei einem Zeitlimit kann der Anbieter bereits abgerechnet haben: nicht blind wiederholen
            raise ProviderError(f"{service} hat nicht rechtzeitig geantwortet.", "Bitte später erneut versuchen.") from e
        except httpx.HTTPError as e:
            if i + 1 < attempts:
                time.sleep(2**i)
                continue
            raise ProviderError(f"{service} ist nicht erreichbar.", "Prüfe die Internetverbindung.") from e
        if r.status_code in (429, 500, 502, 503, 529) and i + 1 < attempts:
            wait = r.headers.get("retry-after", "")
            time.sleep(min(30, float(wait) if wait.replace(".", "", 1).isdigit() else 2 ** (i + 1)))
            continue
        if r.is_error:
            log.warning("%s meldet %s: %s", service, r.status_code, r.text[:500])
            hint = {401: "Der API-Schlüssel ist ungültig. Prüfe die Datei .env.", 402: "Dein Guthaben beim Anbieter reicht nicht.", 403: "Der Schlüssel hat für diese Funktion keine Berechtigung.", 429: "Limit erreicht. Warte kurz und versuche es erneut."}.get(r.status_code, _detail(r))
            raise ProviderError(f"{service} meldet Fehler {r.status_code}.", hint)
        return r
    raise ProviderError(f"{service} ist überlastet.", "Bitte später erneut versuchen.")


def _detail(r: httpx.Response) -> str:
    try:
        d = r.json()
    except ValueError:
        return "Bitte später erneut versuchen."
    e = d.get("error", d.get("detail", d)) if isinstance(d, dict) else d
    return str(e.get("message", e) if isinstance(e, dict) else e)[:300]
