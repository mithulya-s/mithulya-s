"""Generate the header illustration (moonlit blue mountains over a lake) as a smooth vector SVG.

Usage:   python assets/src/scene.py            -> writes assets/header-scene.svg
         python assets/src/scene.py out.svg    -> writes somewhere else
"""
import math, random, sys
from html import escape
from pathlib import Path

# ======== edit here ========
TITLE      = "Hi, I'm Mithulya"
TITLE_SIZE = 60          # px; the image is 960 wide
SEED       = 11          # change for a differently shaped landscape
# ===========================

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "header-scene.svg"
W, H = 960, 320
HORIZON = 228            # where the water starts
rnd = random.Random(SEED)
MOON = (690, 66, 21)     # x, y, r


def f(v): return f"{v:.1f}".rstrip("0").rstrip(".")


def ridge(peaks, base, rough, step=4):
    """Mountain silhouette: max of soft peaks + layered noise. Returns heights above HORIZON."""
    phases = [(rnd.uniform(0, 6.3), rnd.uniform(0.012, 0.02) * k, rough / k) for k in (1, 2, 4, 8)]
    pts = []
    for x in range(0, W + step, step):
        h = base
        for (px, ph, pw) in peaks:
            d = abs(x - px) / pw
            h = max(h, ph * (1 - d) if d < 1 else 0)
        h += sum(a * math.sin(x * fr + p) for (p, fr, a) in phases)
        pts.append((x, max(0, h)))
    return pts


def mountain_path(pts):
    return f"M0 {HORIZON} " + " ".join(f"L{x} {f(HORIZON - h)}" for x, h in pts) + f" L{W} {HORIZON} Z"


def pine(cx, base, h, w):
    """Jagged tiered pine silhouette."""
    tiers = max(4, int(h / 16))
    top = base - h
    left = [(cx, top)]
    for i in range(tiers):
        t0 = top + h * 0.9 * i / tiers
        t1 = top + h * 0.9 * (i + 1) / tiers + h * 0.04
        wi = w * (0.25 + 0.75 * (i + 1) / tiers) * rnd.uniform(0.9, 1.08)
        left += [(cx - wi * 0.55, t0 + (t1 - t0) * 0.35), (cx - wi, t1), (cx - wi * 0.42, t1 - (t1 - t0) * 0.18)]
    left.append((cx - w * 0.08, base - h * 0.06))
    left.append((cx - w * 0.08, base + 6))
    right = [(2 * cx - x, y) for (x, y) in reversed(left[1:])]
    return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in left + right) + " Z"


# ---------- layers ----------
far  = ridge([(60, 120, 150), (230, 104, 130), (420, 128, 160), (610, 100, 120), (840, 118, 150)], 40, 7)
mid  = ridge([(0, 78, 120), (180, 84, 120), (360, 62, 100), (560, 88, 130), (760, 70, 110), (960, 84, 120)], 22, 5)
near = ridge([(120, 42, 110), (330, 30, 90), (520, 40, 100), (700, 28, 80), (880, 46, 110)], 10, 3)

trees = []
for (cx, h, w) in [(28, 190, 34), (78, 150, 28), (122, 118, 24), (160, 86, 18), (192, 62, 14),
                   (936, 196, 34), (888, 150, 28), (846, 112, 22), (812, 80, 17), (784, 58, 13)]:
    trees.append(pine(cx, H - 18, h, w))
# small distant pines on the far shore
shore = [pine(x, HORIZON + 2, rnd.uniform(10, 18), rnd.uniform(3, 5)) for x in range(230, 760, 11) if rnd.random() < 0.55]

stars = []
while len(stars) < 70:
    x, y = rnd.uniform(0, W), rnd.uniform(4, 150)
    if math.hypot(x - MOON[0], y - MOON[1]) > 60:
        stars.append((x, y, rnd.choice([0.5, 0.6, 0.7, 0.9, 1.2])))

mx, my, mr = MOON
glints = []
y, i = HORIZON + 6, 0
while y < H - 26:
    half = max(2, 34 - i * 3.2) * rnd.uniform(0.6, 1.0)
    off = rnd.uniform(-6, 6)
    glints.append(f'<rect x="{f(mx - half + off)}" y="{f(y)}" width="{f(half * 2)}" height="1.6" rx=".8" opacity="{f(max(0.15, 0.75 - i * 0.05))}"/>')
    y += rnd.uniform(3.2, 5.2); i += 1

