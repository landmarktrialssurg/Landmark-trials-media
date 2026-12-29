"""Technologies in Surgery long-form renderer (1920x1080). Usage: render.py <first> <last> | stills i@t,..."""
import sys, os, json, math, subprocess, random
sys.path.insert(0, "/home/claude"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import *
from script import S, C, TITLE
from PIL import Image, ImageDraw, ImageFilter
W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__)); WK = HERE + "/work"
TM = json.load(open(f"{WK}/timing.json")); TOTAL = TM[-1]["end"]
INK = (38, 48, 62); CREAM = (250, 246, 236); RED = (196, 72, 60); GREEN = (62, 128, 88); BLUE = (70, 120, 180)
YEL = (250, 205, 60); SKIN = (236, 196, 178); FLESH = (214, 140, 130); GOLD = (232, 184, 74)
def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eback(x):
    x = clamp(x); s = 1.7; x -= 1; return x * x * ((s + 1) * x + s) + 1
def mix(a, b, t): t = clamp(t); return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def bstart(sc, b): bt = sc["_bt"]; b = min(b, len(bt) - 1); return bt[b][0] - 0.05
def k_at(sc, t, b, dur=0.5, delay=0.0): return ease((t - bstart(sc, b) - delay) / dur)
def chip(d, x, y, text, k, fill=SAND, ink=FG, f=None):
    if k <= 0: return 0
    f = f or sans(32, "SemiBold"); tw = d.textlength(text, font=f); w = tw + 48; h = f.size + 28
    oy = (1 - eback(k)) * 30
    d.rounded_rectangle([x, y + oy, x + w, y + h + oy], h // 2, fill=mix(d._bg, fill, k))
    d.text((x + 24, y + 13 + oy), text, font=f, fill=mix(d._bg, ink, k)); return w
def stamp(img, cx, cy, text, k, col=RED, rot=-6):
    if k <= 0: return
    f = sans(44, "Bold"); td = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = int(td.textlength(text, font=f)); w, h = tw + 64, 90
    s = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); sd = ImageDraw.Draw(s)
    sd.rounded_rectangle([10, 10, w + 10, h + 10], 14, outline=col + (255,), width=6)
    sd.text((42, 28), text, font=f, fill=col + (255,))
    scl = 1.0 + 1.2 * (1 - ease(k / 0.6)) if k < 1 else 1.0
    s = s.rotate(rot, expand=True, resample=Image.BICUBIC)
    s = s.resize((max(1, int(s.width * scl)), max(1, int(s.height * scl))), Image.BICUBIC)
    s.putalpha(s.split()[3].point(lambda p: int(p * clamp(k * 2))))
    img.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))
def title(d, t, text, sub=None, x=110, y=165):
    k = ease(t / 0.5); d.text((x, y + (1 - k) * 25), text, font=serif(76), fill=mix(d._bg, FG, k))
    if sub: d.text((x, y + 100), sub, font=ital(36), fill=mix(d._bg, SAGE, ease((t - 0.3) / 0.6)))
_IMG = {}
def photo(name):
    if name not in _IMG:
        p = f"{HERE}/img/{name}.jpg"
        _IMG[name] = Image.open(p).convert("RGB") if os.path.exists(p) and os.path.getsize(p) > 5000 else None
    return _IMG[name]
def framed(img, im, box, t, dur, k):
    x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0
    if k <= 0: return
    if im is None:
        ph = Image.new("RGB", (bw, bh), SAND); pd = ImageDraw.Draw(ph)
        pd.ellipse([bw/2-110, bh*0.22, bw/2+110, bh*0.22+220], fill=RULE); pd.rounded_rectangle([bw/2-200, bh*0.6, bw/2+200, bh+80], 120, fill=RULE)
        im2 = ph
    else:
        z = 1.0 + 0.08 * clamp(t / max(dur, 1)); r = max(bw / im.width, bh / im.height) * z
        rs = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        ox = (rs.width - bw) // 2; oy = int((rs.height - bh) * 0.25)
        im2 = rs.crop((ox, oy, ox + bw, oy + bh))
    sh = Image.new("RGBA", (bw + 60, bh + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([30, 36, bw + 30, bh + 36], 22, fill=(0, 0, 0, int(60 * k)))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (x0 - 30, y0 - 30))
    m = Image.new("L", (bw, bh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, bw, bh], 22, fill=int(255 * k))
    oy = int((1 - ease(k)) * 40)
    img.paste(im2, (x0, y0 + oy), m)
def spark(d, x, y, t, r=60, col=YEL, n=7, seed=0):
    rnd = random.Random(int(t * 20) + seed)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); L = rnd.uniform(r * 0.4, r)
        pts = [(x, y)]; cx, cy = x, y
        for j in range(3):
            cx += math.cos(a) * L / 3 + rnd.uniform(-8, 8); cy += math.sin(a) * L / 3 + rnd.uniform(-8, 8); pts.append((cx, cy))
        d.line(pts, fill=col, width=3)
def pen(d, x, y, ang=-35, k=1.0):
    # electrosurgical pencil: tip at (x,y)
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
    def P(s, w): return (x - ux * s - uy * w, y - uy * s + ux * w)
    d.polygon([P(0, 0), P(60, -10), P(60, 10)], fill=(150, 150, 160))
    d.polygon([P(60, -26), P(380, -30), P(380, 30), P(60, 26)], fill=mix(d._bg, (60, 140, 120), k))
    d.polygon([P(120, -28), P(160, -28), P(160, 28), P(120, 28)], fill=YEL); d.polygon([P(190, -29), P(230, -29), P(230, 29), P(190, 29)], fill=BLUE)
    d.line([P(380, 0), P(470, 40)], fill=MUTED, width=6)
