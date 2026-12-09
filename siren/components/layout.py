"""Shared Streamlit layout pieces: sidebar, footer, notices, metric cards, empty states.

Only this module and ``views/`` import Streamlit. Business logic stays in ``siren.services``.
"""

from __future__ import annotations

from html import escape
from pathlib import Path

import streamlit as st

from siren.components.theme import build_css
from siren.config import ASSETS_DIR, AppConfig

FOOTER_LINES: tuple[str, ...] = (
    "Project S.I.R.E.N. | Siren of the Cyber Sea",
    "Forensic Cyberpsychology and Behavioral Security Research",
    "Created by Shavvon A. Cintron",
)

INTEGRITY_NOTICE = (
    "<strong>Research integrity notice.</strong> Project S.I.R.E.N. is a research platform, "
    "not a clinical or diagnostic tool. Labels matter: <em>established</em> theory, "
    "<em>peer-reviewed</em> findings, <em>documented</em> threat intelligence, researcher "
    "<em>interpretations</em>, <em>proposed</em> hypotheses, <em>synthetic</em> demonstrations, "
    "and <em>empirical</em> results must never be confused. Software does not provide ethics approval."
)


def apply_theme() -> None:
    """Inject the brand CSS. Call once near the top of every page."""
    st.markdown(build_css(), unsafe_allow_html=True)


def render_sidebar(config: AppConfig, active_project_code: str) -> None:
    """Draw the sidebar header: logo, product name, version, and active project."""
    with st.sidebar:
        logo_path: Path = ASSETS_DIR / "siren_trident.svg"
        if logo_path.exists():
            st.image(str(logo_path), width=56)
        st.markdown(
            '<p class="siren-sidebar-title">Project S.I.R.E.N.</p>'
            '<p class="siren-sidebar-sub">Siren of the Cyber Sea</p>',
            unsafe_allow_html=True,
        )
        st.caption(f"Version {escape(config.version)} · Local mode · Synthetic-first")
        st.caption(f"Active project: **{escape(active_project_code)}**")
        st.divider()


def render_integrity_notice() -> None:
    """Show the standing research integrity notice."""
    st.markdown(f'<div class="siren-notice">{INTEGRITY_NOTICE}</div>', unsafe_allow_html=True)


def render_footer() -> None:
    """Show the required application footer."""
    lines = "<br/>".join(escape(line) for line in FOOTER_LINES)
    st.markdown(f'<div class="siren-footer">{lines}</div>', unsafe_allow_html=True)


def render_metric_card(label: str, value: str | int | float, hint: str = "") -> None:
    """Render one metric card. ``value`` is shown exactly as given (no invented numbers)."""
    st.markdown(
        f'<div class="siren-metric"><div class="label">{escape(label)}</div>'
        f'<div class="value">{escape(str(value))}</div>'
        f'<div class="hint">{escape(hint)}</div></div>',
        unsafe_allow_html=True,
    )


def render_empty_state(message: str, next_step: str = "") -> None:
    """Explain why a list or chart is empty and what to do next."""
    extra = f"<br/><em>Next step:</em> {escape(next_step)}" if next_step else ""
    st.markdown(f'<div class="siren-empty">{escape(message)}{extra}</div>', unsafe_allow_html=True)


def render_planned_module(title: str, phase: str, purpose: str, planned_features: list[str]) -> None:
    """Placeholder page for a module that is not built yet. It states its status honestly."""
    apply_theme()
    st.title(title)
    render_integrity_notice()
    st.info(f"**Status: planned, not yet implemented.** Scheduled for {phase}.")
    st.write(purpose)
    st.markdown("**Planned features (none are working yet):**")
    for feature in planned_features:
        st.markdown(f"- {feature}")
