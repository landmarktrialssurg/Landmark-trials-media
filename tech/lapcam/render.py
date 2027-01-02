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
    title(d, t, sc.get("ttl", "The timeline"))
    ev = sc["events"]; x0, x1, y = 200, 1680, 560
    d.line([x0, y, x0 + (x1 - x0) * ease(t / 1.5), y], fill=FG, width=6)
    for i, (yr, lab) in enumerate(ev):
        k = ease((t - 0.3 - i * 0.45) / 0.5)
        if k <= 0: continue
        x = x0 + (x1 - x0) * i / (len(ev) - 1)
        r = 18 * eback(k); d.ellipse([x - r, y - r, x + r, y + r], fill=TERRA)
        up = i % 2 == 0; ty = y - 150 if up else y + 50
        d.text((x, ty + (1 - k) * 20), yr, font=serif(48), fill=mix(d._bg, FG, k), anchor="ma")
        d.text((x, ty + 62 + (1 - k) * 20), lab, font=sans(28, "SemiBold"), fill=mix(d._bg, SAGE, k), anchor="ma")

# ================================================================== episode 3 kinds: staplers

# ================================================================== episode 4 kinds: laparoscopic camera
STEEL = (150, 160, 172); STEEL_D = (96, 106, 120); STEEL_L = (205, 212, 220)
LIVER = (150, 60, 60); GB = (120, 160, 90); SCREEN = (20, 24, 30); GLASS = (170, 205, 230); FAT = (240, 215, 150)
def abdomen_view(d, box, k, t=0.0):
    """Stylised laparoscopic view: liver edge, gallbladder, instruments."""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    d.rounded_rectangle(box, 20, fill=mix(d._bg, SCREEN, k))
    cx, cy = x0 + w / 2, y0 + h / 2; r = min(w, h) * 0.46
    d.ellipse([cx - r * 1.25, cy - r, cx + r * 1.25, cy + r], fill=mix(d._bg, (190, 110, 100), k))
    d.chord([cx - r * 1.3, cy - r * 1.1, cx + r * 1.3, cy + r * 0.35], 180, 360, fill=mix(d._bg, LIVER, k))
    d.ellipse([cx - r * 0.35, cy - r * 0.25, cx + r * 0.25, cy + r * 0.45], fill=mix(d._bg, GB, k))
    d.ellipse([cx - r * 0.9, cy + r * 0.3, cx - r * 0.3, cy + r * 0.8], fill=mix(d._bg, FAT, k))
    sw = math.sin(t * 2) * 10
    d.line([x0 + 20, y1 - 30, cx - r * 0.1 + sw, cy + r * 0.2], fill=mix(d._bg, STEEL_L, k), width=14)
    d.line([x1 - 20, y1 - 40, cx + r * 0.2 - sw, cy + r * 0.05], fill=mix(d._bg, STEEL_L, k), width=14)
    # vignette ring
    d.ellipse([cx - r * 1.45, cy - r * 1.12, cx + r * 1.45, cy + r * 1.12], outline=mix(d._bg, SCREEN, k), width=int(r * 0.12))
def person(d, x, y, k, col=(90, 120, 150), s=1.0):
    d.ellipse([x - 38 * s, y - 38 * s, x + 38 * s, y + 38 * s], fill=mix(d._bg, col, k))
    d.rounded_rectangle([x - 70 * s, y + 50 * s, x + 70 * s, y + 230 * s], int(60 * s), fill=mix(d._bg, col, k))
def k_hook(img, d, sc, t):
    k = ease(t / 0.6)
    abdomen_view(d, [560, 170, 1360, 620], k, t)
    d.rectangle([940, 620, 980, 700], fill=mix(d._bg, STEEL_D, k))
    kp = k_at(sc, t, 1, 0.6)
    for i, (x, c) in enumerate([(560, (60, 130, 110)), (800, (60, 130, 110)), (1120, (90, 120, 150)), (1360, (180, 120, 90))]):
        person(d, x, 760, ease((kp * 1.6) - i * 0.15), c)
    k2 = k_at(sc, t, 2, 0.6)
    if k2 > 0:
        d.rounded_rectangle([110, 700, 470, 930], 26, fill=mix(d._bg, CARD, k2), outline=mix(d._bg, RULE, k2), width=3)
        person(d, 200, 760, k2, (120, 120, 120), 0.6)
        d.line([240, 770, 440, 700], fill=mix(d._bg, STEEL_D, k2), width=12)
        d.text((290, 890), "one eye", font=ital(32), fill=mix(d._bg, MUTED, k2), anchor="mm")