def tissue(d, x0, y0, x1, y1, cut=None):
    d.rounded_rectangle([x0, y0, x1, y1], 30, fill=FLESH); d.rounded_rectangle([x0, y0, x1, y0 + 40], 20, fill=SKIN)
    if cut: d.line([cut[0], y0 + 4, cut[1], y0 + 4], fill=(120, 60, 50), width=10)
# ------------------------------------------------------------------ scene kinds
def k_sting(img, d, sc, t):
    k = eback(t / 0.6); num = str(sc["num"])
    d.text((200, 560), num, font=serif(int(380 * (0.6 + 0.4 * k))), fill=mix(d._bg, TERRA, clamp(t / 0.4)), anchor="lm")
    kx = ease((t - 0.2) / 0.6); x = 640 - 120 * (1 - kx)
    d.text((x, 420), f"CHAPTER {num}", font=sans(40, "Bold"), fill=mix(d._bg, (241, 228, 184), kx))
    d.text((x, 480), sc["title"], font=serif(96), fill=mix(d._bg, CREAM, kx))
    d.text((x, 610), sc["sub"], font=ital(48), fill=mix(d._bg, (180, 200, 190), ease((t - 0.5) / 0.6)))
    d.rectangle([x, 700, x + 1100 * ease((t - 0.3) / 0.8), 708], fill=TERRA)

def k_summary(img, d, sc, t):
    d.text((110, 180), "Remember", font=serif(80), fill=mix(d._bg, CREAM, ease(t / 0.5)))
    for i, p in enumerate(sc["points"]):
        k = ease((t - 0.4 - i * 0.35) / 0.5)
        y = 310 + i * 95
        d.ellipse([110, y + 12, 140, y + 42], fill=mix(d._bg, TERRA, k))
        d.text((170, y + (1 - k) * 15), p, font=sans(40, "SemiBold"), fill=mix(d._bg, CREAM, k))
    ks = k_at(sc, t, 2, 0.6)
    if ks > 0:
        d.rounded_rectangle([1300, 400, 1800, 700], 30, fill=mix(d._bg, RED, ks))
        d.text((1550, 500), "SUBSCRIBE", font=sans(56, "Bold"), fill=mix(d._bg, CREAM, ks), anchor="mm")
        d.text((1550, 590), "Technologies in Surgery", font=ital(36), fill=mix(d._bg, CREAM, ks), anchor="mm")

def chrome(d, si, sc, t, dark):
    ink = CREAM if dark else FG; faint = mix(d._bg, ink, 0.35); chn = sc["chapter"]
    lab = f"{chn} · {C[chn - 1].upper()}" if chn else "TECHNOLOGIES IN SURGERY"
    d.text((110, 62), lab, font=sans(26, "Bold"), fill=SAGE if not dark else (180, 200, 190))
    d.text((W - 110, 62), f"Technologies in Surgery · {TITLE}", font=sans(26, "SemiBold"), fill=faint, anchor="ra")
    y = 110; d.line([110, y, W - 110, y], fill=faint, width=3)
    for i in range(1, len(C) + 1):
        st = next(TM[j]["start"] for j, s in enumerate(S) if s["chapter"] == i)
        x = 110 + (W - 220) * st / TOTAL; d.line([x, y - 9, x, y + 9], fill=faint, width=3)
    xd = 110 + (W - 220) * (TM[si]["start"] + t) / TOTAL
    d.line([110, y, xd, y], fill=ink, width=5); s = 13; d.polygon([(xd, y - s), (xd + s, y), (xd, y + s), (xd - s, y)], fill=TERRA)

def caption(d, text, t0, t1, t, dark):
    f = serif(54); bg = d._bg
    words = [(w.replace("*", ""), "*" in w) for w in text.split()]
    sp = d.textlength(" ", font=f); tw = sum(d.textlength(w, font=f) for w, _ in words) + sp * (len(words) - 1)
    x = (W - tw) / 2; y = 975; ink = CREAM if dark else FG; acc = (241, 228, 184) if dark else TERRA; acc_ink = FG if dark else CREAM
    span = max(0.3, min(t1 - t0, 3.0)); n = len(words)
    for i, (w, key) in enumerate(words):
        ts = t0 + span * i / max(1, n); on = t >= ts; ww = d.textlength(w, font=f)
        if key and on:
            p = ease((t - ts) / 0.2); d.rounded_rectangle([x - 10, y - 4, x - 10 + (ww + 20) * p, y + f.size + 12], 10, fill=acc); col = mix(ink, acc_ink, p)
        else: col = ink if on else mix(bg, ink, 0.3)
        d.text((x, y), w, font=f, fill=col); x += ww + sp


DARK = ("sting", "summary")
def k_date(img, d, sc, t):
    k = eback((t - 0.1) / 0.7)
    cx = W / 2
    d.rounded_rectangle([cx - 330, 200, cx + 330, 560], 30, fill=mix(d._bg, CARD, clamp(k)), outline=mix(d._bg, RULE, clamp(k)), width=4)
    d.rectangle([cx - 330, 200, cx + 330, 290], fill=mix(d._bg, RED, clamp(k)))
    d.text((cx, 245), sc["month"], font=sans(44, "Bold"), fill=mix(d._bg, CREAM, clamp(k)), anchor="mm")
    d.text((cx, 425), sc["day"], font=serif(int(180 * (0.5 + 0.5 * clamp(k)))), fill=mix(d._bg, FG, clamp(k)), anchor="mm")
    d.text((cx, 610), sc["place"], font=ital(46), fill=mix(d._bg, SAGE, ease((t - 0.6) / 0.6)), anchor="mm")
    stamp(img, cx + 470, 330, sc["stamp"], k_at(sc, t, 1, 0.6), col=GREEN, rot=8)
    d = ImageDraw.Draw(img); d._bg = BG
    k3 = k_at(sc, t, 1)
    if k3 > 0:
        d.text((cx, 720), sc["cite"], font=sans(30, "Medium"), fill=mix(d._bg, FG, k3), anchor="mm")
        d.text((cx, 780), sc["cite2"], font=ital(34), fill=mix(d._bg, MUTED, k3), anchor="mm")
    return d
