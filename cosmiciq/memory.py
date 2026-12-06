"""Browser memory so a returning traveler is recognized on this device."""

from __future__ import annotations

from pathlib import Path

import streamlit.components.v1 as components

_VAULT = components.declare_component(
    "cosmiciq_memory",
    path=str(Path(__file__).resolve().parent / "frontend"),
)


def memory_vault(*, payload: str, write: bool, scroll_token: str = "") -> str | dict | None:
    """Return the saved chart text, or None while the browser is still answering."""
    value = _VAULT(
        payload=payload,
        write=bool(write),
        scrollToken=scroll_token,
        key="cosmiciq_memory",
        default=None,
        tab_index=-1,
    )
    if value is None or isinstance(value, (str, dict)):
        return value
    return None
