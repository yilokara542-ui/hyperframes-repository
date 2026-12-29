import pytest

from app.providers.llm_mock import MockLLM
from app.schemas import StoryParams
from app.services.writing import repair_ranges
from app.story import framework as fw
from app.story import quality


def script(**kw):
    p = StoryParams(length_s=60, **kw)
    return MockLLM()._script({"params": p, "brief": {}}).model_dump(), p


@pytest.mark.parametrize("genre", ["survival", "mystery", "psychothriller", "horror", "adventure", "disaster", "scifi", "crime", "social"])
def test_demo_author_meets_all_rules(genre):
    s, p = script(genre=genre)
    assert quality.check_rules(s, p) == []


def test_series_part_needs_cliffhanger_and_last_part_needs_payoff():
    s, p = script(structure="zweiteiler")
    assert s["beats"][-1]["section"] == "cliffhanger" and quality.check_rules(s, p, 1) == []
    assert any("Auflösung" in i for i in quality.check_rules(s, p, 2))


def test_rules_catch_weak_scripts():
    s, p = script()
    s["beats"][0]["text"] = "Stell dir vor, du bist ganz allein in einem alten Haus, und dann hörst du plötzlich ein sehr lautes Geräusch."
    s["beats"][2]["text"] = s["beats"][3]["text"] = "Du hörst Schritte auf der Treppe."
    text = " ".join(quality.check_rules(s, p))
    assert "zu lang" in text and "Vorrede" in text and "doppelt" in text


def test_score_is_out_of_100_with_penalty():
    full = dict.fromkeys(quality.SCORE_KEYS, 8)
    assert quality.total_score(full, []) == 80
    assert quality.total_score(full, ["a", "b"]) == 72
    assert quality.total_score(full, ["x"] * 20) == 60


def test_originality_finds_similar_story_and_protected_names():
    s, _ = script()
    text = fw.script_text(s)
    r = quality.originality(text, "x", [{"id": "1", "title": "Alt", "text": text, "pattern": ""}])
    assert not r["ok"] and r["nearest"][0]["similarity"] == 1
    assert quality.originality("Ein Bäcker backt nachts Brot für den Mond.", "", [{"id": "1", "title": "Alt", "text": text, "pattern": ""}])["ok"]
    assert quality.protected_names("Batman steht im Flur, aber die Batmannschaft nicht") == ["batman"]


def test_sentences_and_ranges():
    assert fw.sentences("Es ist 3 Uhr 12. Er sagt: Komm mit! Wohin?") == ["Es ist 3 Uhr 12.", "Er sagt: Komm mit!", "Wohin?"]
    assert repair_ranges([(1, 2), (2, 5), (9, 9)], 7) == [(1, 2), (3, 5), (6, 7)]
    assert repair_ranges([(1, 3)], 6) == [(1, 6)]
    assert repair_ranges([(1, 9), (2, 3)], 4) == [(1, 4)]
    assert repair_ranges([], 3) == [(1, 3)]
