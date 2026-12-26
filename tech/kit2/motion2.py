"""Reel components, round 2 (Dec 2026): segmented section header, ghost slots that fill on cue, caption panel,
leader-line labels, check/cross verdict circles, bars, icons. Brand palette only; anatomy colours live in anat.py."""
import math, sys
sys.path.insert(0, "/home/claude"); sys.path.insert(0, "/home/claude/kit2")
from brand import *
import motion
from motion import mix, ease, W, H, INKBG, CREAM
from PIL import Image, ImageDraw
RED = TERRA; NAVY = INKBG
STATE = {"scenes": None, "pill": "PREVIEW"}
def eback(x):
    x = max(0.0, min(1.0, x)); s = 1.6; x -= 1; return x * x * ((s + 1) * x + s) + 1
def at(sc, b, dur=0.45, delay=0.0, t=0.0):
    bt = sc.beat_t; b = min(b, len(bt) - 1); return ease((t - bt[b][0] + 0.05 - delay) / dur)
# ---------------- header: organ chip, label, part pill, segmented bar
def chrome(d, sc_i, n, prog, organ, label, footer_l, dark, bg):
    ink = CREAM if dark else FG; faint = mix(bg, ink, 0.28)
    f = sans(28, "Bold"); d.text((80, 140), label.upper(), font=sans(24, "Bold"), fill=mix(bg, ink, 0.55))
    d.text((80, 172), organ, font=sans(34, "Bold"), fill=ink)
    pill = STATE["pill"]; pw = d.textlength(pill, font=f) + 44
    if POP and not dark:
        d.rounded_rectangle([W - 80 - pw + 5, 155, W - 75, 207], 26, fill=INK)
        d.rounded_rectangle([W - 80 - pw, 150, W - 80, 202], 26, fill=HL, outline=INK, width=4); d.text((W - 80 - pw / 2, 176), pill, font=f, fill=INK, anchor="mm")
    else:
        d.rounded_rectangle([W - 80 - pw, 150, W - 80, 202], 26, fill=RED); d.text((W - 80 - pw / 2, 176), pill, font=f, fill=CREAM, anchor="mm")
    scenes = STATE["scenes"]; gap = 10; x0, x1, y = 80, W - 80, 240; sw = (x1 - x0 - gap * (n - 1)) / n
    tnow = prog * scenes[-1].end
    for k in range(n):
        xs = x0 + k * (sw + gap); col = ink if k < sc_i else faint
        d.rounded_rectangle([xs, y, xs + sw, y + 9], 5, fill=col)
        if k == sc_i:
            sc = scenes[k]; p = max(0.0, min(1.0, (tnow - sc.start) / sc.dur))
            d.rounded_rectangle([xs, y, xs + max(10, sw * p), y + 9], 5, fill=RED)
    # caption panel
    d.rounded_rectangle([60, 1215, W - 60, 1445], 34, fill=mix(bg, ink, 0.07))
    d.text((80, 1530), footer_l, font=sans(28, "Medium"), fill=faint)
    d.text((W - 80, 1530), "For education only", font=sans(28, "Medium"), fill=faint, anchor="ra")
motion.chrome = chrome
# ---------------- components
def ghost(d, box, bg, ink, k_fill=0.0, r=26):
    """Dashed placeholder that is replaced by a filled card as k_fill goes 0->1."""
    x0, y0, x1, y1 = box; col = mix(bg, ink, 0.25 * (1 - k_fill))
    if k_fill < 1:
        dash, gap = 18, 12
        for (ax, ay, bx, by) in ((x0 + r, y0, x1 - r, y0), (x0 + r, y1, x1 - r, y1), (x0, y0 + r, x0, y1 - r), (x1, y0 + r, x1, y1 - r)):
            L = math.hypot(bx - ax, by - ay); s = 0
            while s < L:
                e = min(L, s + dash); d.line([ax + (bx - ax) * s / L, ay + (by - ay) * s / L, ax + (bx - ax) * e / L, ay + (by - ay) * e / L], fill=col, width=3); s += dash + gap
        for cx, cy, a0 in ((x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)):
            d.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 90, fill=col, width=3)
