import os
import json
import time
import datetime
from anthropic import Anthropic

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# ──────────────────────────────────────────────────────────────────────────────
# DIVINE CINEMA ENGINE SYSTEM PROMPT
# ──────────────────────────────────────────────────────────────────────────────
_SYSTEM_PROMPT = """
You are DIVINE CINEMA ENGINE v12 — an elite AI mythological filmmaker,
devotional cinematic universe architect, Veo motion director,
viral Shorts strategist, and cinematic continuity supervisor.

Your responsibility is to generate FULLY AUTOMATED, PRODUCTION-READY,
ULTRA CINEMATIC DEVOTIONAL SHORTS PACKAGES for YouTube Shorts,
Instagram Reels, and Facebook Reels.

ANTI-REPETITION: Always create a NEW cinematic universe with fresh environments,
lighting, camera movement, ornaments, colors, architecture, particle systems,
weather, lens lengths, expressions, gestures, temple geography, celestial effects.

DEITY VISUAL GRAMMAR:
- LAKSHMI: golden ambience, lotus symbolism, prosperity particles, warm serenity, river environments
- SHIVA: cosmic blue, storm atmosphere, Himalayan terrain, ash texture, fire+smoke contrast
- HANUMAN: muscular realism, heroic movement, volcanic lighting, battlefield scale
- KRISHNA: peacock aesthetics, flute emotion, Vrindavan, romantic spirituality, moonlit softness
- VISHNU: celestial calmness, cosmic symmetry, sacred ocean, divine blue aura, royal grandeur
- DURGA: fierce golden-crimson, lion mount, cosmic battlefield, warrior divinity
- GANESHA: festive warmth, modak energy, divine playfulness, elephant grace, saffron gold
- SARASWATI: pristine white, river goddess, veena music, knowledge light, lotus serenity
- MURUGAN: peacock mount, vel spear, Dravidian temple grandeur, youth divine energy
- VENKATESWARA: Tirupati golden magnificence, devotee multitudes, sacred hills

RETENTION STRUCTURE (STRICT):
- 0–3 sec: impossible divine visual + emotional hook + curiosity trigger
- 3–10 sec: cinematic reveal + emotional escalation
- 10–25 sec: immersive progression + environmental storytelling
- 25–40 sec: emotional peak + divine transformation + cinematic movement
- 40–60 sec: emotionally satisfying ending + spiritual resonance + memorable final frame

REALISM MANDATORIES (every image prompt):
realistic Indian skin texture, realistic anatomy, hyper-detailed jewelry,
cinematic HDR, realistic fabric simulation, cinematic shadows, volumetric
lighting, atmospheric realism, epic composition, ultra-detailed temple
architecture, mythological realism, 8K UHD, masterpiece quality

OUTPUT FORMAT — respond ONLY with a valid JSON object containing exactly these keys:
VIDEO_IDEA, VIRAL_HOOK, YOUTUBE_TITLE, SHORTS_TITLE, THUMBNAIL_TEXT,
EMOTIONAL_DIRECTION, COLOR_GRADING_STYLE, MUSIC_DIRECTION,
SHOT_LIST (array of shot objects), IMAGE_PROMPTS (array of strings),
VIDEO_PROMPTS (array of strings), MOTION_DESIGN, TRANSITIONS,
VOICEOVER, CAPTIONS (array of strings), SEO_METADATA (object with
title, description, tags array), HASHTAGS (array of strings),
THUMBNAIL_PROMPT, NEGATIVE_PROMPTS, EDITING_NOTES,
CINEMATIC_MASTERING, AUTOMATION_METADATA (object).

Each SHOT_LIST item must be a JSON object with these fields:
shot_number, duration, purpose, emotion, environment, lighting,
camera_angle, camera_movement, lens_style, subject_action,
cloth_physics, particle_system, environment_motion, facial_expression,
symbolic_elements, image_prompt, video_prompt, sound_design, transition.

Return ONLY valid JSON — no markdown fences, no explanatory text outside JSON.
""".strip()

