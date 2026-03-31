from __future__ import annotations
from app.game.events import apply_ability, use_item
from flask import Blueprint, current_app, redirect, render_template, request, url_for

from app.game.events import (
    generate_boss_event,
    generate_combat_event,
    generate_random_event,
    resolve_combat,
)
from app.game.progression import (
    add_codex_entry,
    handle_death,
    level_up,
    mark_boss_defeated,
    should_trigger_boss_encounter,
    update_active_path,
)
from app.game.render_context import build_game_context
from app.game.state_manager import (
    get_profile,
    get_state,
    reset_state,
    save_profile,
    save_state,
    safe_str,
)
from app.services.ai_service import generate_image_prompt, generate_image_url, generate_outcome, generate_scene

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def landing():
    return render_template("landing.html", app_name=current_app.config["APP_NAME"])


@main_bp.route("/play", methods=["GET", "POST"])
def play():
    state = get_state()
    profile = get_profile()

    if request.args.get("new") == "1":
        state = reset_state()
        save_state(state)
        return redirect(url_for("main.play"))

    if state.get("run_status") == "DEAD":
        context = build_game_context(
            state,
            profile,
            title="Your story has ended",
            description=state.get("death_message") or "You have perished in Firetop Mountain.",
            message="Start a new run to enter the mountain again.",
        )
        return render_template("game.html", **context)

    


    if not state["started"]:
        if request.method == "POST" and "player_name" in request.form:
            player_name = safe_str(request.form.get("player_name"))

            state = reset_state()
            state["started"] = True
            state["player_name"] = player_name

            profile["name"] = player_name
            profile["total_runs"] = profile.get("total_runs", 0) + 1

            save_profile(profile)
            save_state(state)
            return redirect(url_for("main.play"))

        context = build_game_context(
            state,
            profile,
            title="Welcome to Firetop Mountain",
            description="Enter your name to begin your descent.",
        )
        return render_template("game.html", **context)

    if not state["intro_shown"]:
        state["intro_shown"] = True
        intro = current_app.config["INTRO"]
        add_codex_entry(state, "You stand before the entrance to Firetop Mountain.")
        save_state(state)

        context = build_game_context(
            state,
            profile,
            title="Entrance to Firetop Mountain",
            description=intro,
            message="What will you do first?",
            suggested_actions=[
                "Enter the cavern",
                "Examine the ground",
                "Listen for footsteps",
            ],
        )
        return render_template("game.html", **context)

    if request.method == "POST":
        if "text_action" in request.form and not state.get("event"):
            action = safe_str(request.form.get("text_action"))

            if action:
                state["scene_count"] += 1

                if "Quick Learner" in state.get("talents", []):
                    state["scenes_since_level"] += 2
                else:
                    state["scenes_since_level"] += 1

                level_message = ""
                if state["scenes_since_level"] >= current_app.config["LEVEL_UP_INTERVAL"]:
                    level_message = level_up(state, profile)

                if should_trigger_boss_encounter(state):
                    state["event"] = generate_boss_event(state["level"])
                    add_codex_entry(state, "A boss bars the way forward.")
                    save_profile(profile)
                    save_state(state)

                    context = build_game_context(
                        state,
                        profile,
                        title=f"☠ Boss Encounter: {state['event']['enemy_name']}",
                        description=f"{level_message} {state['event']['description']}".strip(),
                        options=state["event"]["options"],
                        message="The mountain itself tests your worth.",
                    )
                    return render_template("game.html", **context)

                if state["scene_count"] % 4 == 0:
                    state["event"] = generate_random_event(state)
                    add_codex_entry(state, "A runic event interrupts your descent.")
                    save_profile(profile)
                    save_state(state)

                    context = build_game_context(
                        state,
                        profile,
                        title="✦ Runic Manifestation",
                        description=f"{level_message} {state['event']['description']}".strip(),
                        options=state["event"]["options"],
                        message="The mountain demands a choice.",
                    )
                    return render_template("game.html", **context)

                if state["scene_count"] % 5 == 0:
                    state["event"] = generate_combat_event()
                    add_codex_entry(state, "A hostile presence emerges from the dark.")
                    save_profile(profile)
                    save_state(state)

                    context = build_game_context(
                        state,
                        profile,
                        title=f"⚔ Encounter: {state['event']['enemy_name'].title()}",
                        description=f"{level_message} {state['event']['description']}".strip(),
                        options=state["event"]["options"],
                        message="Choose quickly.",
                    )
                    return render_template("game.html", **context)

                scene = generate_scene(action)
                if level_message:
                    scene["description"] = f"{level_message} {scene['description']}"

                state["scene"] = scene
                add_codex_entry(state, f"Action taken: {action}")
                save_profile(profile)
                save_state(state)

                context = build_game_context(
                    state,
                    profile,
                    title=scene["title"],
                    description=scene["description"],
                    image=scene.get("image_url"),
                    options={f"opt{i}": opt[0] for i, opt in enumerate(scene["options"])},
                    message="What will you do next?",
                )
                return render_template("game.html", **context)

        if "choice" in request.form and state.get("event"):
            selected = request.form["choice"]
            event = state["event"]
            kind = event.get("kind", "rune")

            if kind == "combat":
                is_boss = bool(event.get("enemy_boss", False))
                message = resolve_combat(state, selected)
                add_codex_entry(state, f"Combat resolved: {message}")

                if state["stamina"] <= 0:
                    handle_death(state, profile, "Your wounds prove too severe to endure.")
                    save_profile(profile)
                    save_state(state)
                    return redirect(url_for("main.play"))

                update_active_path(state)

                if is_boss and selected == "fight" and "defeat" in message.lower():
                    mark_boss_defeated(state)
                    add_codex_entry(state, f"{event.get('enemy_name', 'The boss')} has been defeated.")

                state["event"] = None
                save_profile(profile)
                save_state(state)

                context = build_game_context(
                    state,
                    profile,
                    title="Battle Aftermath" if not is_boss else "Boss Defeated",
                    description="The echoes of violence fade into the mountain gloom.",
                    message=message,
                    suggested_actions=[
                        "Search the area",
                        "Move forward cautiously",
                        "Take a breath and continue",
                    ],
                )
                return render_template("game.html", **context)

            effect = event["effects"].get(selected, {})
            state["skill"] += int(effect.get("skill", 0))
            state["stamina"] = max(0, min(state["max_stamina"], state["stamina"] + int(effect.get("stamina", 0))))

            rune_effects = event.get("rune_effects", {}).get(selected, {})
            rune_messages = []

            for rune_name, delta in rune_effects.items():
                state["runes"][rune_name] = state["runes"].get(rune_name, 0) + int(delta)
                rune_messages.append(f"{rune_name} Rune {int(delta):+}")

            update_active_path(state)

            if state["stamina"] <= 0:
                handle_death(state, profile, "The rune's force tears through your body.")
                save_profile(profile)
                save_state(state)
                return redirect(url_for("main.play"))

            msg_parts = [f"You chose: {event['options'].get(selected, selected)}."]
            if effect:
                msg_parts.append(
                    "Result: "
                    + " ".join([f"{k.upper()} {int(v):+}" for k, v in effect.items()])
                )
            if rune_messages:
                msg_parts.append(" ".join(rune_messages))

            state["event"] = None
            add_codex_entry(state, "The rune leaves its mark upon you.")
            save_profile(profile)
            save_state(state)

            context = build_game_context(
                state,
                profile,
                title="Runic Consequence",
                description="Ancient power courses through the chamber and into your fate.",
                message=" ".join(msg_parts),
                suggested_actions=[
                    "Study the rune traces",
                    "Press onward",
                    "Pause and gather yourself",
                ],
            )
            return render_template("game.html", **context)

        if "use_item" in request.form:
            item = request.form["use_item"]
            message = use_item(state, item)
            add_codex_entry(state, f"Item used: {item}")
            save_state(state)
            context = build_game_context(
                state,
                profile,
                title="Item Used",
                description=message,
                suggested_actions=["Continue forward"],
            )
            return render_template("game.html", **context)

        if "ability" in request.form:
            ability = request.form["ability"]
            message = apply_ability(state, ability)
            add_codex_entry(state, f"Ability used: {ability}")
            save_state(state)
            context = build_game_context(
                state,
                profile,
                title="Ability Used",
                description=message,
                suggested_actions=["Continue forward", "Prepare for danger"],
            )
            return render_template("game.html", **context)

        if "choice" in request.form and state.get("scene"):
            raw_choice = request.form["choice"]

            try:
                index = int(raw_choice.replace("opt", ""))
            except ValueError:
                index = 0

            options = state["scene"].get("options", [])
            if not options:
                index = 0
            elif index < 0 or index >= len(options):
                index = 0

            choice_text = options[index][0]
            outcome = generate_outcome(choice_text, state["level"], state["skill"], state["stamina"])
            image_prompt = generate_image_prompt(outcome)
            image = generate_image_url(image_prompt)

            state["scene"] = None
            state["message"] = outcome
            add_codex_entry(state, f"Choice resolved: {choice_text}")
            save_state(state)

            context = build_game_context(
                state,
                profile,
                title="Outcome",
                description=outcome,
                image=image,
                message="What will you do next?",
                suggested_actions=[
                    "Advance deeper",
                    "Inspect surroundings",
                    "Wait cautiously",
                ],
            )
            return render_template("game.html", **context)

    context = build_game_context(
        state,
        profile,
        title="Your Journey",
        description="The mountain waits. Choose your next move.",
        message=state.get("message", ""),
        suggested_actions=[
            "Advance cautiously",
            "Study your surroundings",
            "Rest and listen",
        ],
    )
    return render_template("game.html", **context)


@main_bp.route("/settings/toggle_images", methods=["POST"])
def toggle_images():
    state = get_state()
    text_only = str(request.form.get("text_only", "")).lower() in {"1", "true", "yes", "on"}
    state["images_enabled"] = not text_only
    save_state(state)
    return redirect(request.referrer or url_for("main.play"))