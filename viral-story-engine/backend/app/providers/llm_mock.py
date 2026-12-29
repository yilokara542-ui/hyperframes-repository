"""Demo-Autor ohne API. Setzt Geschichten aus eigenen, fest geschriebenen Bausteinen zusammen.

Damit lässt sich der komplette Ablauf kostenlos testen. Eigene Ideen denkt er sich nicht aus: Dafür braucht es Claude.
"""
import hashlib
import re

from pydantic import BaseModel

from ..schemas import CharacterDraft, HookList, Idea, IdeaList, Judgement, SceneDraft, SceneList, Scores, Script
from ..story.framework import is_last_part, sentences, target_words, word_count
from ..story.quality import check_rules
from .base import LLMProvider, LLMResult

W = {  # Welten je Genre: ort (im …), wer (Nominativ), wem (Dativ), ding, weg (Akkusativ), draussen, bild
    "mystery": dict(titel="Der leere Platz", hook="Im letzten Zug der Nacht schreibt dir jemand, der neben dir sitzt. Der Platz ist leer.", ort="im letzten Zug der Nacht", wer="der Schaffner", wem="dem Schaffner", ding="der leere Sitz", weg="die Tür zum letzten Wagen", draussen="ein Bahnsteig im Morgengrauen", bild="empty night train carriage"),
    "psychothriller": dict(titel="Wohnung 9", hook="Dein Nachbar klopft und sagt, du sollst leiser schreien. Du hast geschlafen.", ort="in deiner Wohnung", wer="der Nachbar", wem="dem Nachbarn", ding="der alte Spiegel", weg="die Wohnungstür", draussen="das helle Treppenhaus", bild="narrow apartment corridor at night"),
    "survival": dict(titel="Hütte 14", hook="Die Rettungshütte ist verschlossen. Von innen. Und du bist seit drei Tagen allein am Berg.", ort="in einer Hütte im Schneesturm", wer="der Bergführer", wem="dem Bergführer", ding="der kalte Ofen", weg="die Hintertür", draussen="der Morgen über dem Schnee", bild="mountain cabin in a snowstorm"),
    "horror": dict(titel="Zimmer ohne Fenster", hook="Das Babyfon ist an. Du hast kein Kind.", ort="in dem alten Haus", wer="der Hausmeister", wem="dem Hausmeister", ding="das leere Kinderbett", weg="die Kellertür", draussen="der stille Garten", bild="old house room at night"),
    "adventure": dict(titel="Die zweite Karte", hook="Auf der Schatzkarte ist dein Haus eingezeichnet. Die Karte ist 200 Jahre alt.", ort="unter der alten Festung", wer="der Museumswächter", wem="dem Museumswächter", ding="die leere Truhe", weg="das Steintor", draussen="das Licht über der Stadt", bild="ancient stone vault"),
    "disaster": dict(titel="Sektor 7", hook="Alle Handys zeigen dieselbe Warnung. Nur deines zeigt: Bleib genau hier.", ort="in der gesperrten Innenstadt", wer="der Einsatzleiter", wem="dem Einsatzleiter", ding="der stehende Bus", weg="die Absperrung", draussen="die leere Brücke im Sonnenaufgang", bild="deserted city street at night"),
    "scifi": dict(titel="Schlafkapsel 12", hook="Du wachst nach 90 Jahren auf. Neben dir liegt dein eigener Koffer, frisch gepackt.", ort="auf der stillen Raumstation", wer="der Techniker", wem="dem Techniker", ding="die offene Schlafkapsel", weg="die Schleuse", draussen="die Erde, blau und nah", bild="dim space station corridor"),
    "crime": dict(titel="Der Zeuge", hook="Die Polizei zeigt dir ein Foto vom Täter. Er trägt deine Jacke.", ort="im Verhörraum", wer="der Kommissar", wem="dem Kommissar", ding="der leere Stuhl", weg="die Stahltür", draussen="die Straße vor der Wache", bild="police interrogation room"),
    "social": dict(titel="Der sechste Stuhl", hook="Fünf Fremde sollen den Lügner finden. Auf dem Zettel in deiner Hand steht: Du bist es nicht. Lüg trotzdem.", ort="in dem Raum mit den sechs Stühlen", wer="der Spielleiter", wem="dem Spielleiter", ding="der sechste Stuhl", weg="die graue Tür", draussen="ein ganz normaler Flur", bild="bare room with six chairs"),
}
EIGEN = dict(titel="Die eigene Idee", ort="hier drin", wer="der Mann im grauen Mantel", wem="dem Mann im grauen Mantel", ding="der leere Platz neben dir", weg="die hintere Tür", draussen="der Morgen", bild="dim room at night")

