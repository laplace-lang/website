#!/usr/bin/env python3
"""Draw the background of the main page: three Laplace densities,
exp(-|x| / b) / (2b), in the colours of the theme.

    python3 scripts/laplace-density.py

writes src/assets/laplace-density.svg (dark) and -light.svg. The peak is in
the middle of the picture; 10 units are 1rem in theme.css.
"""
from math import exp
from pathlib import Path

W, H, TOP = 2400, 1000, 30  # picture, and the space above the highest peak
SCALES = [280, 160, 90]  # b, widest first (drawn at the back)
THEMES = {
    "laplace-density.svg": dict(line="#b18cf2", fill="#8b5cf6", fills=(0.16, 0.2, 0.3), lines=(0.3, 0.42, 0.7)),
    "laplace-density-light.svg": dict(line="#7c3aed", fill="#8b5cf6", fills=(0.1, 0.12, 0.2), lines=(0.25, 0.32, 0.5)),
}


def curve(b):
    """Points of the density, scaled so that the narrowest one fills the picture."""
    height = (H - TOP) * min(SCALES) / b
    half = [W / 2 * (i / 90) ** 2 for i in range(91)]  # denser near the peak
    xs = [-x for x in reversed(half)] + half[1:]
    return " ".join(f"{W / 2 + x:.1f},{H - height * exp(-abs(x) / b):.1f}" for x in xs)


for name, t in THEMES.items():
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="none">',
        "<defs>",
        '<linearGradient id="f" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="1000">'
        f'<stop offset="0" stop-color="{t["fill"]}"/><stop offset="1" stop-color="{t["fill"]}" stop-opacity="0"/></linearGradient>',
        f'<linearGradient id="l" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0">'
        + "".join(f'<stop offset="{o}" stop-color="{t["line"]}" stop-opacity="{a}"/>' for o, a in ((0, 0), (0.3, 0.5), (0.5, 1), (0.7, 0.5), (1, 0)))
        + "</linearGradient>",
        "</defs>",
    ]
    for b, fill, line in zip(SCALES, t["fills"], t["lines"]):
        p = curve(b)
        out.append(f'<polygon points="0,{H} {p} {W},{H}" fill="url(#f)" opacity="{fill}"/>')
        for width, alpha in ((9, 0.12), (4, 0.2), (1.5, 1)):  # a soft glow, then the line
            out.append(f'<polyline points="{p}" fill="none" stroke="url(#l)" stroke-width="{width}" opacity="{line * alpha:.3f}" vector-effect="non-scaling-stroke"/>')
    out.append("</svg>\n")
    (Path(__file__).parent.parent / "src/assets" / name).write_text("\n".join(out))