star_svg = "".join(
    f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}"'
    + (f' class="tw" style="animation-delay:{f((k * 0.9) % 6)}s"' if k % 6 == 0 else ' opacity=".75"') + "/>"
    for k, (x, y, r) in enumerate(stars))
ripples = "".join(f'<rect x="0" y="{yy}" width="{W}" height="1"/>' for yy in range(HORIZON + 4, H, 5))

# ---------- svg ----------
title = escape(TITLE)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{title}. A moonlit night over blue mountains and a lake.">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#060F24"/><stop offset=".45" stop-color="#11284F"/>
    <stop offset=".8" stop-color="#2A5285"/><stop offset="1" stop-color="#5383B2"/>
  </linearGradient>
  <radialGradient id="glow" cx="{mx}" cy="{my}" r="190" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#BFD9F2" stop-opacity=".45"/><stop offset=".25" stop-color="#8FB6DD" stop-opacity=".18"/>
    <stop offset="1" stop-color="#8FB6DD" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="far" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4A78A8"/><stop offset="1" stop-color="#365F8E"/></linearGradient>
  <linearGradient id="mid" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2D5686"/><stop offset="1" stop-color="#21446F"/></linearGradient>
  <linearGradient id="near" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1A3860"/><stop offset="1" stop-color="#132B4C"/></linearGradient>
  <linearGradient id="haze" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#9CC0E3" stop-opacity="0"/><stop offset="1" stop-color="#9CC0E3" stop-opacity=".22"/>
  </linearGradient>
  <linearGradient id="water" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#2B4F7E"/><stop offset="1" stop-color="#0E2141"/>
  </linearGradient>
  <clipPath id="waterclip"><rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}"/></clipPath>
  <filter id="soft" x="-20%" y="-50%" width="140%" height="200%"><feDropShadow dx="0" dy="1" stdDeviation="2" flood-color="#04102A" flood-opacity=".7"/></filter>
  <filter id="blur"><feGaussianBlur stdDeviation="1.2"/></filter>
</defs>
<style>
  .tw {{ animation: tw 6s ease-in-out infinite; }}
  @keyframes tw {{ 0%,100% {{ opacity: .9; }} 50% {{ opacity: .2; }} }}
  @media (prefers-reduced-motion: reduce) {{ .tw {{ animation: none; }} }}
  .t {{ font: 600 {TITLE_SIZE}px ui-sans-serif, -apple-system, "Segoe UI", "Helvetica Neue", Arial, sans-serif; letter-spacing: .04em; fill: #EEF5FF; }}
</style>

<rect width="{W}" height="{H}" fill="url(#sky)"/>
<g fill="#DCEBFA">{star_svg}</g>
<rect width="{W}" height="{H}" fill="url(#glow)"/>
<circle cx="{mx}" cy="{my}" r="{mr}" fill="#F1F7FF"/>
<circle cx="{mx - 6}" cy="{my - 4}" r="4" fill="#DCE8F5"/><circle cx="{mx + 7}" cy="{my + 6}" r="3" fill="#E1ECF7"/>

<g id="land">
  <path d="{mountain_path(far)}" fill="url(#far)"/>
  <rect x="0" y="{HORIZON - 70}" width="{W}" height="70" fill="url(#haze)"/>
  <path d="{mountain_path(mid)}" fill="url(#mid)"/>
  <path d="{mountain_path(near)}" fill="url(#near)"/>
  <g fill="#10264A">{"".join(f'<path d="{p}"/>' for p in shore)}</g>
</g>

<rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#water)"/>
<g clip-path="url(#waterclip)" opacity=".38" filter="url(#blur)">
  <use href="#land" transform="translate(0 {2 * HORIZON}) scale(1 -1)"/>
</g>
<g fill="#A9C9EA" opacity=".07">{ripples}</g>
<g fill="#CFE3F7">{"".join(glints)}</g>
<rect x="0" y="{HORIZON - 1}" width="{W}" height="1.2" fill="#8DB3D9" opacity=".35"/>

<path d="M0 {H} L0 {H - 34} C 90 {H - 40}, 180 {H - 22}, 260 {H - 14} L 700 {H - 14} C 780 {H - 22}, 870 {H - 40}, {W} {H - 34} L{W} {H} Z" fill="#081A33"/>
<g fill="#07172E">{"".join(f'<path d="{p}"/>' for p in trees)}</g>

<text class="t" x="{W / 2}" y="132" text-anchor="middle" filter="url(#soft)">{title}</text>
</svg>
'''
OUT.write_text(svg, encoding="utf-8", newline="\n")
print("wrote", OUT, f"({len(svg) // 1024} KB)")
