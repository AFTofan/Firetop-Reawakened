from __future__ import annotations

import base64
import json
import os
import uuid
from typing import Optional

from flask import current_app
from openai import OpenAI

client = OpenAI()


def _safe_str(value: object, default: str = "") -> str:
    return str(value or default).strip()


def generate_image_prompt(text: str) -> str:
    style = current_app.config["STYLE_PROMPT"]
    base = _safe_str(text)
    first_part = base.split("\n")[0].split(".")[0][:400]
    return (
        f"{style}. "
        f"Strictly black and white only, no color at all, monochrome ink illustration, "
        f"1980s fighting-fantasy book art, cross-hatching, dark fantasy. "
        f"Scene: {first_part}"
    )


def generate_image_url(prompt: str) -> Optional[str]:
    if not current_app.config.get("IMAGE_ENABLED", True):
        return None

    try:
        response = client.images.generate(
            model=current_app.config["IMAGE_MODEL"],
            prompt=prompt,
            n=1,
            size=current_app.config["IMAGE_SIZE"],
        )

        data0 = response.data[0]
        url = getattr(data0, "url", None)
        if isinstance(url, str) and url:
            return url

        b64_data = getattr(data0, "b64_json", None)
        if isinstance(b64_data, str) and b64_data:
            img_bytes = base64.b64decode(b64_data)
            out_dir = os.path.join(current_app.static_folder, "generated")
            os.makedirs(out_dir, exist_ok=True)

            filename = f"img_{uuid.uuid4().hex}.png"
            file_path = os.path.join(out_dir, filename)

            with open(file_path, "wb") as f:
                f.write(img_bytes)

            return f"/static/generated/{filename}"

    except Exception:
        return None

    return None


def generate_scene(prompt: str) -> dict:
    style = current_app.config["STYLE_PROMPT"]
    model = current_app.config["CHAT_MODEL"]

    system = (
        "You are the narrator and game engine for a dark fantasy adventure set inside Firetop Mountain.\n"
        "Respond ONLY with strict JSON using this schema:\n"
        "{\n"
        '  "title": "short room name",\n'
        '  "narration": "2-4 sentences of dark fantasy narration",\n'
        '  "choices": ["choice 1", "choice 2", "choice 3"]\n'
        "}\n"
        "Do not use markdown."
    )

    user = (
        f"Player action: {prompt}\n"
        f"Visual style: {style}\n"
        "Stay inside Firetop Mountain."
    )

    try:
        res = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            max_completion_tokens=450,
        )

        raw = _safe_str(res.choices[0].message.content)
        data = json.loads(raw)

        title = _safe_str(data.get("title"), "Unknown Chamber")
        description = _safe_str(data.get("narration"), "Darkness surrounds you.")
        choices_raw = data.get("choices") or []
        choices = [_safe_str(c) for c in choices_raw if _safe_str(c)][:3]

        if not choices:
            choices = ["Explore", "Wait", "Retreat"]

        image_prompt = generate_image_prompt(description)
        image_url = generate_image_url(image_prompt)

        return {
            "title": title,
            "description": description,
            "options": [(c, f"You chose to: {c}.") for c in choices],
            "image_prompt": image_prompt,
            "image_url": image_url,
        }

    except Exception:
        description = "A dim stone chamber opens before you, and the silence feels alive."
        image_prompt = generate_image_prompt(description)
        return {
            "title": "Unknown Chamber",
            "description": description,
            "options": [
                ("Explore the chamber", "You chose to explore."),
                ("Wait and listen", "You chose to wait."),
                ("Retreat a few steps", "You chose to retreat."),
            ],
            "image_prompt": image_prompt,
            "image_url": generate_image_url(image_prompt),
        }


def generate_outcome(choice: str, level: int, skill: int, stamina: int) -> str:
    model = current_app.config["CHAT_MODEL"]

    try:
        res = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a dark fantasy narrator inside Firetop Mountain. "
                        "Write one short immersive paragraph."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Player stats: Level {level}, Skill {skill}, Stamina {stamina}. "
                        f"Describe the outcome of this action: {choice}"
                    ),
                },
            ],
            max_completion_tokens=180,
        )
        return _safe_str(res.choices[0].message.content, "The mountain answers in silence.")
    except Exception:
        return "Your choice sends a faint echo through the dark, and something deeper within the mountain stirs."