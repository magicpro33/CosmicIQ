"""CosmicIQ, a pocket planetarium.

Run it with:

    streamlit run app.py
"""

from __future__ import annotations

import copy
from datetime import datetime, timezone

import streamlit as st

from cosmiciq.memory import memory_vault
from cosmiciq.profile import dumps_profile, profile_from_storage
from cosmiciq.render import shell, welcome
from cosmiciq.store import StarStore
from cosmiciq.theme import inject_css, loader

st.set_page_config(
    page_title="CosmicIQ",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="auto",
)
inject_css()
store = StarStore()

payload = ""
write = False
if "pending_payload" in st.session_state:
    payload = st.session_state.pop("pending_payload")
    write = True

if not st.session_state.get("hydrated"):
    scroll_token = "loading"
elif st.session_state.get("profile") is None:
    scroll_token = "welcome"
else:
    scroll_token = "sky-" + str(st.session_state.get("nav", "today"))
    if st.session_state.get("nav") == "horizon":
        scroll_token += f"-{st.session_state.get('horizon_year')}-{st.session_state.get('horizon_month')}"

remembered = memory_vault(payload=payload, write=write, scroll_token=scroll_token)

if not st.session_state.get("hydrated"):
    if remembered is None:
        loader()
        st.caption("If the sky stays folded, you can go on without this browser remembering you.")

        def skip_memory() -> None:
            st.session_state.profile = None
            st.session_state.hydrated = True
            st.session_state.memory_failed = True

        st.button("Continue without browser memory", on_click=skip_memory, key="skip_memory")
        st.stop()

    profile, warning = profile_from_storage(remembered)
    st.session_state.hydrated = True
    st.session_state.profile = profile
    if warning:
        st.session_state.chart_warning = warning
        st.session_state.pending_payload = ""
        st.rerun()
    if profile:
        store.upsert(profile)
        st.session_state.show_welcome_back = True


def commit(profile: dict | None, *, erase_id: str | None = None) -> None:
    previous = st.session_state.get("profile")
    if erase_id:
        store.delete(erase_id)
    if profile is None:
        st.session_state.pending_payload = ""
        st.session_state.profile = None
        st.session_state.nav = "today"
    else:
        saved = copy.deepcopy(profile)
        saved["updated_at"] = datetime.now(timezone.utc).isoformat()
        store.upsert(saved)
        st.session_state.pending_payload = dumps_profile(saved)
        st.session_state.profile = saved
        if previous is None:
            st.session_state.just_joined = True
            st.session_state.nav = "today"
    st.rerun()


if st.session_state.get("profile") is None:
    welcome(commit, store)
else:
    shell(st.session_state.profile, commit, store)