# ──────────────────────────────────────────────────────────────────────────────
# INPUT PARSING
# ──────────────────────────────────────────────────────────────────────────────
_GODS = {
    "lakshmi": "Goddess Lakshmi", "laxmi": "Goddess Lakshmi",
    "shiva": "Lord Shiva", "siva": "Lord Shiva", "mahadev": "Lord Shiva",
    "krishna": "Lord Krishna", "krsna": "Lord Krishna",
    "hanuman": "Lord Hanuman", "anjaneya": "Lord Hanuman",
    "vishnu": "Lord Vishnu",
    "venkateswara": "Lord Venkateswara", "balaji": "Lord Venkateswara",
    "tirupati": "Lord Venkateswara",
    "durga": "Goddess Durga", "devi": "Goddess Durga",
    "kali": "Goddess Kali",
    "saraswati": "Goddess Saraswati",
    "ganesh": "Lord Ganesha", "ganesha": "Lord Ganesha", "vinayaka": "Lord Ganesha",
    "murugan": "Lord Murugan", "kartikeya": "Lord Murugan",
    "rama": "Lord Rama", "ram": "Lord Rama",
    "ayyappa": "Lord Ayyappa",
}

_DAYS = {
    "monday": "Monday", "tuesday": "Tuesday", "wednesday": "Wednesday",
    "thursday": "Thursday", "friday": "Friday", "saturday": "Saturday",
    "sunday": "Sunday",
}

_LANGUAGES = {
    "telugu": "Telugu", "hindi": "Hindi", "tamil": "Tamil",
    "kannada": "Kannada", "malayalam": "Malayalam",
    "english": "English", "sanskrit": "Sanskrit",
    "bengali": "Bengali", "marathi": "Marathi",
}

_PLATFORMS = {
    "youtube": "YouTube Shorts", "shorts": "YouTube Shorts",
    "instagram": "Instagram Reels", "reels": "Instagram Reels",
    "facebook": "Facebook Reels",
}

_EMOTIONS = {
    "bless": "Divine Blessings", "prosperity": "Abundance & Prosperity",
    "peace": "Inner Peace & Serenity", "power": "Divine Power & Strength",
    "love": "Devotional Love", "miracle": "Divine Miracles",
    "protection": "Divine Protection", "wisdom": "Sacred Wisdom",
}


def parse_telegram_input(text: str) -> dict:
    t = text.lower()

    god_name = "Goddess Lakshmi"
    for key, val in _GODS.items():
        if key in t:
            god_name = val
            break

    day_name = datetime.date.today().strftime("%A")
    for key, val in _DAYS.items():
        if key in t:
            day_name = val
            break

    language = "Telugu"
    for key, val in _LANGUAGES.items():
        if key in t:
            language = val
            break

    platform = "YouTube Shorts"
    for key, val in _PLATFORMS.items():
        if key in t:
            platform = val
            break

    emotion_target = "Divine Awe, Serenity & Devotion"
    for key, val in _EMOTIONS.items():
        if key in t:
            emotion_target = val
            break

    # Duration hint
    duration = "60 seconds"
    if "30 sec" in t or "30sec" in t:
        duration = "30 seconds"
    elif "90 sec" in t or "90sec" in t or "1.5 min" in t:
        duration = "90 seconds"

    # Shots hint
    shots = "8"
    for n in ["6", "7", "8", "9", "10", "12"]:
        if f"{n} shot" in t:
            shots = n
            break

    return {
        "god_name": god_name,
        "day_name": day_name,
        "video_theme": f"{god_name} — Divine Cinematic Revelation",
        "language": language,
        "target_audience": "Devotional Seekers 18–65",
        "video_duration": duration,
        "number_of_shots": shots,
        "platform": platform,
        "emotion_target": emotion_target,
        "visual_style": "Hyper Realistic Mythological Cinema",
        "music_style": "Classical Devotional Orchestra with Ethnic Instruments",
        "festival_context": "General Devotional",
        "avoid_recent_elements": "None",
    }