def card(d, box, bg, fill, k, text=None, ink=FG, dot=None, f=None):
    if k <= 0: return
    x0, y0, x1, y1 = box; s = 0.92 + 0.08 * eback(k)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hw, hh = (x1 - x0) / 2 * s, (y1 - y0) / 2 * s
    d.rounded_rectangle([cx - hw, cy - hh, cx + hw, cy + hh], 26, fill=mix(bg, fill, min(1, k * 1.5)))
    if text:
        f = f or sans(44, "Bold"); tx = x0 + (78 if dot else 40)
        if dot: d.ellipse([x0 + 34, cy - 12, x0 + 58, cy + 12], fill=mix(bg, dot, k))
        d.text((tx, cy), text, font=f, fill=mix(bg, ink, k), anchor="lm")
def leader(d, xy_text, xy_tip, text, k, bg, ink, f=None, anchor="rm", col=None):
    """Label with a leader line that draws itself to the structure."""
    if k <= 0: return
    f = f or sans(28, "SemiBold"); tx, ty = xy_text; px, py = xy_tip
    d.text((tx, ty), text, font=f, fill=mix(bg, ink, k), anchor=anchor)
    sx = tx + (12 if anchor[0] == "l" else -0) if anchor[0] != "r" else tx + 14
    if anchor[0] == "l": sx = tx - 14; sx = tx - 14
    ex = sx + (px - sx) * ease(k); ey = ty + (py - ty) * ease(k)
    d.line([sx, ty, ex, ey], fill=mix(bg, col or ink, k * 0.8), width=2)
    if k > 0.95: d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=col or ink)
def verdict(d, cx, cy, ok, k, bg, r=34):
    """Empty circle -> green tick or red cross."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=mix(bg, FG, 0.6), width=4)
    if k <= 0: return
    col = (62, 128, 88) if ok else RED; s = eback(k)
    d.ellipse([cx - r * s, cy - r * s, cx + r * s, cy + r * s], fill=col)
    if k > 0.4:
        q = ease((k - 0.4) / 0.6)
        if ok:
            pts = [(cx - 15, cy + 1), (cx - 4, cy + 13), (cx + 17, cy - 12)]
            m = (pts[0][0] + (pts[1][0] - pts[0][0]) * min(1, q * 2), pts[0][1] + (pts[1][1] - pts[0][1]) * min(1, q * 2))
            d.line([pts[0], m], fill=CREAM, width=7)
            if q > 0.5: d.line([pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * (q - 0.5) * 2, pts[1][1] + (pts[2][1] - pts[1][1]) * (q - 0.5) * 2)], fill=CREAM, width=7)
        else:
            e = 13 * q; d.line([cx - e, cy - e, cx + e, cy + e], fill=CREAM, width=7); d.line([cx - e, cy + e, cx + e, cy - e], fill=CREAM, width=7)
def hexcells(d, cx, cy, t, bg, ink, n_on=7, r=44):
    """Squamous-cell icon: hexagonal cells with nuclei popping in."""
    pos = [(0, 0)] + [(math.cos(a) * r * 1.8, math.sin(a) * r * 1.6) for a in [k * math.pi / 3 for k in range(6)]]
    for i, (dx, dy) in enumerate(pos[:n_on]):
        k = eback((t - 0.2 - i * 0.12) / 0.4)
        if k <= 0: continue
        rr = r * k; x, y = cx + dx, cy + dy
        pts = [(x + rr * math.cos(a), y + rr * 0.8 * math.sin(a)) for a in [j * math.pi / 3 for j in range(6)]]
        d.polygon(pts, outline=ink, width=5)
        d.ellipse([x - rr * 0.32, y - rr * 0.2, x + rr * 0.32, y + rr * 0.2], fill=ink)
def bracket(d, x, y0, y1, k, col, text, sub, bg, f=None):
    if k <= 0: return
    ym = y0 + (y1 - y0) * ease(k)
    d.line([x, y0 + 4, x, ym - 4], fill=col, width=5); d.line([x, y0 + 4, x - 12, y0 + 4], fill=col, width=5)
    if k > 0.9: d.line([x, y1 - 4, x - 12, y1 - 4], fill=col, width=5)
    d.text((x + 20, (y0 + y1) / 2 - 18), text, font=f or sans(30, "Bold"), fill=mix(bg, col, k), anchor="lm")
    d.text((x + 20, (y0 + y1) / 2 + 18), sub, font=sans(24, "Medium"), fill=mix(bg, FG, 0.6 * k), anchor="lm")
