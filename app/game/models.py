from __future__ import annotations
from typing import Dict, List, Optional, Tuple, TypedDict


class Scene(TypedDict):
    title: str
    description: str
    options: List[Tuple[str, str]]
    image_prompt: str
    image_url: Optional[str]


class Event(TypedDict, total=False):
    kind: str
    description: str
    options: Dict[str, str]
    effects: Dict[str, Dict[str, int]]
    rune_effects: Dict[str, Dict[str, int]]
    enemy_name: str
    enemy_skill: int
    enemy_hp: int


class State(TypedDict):
    intro_shown: bool
    scene_count: int
    skill: int
    stamina: int
    max_stamina: int
    scene: Optional[Scene]
    event: Optional[Event]
    message: str
    pending_outcome: str
    outcome_image: Optional[str]
    player_name: str
    started: bool
    level: int
    scenes_since_level: int
    runes: Dict[str, int]
    active_path: Optional[str]
    talents: List[str]
    bosses_defeated: List[str]
    codex: List[str]
    run_status: str
    death_message: str
    inventory: List[str]
    suggested_actions: List[str]
    images_enabled: bool


class Profile(TypedDict, total=False):
    player_id: str
    name: str
    total_runs: int
    deaths: int
    completed_runs: int
    highest_level: int