def k_timeline(img, d, sc, t):
    title(d, t, "A century of staples")
    ev = sc["events"]; x0, x1, y = 200, 1680, 560
    d.line([x0, y, x0 + (x1 - x0) * ease(t / 1.5), y], fill=FG, width=6)
    for i, (yr, lab) in enumerate(ev):
        k = ease((t - 0.3 - i * 0.6) / 0.5)
        if k <= 0: continue
        x = x0 + (x1 - x0) * i / (len(ev) - 1)
        r = 18 * eback(k); d.ellipse([x - r, y - r, x + r, y + r], fill=TERRA)
        up = i % 2 == 0; ty = y - 150 if up else y + 50
        d.text((x, ty + (1 - k) * 20), yr, font=serif(48), fill=mix(d._bg, FG, k), anchor="ma")
        d.text((x, ty + 62 + (1 - k) * 20), lab, font=sans(28, "SemiBold"), fill=mix(d._bg, SAGE, k), anchor="ma")

# ================================================================== episode 3 kinds: staplers
STEEL = (150, 160, 172); STEEL_D = (96, 106, 120); STEEL_L = (205, 212, 220); BOWEL = (232, 160, 150); BOWEL_D = (196, 110, 104)
VESS = (190, 50, 50)
def ubend(d, cx, yb, half, legh, f, col=STEEL_D, w=6, r=None):
    """Staple: base at yb, legs up legh; f=0 open U, f=1 closed B (tips curl back down inside)."""
    r = r or half * 0.55
    d.line([cx - half, yb, cx + half, yb], fill=col, width=w)
    for s in (-1, 1):
        x = cx + s * half; top = yb - legh
        d.line([x, yb, x, top], fill=col, width=w)
        if f > 0:
            pts = []; n = 10
            for i in range(n + 1):
                a = math.pi * f * i / n           # sweep over the top, inward
                pts.append((x - s * r * (1 - math.cos(a)), top - r * math.sin(a)))
            pts.append((x - s * 2 * r, top + r * 0.9 * f))
            d.line(pts, fill=col, width=w, joint="curve")
def jaw(d, x0, y0, x1, y1, k, col=STEEL):
    d.rounded_rectangle([x0, y0, x1, y1], 16, fill=mix(d._bg, col, k), outline=mix(d._bg, STEEL_D, k), width=3)
def k_hook(img, d, sc, t):
    d.text((110, 175), "TECHNOLOGIES IN SURGERY", font=sans(32, "Bold"), fill=mix(d._bg, SAGE, ease(t / 0.5)))
    d.text((110, 220), "Surgical", font=serif(130), fill=mix(d._bg, FG, ease((t - 0.2) / 0.6)))
    d.text((110, 370), "Staplers", font=serif(130), fill=mix(d._bg, FG, ease((t - 0.35) / 0.6)))
    cx, cy = 1380, 540
    kc = clamp((t - 0.8) / 1.4); kf = clamp((t - 2.4) / 1.6); ks = clamp((t - 4.4) / 1.2)
    gap = 26 * ease(ks)
    for side in (-1, 1):    # bowel halves
        y0, y1 = (cy - 330, cy - 8 - gap) if side < 0 else (cy + 8 + gap, cy + 330)
        if side < 0: d.rounded_rectangle([cx - 110, y0, cx + 110, y1 + 20], 60, fill=BOWEL, outline=BOWEL_D, width=4)
        else: d.rounded_rectangle([cx - 110, y0 - 20, cx + 110, y1], 60, fill=BOWEL, outline=BOWEL_D, width=4)
    if ks > 0:
        d.rectangle([cx - 112, cy - 10 - gap, cx + 112, cy - 8 - gap + 10], fill=BG); d.rectangle([cx - 112, cy + 8 + gap - 10, cx + 112, cy + 10 + gap], fill=BG)
        d.rounded_rectangle([cx - 110, cy - 40 - gap, cx + 110, cy - 8 - gap], 8, fill=BOWEL)
        d.rounded_rectangle([cx - 110, cy + 8 + gap, cx + 110, cy + 40 + gap], 8, fill=BOWEL)
    if kf > 0:   # staple marks: 3 staggered rows each side
        for side in (-1, 1):
            for r_ in range(3):
                yy = cy + side * (16 + gap + r_ * 10); off = 9 if r_ % 2 else 0
                n = int(16 * kf)
                for i in range(n):
                    x = cx - 100 + off + i * 12
                    if x < cx + 104: d.line([x, yy, x + 7, yy], fill=STEEL_D, width=3)
    # jaws: come in from the right, close, then withdraw
    out = ease((t - 4.0) / 1.0)
    jx0 = cx - 150 + 900 * out; jx1 = W + 40
    if jx0 < W:
        op = 90 * (1 - ease(kc))
        jaw(d, jx0, cy - 60 - op, jx1, cy - 14 - op * 0.2, 1)
        jaw(d, jx0, cy + 14, jx1, cy + 60, 1, col=STEEL_L)
        if 0 < kf < 1 and out < 0.05:
            kx = jx0 + (cx + 140 - jx0) * (1 - kf); d.polygon([(kx, cy - 10), (kx + 30, cy), (kx, cy + 10)], fill=RED)
    y = 560
    for b, txt in [(1, "No needle, no knot"), (2, "1908: two hours to load")]:
        chip(d, 110, y, txt, k_at(sc, t, b), fill=SAND if b == 1 else (250, 225, 215), ink=FG if b == 1 else RED); y += 100
    x = 110
    for i, s_ in enumerate(["Who started it", "How it works", "What it does today"]):
        x += chip(d, x, 790, s_, k_at(sc, t, 3, delay=i * 0.15), fill=SAGE, ink=CREAM) + 20
    d.text((cx, 920), "Schematic", font=sans(20, "Medium"), fill=MUTED, anchor="mm")
