from __future__ import annotations

import random

from .constants import BOSS_CONFIG, ITEM_EFFECTS, PATH_CONFIG
from .models import Event, State


def _get_path_bonus(state: State, key: str) -> int:
    path = state.get("active_path")
    if not path:
        return 0
    return int(PATH_CONFIG.get(path, {}).get(key, 0))


def _get_item_bonus(state: State, key: str) -> int:
    total = 0
    for item in state.get("inventory", []):
        total += int(ITEM_EFFECTS.get(item, {}).get(key, 0))
    return total


def generate_random_event(state: State) -> Event:
    description = random.choice(
        [
            "A faint rune glows on the wall, pulsing like a buried heartbeat.",
            "A cold sigil forms in the air before you, humming with unseen power.",
            "Ancient markings flare beneath your feet, asking for a choice.",
        ]
    )

    rune_name = random.choice(["Fire", "Shadow", "Mountain", "Mind"])
    rune_bonus = _get_path_bonus(state, "rune_bonus")
    if "Rune Attunement" in state.get("talents", []):
        rune_bonus += 1

    return {
        "kind": "rune",
        "description": description,
        "options": {
            "yes": "Reach out and accept the rune.",
            "no": "Step back and reject its power.",
        },
        "effects": {
            "yes": {
                "skill": random.choice([-1, 0, 1]),
                "stamina": random.choice([-2, 0, 1]),
            },
            "no": {
                "skill": 0,
                "stamina": 0,
            },
        },
        "rune_effects": {
            "yes": {rune_name: 1 + rune_bonus},
            "no": {},
        },
    }


def generate_combat_event() -> Event:
    enemy = random.choice(
        [
            {"name": "goblin scout", "skill": 5, "hp": 6, "boss": False},
            {"name": "skeletal warrior", "skill": 6, "hp": 7, "boss": False},
            {"name": "cave troll", "skill": 7, "hp": 9, "boss": False},
            {"name": "shadow wraith", "skill": 8, "hp": 8, "boss": False},
        ]
    )

    return {
        "kind": "combat",
        "description": f"A {enemy['name']} emerges from the dark and blocks your path.",
        "options": {
            "fight": f"Fight the {enemy['name']}.",
            "flee": "Slip back into the shadows and flee.",
        },
        "effects": {
            "fight": {"skill": 0, "stamina": 0},
            "flee": {"skill": 0, "stamina": 0},
        },
        "enemy_name": enemy["name"],
        "enemy_skill": enemy["skill"],
        "enemy_hp": enemy["hp"],
        "enemy_boss": enemy["boss"],
        "rune_effects": {},
    }


def generate_boss_event(level: int) -> Event:
    boss = BOSS_CONFIG.get(
        level,
        {
            "name": f"Guardian of Depth {level}",
            "skill": 10 + level // 2,
            "hp": 10 + level,
            "reward_rune": "Fire",
        },
    )

    return {
        "kind": "combat",
        "description": (
            f"The air hardens around you as {boss['name']} rises to challenge your descent. "
            "This is no wandering creature, but a true guardian of the mountain."
        ),
        "options": {
            "fight": f"Face {boss['name']}.",
            "flee": "Try to evade the guardian.",
        },
        "effects": {
            "fight": {"skill": 0, "stamina": 0},
            "flee": {"skill": 0, "stamina": 0},
        },
        "enemy_name": boss["name"],
        "enemy_skill": boss["skill"],
        "enemy_hp": boss["hp"],
        "enemy_boss": True,
        "boss_reward_rune": boss["reward_rune"],
        "rune_effects": {},
    }


