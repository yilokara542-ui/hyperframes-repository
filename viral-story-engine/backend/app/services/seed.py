"""Mitgelieferte Vorlagen. Wird bei jedem Start geprüft, legt nichts doppelt an."""
from sqlalchemy import select

from ..db import session_scope
from ..models import Template
from ..schemas import StoryParams

BUILTIN = [
    ("Nachricht aus dem Nichts", "Eine unmögliche Nachricht, ein leerer Raum, ein Twist. Gut für den ersten Test.", dict(genre="mystery", length_s=60, tension="hoch", idea="Du bist nachts allein in einem Zug. Eine Nachricht kommt von jemandem, der behauptet, neben dir zu sitzen. Dein Abteil ist leer.")),
    ("Kurz und hart", "30 Sekunden, eine einzige Idee, sofortige Gefahr.", dict(genre="survival", length_s=30, tension="extrem")),
    ("Dreiteiler mit offenem Ende", "Drei Teile zu 90 Sekunden, jeder mit eigener Entwicklung.", dict(genre="psychothriller", length_s=90, structure="dreiteiler")),
    ("Was würdest du tun?", "Soziales Experiment mit einer Entscheidung, über die Zuschauer streiten.", dict(genre="social", length_s=60, tension="moderat")),
    ("Fortlaufende Serie", "Gleiche Figuren, jede Folge ein neues Rätsel.", dict(genre="crime", length_s=90, structure="serie")),
]


def run() -> None:
    with session_scope() as db:
        have = set(db.scalars(select(Template.name).where(Template.builtin)))
        for name, text, params in BUILTIN:
            if name not in have:
                db.add(Template(name=name, description=text, params=StoryParams(**params).model_dump(), builtin=True))