def scale_dial(d, cx, cy, R, val, k, lab):
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=mix(d._bg, CARD, k), outline=mix(d._bg, FG, k), width=5)
    for i in range(11):
        a = math.radians(210 - 240 * i / 10)
        d.line([cx + math.cos(a) * R * .8, cy - math.sin(a) * R * .8, cx + math.cos(a) * R * .92, cy - math.sin(a) * R * .92], fill=mix(d._bg, FG, k), width=3)
    a = math.radians(210 - 240 * val * k)
    d.line([cx, cy, cx + math.cos(a) * R * .75, cy - math.sin(a) * R * .75], fill=RED, width=6); d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=FG)
    d.text((cx, cy + R * .45), lab, font=sans(28, "Bold"), fill=mix(d._bg, FG, k), anchor="mm")
def clock(d, cx, cy, R, frac, k):
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=mix(d._bg, CARD, k), outline=mix(d._bg, FG, k), width=5)
    if frac > 0: d.pieslice([cx - R + 10, cy - R + 10, cx + R - 10, cy + R - 10], -90, -90 + 360 * frac, fill=mix(d._bg, (250, 225, 215), k))
    a = math.radians(90 - 360 * frac * 2)
    d.line([cx, cy, cx + math.cos(a) * R * .7, cy - math.sin(a) * R * .7], fill=FG, width=5)
    d.line([cx, cy, cx + math.cos(math.radians(90 - 360 * frac / 6)) * R * .45, cy - math.sin(math.radians(90 - 360 * frac / 6)) * R * .45], fill=FG, width=7)
def tweezers(d, x, y, k, ang=-0.6):
    L = 220; c = mix(d._bg, STEEL_D, k)
    for s in (-1, 1):
        d.line([x, y, x - L * math.cos(ang) + s * 14, y - L * math.sin(ang) * -1 - 60], fill=c, width=8)
def art_hultl(img, d, t, k, sc):
    # big machine box with many parts
    x0, y0 = 980, 300
    d.rounded_rectangle([x0, y0, x0 + 520, y0 + 260], 24, fill=mix(d._bg, STEEL, k), outline=mix(d._bg, STEEL_D, k), width=5)
    for i in range(6):
        d.ellipse([x0 + 40 + i * 78, y0 + 40, x0 + 90 + i * 78, y0 + 90], fill=mix(d._bg, STEEL_D, k))
        d.rectangle([x0 + 40 + i * 78, y0 + 130, x0 + 90 + i * 78, y0 + 220], fill=mix(d._bg, STEEL_L, k))
    d.rectangle([x0 + 520, y0 + 110, x0 + 760, y0 + 150], fill=mix(d._bg, STEEL_D, k))
    d.text((x0 + 260, y0 + 290), "12 moving parts · heavy", font=ital(32), fill=mix(d._bg, MUTED, k), anchor="ma")
    k2 = k_at(sc, t, 2, 0.6)
    if k2 > 0:
        scale_dial(d, 1110, 780, 120, 0.85, k2, "kg")
        fr = clamp((t - bstart(sc, 2)) / 4.0)
        clock(d, 1480, 780, 120, fr, k2); d.text((1480, 930), "about 2 hours", font=sans(26, "Bold"), fill=mix(d._bg, FG, k2), anchor="mm")
    else:
        for i in range(int(8 * k_at(sc, t, 1, 1.5))):
            ubend(d, 1060 + i * 60, 760, 16, 34, 0, w=5)
        d.text((1270, 830), "fine wire staples", font=ital(30), fill=mix(d._bg, MUTED, k_at(sc, t, 1)), anchor="ma")
def art_petz(img, d, t, k, sc):
    x0, y0 = 1000, 360
    d.rounded_rectangle([x0, y0, x0 + 560, y0 + 54], 18, fill=mix(d._bg, STEEL, k), outline=mix(d._bg, STEEL_D, k), width=4)
    d.rounded_rectangle([x0, y0 + 80, x0 + 560, y0 + 134], 18, fill=mix(d._bg, STEEL_L, k), outline=mix(d._bg, STEEL_D, k), width=4)
    d.rectangle([x0 + 560, y0 + 20, x0 + 720, y0 + 110], fill=mix(d._bg, STEEL_D, k))
    d.ellipse([x0 + 690, y0 + 40, x0 + 760, y0 + 90], fill=mix(d._bg, GOLD, k))
    k1 = k_at(sc, t, 1, 0.6)
    if k1 > 0:
        scale_dial(d, 1180, 760, 120, 0.2, k1, "about 1 kg")
        for i in range(5): ubend(d, 1440 + i * 50, 790, 14, 30, 1, col=mix(d._bg, (176, 176, 186), k1), w=5)
        d.text((1540, 840), "nickel-silver", font=ital(28), fill=mix(d._bg, MUTED, k1), anchor="ma")
    k2 = k_at(sc, t, 2, 0.8)
    if k2 > 0:
        d.ellipse([x0 + 120, y0 + 30, x0 + 430, y0 + 110], outline=mix(d._bg, BOWEL_D, k2), width=0, fill=None)
        d.text((x0 + 280, y0 + 180), "closing the stomach", font=ital(30), fill=mix(d._bg, MUTED, k2), anchor="ma")