def resolve_combat(state: State, selected: str) -> str:
    event = state.get("event")
    if not event:
        return "The moment passes."

    enemy_name = str(event.get("enemy_name", "enemy"))
    enemy_skill = int(event.get("enemy_skill", 6))
    is_boss = bool(event.get("enemy_boss", False))

    path_combat_bonus = _get_path_bonus(state, "combat_bonus")
    path_damage_reduction = _get_path_bonus(state, "damage_reduction")

    item_combat_bonus = _get_item_bonus(state, "combat_bonus")
    item_damage_reduction = _get_item_bonus(state, "damage_reduction")
    boss_bonus = _get_item_bonus(state, "boss_bonus") if is_boss else 0

    total_attack_bonus = path_combat_bonus + item_combat_bonus + boss_bonus
    total_damage_reduction = path_damage_reduction + item_damage_reduction

    if selected == "fight":
        player_roll = state["skill"] + random.randint(4, 10) + total_attack_bonus
        enemy_roll = enemy_skill + random.randint(4, 10)

        if player_roll >= enemy_roll:
            base_damage = random.randint(1, 4) if not is_boss else random.randint(2, 5)
            damage = max(0, base_damage - total_damage_reduction)
            state["stamina"] = max(0, state["stamina"] - damage)

            rewards = []

            if is_boss:
                reward_rune = str(event.get("boss_reward_rune", "Fire"))
                state["runes"][reward_rune] = state["runes"].get(reward_rune, 0) + 2
                rewards.append(f"{reward_rune} Rune +2")
                state["skill"] += 1
                rewards.append("Skill +1")
            else:
                if random.random() < 0.75:
                    rune_name = random.choice(["Fire", "Shadow", "Mountain", "Mind"])
                    state["runes"][rune_name] = state["runes"].get(rune_name, 0) + 1
                    rewards.append(f"{rune_name} Rune +1")

                if random.random() < 0.25:
                    state["skill"] += 1
                    rewards.append("Skill +1")

                if random.random() < 0.5:
                    loot = random.choice(["Rusty Blade", "Bone Charm", "Iron Ring", "Map Fragment"])
                    inventory = state.get("inventory", [])
                    inventory.append(loot)
                    state["inventory"] = inventory
                    rewards.append(f"Found: {loot}")

            reward_text = f" Rewards: {', '.join(rewards)}." if rewards else ""
            if is_boss:
                return f"You defeat {enemy_name}, suffering {damage} damage in the clash.{reward_text}"
            return f"You defeat the {enemy_name}, but suffer {damage} damage.{reward_text}"

        base_damage = random.randint(3, 6) if not is_boss else random.randint(4, 8)
        damage = max(0, base_damage - total_damage_reduction)
        state["stamina"] = max(0, state["stamina"] - damage)
        if is_boss:
            return f"{enemy_name} crushes your defense and deals {damage} damage."
        return f"The {enemy_name} overwhelms you and deals {damage} damage."

    if is_boss:
        base_damage = random.randint(2, 4)
        damage = max(0, base_damage - total_damage_reduction)
        state["stamina"] = max(0, state["stamina"] - damage)
        return f"You fail to cleanly escape {enemy_name} and suffer {damage} damage while retreating."

    if random.random() < 0.4:
        base_damage = random.randint(1, 2)
        damage = max(0, base_damage - total_damage_reduction)
        state["stamina"] = max(0, state["stamina"] - damage)
        return f"You flee from the {enemy_name}, but not before taking {damage} damage."

    return f"You flee from the {enemy_name} and escape into the dark."

def apply_ability(state: State, ability: str) -> str:
    runes = state.get("runes", {})

    if ability == "fire":
        if runes.get("Fire", 0) <= 0:
            return "You lack the Fire rune."

        runes["Fire"] -= 1
        bonus = 3
        state["skill"] += 1
        return f"You unleash Fire energy, empowering your attack (+{bonus})."

    if ability == "shadow":
        if runes.get("Shadow", 0) <= 0:
            return "You lack the Shadow rune."

        runes["Shadow"] -= 1
        state["stamina"] = min(state["max_stamina"], state["stamina"] + 2)
        return "You slip into shadow, recovering stamina."

    if ability == "mountain":
        if runes.get("Mountain", 0) <= 0:
            return "You lack the Mountain rune."

        runes["Mountain"] -= 1
        state["stamina"] += 1
        return "Stone hardens your body. You brace yourself."

    if ability == "mind":
        if runes.get("Mind", 0) <= 0:
            return "You lack the Mind rune."

        runes["Mind"] -= 1
        state["skill"] += 2
        return "Your mind sharpens your perception (+2 skill)."

    return "Nothing happens."

def use_item(state: State, item: str) -> str:
    inventory = state.get("inventory", [])

    if item not in inventory:
        return "Item not found."

    inventory.remove(item)

    if item == "Rusty Blade":
        state["skill"] += 1
        return "You grip the Rusty Blade. Your attacks feel stronger."

    if item == "Bone Charm":
        state["stamina"] = min(state["max_stamina"], state["stamina"] + 3)
        return "The Bone Charm restores your vitality."

    if item == "Iron Ring":
        state["stamina"] += 2
        return "The Iron Ring steadies your body."

    if item == "Map Fragment":
        return "You study the map fragment. It may help against future dangers."

    return "Nothing happens."