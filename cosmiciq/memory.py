"""Browser memory so a returning traveler is recognized on this device."""

from __future__ import annotations

from pathlib import Path

import streamlit.components.v1 as components

_VAULT = components.declare_component(
    "cosmiciq_memory",
    path=str(Path(__file__).resolve().parent / "frontend"),
)
_SKY = components.declare_component(
    "cosmiciq_sky",
    path=str(Path(__file__).resolve().parent / "skyfront"),
)


def memory_vault(*, payload: str, write: bool, scroll_token: str = "") -> str | dict | None:
    """Return the saved chart text, or None while the browser is still answering."""
    value = _VAULT(
        payload=payload,
        write=bool(write),
        scrollToken=scroll_token,
        notices=[],
        key="cosmiciq_memory",
        default=None,
        tab_index=-1,
    )
    if value is None or isinstance(value, (str, dict)):
        return value
    return None


def sky_latch(token: str) -> bool:
    """True after the traveler taps the chart on this visit."""
    value = _SKY(key=f"sky_latch_{token}", default=0, token=token, tab_index=-1)
    try:
        stamp = float(value)
    except (TypeError, ValueError):
        return False
    return stamp > 0


def birthday_bell(notices: list[dict[str, str]]) -> None:
    """Ask the browser to show a birthday notice. The chart memory is left alone."""
    _VAULT(
        payload="",
        write=False,
        scrollToken="",
        notices=notices,
        key="cosmiciq_bell",
        default=None,
        tab_index=-1,
    )