# (Priorität, Abschnitt, Text). Priorität 0 ist immer dabei, höhere kommen dazu, bis die Länge passt.
PLOTS = [
    dict(pattern="die Warnung kommt von dir selbst", name="Schleife", twist="Die Warnungen hast du dir selbst geschickt, gestern um dieselbe Zeit.", text=[
        (1, "setup", "Du bist {ort}. Außer dir ist niemand zu sehen."),
        (0, "setup", "Dein Handy summt. Da steht: Vertrau {wem} nicht."),
        (0, "escalation", "Genau jetzt geht das Licht an, und {wer} kommt auf dich zu."),
        (1, "escalation", "Er lächelt. Er kennt deinen Namen, bevor du ihn sagst."),
        (0, "escalation", "Seine Uhr steht auf 3 Uhr 12."),
        (2, "escalation", "Du fragst, wer noch hier ist. Er sagt: niemand. Hinter ihm klopft es, dreimal, ganz langsam."),
        (1, "escalation", "Die nächste Nachricht ist ein Foto. Es zeigt dich von hinten, aufgenommen vor zehn Sekunden."),
        (2, "escalation", "Du drehst dich um. Da ist nur {ding}. Darauf liegt ein Zettel in einer Schrift, die du kennst."),
        (3, "escalation", "Auf dem Zettel steht eine Zeit: 3 Uhr 12. Auf deinem Handy ist es 3 Uhr 10."),
        (3, "escalation", "{Wer} streckt die Hand aus. Er sagt, ihr müsst jetzt gehen. Seine Finger sind eiskalt."),
        (4, "escalation", "Du ziehst die Hand zurück. Für einen Moment ist sein Lächeln weg."),
        (4, "escalation", "Das Licht flackert. Bei jedem Flackern steht er einen Schritt näher, obwohl er sich nicht bewegt."),
        (5, "escalation", "Du zählst die Schritte bis zum Ausgang. Es sind neun. Er zählt laut mit."),
        (5, "escalation", "In deiner Tasche findest du einen zweiten Zettel. Darauf sind vier Striche. Der letzte ist noch feucht."),
        (0, "twist", "Du tippst auf den Absender. Es ist deine eigene Nummer, gesendet gestern um 3 Uhr 12."),
        (2, "twist", "Du warst schon einmal hier. Und du hast dich selbst gewarnt."),
        (0, "payoff", "Diesmal gehst du nicht mit. Du öffnest {weg}. Dahinter ist {draussen}."),
        (1, "payoff", "{Wer} bleibt stehen, zieht seine Uhr auf und sagt leise: Dann bis morgen."),
        (0, "cliffhanger", "Dann summt es noch einmal. Eine letzte Nachricht: Du hast den falschen Weg genommen. Wer hat sie geschickt?"),
    ]),
    dict(pattern="der Retter ist eine alte Aufnahme", name="Funkstille", twist="Die Stimme, die dich rettet, ist eine Aufnahme von vor elf Jahren.", text=[
        (1, "setup", "Du bist {ort}, und {weg} ist zugefallen."),
        (0, "setup", "Aus einem Lautsprecher spricht eine Frau. Sie sagt: Keine Angst, ich hole dich da raus."),
        (0, "escalation", "Sie führt dich Schritt für Schritt. Links. Stopp. Jetzt geradeaus."),
        (1, "escalation", "Du fragst nach ihrem Namen. Sie sagt nur: Weiter, du hast nicht viel Zeit."),
        (0, "escalation", "Nach jedem Satz hustet sie. Immer genau gleich."),
        (2, "escalation", "Sie warnt dich vor einer losen Platte. Die Platte ist längst durchgebrochen, die Kanten sind voller Staub."),
        (1, "escalation", "Auf dem Boden liegen Spuren. Sie führen genau dort entlang, wo sie dich hinschickt. Keine kommt zurück."),
        (2, "escalation", "{Wer} ruft von hinten, du sollst sofort stehen bleiben. Die Frau sagt: Hör nicht auf ihn."),
        (3, "escalation", "Du rufst ihr zu, dass du nicht mehr kannst. Sie antwortet: Gut so. Gleich hast du es geschafft."),
        (3, "escalation", "Neben dir steht {ding}. Darauf ist mit Kreide ein Pfeil gemalt, und darunter ein Datum. Es ist elf Jahre alt."),
        (4, "escalation", "Das Wasser an den Wänden wird mehr. Deine Taschenlampe wird schwächer."),
        (4, "escalation", "Sie zählt rückwärts. Zehn. Neun. Acht. Bei jeder Zahl geht hinter dir ein Licht aus."),
        (5, "escalation", "Du sagst nichts mehr. Sie redet trotzdem weiter, als hättest du geantwortet."),
        (5, "escalation", "An der Decke hängt der nächste Lautsprecher. Sein Kabel ist durchtrennt."),
        (0, "twist", "Am Ende findest du das Mikrofon. Daneben läuft ein Band. Die Stimme ist elf Jahre alt."),
        (2, "twist", "Sie hat dich nie gehört. Sie hat den Weg für jeden aufgenommen, der nach ihr kommt."),
        (0, "payoff", "Du drückst auf Aufnahme und sagst: Keine Angst, ich hole dich da raus. Dann öffnest du {weg}."),
        (1, "payoff", "Draußen ist {draussen}. An der Wand stehen Namen. Du schreibst deinen dazu."),
        (0, "cliffhanger", "Dann bleibt das Band stehen. Und die Frau sagt deinen Namen. Wie kann sie ihn kennen?"),
    ]),
    dict(pattern="die Fremden beschützen dich", name="Falscher Name", twist="Du hast dein Gedächtnis verloren, und alle spielen jeden Tag mit, um dich zu schützen.", text=[
        (1, "setup", "Du bist {ort}. Alle hier begrüßen dich, aber mit einem fremden Namen."),
        (0, "setup", "{Wer} sagt: Schön, dass du wieder da bist. Du hast ihn noch nie gesehen."),
        (0, "escalation", "In deiner Jacke steckt ein Foto. Darauf bist du, Arm in Arm mit ihm."),
        (1, "escalation", "Du sagst, das muss ein Irrtum sein. Keiner widerspricht. Alle schauen auf den Boden."),
        (0, "escalation", "An deinem Handgelenk ist ein Band. Darauf steht: Bitte nicht erschrecken."),
        (2, "escalation", "Eine Frau stellt dir Tee hin, genau so, wie du ihn trinkst. Du hast nichts bestellt."),
        (1, "escalation", "Du gehst zum Ausgang. Drei Leute stehen gleichzeitig auf."),
        (2, "escalation", "Neben dir ist {ding}. Darunter klemmen Zettel, alle in deiner Schrift. Auf jedem steht: Nicht weglaufen."),
        (3, "escalation", "Du zählst die Zettel. Es sind 212."),
        (3, "escalation", "{Wer} fragt, ob du die Musik hören willst. Da ist keine Musik. Trotzdem summst du plötzlich mit."),
        (4, "escalation", "Im Fenster siehst du dein Gesicht. Es ist älter, als es sein dürfte."),
        (4, "escalation", "Jemand flüstert: Heute dauert es länger als gestern."),
        (5, "escalation", "Auf dem Tisch liegt ein Heft. Die erste Seite beginnt mit: Wenn du das liest, hast du es wieder vergessen."),
        (5, "escalation", "Du willst schreien. Da nimmt die Frau deine Hand, und deine Hand kennt ihre."),
        (0, "twist", "Dann fällt dein Blick auf das Datum. Dir fehlen sechs Jahre."),
        (2, "twist", "Sie halten dich nicht fest. Sie erzählen dir jeden Morgen von vorn, wer du bist."),
        (0, "payoff", "Du setzt dich wieder hin und fragst: Wie habe ich gestern reagiert? Er lächelt und sagt: Genau so."),
        (1, "payoff", "Du nimmst einen neuen Zettel und schreibst: Bleib. Sie meinen es gut."),
        (0, "cliffhanger", "Doch auf dem untersten Zettel steht etwas anderes: Einer von ihnen lügt. Welcher?"),
    ]),
]
EN = dict(pattern="the warning comes from yourself", twist="You sent the warnings to yourself last night.", text=[
    (1, "setup", "There is nobody else in sight."), (0, "setup", "Your phone buzzes. It says: do not trust the man in the grey coat."),
    (0, "escalation", "The lights come on, and he walks straight towards you."), (1, "escalation", "He smiles. He says your name before you do."),
    (0, "escalation", "His watch has stopped at 3:12."), (2, "escalation", "You ask who else is here. Nobody, he says. Behind him, something knocks three times."),
    (1, "escalation", "The next message is a photo. It shows you from behind, taken ten seconds ago."), (2, "escalation", "You turn around. There is only an empty chair, and a note in handwriting you know."),
    (3, "escalation", "The note gives a time: 3:12. Your phone says 3:10."), (3, "escalation", "He holds out his hand. We have to leave now, he says. His fingers are ice cold."),
    (4, "escalation", "You pull back. For one second his smile is gone."), (4, "escalation", "The light flickers. With every flicker he stands one step closer, although he never moves."),
    (5, "escalation", "You count the steps to the exit. Nine. He counts along out loud."), (5, "escalation", "In your pocket is a second note with four marks. The last one is still wet."),
    (0, "twist", "You tap the sender. It is your own number, sent yesterday at 3:12."), (2, "twist", "You have been here before. And you tried to warn yourself."),
    (0, "payoff", "This time you do not follow him. You open the back door and step into the morning."), (1, "payoff", "He stays behind, winds his watch and whispers: until tomorrow, then."),
    (0, "cliffhanger", "Then the phone buzzes again. One last message: you took the wrong door. Who sent it?"),
])
HOOKS = ["Dein Handy klingelt. Auf dem Display steht dein eigener Name.", "Hinter der Tür ruft jemand um Hilfe. Mit deiner Stimme.", "Alle Uhren hier stehen. Nur eine läuft rückwärts.", "Auf dem Zettel steht: Lies das nicht laut. Du hast es gerade getan.", "Der Mann neben dir weiß, was du gleich sagen wirst."]
HOOKS_EN = ["Your phone rings. The display shows your own name.", "Someone behind the door calls for help. In your voice.", "Every clock here has stopped. One runs backwards."]
SCENERY = [("zug|wagen|bahnsteig|schaffner|train|carriage", "interior of an empty night train carriage"), ("schnee|berg|hütte|snow", "mountain cabin in a snowstorm"), ("wald|garten|forest", "dark forest with fog"), ("straße|innenstadt|absperrung|brücke|street|city", "deserted city street at night"), ("schleuse|kapsel|raumstation|erde|space", "dim space station corridor"), ("meer|schiff|boot|wasser|sea|boat", "black sea at night"), ("festung|steintor|truhe|stone|vault", "ancient stone vault"), ("verhör|stuhl|stühle|chair", "bare room with a single lamp"), ("haus|wohnung|treppenhaus|keller|kinderbett|flur|house|corridor", "narrow old corridor at night")]
SOUNDS = [("summt|nachricht|handy|klingelt|phone|buzz", "handy"), ("klopft|tür|ausgang|öffnest|door|knock", "tuer"), ("schritt|läufst|gehst|kommt auf|walks|steps", "schritte"), ("uhr |uhr$|3 uhr|zähl|watch|clock", "uhr"), ("schnee|sturm|wind|storm", "wind"), ("wasser|water", "wasser"), ("zug|wagen|train", "zug"), ("hand|eiskalt|näher|closer|angst", "herzschlag"), ("licht geht|flackert|light", "spannung")]


