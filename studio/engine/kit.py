"""Shared helpers for the vector scene renderers (evidence, crime)."""
from gfx import *
from visuals import dark_bg

COL = {'red': RED, 'amber': AMBER, 'cyan': CYAN, 'green': GREEN, 'white': INK, 'dim': DIM}


def _base(ctx=None):
    return dark_bg('grid'), new_layer()


def _fade(ctx, t):
    return (1 - ease(prog(t, ctx.dur - 0.5, 0.5))) * ease(prog(t, 0, 0.4))


def _heading(L, head, title, a):
    draw_text(L, (110, 100), head.upper(), size=30, weight='SemiBold', color=RED, alpha=a, tracking=6, mono=True)
    if title:
        draw_text(L, (110, 150), title, size=46, weight='Bold', alpha=a)


def _note(L, s, a):
    if s:
        draw_text(L, (W - 60, H - 50), s, size=20, color=DIM, alpha=0.9 * a, anchor='rs', mono=True)