def art_soviet(img, d, t, k, sc):
    x0, y0 = 1000, 300
    labs = ["Vessels", "Bronchus", "Lung", "Stomach", "Bowel"]
    for i, lab in enumerate(labs):
        kk = k_at(sc, t, 1 if i == 0 else 2, 0.5, delay=(0 if i == 0 else (i - 1) * 0.25))
        if kk <= 0: continue
        x = x0 + (i % 3) * 270; y = y0 + (i // 3) * 200; oy = (1 - eback(kk)) * 30
        d.rounded_rectangle([x, y + oy, x + 240, y + 160 + oy], 22, fill=mix(d._bg, CARD, kk), outline=mix(d._bg, RULE, kk), width=3)
        d.rounded_rectangle([x + 30, y + 40 + oy, x + 210, y + 70 + oy], 10, fill=mix(d._bg, STEEL, kk))
        d.text((x + 120, y + 115 + oy), lab, font=sans(30, "Bold"), fill=mix(d._bg, FG, kk), anchor="mm")
    k3 = k_at(sc, t, 3, 0.5)
    if k3 > 0:
        bx, by = 1080, 760
        d.rounded_rectangle([bx, by, bx + 560, by + 60], 12, fill=mix(d._bg, STEEL_L, k3), outline=mix(d._bg, STEEL_D, k3), width=3)
        n = int(clamp((t - bstart(sc, 3)) / 3.0) * 10)
        for i in range(n): ubend(d, bx + 40 + i * 52, by + 46, 12, 26, 0, w=4)
        x = bx + 40 + n * 52; tip = (x, by + 10)
        d.line([tip[0], tip[1], tip[0] + 160, tip[1] - 150], fill=STEEL_D, width=8); d.line([tip[0] + 14, tip[1], tip[0] + 174, tip[1] - 140], fill=STEEL_D, width=8)
        d.text((bx + 280, by + 100), "one staple at a time", font=ital(30), fill=mix(d._bg, MUTED, k3), anchor="ma")
def k_cards(img, d, sc, t):
    title(d, t, sc["title"], sc.get("sub"))
    y = 360
    for b, txt in sc["chips"]:
        chip(d, 110, y, txt, k_at(sc, t, b, delay=0.1 * (y - 360) / 95)); y += 100
    a = sc["art"]; kk = ease((t - 0.3) / 0.6)
    {"hultl": art_hultl, "petz": art_petz, "soviet": art_soviet}[a](img, d, t, kk, sc)
    d.text((1300, 925), "Illustration", font=sans(20, "Medium"), fill=MUTED, anchor="mm")
def k_ravitch(img, d, sc, t):
    title(d, t, "Across the Iron Curtain", "Mark Ravitch, 1910–1989")
    y = 360
    for b, txt in [(0, "1958: US medical delegation"), (1, "Kiev: Amosov's lung staplers"), (2, "Baltimore: with Steichen"), (3, "Leon Hirsch, entrepreneur")]:
        chip(d, 110, y, txt, k_at(sc, t, b)); y += 100
    A = (1500, 360); B = (1020, 640)   # Kiev, Baltimore (schematic)
    k0 = k_at(sc, t, 0, 0.6)
    if k0 > 0:
        d.rounded_rectangle([900, 250, 1800, 860], 30, fill=mix(d._bg, CARD, k0), outline=mix(d._bg, RULE, k0), width=3)
    k1 = k_at(sc, t, 1, 0.5)
    if k1 > 0:
        d.ellipse([A[0] - 16, A[1] - 16, A[0] + 16, A[1] + 16], fill=RED); d.text((A[0] + 30, A[1]), "Kiev", font=sans(36, "Bold"), fill=FG, anchor="lm")
        d.text((A[0] - 40, A[1] + 70), "bronchus stapler", font=ital(28), fill=MUTED, anchor="ma")
    k2 = k_at(sc, t, 2, 1.2)
    if k2 > 0:
        pts = []
        for i in range(31):
            s = i / 30 * k2; x = A[0] + (B[0] - A[0]) * s; y_ = A[1] + (B[1] - A[1]) * s - 220 * math.sin(math.pi * s)
            pts.append((x, y_))
        d.line(pts, fill=TERRA, width=5, joint="curve")
        x, y_ = pts[-1]; d.rounded_rectangle([x - 30, y_ - 14, x + 30, y_ + 14], 6, fill=STEEL_D)
        if k2 > .95: d.ellipse([B[0] - 16, B[1] - 16, B[0] + 16, B[1] + 16], fill=GREEN); d.text((B[0] + 30, B[1]), "Baltimore", font=sans(36, "Bold"), fill=FG, anchor="lm")
    k3 = k_at(sc, t, 3, 0.5)
    if k3 > 0:
        d.rounded_rectangle([1100, 720, 1700, 830], 22, fill=mix(d._bg, (250, 225, 215), k3))
        d.text((1400, 775), "Leon Hirsch: could this be a business?", font=sans(30, "Bold"), fill=mix(d._bg, RED, k3), anchor="mm")
    d.text((1350, 925), "Schematic map, not to scale", font=sans(20, "Medium"), fill=MUTED, anchor="mm")
def k_staple(img, d, sc, t):
    title(d, t, "The staple", "From U to B")
    cx = 1250; ya = 330; legh = 140
    d.rounded_rectangle([900, ya - 70, 1600, ya + 40], 16, fill=STEEL, outline=STEEL_D, width=3)
    for s_ in (-1, 1): d.arc([cx + s_ * 70 - 34, ya + 10, cx + s_ * 70 + 34, ya + 70], 180, 360, fill=STEEL_D, width=5)
    d.text((1620, ya - 15), "anvil", font=sans(30, "Bold"), fill=FG, anchor="lm")
    kcl = k_at(sc, t, 1, 0.8)
    top = ya + 40; thick = 230 - 90 * kcl; bot = top + thick
    d.rounded_rectangle([900, top, 1600, bot], 20, fill=BOWEL, outline=BOWEL_D, width=3)
    for i in range(3): d.line([900, top + thick * (i + 1) / 4, 1600, top + thick * (i + 1) / 4], fill=BOWEL_D, width=2)
    d.text((1620, (top + bot) / 2), "tissue", font=sans(30, "Bold"), fill=FG, anchor="lm")
    yc = bot
    d.rounded_rectangle([900, yc, 1600, yc + 150], 16, fill=STEEL_L, outline=STEEL_D, width=3)
    d.text((1620, yc + 75), "cartridge", font=sans(30, "Bold"), fill=FG, anchor="lm")
    kd = clamp((t - bstart(sc, 1) - 1.0) / 2.0); kb = clamp((t - bstart(sc, 2)) / 1.5)
    yb0 = yc + 146; yb1 = top + legh
    yb = yb0 + (yb1 - yb0) * ease(kd)
    d.rectangle([cx - 90, yb + 6, cx + 90, max(yb + 8, min(yb + 40, yc + 148))], fill=TERRA)
    if kd > 0:
        sx = 900 + 700 * kd; d.polygon([(sx - 60, yc + 146), (sx + 40, yc + 146), (sx + 40, yc + 100)], fill=GOLD)
    ubend(d, cx, yb, 70, legh if kd < 1 else legh, ease(kb), col=(60, 66, 76), w=9, r=34)
    ky = k_at(sc, t, 3, 0.6)
    if ky > 0:
        for s_ in (-1, 1):
            vx = cx + s_ * 30; vy = yb - 55
            d.ellipse([vx - 15, vy - 15, vx + 15, vy + 15], fill=mix(BOWEL, VESS, ky))
            ph = (t * 1.5) % 1; d.ellipse([vx - 5, vy - 5 - 28 + 56 * ph, vx + 5, vy + 5 - 28 + 56 * ph], fill=(255, 200, 200))
        d.text((cx, 905), "blood still reaches the cut edge", font=ital(34), fill=mix(d._bg, RED, ky), anchor="mm")
    y = 360
    for b, txt in [(0, "Open U in the cartridge"), (1, "Sled pushes drivers up"), (2, "Anvil pockets curl the legs"), (3, "B shape: room for vessels")]:
        chip(d, 110, y, txt, k_at(sc, t, b), fill=(250, 225, 215) if b == 3 else SAND, ink=RED if b == 3 else FG); y += 100
    d.text((1250, 945), "Schematic, not to scale", font=sans(20, "Medium"), fill=MUTED, anchor="mm")
def k_rows(img, d, sc, t):
    title(d, t, "Rows, a blade, and the right height")
    x0, x1, cy = 820, 1800, 470
    kc = k_at(sc, t, 1, 0.4); gap = 40 * clamp((t - bstart(sc, 1) - 2.2) / 1.0)
    for side in (-1, 1):
        y0 = cy - 150 - gap if side < 0 else cy + 2 + gap
        d.rounded_rectangle([x0, y0, x1, y0 + 148], 18, fill=BOWEL, outline=BOWEL_D, width=3)
    for side in (-1, 1):
        for r_ in range(3):
            kr = k_at(sc, t, 0, 0.5, delay=0.35 * r_ + (0.2 if side > 0 else 0))
            if kr <= 0: continue
            yy = cy + side * (26 + r_ * 26) + (side * gap)
            off = 18 if r_ % 2 else 0; n = int(28 * kr)
            for i in range(n):
                x = x0 + 30 + off + i * 34
                if x < x1 - 30: d.rounded_rectangle([x, yy - 4, x + 22, yy + 4], 3, fill=STEEL_D)
    if 0 < kc:
        bx = x0 + (x1 - x0) * clamp((t - bstart(sc, 1)) / 2.0)
        d.line([x0, cy, bx, cy], fill=BG, width=6)
        d.polygon([(bx, cy - 16), (bx + 34, cy), (bx, cy + 16)], fill=RED)
    k2 = k_at(sc, t, 2, 0.5)
    if k2 > 0:
        cols = [(200, 200, 205), (80, 140, 200), (220, 190, 60), (70, 140, 90), (60, 60, 64)]
        labs = ["thin", "", "medium", "", "thick"]
        for i, c in enumerate(cols):
            kk = k_at(sc, t, 2, 0.4, delay=0.15 * i)
            x = 830 + i * 195; h = 40 + i * 22
            d.rounded_rectangle([x, 820 - h, x + 150, 820], 12, fill=mix(d._bg, c, kk), outline=mix(d._bg, STEEL_D, kk), width=3)
            if labs[i]: d.text((x + 75, 850), labs[i], font=sans(26, "Bold"), fill=mix(d._bg, FG, kk), anchor="mm")
        d.text((1310, 905), "Colours vary by manufacturer", font=sans(20, "Medium"), fill=MUTED, anchor="mm")
    k3 = k_at(sc, t, 3, 0.5)
    if k3 > 0:
        fr = clamp((t - bstart(sc, 3)) / 3.0)
        cx, cy2, R = 190, 860, 55
        d.ellipse([cx - R, cy2 - R, cx + R, cy2 + R], outline=mix(d._bg, FG, k3), width=5)
        d.arc([cx - R, cy2 - R, cx + R, cy2 + R], -90, -90 + 360 * fr, fill=TERRA, width=12)
        d.text((cx, cy2), "wait", font=sans(28, "Bold"), fill=mix(d._bg, FG, k3), anchor="mm")
    y = 360
    for b, txt in [(0, "Staggered rows cover the gaps"), (1, "Blade cuts between"), (2, "Staple height = tissue thickness"), (3, "Compress, then fire")]:
        chip(d, 110, y, txt, k_at(sc, t, b)); y += 100
def k_circular(img, d, sc, t):
    title(d, t, "The circular stapler", "End-to-end, deep in the pelvis")
    cy = 520; cx = 1300
    k1 = k_at(sc, t, 1, 0.8); dist = 220 * (1 - ease(k1))
    # upper bowel (left) with anvil, rectum (right) with shaft
    d.rounded_rectangle([760, cy - 110, cx - 20 - dist, cy + 110], 50, fill=BOWEL, outline=BOWEL_D, width=4)
    d.rounded_rectangle([cx + 20 + dist, cy - 110, 1860, cy + 110], 50, fill=BOWEL, outline=BOWEL_D, width=4)
    d.rounded_rectangle([cx - 70 - dist, cy - 90, cx - 30 - dist, cy + 90], 12, fill=STEEL, outline=STEEL_D, width=3)   # anvil head
    d.rectangle([cx - 30 - dist, cy - 10, cx + 40 + dist, cy + 10], fill=STEEL_D)                                        # spike / trocar
    d.rounded_rectangle([cx + 30 + dist, cy - 90, cx + 90 + dist, cy + 90], 12, fill=STEEL_L, outline=STEEL_D, width=3)  # head
    d.rectangle([cx + 90 + dist, cy - 26, 1900, cy + 26], fill=STEEL)
    d.text((900, cy - 160), "anvil in upper bowel", font=sans(28, "Bold"), fill=FG); d.text((1480, cy - 160), "shaft through the anus", font=sans(28, "Bold"), fill=FG)
    if k1 > .9:
        for i in range(8):
            yy = cy - 80 + i * 22; d.line([cx - 6, yy, cx + 6, yy], fill=STEEL_D, width=3)
    k2 = k_at(sc, t, 2, 0.6)
    if k2 > 0:
        for j, x in enumerate((1080, 1360)):
            kk = k_at(sc, t, 2, 0.5, delay=0.3 * j)
            d.ellipse([x - 90, 760 - 90, x + 90, 760 + 90], fill=mix(d._bg, BOWEL, kk), outline=mix(d._bg, BOWEL_D, kk), width=4)
            d.ellipse([x - 45, 760 - 45, x + 45, 760 + 45], fill=d._bg)
            if kk > .9: d.line([x + 60, 700, x + 78, 720, x + 112, 680], fill=GREEN, width=8)
        d.text((1220, 880), "two complete doughnuts", font=ital(32), fill=mix(d._bg, GREEN, k2), anchor="mm")
    k3 = k_at(sc, t, 3, 0.5)
    if k3 > 0:
        d.rounded_rectangle([1520, 650, 1880, 900], 22, fill=mix(d._bg, CARD, k3), outline=mix(d._bg, RULE, k3), width=3)
        d.rounded_rectangle([1560, 690, 1840, 800], 30, fill=mix(d._bg, BOWEL, k3))
        for i in range(10): d.line([1580 + i * 26, 700, 1590 + i * 26, 700], fill=STEEL_D, width=3)
        d.line([1700, 860, 1700, 700], fill=STEEL_D, width=6); d.polygon([(1690, 712), (1710, 712), (1700, 690)], fill=STEEL_D)
        d.text((1700, 840), "Knight and Griffen, 1980", font=sans(22, "Bold"), fill=mix(d._bg, FG, k3), anchor="mm")
    y = 360
    for b, txt in [(0, "Anvil above, shaft below"), (1, "Two rings + circular knife"), (2, "Check the doughnuts"), (3, "1980: double stapling")]:
        chip(d, 110, y, txt, k_at(sc, t, b)); y += 100
    d.text((1300, 945), "Schematic, not to scale", font=sans(20, "Medium"), fill=MUTED, anchor="mm")
def ticon(d, kind, cx, cy, k, t):
    c = mix(d._bg, STEEL_D, k)
    if kind == 0:
        d.ellipse([cx - 60, cy - 60, cx + 60, cy + 60], outline=c, width=8); d.text((cx, cy), "12 mm", font=sans(26, "Bold"), fill=mix(d._bg, FG, k), anchor="mm")
    if kind == 1:
        d.line([cx - 70, cy + 40, cx, cy + 40], fill=c, width=16); ang = math.radians(35 + 20 * math.sin(t * 2))
        d.line([cx, cy + 40, cx + 70 * math.cos(ang), cy + 40 - 70 * math.sin(ang)], fill=c, width=16)
    if kind == 2:
        for i in range(8):
            a = t * 2 + i * math.pi / 4; d.line([cx, cy, cx + 55 * math.cos(a), cy + 55 * math.sin(a)], fill=c, width=12)
        d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=mix(d._bg, GOLD, k))
    if kind == 3:
        pts = [(cx - 70 + i * 7, cy + 30 * math.sin(i * 0.6 + t * 3) * (0.3 + 0.7 * (i > 10))) for i in range(21)]
        d.line(pts, fill=mix(d._bg, TERRA, k), width=6)