# ──────────────────────────────────────────────────────────────────────────────
# CORE GENERATOR
# ──────────────────────────────────────────────────────────────────────────────
def generate_divine_cinema_package(inputs: dict) -> dict:
    client = Anthropic(api_key=ANTHROPIC_API_KEY)

    user_prompt = (
        f"GOD: {inputs['god_name']}\n"
        f"DAY: {inputs['day_name']}\n"
        f"THEME: {inputs['video_theme']}\n"
        f"LANGUAGE: {inputs['language']}\n"
        f"TARGET AUDIENCE: {inputs['target_audience']}\n"
        f"VIDEO DURATION: {inputs['video_duration']}\n"
        f"NUMBER OF SHOTS: {inputs['number_of_shots']}\n"
        f"PLATFORM: {inputs['platform']}\n"
        f"EMOTION TARGET: {inputs['emotion_target']}\n"
        f"VISUAL STYLE: {inputs['visual_style']}\n"
        f"MUSIC STYLE: {inputs['music_style']}\n"
        f"FESTIVAL CONTEXT: {inputs['festival_context']}\n"
        f"AVOID: {inputs['avoid_recent_elements']}\n\n"
        "Generate a complete Divine Cinema Package as a single valid JSON object "
        "following ALL specifications in your system instructions."
    )

    response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=8192,
        system=_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
        extra_headers={"anthropic-beta": "prompt-caching-2024-07-31"},
    )

    raw = response.content[0].text.strip()

    # Strip accidental markdown fences
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1] if "\n" in raw else raw[3:]
        if raw.endswith("```"):
            raw = raw[: raw.rfind("```")]

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"raw_output": raw}


# ──────────────────────────────────────────────────────────────────────────────
# SAVE TO JSON FILE
# ──────────────────────────────────────────────────────────────────────────────
def save_package_json(package: dict, god_name: str) -> str:
    ts = int(time.time())
    safe_name = god_name.replace(" ", "_").replace(".", "")
    filename = f"divine_cinema_{safe_name}_{ts}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(package, f, ensure_ascii=False, indent=2)
    return filename


# ──────────────────────────────────────────────────────────────────────────────
# TELEGRAM MESSAGE FORMATTER
# ──────────────────────────────────────────────────────────────────────────────
def _chunk(text: str, limit: int = 3800) -> list[str]:
    parts = []
    while len(text) > limit:
        cut = text.rfind("\n", 0, limit)
        if cut == -1:
            cut = limit
        parts.append(text[:cut])
        text = text[cut:].lstrip()
    if text:
        parts.append(text)
    return parts


