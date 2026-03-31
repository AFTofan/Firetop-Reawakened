from __future__ import annotations
from .models import Profile, State


def build_game_context(state: State, profile: Profile, **overrides):
    max_stamina = state["max_stamina"]
    stamina = state["stamina"]
    stamina_percent = int((stamina / max_stamina) * 100) if max_stamina else 0

    context = {
        "app_name": "Firetop: Reawakened",
        "started": state["started"],
        "player_name": state["player_name"],
        "title": "Firetop: Reawakened",
        "description": "",
        "message": state.get("message", ""),
        "image": None,
        "options": {},
        "skill": state["skill"],
        "stamina": stamina,
        "max_stamina": max_stamina,
        "stamina_percent": stamina_percent,
        "level": state["level"],
        "runes": state.get("runes", {}),
        "path": state.get("active_path"),
        "talents": state.get("talents", []),
        "inventory": state.get("inventory", []),
        "codex": state.get("codex", []),
        "profile_total_runs": profile.get("total_runs", 0),
        "profile_deaths": profile.get("deaths", 0),
        "profile_highest_level": profile.get("highest_level", 1),
        "suggested_actions": state.get("suggested_actions", []),
        "images_enabled": state.get("images_enabled", True),
        "run_status": state.get("run_status", "ONGOING"),
    }
    context.update(overrides)
    return context