def k_today(img, d, sc, t):
    title(d, t, "Smaller and smarter")
    subs = ["Through a 12 mm port, 1990s", "Jaws that bend to reach deep", "A motor fires; the tip stays still", "Senses tissue as it fires"]
    for i, lab in enumerate(sc["items"]):
        k = k_at(sc, t, i, 0.5)
        if k <= 0: continue
        col, row = i % 2, i // 2; x = 110 + col * 860; y = 300 + row * 320; oy = (1 - eback(k)) * 40
        d.rounded_rectangle([x, y + oy, x + 800, y + 280 + oy], 26, fill=mix(d._bg, CARD, k), outline=mix(d._bg, RULE, k), width=3)
        ticon(d, i, x + 130, y + 140 + oy, k, t)
        d.text((x + 260, y + 80 + oy), lab, font=serif(56), fill=mix(d._bg, FG, k))
        ls = wrap(d, subs[i], sans(30, "Medium"), 500); yy = y + 165 + oy
        for l in ls: d.text((x + 260, yy), l, font=sans(30, "Medium"), fill=mix(d._bg, MUTED, k)); yy += 40
def k_uses(img, d, sc, t):
    title(d, t, "Where staplers work today")
    items = [(0, "Sleeve gastrectomy"), (0, "Lung lobectomy"), (0, "Bowel resection"), (1, "Oesophagus to stomach"), (1, "Colon to rectum")]
    for i, (b, lab) in enumerate(items):
        k = k_at(sc, t, b, 0.5, delay=0.25 * (i if b == 0 else i - 3))
        if k <= 0: continue
        col, row = i % 3, i // 3; x = 110 + col * 580; y = 300 + row * 200; oy = (1 - eback(k)) * 30
        d.rounded_rectangle([x, y + oy, x + 540, y + 160 + oy], 24, fill=mix(d._bg, CARD, k), outline=mix(d._bg, RULE, k), width=3)
        for j in range(5): d.rounded_rectangle([x + 40 + j * 26, y + 60 + oy, x + 58 + j * 26, y + 68 + oy], 3, fill=mix(d._bg, STEEL_D, k))
        d.text((x + 185, y + 80 + oy), lab, font=sans(30, "Bold"), fill=mix(d._bg, FG, k), anchor="lm")
    k2 = k_at(sc, t, 2, 0.5)
    if k2 > 0:
        x = 110
        for i, s_ in enumerate(["Right staple height", "Right tissue", "Right blood supply"]):
            x += chip(d, x, 760, s_, k_at(sc, t, 2, delay=0.3 * i), fill=(250, 225, 215), ink=RED) + 24
