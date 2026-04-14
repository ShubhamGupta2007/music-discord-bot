from __future__ import annotations

_user_vibes: dict[str, str] = {}


def set_user_vibe(user_id: str, vibe: str) -> None:
    _user_vibes[user_id] = vibe


def get_user_vibe(user_id: str) -> str:
    return _user_vibes.get(user_id, "something upbeat")