def _pick(text: str, table: list[tuple[str, str]], default: str = "") -> str:
    low = text.lower()
    return next((v for k, v in table if re.search(k, low)), default)


def _num(*parts: str) -> int:
    return int(hashlib.sha256("|".join(parts).encode()).hexdigest()[:8], 16)


def _build(plot: dict, world: dict, hook: str, setup: str, target: int, last: bool) -> list[dict]:
    fill = {**world, "Wer": world["wer"][0].upper() + world["wer"][1:]}
    rows = [(p, s, t.format(**fill)) for p, s, t in plot["text"] if s != ("cliffhanger" if last else "payoff")]
    if setup:  # eigene Idee: der Ort steht schon darin
        rows = [r for r in rows if not (r[0] == 1 and r[1] == "setup")]
        rows.insert(0, (0, "setup", setup))
    total = word_count(hook) + sum(word_count(t) for p, _, t in rows if p == 0)
    keep = {i for i, r in enumerate(rows) if r[0] == 0}
    for i in sorted((i for i, r in enumerate(rows) if r[0] > 0), key=lambda i: rows[i][0]):
        n = word_count(rows[i][2])
        if total + n > target * 1.08:
            break  # nicht überspringen: spätere Sätze beziehen sich auf frühere
        keep.add(i)
        total += n
    beats = [{"section": "hook", "text": hook}]
    for i, (_, s, t) in enumerate(rows):
        if i in keep:
            if s == "setup" and beats[-1]["section"] == "setup":
                beats[-1]["text"] += " " + t
            else:
                beats.append({"section": s, "text": t})
    return beats


