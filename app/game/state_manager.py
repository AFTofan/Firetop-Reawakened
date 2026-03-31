from __future__ import annotations
import secrets
from typing import cast
from flask import session
from .models import Profile, State
from .constants import DEFAULT_STATE


def safe_str(x: str | None, default: str = "") -> str:
    return (x or default).strip()


def get_state() -> State:
    if "sid" not in session:
        session["sid"] = secrets.token_hex(16)

    raw = session.get("state")
    if not isinstance(raw, dict):
        raw = DEFAULT_STATE.copy()
    else:
        for k, v in DEFAULT_STATE.items():
            raw.setdefault(k, v)

    session["state"] = raw
    return cast(State, raw)


def save_state(state: State) -> None:
    session["state"] = state


def reset_state() -> State:
    state = DEFAULT_STATE.copy()
    session["state"] = state
    return cast(State, state)


def get_profile() -> Profile:
    if "sid" not in session:
        session["sid"] = secrets.token_hex(16)

    raw = session.get("profile")
    if not isinstance(raw, dict):
        raw = {
            "player_id": session["sid"],
            "name": "",
            "total_runs": 0,
            "deaths": 0,
            "completed_runs": 0,
            "highest_level": 1,
        }

    session["profile"] = raw
    return cast(Profile, raw)


def save_profile(profile: Profile) -> None:
    session["profile"] = profile