def scope_through_wall(d, k, t, hot=True, y0=360):
    # abdominal wall (skin + muscle) arc and cavity, scope entering from top-left
    d.rounded_rectangle([980, y0, 1760, y0 + 420], 180, fill=mix(d._bg, (236, 200, 190), k))
    d.rounded_rectangle([1010, y0 + 40, 1730, y0 + 400], 160, fill=mix(d._bg, (250, 236, 230), k))
    d.ellipse([1150, y0 + 220, 1400, y0 + 360], fill=mix(d._bg, (200, 120, 110), k))
    d.ellipse([1380, y0 + 250, 1620, y0 + 370], fill=mix(d._bg, (190, 110, 100), k))
    d.line([900, y0 - 80, 1300, y0 + 180], fill=mix(d._bg, STEEL_D, k), width=26)
    d.rectangle([860, y0 - 120, 920, y0 - 60], fill=mix(d._bg, STEEL, k))
    if hot:
        g = 0.6 + 0.4 * math.sin(t * 6)
        d.ellipse([1290, y0 + 168, 1316, y0 + 194], fill=mix(d._bg, (255, 200, 60), k))
        for r in (40, 60):
            d.ellipse([1303 - r, y0 + 181 - r, 1303 + r, y0 + 181 + r], outline=mix(d._bg, (255, 220, 120), k * g * 0.6), width=3)
def art_kelling(img, d, t, k, sc):
    scope_through_wall(d, k, t)
    k1 = k_at(sc, t, 1, 0.6)
    if k1 > 0:
        for i in range(6):
            a = t * 1.5 + i; x = 1200 + (i * 90) % 450; y = 470 + 40 * math.sin(a)
            d.ellipse([x - 14, y - 14, x + 14, y + 14], outline=mix(d._bg, BLUE, k1), width=3)
        d.text((1370, 820), "air fills the abdomen", font=ital(30), fill=mix(d._bg, MUTED, k1), anchor="ma")
def art_jacob(img, d, t, k, sc):
    for i in range(17):
        kk = ease((k * 2.2) - i * 0.08)
        if kk <= 0: continue
        x = 1000 + (i % 6) * 120; y = 320 + (i // 6) * 150
        d.ellipse([x, y, x + 80, y + 80], fill=mix(d._bg, (236, 200, 190), kk)); d.line([x + 10, y - 20, x + 45, y + 35], fill=mix(d._bg, STEEL_D, kk), width=8)
    d.text((1330, 790), "17 patients, 1910", font=ital(32), fill=mix(d._bg, MUTED, k), anchor="ma")
def art_semm(img, d, t, k, sc):
    x0, y0 = 1020, 320
    d.rounded_rectangle([x0, y0, x0 + 560, y0 + 300], 24, fill=mix(d._bg, STEEL_L, k), outline=mix(d._bg, STEEL_D, k), width=4)
    cx, cy, R = x0 + 170, y0 + 150, 100
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=mix(d._bg, CARD, k), outline=mix(d._bg, FG, k), width=5)
    v = 0.3 + 0.08 * math.sin(t * 2); a = math.pi * (0.75 + 1.5 * v)
    d.line([cx, cy, cx + 0.8 * R * math.cos(a), cy + 0.8 * R * math.sin(a)], fill=mix(d._bg, RED, k), width=6)
    d.text((cx, cy + 60), "mmHg", font=sans(24, "Bold"), fill=mix(d._bg, MUTED, k), anchor="mm")
    d.text((x0 + 410, y0 + 110), "CO", font=serif(80), fill=mix(d._bg, FG, k), anchor="mm"); d.text((x0 + 475, y0 + 135), "2", font=serif(44), fill=mix(d._bg, FG, k), anchor="mm")
    d.text((x0 + 420, y0 + 210), "safe pressure", font=ital(28), fill=mix(d._bg, MUTED, k), anchor="mm")
    k2 = k_at(sc, t, 2, 0.6)
    stamp(img, 1300, 790, "NONSENSE?", k2, col=RED, rot=-7)
def k_cards(img, d, sc, t):
    title(d, t, sc["title"], sc.get("sub"))
    y = 360
    for b, txt in sc["chips"]:
        chip(d, 110, y, txt, k_at(sc, t, b, delay=0.1 * (y - 360) / 95)); y += 100
    kk = ease((t - 0.3) / 0.6)
    {"kelling": art_kelling, "jacob": art_jacob, "semm": art_semm}[sc["art"]](img, d, t, kk, sc)
    d.text((1370, 925), "Illustration", font=sans(20, "Medium"), fill=MUTED, anchor="mm")
