from __future__ import annotations
from .models import State

PATH_CONFIG = {
    "Berserker": {
        "requires": {"Fire": 2, "Mountain": 1},
        "description": "Rune-scarred warrior of fire and stone.",
        "combat_bonus": 2,
        "damage_reduction": 0,
        "rune_bonus": 0,
    },
    "Warlock": {
        "requires": {"Shadow": 2, "Mind": 1},
        "description": "Rune-binder of shadow and thought.",
        "combat_bonus": 0,
        "damage_reduction": 0,
        "rune_bonus": 1,
    },
    "Guardian": {
        "requires": {"Mountain": 2},
        "description": "Stoic defender shaped by stone.",
        "combat_bonus": 0,
        "damage_reduction": 1,
        "rune_bonus": 0,
    },
}

TALENT_CONFIG = {
    "Toughness": {
        "id": "Toughness",
        "description": "+3 Max Stamina.",
    },
    "Rune Attunement": {
        "id": "Rune Attunement",
        "description": "Gain bonus rune power in some events.",
    },
    "Quick Learner": {
        "id": "Quick Learner",
        "description": "Levels slightly faster.",
    },
}

BOSS_LEVELS = [5, 10, 15, 20, 30, 40, 50, 75, 99]

BOSS_CONFIG = {
    5: {"name": "Ashbound Knight", "skill": 9, "hp": 12, "reward_rune": "Fire"},
    10: {"name": "Crypt Warden", "skill": 11, "hp": 15, "reward_rune": "Mountain"},
    15: {"name": "Veil Seer", "skill": 12, "hp": 16, "reward_rune": "Mind"},
    20: {"name": "Shadow Herald", "skill": 13, "hp": 18, "reward_rune": "Shadow"},
}

ITEM_EFFECTS = {
    "Rusty Blade": {
        "combat_bonus": 1,
        "description": "+1 combat roll",
    },
    "Bone Charm": {
        "damage_reduction": 1,
        "description": "-1 damage taken",
    },
    "Iron Ring": {
        "damage_reduction": 1,
        "description": "-1 damage taken",
    },
    "Map Fragment": {
        "boss_bonus": 1,
        "description": "+1 against bosses",
    },
}

DEFAULT_STATE: State = {
    "intro_shown": False,
    "scene_count": 0,
    "skill": 5,
    "stamina": 10,
    "max_stamina": 10,
    "scene": None,
    "event": None,
    "message": "",
    "pending_outcome": "",
    "outcome_image": None,
    "player_name": "",
    "started": False,
    "level": 1,
    "scenes_since_level": 0,
    "runes": {"Fire": 0, "Shadow": 0, "Mountain": 0, "Mind": 0},
    "active_path": None,
    "talents": [],
    "bosses_defeated": [],
    "codex": [],
    "run_status": "ONGOING",
    "death_message": "",
    "inventory": [],
    "suggested_actions": [],
    "images_enabled": True,
}