KIND = dict(hook=k_hook, sting=k_sting, cards=k_cards, ravitch=k_ravitch, date=k_date, staple=k_staple, rows=k_rows,
            circular=k_circular, today=k_today, uses=k_uses, timeline=k_timeline, summary=k_summary)


def frame(si, t):
    sc = S[si]; sc["_bt"] = TM[si]["beats"]; sc["_dur"] = TM[si]["end"] - TM[si]["start"]
    dark = sc["kind"] in DARK; bg = INK if dark else BG
    img = Image.new("RGBA", (W, H), bg + (255,)); d = ImageDraw.Draw(img); d._bg = bg
    KIND[sc["kind"]](img, d, sc, t)
    z = 1 + 0.02 * clamp(t / sc["_dur"])
    cw, ch_ = int(W / z), int(H / z)
    img = img.crop(((W - cw) // 2, (H - ch_) // 2, (W - cw) // 2 + cw, (H - ch_) // 2 + ch_)).resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(img); d._bg = bg
    d.rectangle([0, 0, W, 135], fill=bg); d.rectangle([0, 950, W, H], fill=bg)
    chrome(d, si, sc, t, dark)
    cur = None
    for bi, (a, b) in enumerate(sc["_bt"]):
        if t >= a - 0.05: cur = bi
    if cur is not None: a, b = sc["_bt"][cur]; caption(d, sc["beats"][cur][1], a, b, t, dark)
    if si and t < 0.45:
        q = ease(t / 0.45); x = W * q
        d.rectangle([x - 260, 0, x, H], fill=TERRA); d.rectangle([x, 0, W, H], fill=(INK if S[si - 1]["kind"] in DARK else BG))
    return img.convert("RGB")
def render_scene(si):
    out = f"{WK}/scene{si:02d}.mp4"
    if os.path.exists(out): return
    n = int(round((TM[si]["end"] - TM[si]["start"]) * FPS)); tmp = out[:-4] + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(n): p.stdin.write(frame(si, fi / FPS).tobytes())
    p.stdin.close(); p.wait(); os.replace(tmp, out); print("done", si, flush=True)
if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for spec in sys.argv[2].split(","):
            si, tt = spec.split("@"); frame(int(si), float(tt)).save(f"{WK}/still_{si}_{tt}.jpg", quality=85)
    else:
        for si in range(int(sys.argv[1]), int(sys.argv[2]) + 1): render_scene(si)