def rays(d, x0, x1, y, k, loss):
    for i, dy in enumerate((-22, 0, 22)):
        a = max(0.15, 1 - loss * i * 0.35)
        d.line([x0, y + dy, x1, y + dy * 0.3], fill=mix(d._bg, YEL, k * a), width=4)
def k_rodlens(img, d, sc, t):
    title(d, t, "The rod lens", "Harold Hopkins, 1959")
    y1, y2, x0, x1 = 430, 730, 200, 1720
    k0 = k_at(sc, t, 0, 0.6)
    if k0 > 0:
        d.text((x0, y1 - 80), "Before: thin lenses, long air gaps", font=sans(32, "Bold"), fill=mix(d._bg, FG, k0))
        d.rounded_rectangle([x0, y1 - 40, x1, y1 + 40], 20, outline=mix(d._bg, STEEL_D, k0), width=4)
        for i in range(8):
            x = x0 + 60 + i * 200; d.ellipse([x - 10, y1 - 34, x + 10, y1 + 34], fill=mix(d._bg, GLASS, k0), outline=mix(d._bg, STEEL_D, k0))
        fr = clamp((t - bstart(sc, 0)) / 3)
        for i in range(3):
            a = max(0.08, 1 - fr * (0.3 + 0.25 * i))
            d.line([x0 + 10, y1 - 14 + i * 14, x0 + 10 + (x1 - x0 - 20) * fr, y1 - 14 + i * 14], fill=mix(d._bg, YEL, k0 * a), width=4)
    k1 = k_at(sc, t, 1, 0.6)
    if k1 > 0:
        d.text((x0, y2 - 80), "Hopkins: long glass rods, thin air gaps", font=sans(32, "Bold"), fill=mix(d._bg, FG, k1))
        d.rounded_rectangle([x0, y2 - 40, x1, y2 + 40], 20, outline=mix(d._bg, STEEL_D, k1), width=4)
        for i in range(5):
            x = x0 + 30 + i * 300; d.rounded_rectangle([x, y2 - 32, x + 270, y2 + 32], 30, fill=mix(d._bg, GLASS, k1), outline=mix(d._bg, STEEL_D, k1))
        fr = clamp((t - bstart(sc, 1)) / 3)
        for i in range(3):
            d.line([x0 + 10, y2 - 14 + i * 14, x0 + 10 + (x1 - x0 - 20) * fr, y2 - 14 + i * 14], fill=mix(d._bg, YEL, k1), width=5)
    k2 = k_at(sc, t, 2, 0.6)
    if k2 > 0: chip(d, x0, 830, "Glass carries light better than air: about 80x the light", k2, fill=(250, 235, 190))
def k_coldlight(img, d, sc, t):
    title(d, t, "Cold light", "Karl Storz, 1960")
    k0 = k_at(sc, t, 0, 0.6)
    bx, by = 160, 420
    if k0 > 0:
        d.rounded_rectangle([bx, by, bx + 360, by + 220], 22, fill=mix(d._bg, STEEL_L, k0), outline=mix(d._bg, STEEL_D, k0), width=4)
        g = 0.7 + 0.3 * math.sin(t * 5)
        d.ellipse([bx + 130, by + 60, bx + 230, by + 160], fill=mix(d._bg, (255, 230, 140), k0 * g))
        d.text((bx + 180, by + 260), "lamp outside the body", font=ital(30), fill=mix(d._bg, MUTED, k0), anchor="ma")
    k1 = k_at(sc, t, 1, 0.6)
    if k1 > 0:
        pts = [(bx + 360, by + 110), (700, by + 110), (860, by + 260), (1060, by + 260)]
        fr = clamp((t - bstart(sc, 1)) / 2.0)
        d.line(pts, fill=mix(d._bg, (60, 60, 70), k1), width=22, joint="curve")
        for j in range(12):
            p = (j / 12 + t * 0.6) % 1
            if p > fr: continue
            seg = p * 3; i = min(2, int(seg)); f = seg - i
            x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f; y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=YEL)
        d.text((760, by + 330), "glass fibre cable", font=ital(30), fill=mix(d._bg, MUTED, k1), anchor="ma")
        d.rectangle([1060, by + 240, 1700, by + 280], fill=mix(d._bg, STEEL, k1))
        d.rectangle([1040, by + 225, 1100, by + 295], fill=mix(d._bg, STEEL_D, k1))
        if fr >= 1:
            for r in (20, 45, 70):
                d.arc([1700 - r, by + 260 - r, 1700 + r, by + 260 + r], -60, 60, fill=YEL, width=4)
        chip(d, 1100, by + 340, "No hot bulb inside", k_at(sc, t, 1, 0.5, 0.8), fill=(250, 235, 190))
    k2 = k_at(sc, t, 2, 0.6)
    if k2 > 0:
        x = 160
        for s_ in ["Hopkins: optics", "Berci: 1965", "Storz: light + making"]:
            x += chip(d, x, 840, s_, k_at(sc, t, 2, 0.5, 0.0 if x == 160 else 0.3)) + 24
