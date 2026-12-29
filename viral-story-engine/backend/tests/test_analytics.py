import pytest

from app.services.analytics import hook_type, number, spearman

CSV = "Titel;Aufrufe;Gefällt mir;Geteilt;Vollständig angesehen;Dauer;Genre;Datum\n" + "\n".join(f"Video {i};{v};{v // 20};{v // 400};{c};{sec};{g};0{i + 1}.11.2026" for i, (v, c, sec, g) in enumerate([("52000", "38 %", "62", "Mystery"), ("48000", "35,5 %", "58", "Mystery"), ("61000", "41 %", "65", "Mystery"), ("4000", "12 %", "130", "Horror"), ("6000", "15 %", "125", "Horror"), ("5000", "11 %", "140", "Horror")]) for v in [int(v)])


@pytest.mark.parametrize("text,value", [("1.234", 1234), ("1,234", 1234), ("12,5 %", 12.5), ("1,2 Mio", 1_200_000), ("3.4K", 3400), ("0:42", 42), ("1:02:03", 3723), ("1.234.567", 1234567), ("-", None), ("12.345,6", 12345.6)])
def test_numbers(text, value):
    assert number(text) == value


def test_hook_types_and_rank_correlation():
    assert [hook_type(x) for x in ("Wer klopft?", "Dein Handy klingelt.", "Um 3 Uhr fällt das Licht aus.", "Alle Türen stehen offen.")] == ["Frage", "Direkte Ansprache", "Zahl", "Aussage"]
    assert spearman([1, 2, 3, 4, 5], [2, 4, 6, 8, 10]) == 1 and spearman([1, 2], [1, 2]) is None


def test_csv_import_report_and_caution(client):
    f = {"file": ("s.csv", CSV.encode())}
    assert client.post("/api/stats/import/csv", files=f).json() == {"new": 6, "updated": 0, "skipped": 0}
    assert client.post("/api/stats/import/csv", files=f).json()["updated"] == 6
    r = client.get("/api/stats").json()["report"]
    assert r["dimensions"]["genre"][0]["name"] == "Mystery" and r["dimensions"]["genre"][0]["enough"]
    assert any("Mystery" in t["text"] for t in r["tips"]) and any(t["area"] == "Datenlage" for t in r["tips"])
    assert "keine Ursachen" in r["caution"]


def test_csv_without_needed_columns(client):
    r = client.post("/api/stats/import/csv", files={"file": ("s.csv", b"a,b\n1,2\n")})
    assert r.status_code == 400 and "Titel" in r.json()["message"]


def test_small_groups_make_no_claim(client):
    client.post("/api/stats", json={"title": "A", "genre": "mystery", "views": 100})
    client.post("/api/stats", json={"title": "B", "genre": "horror", "views": 90000})
    r = client.get("/api/stats").json()["report"]
    assert not any(t["area"] == "Genre" for t in r["tips"]) and r["links"] == []


def test_tiktok_without_token_explains_itself(client):
    r = client.post("/api/stats/import/tiktok")
    assert r.status_code == 424 and "TIKTOK_ACCESS_TOKEN" in r.json()["hint"]