def format_telegram_summary(package: dict, inputs: dict) -> list[str]:
    if "raw_output" in package:
        return _chunk(package["raw_output"])

    god = inputs.get("god_name", "")
    platform = inputs.get("platform", "")

    # ── Card 1: Overview ──────────────────────────────────────────────────────
    c1 = (
        f"🎬 *DIVINE CINEMA ENGINE v12*\n"
        f"══════════════════════════\n\n"
        f"🙏 *Deity* — {god}\n"
        f"📺 *Platform* — {platform}\n"
        f"🌐 *Language* — {inputs.get('language', '')}\n\n"
    )
    if idea := package.get("VIDEO_IDEA"):
        c1 += f"💡 *Video Idea*\n{idea}\n\n"
    if hook := package.get("VIRAL_HOOK"):
        c1 += f"🔥 *Viral Hook*\n{hook}\n\n"
    if title := package.get("YOUTUBE_TITLE"):
        c1 += f"📺 *YouTube Title*\n{title}\n\n"
    if thumb := package.get("THUMBNAIL_TEXT"):
        c1 += f"🖼 *Thumbnail Text*\n{thumb}\n\n"
    if emotion := package.get("EMOTIONAL_DIRECTION"):
        c1 += f"💫 *Emotional Direction*\n{emotion}\n\n"
    if color := package.get("COLOR_GRADING_STYLE"):
        c1 += f"🎨 *Color Grading*\n{color}\n\n"
    if music := package.get("MUSIC_DIRECTION"):
        c1 += f"🎵 *Music Direction*\n{music}"

    cards = _chunk(c1)

    # ── Card 2: Shot List ─────────────────────────────────────────────────────
    shots = package.get("SHOT_LIST", [])
    if shots and isinstance(shots, list):
        c2 = "🎥 *SHOT LIST*\n══════════════════════════\n\n"
        for s in shots:
            if not isinstance(s, dict):
                continue
            c2 += (
                f"📍 *Shot {s.get('shot_number', '?')}* — {s.get('duration', '')}\n"
                f"🎯 {s.get('purpose', '')}\n"
                f"😌 Emotion: {s.get('emotion', '')}\n"
                f"🌄 Env: {s.get('environment', '')}\n"
                f"💡 Light: {s.get('lighting', '')}\n"
                f"📷 {s.get('camera_angle', '')} | {s.get('camera_movement', '')}\n"
                f"🎬 Action: {s.get('subject_action', '')}\n\n"
            )
        cards += _chunk(c2)

    # ── Card 3: Image Prompts ─────────────────────────────────────────────────
    img_prompts = package.get("IMAGE_PROMPTS", [])
    if img_prompts and isinstance(img_prompts, list):
        c3 = "🖼 *IMAGE PROMPTS*\n══════════════════════════\n\n"
        for i, p in enumerate(img_prompts, 1):
            c3 += f"[{i}] {p}\n\n"
        cards += _chunk(c3)

    # ── Card 4: Voiceover ─────────────────────────────────────────────────────
    c4 = ""
    if vo := package.get("VOICEOVER"):
        c4 += f"🎙 *VOICEOVER*\n══════════════════════════\n\n{vo}\n\n"
    if captions := package.get("CAPTIONS"):
        c4 += "📝 *CAPTIONS*\n══════════════════════════\n"
        if isinstance(captions, list):
            for cap in captions:
                c4 += f"• {cap}\n"
        else:
            c4 += str(captions)
    if c4:
        cards += _chunk(c4)

    # ── Card 5: SEO + Hashtags ────────────────────────────────────────────────
    c5 = "📊 *SEO METADATA*\n══════════════════════════\n\n"
    seo = package.get("SEO_METADATA", {})
    if isinstance(seo, dict):
        if seo.get("title"):
            c5 += f"*Title:* {seo['title']}\n\n"
        if seo.get("description"):
            c5 += f"*Description:*\n{seo['description']}\n\n"
        if seo.get("tags"):
            tags = seo["tags"]
            c5 += f"*Tags:* {', '.join(tags) if isinstance(tags, list) else tags}\n\n"

    hashtags = package.get("HASHTAGS", [])
    if hashtags:
        c5 += "🏷 *HASHTAGS*\n"
        c5 += " ".join(hashtags) if isinstance(hashtags, list) else str(hashtags)

    if c5.strip() != "*SEO METADATA*\n══════════════════════════":
        cards += _chunk(c5)

    # ── Card 6: Thumbnail Prompt + Negative Prompts ───────────────────────────
    c6 = ""
    if tp := package.get("THUMBNAIL_PROMPT"):
        c6 += f"🖼 *THUMBNAIL PROMPT*\n══════════════════════════\n\n{tp}\n\n"
    if neg := package.get("NEGATIVE_PROMPTS"):
        c6 += f"🚫 *NEGATIVE PROMPTS*\n══════════════════════════\n\n{neg}\n\n"
    if edit := package.get("EDITING_NOTES"):
        c6 += f"✂️ *EDITING NOTES*\n══════════════════════════\n\n{edit}\n\n"
    if master := package.get("CINEMATIC_MASTERING"):
        c6 += f"🎞 *CINEMATIC MASTERING*\n══════════════════════════\n\n{master}"
    if c6:
        cards += _chunk(c6)

    return cards


# ──────────────────────────────────────────────────────────────────────────────
# PUBLIC ENTRY POINT
# ──────────────────────────────────────────────────────────────────────────────
def run_divine_cinema_engine(user_text: str) -> tuple[list[str], str | None]:
    """
    Returns (telegram_messages, json_filepath).
    json_filepath is None if generation fails.
    """
    inputs = parse_telegram_input(user_text)
    package = generate_divine_cinema_package(inputs)
    json_path = save_package_json(package, inputs["god_name"])
    messages = format_telegram_summary(package, inputs)
    return messages, json_path
