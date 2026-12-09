"""Brand palette and CSS for the Project S.I.R.E.N. interface.

Palette (from the project brief):
    Deep burgundy  #591C35    Dark ocean teal #123C42
    Midnight black #101820    Muted rose      #C48A9E
    Metallic gold  #C5A46D    Pearl cream     #F5EFE6
    Slate gray     #26343D
"""

from __future__ import annotations

PALETTE: dict[str, str] = {
    "burgundy": "#591C35",
    "teal": "#123C42",
    "midnight": "#101820",
    "rose": "#C48A9E",
    "gold": "#C5A46D",
    "pearl": "#F5EFE6",
    "slate": "#26343D",
}

# Status colors for research status indicators. Text labels always accompany colors,
# so meaning never depends on color alone.
STATUS_COLORS: dict[str, str] = {
    "proposed": PALETTE["rose"],
    "active": PALETTE["gold"],
    "completed": PALETTE["pearl"],
    "warning": "#E0A458",
    "archived": PALETTE["slate"],
}


def build_css() -> str:
    """Return the CSS injected once per page (dark theme, brand accents)."""
    p = PALETTE
    return f"""
<style>
  :root {{
    --siren-burgundy: {p["burgundy"]};
    --siren-teal: {p["teal"]};
    --siren-midnight: {p["midnight"]};
    --siren-rose: {p["rose"]};
    --siren-gold: {p["gold"]};
    --siren-pearl: {p["pearl"]};
    --siren-slate: {p["slate"]};
  }}
  h1, h2, h3 {{ letter-spacing: 0.01em; }}
  h1 {{ color: var(--siren-pearl); border-bottom: 1px solid var(--siren-gold); padding-bottom: .3rem; }}
  .siren-metric {{
    background: var(--siren-slate);
    border: 1px solid var(--siren-teal);
    border-left: 4px solid var(--siren-gold);
    border-radius: 6px;
    padding: .9rem 1rem;
    margin-bottom: .6rem;
  }}
  .siren-metric .label {{ color: var(--siren-rose); font-size: .82rem; text-transform: uppercase; letter-spacing: .06em; }}
  .siren-metric .value {{ color: var(--siren-pearl); font-size: 1.9rem; font-weight: 600; }}
  .siren-metric .hint {{ color: var(--siren-pearl); opacity: .8; font-size: .8rem; }}
  .siren-notice {{
    background: var(--siren-burgundy);
    color: var(--siren-pearl);
    border-radius: 6px;
    padding: .75rem 1rem;
    margin: .5rem 0 1rem 0;
    border: 1px solid var(--siren-rose);
  }}
  .siren-badge {{
    display: inline-block;
    padding: .1rem .55rem;
    border-radius: 999px;
    font-size: .75rem;
    border: 1px solid currentColor;
    margin-right: .3rem;
  }}
  .siren-empty {{
    border: 1px dashed var(--siren-gold);
    border-radius: 6px;
    padding: 1.1rem;
    color: var(--siren-pearl);
    background: rgba(18, 60, 66, 0.35);
  }}
  .siren-footer {{
    margin-top: 3rem;
    padding-top: 1rem;
    border-top: 1px solid var(--siren-gold);
    color: var(--siren-pearl);
    font-size: .85rem;
    opacity: .9;
    text-align: center;
  }}
  .siren-sidebar-title {{ color: var(--siren-gold); font-weight: 600; margin: 0; line-height: 1.2; }}
  .siren-sidebar-sub {{ color: var(--siren-rose); font-size: .8rem; margin: 0 0 .5rem 0; }}
</style>
"""


def status_badge_html(label: str, color: str) -> str:
    """Return an HTML badge. ``label`` is escaped by the caller using ``html_escape``."""
    return f'<span class="siren-badge" style="color:{color}">{label}</span>'