class MockLLM(LLMProvider):
    name = "mock"
    paid = False

    def generate(self, task: str, prompt: str, schema: type[BaseModel], context: dict) -> LLMResult:
        return LLMResult(getattr(self, "_" + task)(context))

    def _ideas(self, c: dict) -> IdeaList:
        p, n = c["params"], c["count"]
        out = []
        for i in range(n):
            plot = PLOTS[i % len(PLOTS)]
            if p.idea or p.language == "en":
                hooks = HOOKS if p.language == "de" else HOOKS_EN
                hook, title = (sentences(p.idea)[0], f"{plot['name']} {i + 1}") if p.idea and i == 0 else (hooks[i % len(hooks)], f"{plot['name']} {i + 1}")
            else:
                key = (list(W)[list(W).index(p.genre) :] + list(W)[: list(W).index(p.genre)])[0 if i < 3 else i - 2]
                hook = W[key]["hook"] if i in (0, 3, 4, 5, 6, 7) else HOOKS[(i + _num(p.genre)) % len(HOOKS)]
                title = W[key]["titel"] if i in (0, 3, 4, 5, 6, 7) else f"{plot['name']}"
            out.append(Idea(title=title, hook=hook, concept=("Demo-Idee: " + {"Schleife": "Rätselhafte Nachrichten warnen dich vor der einzigen Person, die helfen will.", "Funkstille": "Eine freundliche Stimme führt dich hinaus. Doch sie antwortet nie auf deine Fragen.", "Falscher Name": "Alle kennen dich, nur du kennst niemanden. Und keiner lässt dich gehen."}[plot["name"]]), twist=plot["twist"], pattern=plot["pattern"]))
        return IdeaList(ideas=out)

    def _script(self, c: dict) -> Script:
        p, brief, part = c["params"], c["brief"], c.get("part", 1)
        last = is_last_part(p.structure, part)
        plot = next((x for x in PLOTS if x["pattern"] == brief.get("pattern")), PLOTS[0] if p.idea else PLOTS[_num(brief.get("title", ""), p.genre) % len(PLOTS)])
        if part > 1:
            plot = PLOTS[(PLOTS.index(plot) + part - 1) % len(PLOTS)]
        own = bool(p.idea)
        world = {**(W[p.genre] if not own else EIGEN)}
        hook, setup = brief.get("hook") or (W[p.genre]["hook"] if not own else ""), ""
        if own:
            s = sentences(p.idea)
            hook = brief.get("hook") or " ".join(s[:1])
            setup = " ".join(x for x in s if x not in hook)[:400]
        if part > 1:
            hook, setup = ("Du hast die Tür geöffnet. Dahinter steht jemand, den du kennst.", "") if p.language == "de" else ("You opened the door. Someone you know is standing behind it.", "")
        if p.language == "en":
            plot, hook = EN, hook or HOOKS_EN[0]
        beats = _build(plot, world, hook, setup, target_words(p.length_s, p.language), last)
        chars = c.get("characters") or [
            CharacterDraft(name="Jona", age="27", gender="neutral", face="narrow face, tired dark eyes", hair_color="dark brown", hairstyle="short and messy", clothing="mustard yellow rain jacket, grey hoodie, dark trousers", build="slim", features="small scar on left eyebrow", personality="vorsichtig, neugierig", voice="ruhig", backstory="Ist auf dem Heimweg von der Spätschicht.").model_dump(),
            CharacterDraft(name="Herr Falk", age="60", gender="männlich", face="long face, pale eyes, thin smile", hair_color="grey", hairstyle="combed back", clothing="long grey coat, dark gloves", build="tall and thin", features="old silver wristwatch stopped at 3:12", personality="höflich, undurchschaubar", voice="leise", backstory="Niemand weiß, wie lange er schon hier ist.").model_dump()]
        title = brief.get("title") or (EIGEN["titel"] if own else W[p.genre]["titel"])
        return Script(title=title + (f" – Teil {part}" if part > 1 else ""), description=f"{sentences(hook)[0]} Was würdest du tun?" if p.language == "de" else f"{sentences(hook)[0]} What would you do?", beats=beats, characters=chars, pattern=plot["pattern"], twist_logic="Demo-Skript: Die Hinweise stehen in den Abschnitten vor dem Twist.", open_question="" if last else beats[-1]["text"])

    def _judge(self, c: dict) -> Judgement:
        """Grobe Schätzung nach festen Regeln, kein Urteil eines Modells."""
        s, p, part = c["script"], c["params"], c.get("part", 1)
        issues, beats = check_rules(s, p, part), s["beats"]
        hook, esc = beats[0]["text"], sum(b["section"] == "escalation" for b in beats)
        first = word_count(sentences(hook)[0]) if hook.strip() else 99
        text = " ".join(b["text"] for b in beats)
        avg = word_count(text) / max(1, len(sentences(text)))
        cap = lambda x: max(2, min(9, x))  # noqa: E731
        sc = Scores(hook=cap(9 - max(0, first - 11)), tension=cap(5 + min(3, esc // 2 + 1)), originality=7, clarity=cap(9 - max(0, round(avg) - 10)), emotion=7, visual=8, twist=8 if any(b["section"] == "twist" for b in beats) else 2, cliffhanger=8 if beats[-1]["section"] in ("cliffhanger", "payoff") else 3)
        return Judgement(scores=sc, strengths=["Demo-Bewertung nach festen Regeln, nicht durch ein KI-Modell"], problems=issues)

    def _revise(self, c: dict) -> Script:
        p, old = c["params"], c["script"]
        hooks = HOOKS if p.language == "de" else HOOKS_EN
        hook = next(h for h in hooks if h != old["beats"][0]["text"]) if c.get("focus") == "hook" or word_count(sentences(old["beats"][0]["text"] or "x")[0]) > 14 else old["beats"][0]["text"]
        new = self._script({**c, "brief": {"title": old["title"].split(" – Teil")[0], "hook": hook, "pattern": old.get("pattern", "")}, "characters": old.get("characters")})
        new.beats[0].text = hook
        return new

    def _hooks(self, c: dict) -> HookList:
        pool = HOOKS if c["params"].language == "de" else HOOKS_EN
        current = c["script"]["beats"][0]["text"]
        return HookList(hooks=[h for h in pool if h != current][: c["count"]])

    def _scenes(self, c: dict) -> SceneList:
        sents, sections, names, p = c["sentences"], c["sections"], c["names"], c["params"]
        out, i, place = [], 0, W[p.genre]["bild"] if not p.idea else ""
        whole = " ".join(sents)
        place = place or _pick(whole, SCENERY, "narrow old corridor at night")
        while i < len(sents):
            goal, j, words = (9 if sections[i] == "hook" else 16), i, 0
            while j < len(sents) and sections[j] == sections[i] and (j == i or words + word_count(sents[j]) <= goal):
                words += word_count(sents[j])
                j += 1
            text, sec, k = " ".join(sents[i:j]), sections[i], len(out)
            helper = bool(re.search(r"\b(er|sein|seine|he|his|him)\b|" + "|".join(re.escape(w["wer"]) for w in W.values()) + "|mantel|coat", text.lower()))
            snd = list(dict.fromkeys(s for s in (_pick(text, [t]) for t in SOUNDS) if s))[:2]
            move = {"hook": "zoom_rein", "twist": "zoom_rein", "payoff": "zoom_raus", "cliffhanger": "zoom_rein"}.get(sec, ("schwenk_rechts", "zoom_rein", "schwenk_links", "fahrt_hoch")[k % 4])
            out.append(SceneDraft(first_sentence=i + 1, last_sentence=j, action=text, image_description=("Jona, seen from behind, faces the tall man in the grey coat" if helper else ("Close view of Jona looking at a glowing phone" if "handy" in snd else "Jona stands alone and listens")) + f", {place}", camera=("extreme close-up" if sec in ("hook", "twist") else ("medium shot, eye level", "wide shot, low angle", "over the shoulder", "close-up")[k % 4]), characters=names[: 2 if helper else 1], emotion={"hook": "beunruhigt", "twist": "fassungslos", "payoff": "erleichtert"}.get(sec, "angespannt"), lighting="cold teal night, one warm amber lamp" if sec != "payoff" else "first warm morning light", background=place, sounds=snd + (["schreck"] if sec == "twist" else []), music_mood={"hook": "geheimnis", "setup": "geheimnis", "twist": "dunkel", "payoff": "hoffnung", "cliffhanger": "dunkel"}.get(sec, "spannung"), animation=dict(move=move, intensity="mittel" if sec in ("hook", "twist") else "leicht", effects=[e for e, on in (("schnee", "snow" in place), ("nebel", "forest" in place or "sea" in place or k % 3 == 1), ("lichtflackern", "flicker" in text.lower() or "flacker" in text.lower() or sec == "twist")) if on], instruction="Subtle breathing and a slow head turn, haze drifts through the light"), transition="weiss" if sec == "twist" else "schwarz" if sec == "payoff" else ("schnitt", "blende")[k % 2], speech_speed="schnell" if sec == "hook" else "langsam" if sec in ("twist", "payoff") else "normal", speech_tone={"twist": "panisch", "payoff": "warm"}.get(sec, "angespannt")))
            i = j
        return SceneList(scenes=out)