def k_ccd(img, d, sc, t):
    title(d, t, "The charge-coupled device", "Boyle and Smith, Bell Labs")
    gx, gy, n, cs_ = 180, 330, 8, 62
    k0 = k_at(sc, t, 0, 0.6)
    if k0 > 0:
        for i in range(n):
            for j in range(n):
                x, y = gx + i * cs_, gy + j * cs_
                d.rectangle([x, y, x + cs_ - 6, y + cs_ - 6], fill=mix(d._bg, (60, 70, 90), k0))
    k1 = k_at(sc, t, 1, 0.5)
    if k1 > 0:
        tt = t - bstart(sc, 1)
        for i in range(n):
            for j in range(n):
                v = 0.5 + 0.5 * math.sin(i * 0.9 + j * 0.6)
                fill = clamp(tt / 2.0) * v
                x, y = gx + i * cs_, gy + j * cs_
                yt_ = y + cs_ - 12 - (cs_ - 18) * fill
                if fill > 0.02: d.rectangle([x + 6, yt_, x + cs_ - 12, y + cs_ - 12], fill=YEL)
        row = int(tt * 2) % n
        d.rectangle([gx - 8, gy + row * cs_ - 4, gx + n * cs_, gy + row * cs_ + cs_ - 2], outline=RED, width=4)
        d.text((gx + n * cs_ / 2, gy + n * cs_ + 30), "light → charge → read out, row by row".replace("→", "to"), font=ital(28), fill=mix(d._bg, MUTED, k1), anchor="ma")
    k2 = k_at(sc, t, 2, 0.6)
    if k2 > 0:
        px, py = 1150, 520
        d.polygon([(px, py - 90), (px + 110, py + 90), (px - 110, py + 90)], fill=mix(d._bg, GLASS, k2), outline=mix(d._bg, STEEL_D, k2))
        d.line([px - 400, py + 20, px - 40, py + 20], fill=mix(d._bg, (255, 255, 255), k2), width=8)
        for (c, ex, ey) in [((220, 60, 60), px + 420, py - 140), ((60, 170, 80), px + 440, py + 20), ((60, 100, 220), px + 420, py + 180)]:
            d.line([px + 40, py + 20, ex, ey], fill=mix(d._bg, c, k2), width=7)
            d.rectangle([ex, ey - 40, ex + 80, ey + 40], fill=mix(d._bg, (60, 70, 90), k2), outline=mix(d._bg, c, k2), width=5)
        d.text((px + 100, py + 260), "prism: one chip per colour", font=ital(28), fill=mix(d._bg, MUTED, k2), anchor="ma")
def k_tower(img, d, sc, t):
    title(d, t, "The video laparoscope", "1980s")
    k0 = k_at(sc, t, 0, 0.6)
    if k0 > 0:
        d.rectangle([150, 640, 700, 672], fill=mix(d._bg, STEEL, k0)); d.rectangle([700, 620, 760, 692], fill=mix(d._bg, STEEL_D, k0))
        d.rounded_rectangle([760, 600, 900, 712], 20, fill=mix(d._bg, (50, 60, 75), k0)); d.text((830, 740), "camera head", font=ital(26), fill=mix(d._bg, MUTED, k0), anchor="ma")
    k1 = k_at(sc, t, 1, 0.6)
    if k1 > 0:
        d.line([900, 656, 1050, 656, 1100, 800, 1180, 800], fill=mix(d._bg, (50, 50, 60), k1), width=8)
        tx = 1180
        for i, lab in enumerate(["Camera control unit", "Light source", "Insufflator"]):
            y = 720 + i * 80
            d.rounded_rectangle([tx, y, tx + 340, y + 66], 10, fill=mix(d._bg, STEEL_L, k1), outline=mix(d._bg, STEEL_D, k1), width=3)
            d.text((tx + 20, y + 33), lab, font=sans(26, "Bold"), fill=mix(d._bg, FG, k1), anchor="lm")
        abdomen_view(d, [1180, 300, 1700, 680], k1, t)
    k2 = k_at(sc, t, 2, 0.5)
    if k2 > 0:
        y = 330
        for i, s_ in enumerate(["Both eyes, big screen", "Magnified", "Recorded"]):
            chip(d, 150, y + i * 90, s_, k_at(sc, t, 2, 0.5, 0.35 * i), fill=(250, 235, 190))
    k3 = k_at(sc, t, 3, 0.5)
    if k3 > 0: chip(d, 150, 800, "Assistant holds the camera: two hands free", k3)
