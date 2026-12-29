"""Eigenständige visuelle Identität der Marke. In den Einstellungen änderbar."""

BRAND_NAME = "LETZTES LICHT"
# Wiedererkennung: eine kalte, dunkle Welt und in jedem Bild genau eine warme Lichtquelle. Sie zeigt, worauf es ankommt.
BRAND_STYLE = (
    "Original stylized 3D animated film still, handcrafted look with soft sculpted forms, matte painted textures and slightly oversized expressive eyes. "
    "Signature rule: a cold blue-green world with exactly one warm amber light source in every frame, and that light points at what matters in the story. "
    "Cinematic lighting, volumetric haze, realistic detailed environments, shallow depth of field, 35mm lens feeling, consistent character design. "
    "Muted palette of deep teal, slate, bone white and one amber accent."
)
SAFE_ZONE = (
    "Vertical 9:16 composition. Keep faces and the key object in the upper two thirds and away from the right edge; "
    "leave calmer, darker space between 60 and 80 percent of the image height for subtitles."
)
AVOID = "No text, no letters, no logos, no watermark, no real people, no existing cartoon or film characters, no gore."


def image_prompt(scene, characters, style: str = BRAND_STYLE) -> str:
    """Baut den vollständigen Bild-Prompt: Marke, Szene, Figuren, Licht, Safe Zone."""
    parts = [style, f"Scene: {scene.image_description or scene.action}"]
    if scene.background:
        parts.append(f"Setting: {scene.background}")
    if scene.camera:
        parts.append(f"Camera: {scene.camera}")
    if scene.lighting:
        parts.append(f"Light: {scene.lighting}")
    if scene.emotion:
        parts.append(f"Emotion: {scene.emotion}")
    for c in characters:
        parts.append("Character, keep identical in every image: " + character_line(c))
    return "\n".join([*parts, SAFE_ZONE, AVOID])


def character_line(c) -> str:
    fields = [("age", c.age), ("gender", c.gender), ("face", c.face), ("hair", " ".join(x for x in (c.hair_color, c.hairstyle) if x)), ("clothing", c.clothing), ("build", c.build), ("distinctive", c.features)]
    return f"{c.name} (" + "; ".join(f"{k}: {v}" for k, v in fields if v) + ")"


def reference_prompt(c, style: str = BRAND_STYLE) -> str:
    return "\n".join([style, "Character reference sheet for one single character, front view, waist up, neutral expression, plain dark teal backdrop with one amber rim light.", "Character: " + character_line(c), "Vertical 9:16.", AVOID])
