from __future__ import annotations

import random

from .constants import BOSS_LEVELS, PATH_CONFIG
from .models import Profile, State


def add_codex_entry(state: State, text: str) -> None:
    entries = state.get("codex") or []
    entries.append(text)
    state["codex"] = entries[-40:]


def update_active_path(state: State) -> None:
    runes = state.get("runes", {})
    unlocked_path = None

    for name, cfg in PATH_CONFIG.items():
        requires = cfg.get("requires", {})
        if all(runes.get(rune, 0) >= needed for rune, needed in requires.items()):
            unlocked_path = name

    if unlocked_path and unlocked_path != state.get("active_path"):
        state["active_path"] = unlocked_path
        add_codex_entry(state, f"You have awakened the {unlocked_path} path.")


def apply_talent_automatic(state: State) -> None:
    level = state.get("level", 1)
    talents = state.get("talents", [])

    if level >= 3 and "Toughness" not in talents:
        talents.append("Toughness")
        state["max_stamina"] += 3
        state["stamina"] = min(state["max_stamina"], state["stamina"] + 3)
        add_codex_entry(state, "Talent gained: Toughness.")

    if level >= 6 and "Rune Attunement" not in talents:
        talents.append("Rune Attunement")
        add_codex_entry(state, "Talent gained: Rune Attunement.")

    if level >= 9 and "Quick Learner" not in talents:
        talents.append("Quick Learner")
        add_codex_entry(state, "Talent gained: Quick Learner.")

    state["talents"] = talents


def handle_death(state: State, profile: Profile, reason: str = "") -> None:
    if state.get("run_status") == "DEAD":
        return

    state["run_status"] = "DEAD"
    state["death_message"] = reason or "Your strength fails and the mountain claims you."
    add_codex_entry(state, "Your story ends here.")

    profile["deaths"] = profile.get("deaths", 0) + 1
    profile["highest_level"] = max(profile.get("highest_level", 1), state.get("level", 1))


def should_trigger_boss_encounter(state: State) -> bool:
    level = state.get("level", 1)
    boss_key = str(level)
    return level in BOSS_LEVELS and boss_key not in state.get("bosses_defeated", [])


def mark_boss_defeated(state: State) -> None:
    boss_key = str(state.get("level", 1))
    bosses = state.get("bosses_defeated", [])
    if boss_key not in bosses:
        bosses.append(boss_key)
        state["bosses_defeated"] = bosses


def level_up(state: State, profile: Profile) -> str:
    state["level"] += 1
    state["scenes_since_level"] = 0

    skill_delta = random.choice([-1, 0, 1])
    stamina_delta = random.choice([-1, 0, 1])

    state["skill"] += skill_delta
    state["stamina"] = max(0, min(state["max_stamina"], state["stamina"] + stamina_delta))

    add_codex_entry(state, f"You descend to Level {state['level']} of Firetop Mountain.")
    apply_talent_automatic(state)

    effects = []
    if skill_delta:
        effects.append(f"SKILL {skill_delta:+}")
    if stamina_delta:
        effects.append(f"STAMINA {stamina_delta:+}")
    if should_trigger_boss_encounter(state):
        effects.append("A boss stirs in the deep.")

    profile["highest_level"] = max(profile.get("highest_level", 1), state["level"])

    return f"You descend deeper. {' | '.join(effects) if effects else 'No major change.'}"