def k_today(img, d, sc, t):
    title(d, t, "Sharper and deeper")
    subs = ["Fine vessels, nerves and planes", "Two lenses give back depth", "Sharper still on big screens", "Dye glows: bile ducts, perfusion, nodes"]
    for i, lab in enumerate(sc["items"]):
        k = k_at(sc, t, i, 0.5)
        if k <= 0: continue
        col, row = i % 2, i // 2; x = 110 + col * 860; y = 300 + row * 320; oy = (1 - eback(k)) * 40
        d.rounded_rectangle([x, y + oy, x + 800, y + 280 + oy], 26, fill=mix(d._bg, CARD, k), outline=mix(d._bg, RULE, k), width=3)
        bx = x + 40; by = y + 60 + oy
        if i == 3:
            d.rounded_rectangle([bx, by, bx + 180, by + 160], 14, fill=mix(d._bg, SCREEN, k))
            g = 0.6 + 0.4 * math.sin(t * 4)
            d.line([bx + 30, by + 120, bx + 90, by + 70, bx + 150, by + 40], fill=mix(d._bg, (80, 255, 120), k * g), width=10)
        else:
            abdomen_view(d, [bx, by, bx + 180, by + 160], k, t)
            if i == 1:
                d.text((bx + 90, by + 190), "3D", font=sans(30, "Bold"), fill=mix(d._bg, RED, k), anchor="mm")
        d.text((x + 260, y + 80 + oy), lab, font=serif(56), fill=mix(d._bg, FG, k))
        ls = wrap(d, subs[i], sans(30, "Medium"), 500); yy = y + 165 + oy
        for l in ls: d.text((x + 260, yy), l, font=sans(30, "Medium"), fill=mix(d._bg, MUTED, k)); yy += 40
def k_uses(img, d, sc, t):
    title(d, t, "Where the chip lives now")
    items = ["Flexible endoscopes", "Robotic cameras", "Laparoscopes"]
    for i, lab in enumerate(items):
        k = k_at(sc, t, 0, 0.5, delay=0.3 * i)
        if k <= 0: continue
        x = 110 + i * 580; y = 300; oy = (1 - eback(k)) * 30
        d.rounded_rectangle([x, y + oy, x + 540, y + 160 + oy], 24, fill=mix(d._bg, CARD, k), outline=mix(d._bg, RULE, k), width=3)
        d.rectangle([x + 40, y + 70 + oy, x + 160, y + 90 + oy], fill=mix(d._bg, STEEL_D, k)); d.rectangle([x + 160, y + 66 + oy, x + 180, y + 94 + oy], fill=mix(d._bg, (50, 60, 75), k))
        d.text((x + 210, y + 80 + oy), lab, font=sans(32, "Bold"), fill=mix(d._bg, FG, k), anchor="lm")
    k1 = k_at(sc, t, 1, 0.5)
    if k1 > 0:
        x = 110
        for i, s_ in enumerate(["Horizon level", "Target centred", "Lens clean"]):
            x += chip(d, x, 600, s_, k_at(sc, t, 1, 0.5, 0.3 * i), fill=(250, 225, 215), ink=RED) + 24
        d.text((110, 720), "The camera assistant's job", font=ital(36), fill=mix(d._bg, SAGE, k1))
KIND = dict(hook=k_hook, sting=k_sting, cards=k_cards, rodlens=k_rodlens, coldlight=k_coldlight, ccd=k_ccd, tower=k_tower,
            date=k_date, today=k_today, uses=k_uses, timeline=k_timeline, summary=k_summary)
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
