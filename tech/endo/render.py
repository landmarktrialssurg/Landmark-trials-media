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
def k_hook(img, d, sc, t):
    d.text((110, 175), "TECHNOLOGIES IN SURGERY", font=sans(32, "Bold"), fill=mix(d._bg, SAGE, ease(t / 0.5)))
    d.text((110, 220), TITLE, font=serif(130), fill=mix(d._bg, FG, ease((t - 0.2) / 0.6)))
    # pen + tissue at right
    tissue(d, 1000, 640, 1800, 900, cut=(1150, 1150 + 400 * clamp((t - 0.6) / 6)))
    tx = 1150 + 400 * clamp((t - 0.6) / 6); pen(d, tx, 640, 140, ease(t / 0.6))
    if t > 0.6:
        spark(d, tx, 640, t, 55)
        for i in range(4):
            ph = (t * 0.6 + i * 0.25) % 1; d.ellipse([tx - 20 + 40 * math.sin(i + t) , 600 - 260 * ph, tx + 20 + 40 * math.sin(i + t), 640 - 260 * ph], fill=mix(d._bg, (200, 200, 205), 0.6 * (1 - ph)))
    y = 420
    for b, txt in [(1, "Almost no blood"), (2, "A century ago: bleeding stopped surgery")]:
        w = chip(d, 110, y, txt, k_at(sc, t, b), fill=SAND if b == 1 else (250, 225, 215), ink=FG if b == 1 else RED); y += 100
    x = 110
    for i, s in enumerate(["Who started it", "How it works", "How to stay safe"]):
        x += chip(d, x, 640, s, k_at(sc, t, 3, delay=i * 0.15), fill=SAGE, ink=CREAM) + 20
def k_sting(img, d, sc, t):
    k = eback(t / 0.6); num = str(sc["num"])
    d.text((200, 560), num, font=serif(int(380 * (0.6 + 0.4 * k))), fill=mix(d._bg, TERRA, clamp(t / 0.4)), anchor="lm")
    kx = ease((t - 0.2) / 0.6); x = 640 - 120 * (1 - kx)
    d.text((x, 420), f"CHAPTER {num}", font=sans(40, "Bold"), fill=mix(d._bg, (241, 228, 184), kx))
    d.text((x, 480), sc["title"], font=serif(96), fill=mix(d._bg, CREAM, kx))
    d.text((x, 610), sc["sub"], font=ital(48), fill=mix(d._bg, (180, 200, 190), ease((t - 0.5) / 0.6)))
    d.rectangle([x, 700, x + 1100 * ease((t - 0.3) / 0.8), 708], fill=TERRA)
def art_iron(img, d, t, k):
    cx, cy = 1450, 560
    glow = int(120 + 100 * (0.5 + 0.5 * math.sin(t * 3)))
    d.line([cx - 300, cy - 200, cx - 40, cy + 60], fill=mix(d._bg, (90, 70, 60), k), width=26)
    d.ellipse([cx - 80, cy + 20, cx + 40, cy + 140], fill=mix(d._bg, (255, glow, 60), k))
    tissue(d, cx - 300, cy + 130, cx + 300, cy + 330)
    if k > 0.5:
        for i in range(5):
            ph = (t * 0.5 + i * 0.2) % 1; d.ellipse([cx - 40 + i * 12, cy + 20 - 200 * ph, cx + i * 12, cy + 60 - 200 * ph], fill=mix(d._bg, (150, 150, 155), 0.7 * (1 - ph)))
def art_spark(img, d, t, k):
    cx, cy = 1450, 600
    d.line([cx, 260, cx, cy - 60], fill=mix(d._bg, (120, 120, 130), k), width=14); d.ellipse([cx - 22, cy - 82, cx + 22, cy - 38], fill=mix(d._bg, (150, 150, 160), k))
    tissue(d, cx - 300, cy + 40, cx + 300, cy + 260)
    if k > 0.3:
        rnd = random.Random(int(t * 15))
        for i in range(4):
            pts = [(cx, cy - 40)]; x, y = cx, cy - 40
            while y < cy + 40: x += rnd.uniform(-22, 22); y += rnd.uniform(14, 26); pts.append((x, y))
            d.line(pts, fill=YEL, width=4)
        d.ellipse([cx - 70, cy + 30, cx + 70, cy + 60], fill=(160, 80, 70))
def k_cards(img, d, sc, t):
    title(d, t, sc["title"])
    y = 330
    for b, txt in sc["chips"]:
        chip(d, 110, y, txt, k_at(sc, t, b, delay=0.1 * (y - 330) / 95)); y += 100
    {"iron": art_iron, "spark": art_spark}[sc["art"]](img, d, t, ease((t - 0.3) / 0.6))
def k_portrait(img, d, sc, t):
    dur = sc["_dur"]; k = ease((t - 0.1) / 0.7)
    if photo(sc["img"]) is not None:
        framed(img, photo(sc["img"]), (1180, 170, 1720, 860), t, dur, k)
        d = ImageDraw.Draw(img); d._bg = BG
        d.text((1180, 880), sc["credit"], font=sans(20, "Medium"), fill=mix(d._bg, MUTED, k))
    else:
        dial(img, d, sc, t, k)
    d.text((110, 200), sc["name"], font=serif(72), fill=mix(d._bg, FG, ease(t / 0.5)))
    d.text((110, 300), sc["dates"], font=ital(44), fill=mix(d._bg, TERRA, ease((t - 0.2) / 0.5)))
    y = 420
    for b, txt in sc["bullets"]:
        chip(d, 110, y, txt, k_at(sc, t, b)); y += 100
    return d
def dial(img, d, sc, t, k):
    cx, cy, R = 1450, 610, 270
    d.rounded_rectangle([1140, 190, 1760, 880], 30, fill=mix(d._bg, CARD, k), outline=mix(d._bg, RULE, k), width=3)
    d.text((cx, 240), "FREQUENCY", font=sans(30, "Bold"), fill=mix(d._bg, SAGE, k), anchor="mm")
    for i in range(0, 181, 6):
        a = math.radians(180 + i); r1 = R - (30 if i % 30 == 0 else 15)
        d.line([cx + R * math.cos(a), cy + R * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)], fill=mix(d._bg, FG, k), width=3)
    d.arc([cx - R, cy - R, cx + R, cy + R], 270, 360, fill=mix(d._bg, RED, k), width=14)
    d.arc([cx - R, cy - R, cx + R, cy + R], 180, 270, fill=mix(d._bg, MUTED, k), width=14)
    d.text((cx - R + 10, cy + 30), "50 Hz", font=sans(28, "SemiBold"), fill=mix(d._bg, MUTED, k))
    d.text((cx + R - 10, cy + 30), "1 MHz", font=sans(28, "SemiBold"), fill=mix(d._bg, RED, k), anchor="ra")
    d.text((cx, cy - R - 10), "10 kHz", font=sans(28, "Bold"), fill=mix(d._bg, FG, k), anchor="md")
    p = k_at(sc, t, 1, 2.0); ang = math.radians(180 + 20 + 150 * p)
    d.line([cx, cy, cx + (R - 50) * math.cos(ang), cy + (R - 50) * math.sin(ang)], fill=mix(d._bg, FG, k), width=8)
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=mix(d._bg, FG, k))
    low = p < 0.2
    lab = "Muscle twitch" if low else "No twitch, only heat"
    col = MUTED if low else RED
    jit = 6 * math.sin(t * 40) if low and k > 0.5 else 0
    d.rounded_rectangle([cx - 200 + jit, cy + 80, cx + 200 + jit, cy + 150], 40, fill=mix(d._bg, FLESH, k))
    if not low:
        gl = 0.5 + 0.5 * math.sin(t * 5); d.rounded_rectangle([cx - 200, cy + 80, cx + 200, cy + 150], 40, outline=mix(FLESH, RED, gl), width=6)
    d.text((cx, cy + 205), lab, font=ital(36), fill=mix(d._bg, col, k), anchor="mm")
    d.text((cx, 860), "Illustration", font=sans(20, "Medium"), fill=mix(d._bg, MUTED, k), anchor="mm")
def k_bovie(img, d, sc, t):
    d.text((110, 175), "William T. Bovie", font=serif(72), fill=mix(d._bg, FG, ease(t / 0.5)))
    d.text((110, 275), "1882–1958 · Harvard biophysicist", font=ital(40), fill=mix(d._bg, TERRA, ease((t - 0.2) / 0.5)))
    d.text((110, 340), "No public-domain photograph available", font=sans(22, "Medium"), fill=mix(d._bg, MUTED, ease((t - 0.4) / 0.5)))
    k = k_at(sc, t, 1, 0.7)
    if k > 0:
        x0, y0 = 760, 410
        d.rounded_rectangle([x0, y0, x0 + 1000, y0 + 480], 30, fill=mix(d._bg, (70, 62, 56), k))
        d.text((x0 + 40, y0 + 28), "BOVIE GENERATOR (1920s)", font=sans(30, "Bold"), fill=mix(d._bg, (241, 228, 184), k))
        k2 = k_at(sc, t, 2, 0.6)
        # left: spark gap
        d.rounded_rectangle([x0 + 40, y0 + 90, x0 + 480, y0 + 440], 20, fill=mix(d._bg, (95, 86, 78), k))
        d.text((x0 + 70, y0 + 110), "Spark gap", font=sans(34, "Bold"), fill=mix(d._bg, CREAM, k))
        d.ellipse([x0 + 150, y0 + 220, x0 + 200, y0 + 270], fill=(200, 200, 210)); d.ellipse([x0 + 300, y0 + 220, x0 + 350, y0 + 270], fill=(200, 200, 210))
        if k2 > 0:
            rnd = random.Random(int(t * 12)); pts = [(x0 + 200, y0 + 245)]; xx = x0 + 200
            while xx < x0 + 300: xx += 20; pts.append((xx, y0 + 245 + rnd.uniform(-20, 20)))
            d.line(pts, fill=YEL, width=5)
            chip(d, x0 + 70, y0 + 330, "COAGULATE", k2, fill=RED, ink=CREAM)
        # right: vacuum tube
        d.rounded_rectangle([x0 + 520, y0 + 90, x0 + 960, y0 + 440], 20, fill=mix(d._bg, (95, 86, 78), k))
        d.text((x0 + 550, y0 + 110), "Vacuum tube", font=sans(34, "Bold"), fill=mix(d._bg, CREAM, k))
        gl = 0.5 + 0.5 * math.sin(t * 4)
        d.rounded_rectangle([x0 + 690, y0 + 170, x0 + 790, y0 + 300], 50, fill=mix((120, 110, 100), (255, 170, 80), gl * k2))
        if k2 > 0:
            pts = [(x0 + 560 + i * 4, y0 + 330 - 0 + 18 * math.sin(i * 0.5 + t * 8)) for i in range(95)]
            d.line(pts[:int(95 * k2)], fill=YEL, width=3)
            chip(d, x0 + 550, y0 + 360, "CUT", k2, fill=GREEN, ink=CREAM)
    chip(d, 110, 430, "Bloodless cancer biopsies", k_at(sc, t, 1))
def k_date(img, d, sc, t):
    k = eback((t - 0.1) / 0.7)
    cx = W / 2
    d.rounded_rectangle([cx - 330, 200, cx + 330, 560], 30, fill=mix(d._bg, CARD, clamp(k)), outline=mix(d._bg, RULE, clamp(k)), width=4)
    d.rectangle([cx - 330, 200, cx + 330, 290], fill=mix(d._bg, RED, clamp(k)))
    d.text((cx, 245), "OCTOBER 1926", font=sans(44, "Bold"), fill=mix(d._bg, CREAM, clamp(k)), anchor="mm")
    d.text((cx, 425), "1", font=serif(int(220 * (0.5 + 0.5 * clamp(k)))), fill=mix(d._bg, FG, clamp(k)), anchor="mm")
    d.text((cx, 610), sc["place"], font=ital(46), fill=mix(d._bg, SAGE, ease((t - 0.6) / 0.6)), anchor="mm")
    stamp(img, cx + 420, 330, "TUMOUR REMOVED", k_at(sc, t, 1, 0.6), col=GREEN, rot=8)
    d = ImageDraw.Draw(img); d._bg = BG
    k3 = k_at(sc, t, 2)
    if k3 > 0:
        d.text((cx, 720), sc["cite"], font=sans(30, "Medium"), fill=mix(d._bg, FG, k3), anchor="mm")
        d.text((cx, 780), "Electrosurgery as an aid to the removal of intracranial tumors", font=ital(34), fill=mix(d._bg, MUTED, k3), anchor="mm")
    return d
def k_circuit(img, d, sc, t):
    title(d, t, "Monopolar circuit")
    k1 = k_at(sc, t, 0, 0.6); k2 = k_at(sc, t, 1, 0.8); k3 = k_at(sc, t, 2, 0.6)
    # generator
    gx, gy = 140, 380
    d.rounded_rectangle([gx, gy, gx + 380, gy + 220], 24, fill=mix(d._bg, INK, k1))
    d.text((gx + 190, gy + 60), "GENERATOR", font=sans(30, "Bold"), fill=mix(d._bg, CREAM, k1), anchor="mm")
    d.text((gx + 190, gy + 130), "300 kHz – 3 MHz", font=serif(36), fill=mix(d._bg, YEL, k1), anchor="mm")
    # body
    bx0, by0, bx1, by1 = 700, 520, 1760, 760
    d.rounded_rectangle([bx0, by0, bx1, by1], 110, fill=mix(d._bg, SKIN, k2))
    d.text((1600, 700), "PATIENT", font=sans(34, "Bold"), fill=mix(d._bg, (170, 120, 100), k2), anchor="mm")
    # pad under body
    pad = [1000, 790, 1600, 840]
    d.rounded_rectangle(pad, 16, fill=mix(d._bg, BLUE, k2))
    d.text((1300, 815), "RETURN PAD", font=sans(26, "Bold"), fill=mix(d._bg, CREAM, k2), anchor="mm")
    tip = (1000, 520)
    # wires
    path1 = [(gx + 380, gy + 70), (620, gy + 70), (620, 290), (1405, 290)]
    path2 = [(1300, 840), (1300, 880), (300, 880), (300, gy + 220)]
    if k2 > 0:
        d.line(path1, fill=mix(d._bg, MUTED, k2), width=6); d.line(path2, fill=mix(d._bg, MUTED, k2), width=6)
        pen(d, tip[0], tip[1], 150, k2)
        # flowing dots
        def walk(path, s):
            L = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]; T = sum(L); s = (s % 1) * T
            for i, l in enumerate(L):
                if s <= l: a = s / l; return (path[i][0] + (path[i + 1][0] - path[i][0]) * a, path[i][1] + (path[i + 1][1] - path[i][1]) * a)
                s -= l
            return path[-1]
        for i in range(10):
            for p in (path1, path2):
                x, y = walk(p, t * 0.25 + i / 10); d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=YEL)
        # current through body: tip converging, pad spreading
        for i in range(9):
            ex = pad[0] + 30 + i * (pad[2] - pad[0] - 60) / 8
            ph = (t * 0.8 + i * 0.11) % 1
            x = tip[0] + (ex - tip[0]) * ph; y = tip[1] + (pad[1] - tip[1]) * ph
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=mix(d._bg, YEL, k2 * 0.9))
    if k3 > 0:
        r = 50 + 12 * math.sin(t * 6)
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse([tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r], fill=RED + (int(200 * k3),))
        img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(12)))
        d = ImageDraw.Draw(img); d._bg = BG
        chip(d, 1080, 560, "Tiny tip: high density, heat", k3, fill=RED, ink=CREAM)
        chip(d, 1080, 870 - 0, "Large pad: low density, cool", k3, fill=BLUE, ink=CREAM)
    return d
def k_waves(img, d, sc, t):
    title(d, t, "Cut, coag and blend")
    panels = [(0, "CUT", "continuous · low voltage", GREEN, 300), (1, "COAG", "interrupted · higher voltage", RED, 560), (2, "BLEND", "a mix of both", OCHRE, 800)]
    for b, lab, sub, col, y in panels:
        k = k_at(sc, t, b, 0.5)
        if k <= 0: continue
        d.text((110, y + 10), lab, font=serif(56), fill=mix(d._bg, col, k)); d.text((110, y + 80), sub, font=sans(28, "Medium"), fill=mix(d._bg, MUTED, k))
        x0, x1, ym = 520, 1300, y + 70
        prog = clamp((t - bstart(sc, b)) / 2.0)
        pts = []
        for i in range(int(400 * prog)):
            x = x0 + (x1 - x0) * i / 400; ph = i / 400
            if lab == "CUT": a = 45
            elif lab == "COAG": a = 95 * (1 if (ph * 8) % 1 < 0.12 else 0) * math.exp(-((ph * 8) % 1) * 25)
            else: a = 70 if (ph * 8) % 1 < 0.5 else 0
            pts.append((x, ym - a * math.sin(i * 0.9)))
        if len(pts) > 1: d.line(pts, fill=col, width=4)
        d.line([x0, ym, x1, ym], fill=mix(d._bg, RULE, k), width=2)
        # cells
        cx0 = 1420
        for j in range(4):
            cx = cx0 + j * 95; cy = ym; r = 38
            q = clamp((t - bstart(sc, b) - 0.8 - j * 0.25) / 0.6)
            if lab == "CUT":
                if q < 1:
                    rr = r * (1 + 0.3 * q); d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=mix(FLESH, (255, 230, 220), q))
                else:
                    for a in range(6):
                        ang = a * math.pi / 3; d.line([cx + 20 * math.cos(ang), cy + 20 * math.sin(ang), cx + 46 * math.cos(ang), cy + 46 * math.sin(ang)], fill=(200, 120, 110), width=5)
            elif lab == "COAG":
                rr = r * (1 - 0.3 * q); d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=mix(FLESH, (235, 228, 215), q))
            else:
                rr = r * (1 - 0.15 * q); d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=mix(FLESH, (230, 200, 180), q))
    k = k_at(sc, t, 0, 0.5, 2.5)
    if k > 0: d.text((1420, 430), "cells burst", font=ital(28), fill=mix(d._bg, MUTED, k))
    k = k_at(sc, t, 1, 0.5, 2.5)
    if k > 0: d.text((1420, 690), "proteins coagulate", font=ital(28), fill=mix(d._bg, MUTED, k))
def k_bipolar(img, d, sc, t):
    title(d, t, "Bipolar")
    k = ease((t - 0.2) / 0.6); cx, cy = 1250, 560
    gap = 70 - 30 * k_at(sc, t, 0, 0.8)
    d.polygon([(cx - 520, cy - 180), (cx - 20, cy - gap), (cx - 20, cy - gap + 26), (cx - 520, cy - 150)], fill=mix(d._bg, (150, 155, 165), k))
    d.polygon([(cx - 520, cy + 180), (cx - 20, cy + gap), (cx - 20, cy + gap - 26), (cx - 520, cy + 150)], fill=mix(d._bg, (150, 155, 165), k))
    d.rounded_rectangle([cx - 120, cy - gap + 26, cx + 220, cy + gap - 26], 18, fill=mix(d._bg, FLESH, k))
    d.text((cx + 50, cy), "tissue", font=ital(30), fill=mix(d._bg, CREAM, k), anchor="mm")
    k1 = k_at(sc, t, 0, 0.6)
    if k1 > 0:
        for i in range(6):
            x = cx - 100 + i * 24; ph = (t * 1.5 + i * 0.17) % 1; y = cy - gap + 26 + (2 * gap - 52) * ph
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=YEL)
        chip(d, 110, 330, "Current only between the jaws", k1)
    y = 430
    for i, s in enumerate(["No return pad", "Less thermal spread", "Near nerves and brain", "Around implanted devices"]):
        chip(d, 110, y, s, k_at(sc, t, 1, delay=i * 0.15), fill=MINT); y += 95
def k_timeline(img, d, sc, t):
    title(d, t, "A century of upgrades")
    ev = sc["events"]; x0, x1, y = 170, 1750, 560
    d.line([x0, y, x0 + (x1 - x0) * ease(t / 1.2), y], fill=FG, width=6)
    show = [0, 0, 1, 2, 3]
    for i, (yr, lab) in enumerate(ev):
        k = 1.0 if i == 0 else k_at(sc, t, show[i] if i < len(show) else 3, 0.5)
        if i == 0: k = ease((t - 0.3) / 0.5)
        if k <= 0: continue
        x = x0 + (x1 - x0) * i / (len(ev) - 1)
        r = 18 * eback(k); d.ellipse([x - r, y - r, x + r, y + r], fill=TERRA)
        up = i % 2 == 0; ty = y - 150 if up else y + 50
        d.text((x, ty + (1 - k) * 20), yr, font=serif(48), fill=mix(d._bg, FG, k), anchor="ma")
        d.text((x, ty + 62 + (1 - k) * 20), lab, font=sans(28, "SemiBold"), fill=mix(d._bg, SAGE, k), anchor="ma")
def icon(d, kind, cx, cy, k):
    c = mix(d._bg, FG, k)
    if kind == 0: d.rounded_rectangle([cx - 60, cy - 35, cx + 60, cy + 35], 12, fill=mix(d._bg, BLUE, k)); d.line([cx, cy - 35, cx, cy - 70], fill=c, width=5)
    if kind == 1: d.line([cx - 70, cy + 50, cx + 60, cy - 50], fill=c, width=14); d.ellipse([cx + 40, cy - 70, cx + 80, cy - 30], fill=mix(d._bg, YEL, k))
    if kind == 2: d.polygon([(cx, cy - 70), (cx + 45, cy + 10), (cx + 25, cy + 60), (cx - 25, cy + 60), (cx - 45, cy + 10)], fill=mix(d._bg, (230, 120, 60), k))
    if kind == 3:
        d.ellipse([cx - 55, cy - 45, cx, cy + 10], fill=mix(d._bg, RED, k)); d.ellipse([cx, cy - 45, cx + 55, cy + 10], fill=mix(d._bg, RED, k)); d.polygon([(cx - 52, cy - 5), (cx + 52, cy - 5), (cx, cy + 60)], fill=mix(d._bg, RED, k))
def k_hazards(img, d, sc, t):
    title(d, t, "Safety in theatre")
    for i, lab in enumerate(sc["items"]):
        k = k_at(sc, t, i, 0.5)
        if k <= 0: continue
        col, row = i % 2, i // 2; x = 110 + col * 860; y = 300 + row * 320; oy = (1 - eback(k)) * 40
        d.rounded_rectangle([x, y + oy, x + 800, y + 280 + oy], 26, fill=mix(d._bg, CARD, k), outline=mix(d._bg, RULE, k), width=3)
        icon(d, i, x + 120, y + 140 + oy, k)
        ls = wrap(d, lab, serif(46), 520); yy = y + 140 - len(ls) * 30 + oy
        for l in ls: d.text((x + 230, yy), l, font=serif(46), fill=mix(d._bg, FG, k)); yy += 60
def k_myth(img, d, sc, t):
    title(d, t, "Cautery or electrosurgery?")
    k0 = k_at(sc, t, 0, 0.5); k1 = k_at(sc, t, 1, 0.5)
    for j, (head, lines, col, k) in enumerate([("Electrocautery", ["A heated wire touches tissue", "No current through the patient"], OCHRE, k0),
                                             ("Electrosurgery", ["The patient is part of the circuit", "Heat is made inside the tissue"], SAGE, k1)]):
        if k <= 0: continue
        x = 110 + j * 860; y = 320
        d.rounded_rectangle([x, y, x + 800, y + 420], 26, fill=mix(d._bg, CARD, k), outline=mix(d._bg, col, k), width=5)
        d.text((x + 40, y + 40), head, font=serif(54), fill=mix(d._bg, col, k))
        for i, l in enumerate(lines): d.text((x + 40, y + 160 + i * 80), "• " + l, font=sans(34, "Medium"), fill=mix(d._bg, FG, k))
    stamp(img, 560, 790, "WHAT WE SAY", k0, col=RED, rot=-5)
    stamp(img, 1420, 790, "WHAT IT IS", k1, col=GREEN, rot=5)
    d = ImageDraw.Draw(img); d._bg = BG; return d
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
KIND = dict(hook=k_hook, sting=k_sting, cards=k_cards, portrait=k_portrait, bovie=k_bovie, date=k_date, circuit=k_circuit,
            waves=k_waves, bipolar=k_bipolar, timeline=k_timeline, hazards=k_hazards, myth=k_myth, summary=k_summary)
DARK = ("sting", "summary")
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

# ================================================================== episode 2 kinds
sys.path.insert(0, "/home/claude/kit2")
import anat
_ESO = {}
EX0, EY0, EHH = 330, 150, 620
GEO = anat.eso_geom(EX0, EY0, EHH)
OX, OY = 1080, 40
def eso_layer(key="full"):
    if key not in _ESO:
        s_, c_ = anat.surf(760, 1040)
        anat.draw_eso(c_, EX0, EY0, EHH, show=1, airway=1, aorta=1, stomach=1, spine=0.0, ss=0.62)
        _ESO[key] = anat.to_pil(s_)
    return _ESO[key]
def gp(cm):
    x, y = GEO(cm); return (OX + x, OY + y)
def eso_path(cm1):
    pts = [(gp(15)[0], OY + EY0 - 150), (gp(15)[0], gp(15)[1])]
    c = 15.0
    while c < cm1: c = min(cm1, c + 0.5); pts.append(gp(c))
    return pts
def scope_line(d, pts, k, col=(40, 44, 52), w=16, tipglow=True, img=None):
    if len(pts) < 2: return
    d.line(pts, fill=col, width=w, joint="curve")
    x, y = pts[-1]
    if tipglow and img is not None:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse([x - 40, y - 40, x + 40, y + 40], fill=(255, 240, 180, int(160 * k)))
        img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14)))
def k_hook(img, d, sc, t):
    d.text((110, 175), "TECHNOLOGIES IN SURGERY", font=sans(32, "Bold"), fill=mix(d._bg, SAGE, ease(t / 0.5)))
    d.text((110, 220), "Flexible", font=serif(130), fill=mix(d._bg, FG, ease((t - 0.2) / 0.6)))
    d.text((110, 370), "Endoscopy", font=serif(130), fill=mix(d._bg, FG, ease((t - 0.35) / 0.6)))
    el = eso_layer(); img.alpha_composite(el, (OX, OY))
    d = ImageDraw.Draw(img); d._bg = BG
    cm = 15 + 27 * ease((t - 0.5) / 7.0)
    scope_line(d, eso_path(cm), 1, img=img)
    d = ImageDraw.Draw(img); d._bg = BG
    y = 560
    for b, txt in [(1, "No incision"), (2, "Two centuries ago: darkness")]:
        chip(d, 110, y, txt, k_at(sc, t, b), fill=SAND if b == 1 else (250, 225, 215), ink=FG if b == 1 else RED); y += 100
    x = 110
    for i, s_ in enumerate(["Who started it", "How it works", "What it does today"]):
        x += chip(d, x, 790, s_, k_at(sc, t, 3, delay=i * 0.15), fill=SAGE, ink=CREAM) + 20
    d.text((OX + 380, 1000), "Schematic anatomy", font=sans(20, "Medium"), fill=MUTED, anchor="mm")
    return d
def flame(d, x, y, t, s=1.0):
    f = 1 + 0.12 * math.sin(t * 13) + 0.06 * math.sin(t * 29)
    d.ellipse([x - 16 * s, y - 60 * s * f, x + 16 * s, y + 6 * s], fill=(255, 190, 60))
    d.ellipse([x - 8 * s, y - 36 * s * f, x + 8 * s, y + 2 * s], fill=(255, 245, 200))
def rays(d, pts, t, col=(255, 220, 120), n=6):
    for i in range(n):
        ph = (t * 0.7 + i / n) % 1
        L = [math.dist(pts[j], pts[j + 1]) for j in range(len(pts) - 1)]; T = sum(L); s_ = ph * T
        for j, l in enumerate(L):
            if s_ <= l:
                a = s_ / l if l > 0 else 0; x = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * a; y = pts[j][1] + (pts[j + 1][1] - pts[j][1]) * a
                d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=col); break
            s_ -= l
def art_candle(img, d, t, k):
    cx, cy = 1420, 560; c = mix(d._bg, (150, 120, 80), k)
    # housing (vase-shaped lantern)
    d.rounded_rectangle([cx - 170, cy - 260, cx + 170, cy + 200], 80, fill=mix(d._bg, (196, 160, 104), k), outline=mix(d._bg, (120, 90, 50), k), width=6)
    d.rectangle([cx - 60, cy - 330, cx + 60, cy - 260], fill=mix(d._bg, (120, 90, 50), k))   # chimney
    # candle
    d.rectangle([cx - 20, cy - 40, cx + 20, cy + 150], fill=mix(d._bg, CREAM, k))
    if k > 0.3: flame(d, cx, cy - 40, t)
    # mirror (diagonal) and eyepiece / speculum
    d.line([cx - 110, cy - 160, cx - 30, cy - 80], fill=mix(d._bg, (200, 210, 220), k), width=10)
    d.rounded_rectangle([cx - 400, cy - 150, cx - 170, cy - 100], 16, fill=mix(d._bg, (150, 150, 160), k))   # speculum
    d.rounded_rectangle([cx + 170, cy - 150, cx + 300, cy - 100], 16, fill=mix(d._bg, (110, 110, 120), k))   # eyepiece
    if k > 0.5:
        rays(d, [(cx, cy - 70), (cx - 70, cy - 120), (cx - 400, cy - 125)], t)
    d.text((cx - 390, cy - 190), "speculum", font=ital(28), fill=mix(d._bg, MUTED, k))
    d.text((cx + 180, cy - 190), "eyepiece", font=ital(28), fill=mix(d._bg, MUTED, k))
    d.text((cx, cy + 260), "Illustration of Bozzini's Lichtleiter", font=sans(22, "Medium"), fill=mix(d._bg, MUTED, k), anchor="mm")
def art_lamp(img, d, t, k):
    cx, cy = 1450, 520
    d.rounded_rectangle([cx - 70, cy - 280, cx + 70, cy - 40], 30, fill=mix(d._bg, (170, 175, 185), k))   # chimney
    d.ellipse([cx - 90, cy - 60, cx + 90, cy + 40], fill=mix(d._bg, (140, 110, 70), k))
    if k > 0.3: flame(d, cx, cy - 120, t, 1.3)
    d.rectangle([cx - 30, cy + 30, cx + 30, cy + 380], fill=mix(d._bg, (150, 150, 160), k))   # straight tube down
    d.line([cx - 40, cy - 10, cx + 40, cy - 60], fill=mix(d._bg, (210, 220, 230), k), width=8)
    d.rounded_rectangle([cx + 90, cy - 70, cx + 230, cy - 20], 14, fill=mix(d._bg, (110, 110, 120), k))
    if k > 0.5: rays(d, [(cx, cy - 110), (cx, cy - 35), (cx, cy + 380)], t)
    d.text((cx, 960 - 40), "Illustration: lamp, mirror and straight tube", font=sans(22, "Medium"), fill=mix(d._bg, MUTED, k), anchor="mm")
def art_sword(img, d, t, k, sc=None):
    el = eso_layer(); img.alpha_composite(el, (OX, OY))
    d = ImageDraw.Draw(img); d._bg = BG
    top = (gp(15)[0], OY + EY0 - 150); bot = (gp(15)[0] + 8, gp(40)[1])
    p = ease((t - 0.6) / 2.5); end = (top[0] + (bot[0] - top[0]) * p, top[1] + (bot[1] - top[1]) * p)
    d.line([top, end], fill=(120, 124, 135), width=26)
    d.line([(top[0] - 9, top[1]), (end[0] - 9, end[1])], fill=(185, 190, 200), width=5)
    # gap between straight tube and curving oesophagus
    if sc is not None and k_at(sc, t, 2, 0.5) > 0:
        kk = k_at(sc, t, 2, 0.5); x, y = gp(36)
        r = 46 + 6 * math.sin(t * 6)
        d.ellipse([x - r, y - r, x + r, y + r], outline=mix(d._bg, RED, kk), width=6)
        d.text((x - 70, y + 70), "the oesophagus curves", font=ital(28), fill=mix(d._bg, RED, kk), anchor="ra")
        # dim light cone at the bottom
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse([end[0] - 30, end[1] - 20, end[0] + 30, end[1] + 30], fill=(255, 230, 150, int(70 * kk)))
        img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10)))
    return ImageDraw.Draw(img)
def art_schindler(img, d, t, k, sc=None):
    x0, y0 = 1060, 330; L1 = 360
    d.line([x0, y0, x0 + L1, y0], fill=mix(d._bg, (110, 115, 125), k), width=34)   # rigid upper part
    d.rounded_rectangle([x0 - 120, y0 - 40, x0, y0 + 40], 16, fill=mix(d._bg, (80, 84, 94), k))   # eyepiece end
    bend = 0.0
    if sc is not None: bend = k_at(sc, t, 2, 1.0) * (0.55 + 0.25 * math.sin(t * 1.6))
    x, y, ang = x0 + L1, y0, 0.0; pts = [(x, y)]
    for i in range(12):
        ang += bend / 6; x += 30 * math.cos(ang); y += 30 * math.sin(ang); pts.append((x, y))
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=mix(d._bg, (60, 140, 120) if i % 2 else (70, 160, 138), k), width=34)
    if sc is not None and k_at(sc, t, 2, 0.5) > 0:
        kk = k_at(sc, t, 2, 0.5)
        lens = [(x0 + 60, y0), (x0 + 200, y0), (x0 + 330, y0)] + pts[3::3]
        for (lx, ly) in lens: d.ellipse([lx - 9, ly - 15, lx + 9, ly + 15], fill=mix(d._bg, (200, 230, 250), kk))
        rays(d, [pts[-1]] + lens[::-1] + [(x0 - 120, y0)], t)
        d.text((x0 + 100, y0 + 70), "lenses carry the image round the bend", font=ital(28), fill=mix(d._bg, MUTED, kk))
    if k > 0.3: flame(d, pts[-1][0], pts[-1][1] - 2, t, 0.0001)
    d.text((1450, 960 - 50), "Illustration of a semi-flexible gastroscope", font=sans(22, "Medium"), fill=mix(d._bg, MUTED, k), anchor="mm")
    return ImageDraw.Draw(img)
def k_cards(img, d, sc, t):
    title(d, t, sc["title"], sc.get("sub"))
    y = 360
    for b, txt in sc["chips"]:
        chip(d, 110, y, txt, k_at(sc, t, b, delay=0.1 * (y - 360) / 95)); y += 100
    a = sc["art"]; kk = ease((t - 0.3) / 0.6)
    if a == "candle": art_candle(img, d, t, kk)
    elif a == "lamp": art_lamp(img, d, t, kk)
    elif a == "sword": d = art_sword(img, d, t, kk, sc); d._bg = BG
    elif a == "schindler": d = art_schindler(img, d, t, kk, sc); d._bg = BG
    return d
def fibre_curve(s):   # s in [0,1] -> centre point and normal of a curved fibre band
    x = 200 + 1450 * s; y = 520 - 160 * math.sin(math.pi * s)
    dx = 1450; dy = -160 * math.pi * math.cos(math.pi * s); L = math.hypot(dx, dy)
    return x, y, -dy / L, dx / L
def k_fibre(img, d, sc, t):
    title(d, t, "Light that bends")
    k0 = k_at(sc, t, 0, 0.6); k1 = k_at(sc, t, 1, 0.6); k2 = k_at(sc, t, 2, 0.6)
    bundle = k2 > 0
    if not bundle:
        R = 60
        top = []; bot = []; topc = []; botc = []
        for i in range(61):
            x, y, nx, ny = fibre_curve(i / 60); top.append((x + nx * R, y + ny * R)); bot.append((x - nx * R, y - ny * R))
            topc.append((x + nx * (R + 22), y + ny * (R + 22))); botc.append((x - nx * (R + 22), y - ny * (R + 22)))
        if k1 > 0: d.polygon(topc + botc[::-1], fill=mix(d._bg, (200, 220, 230), k1))
        d.polygon(top + bot[::-1], fill=mix(d._bg, (225, 240, 248), k0))
        # zigzag light ray
        if k0 > 0:
            pts = []
            for i in range(25):
                s_ = i / 24; x, y, nx, ny = fibre_curve(s_); side = 1 if i % 2 else -1
                pts.append((x + nx * R * 0.92 * side, y + ny * R * 0.92 * side))
            n = int(len(pts) * clamp((t - bstart(sc, 0)) / 3.0))
            if n > 1: d.line(pts[:n], fill=(240, 170, 40), width=5)
            rays(d, pts, t, col=(255, 210, 90), n=4)
        if k1 > 0:
            d.text((1000, 760), "core: higher refractive index", font=ital(30), fill=mix(d._bg, FG, k1), anchor="mm")
            d.text((1000, 810), "cladding: lower, so light reflects back in", font=ital(30), fill=mix(d._bg, SAGE, k1), anchor="mm")
    else:
        # coherent bundle carries an image dot by dot
        img_px = ["..RRRR..", ".RRYYRR.", "RRYYYYRR", "RRYYYYRR", ".RRYYRR.", "..RRRR.."]
        cols = {"R": (205, 95, 90), "Y": (240, 200, 160), ".": (245, 220, 215)}
        cell = 34; gx0, gy0 = 260, 380; gx1 = 1380
        k3 = k_at(sc, t, 3, 1.5)
        for r_, row in enumerate(img_px):
            for c_, ch_ in enumerate(row):
                x = gx0 + c_ * cell; y = gy0 + r_ * cell
                d.ellipse([x, y, x + cell - 4, y + cell - 4], fill=mix(d._bg, cols[ch_], k2))
                # fibre line to output
                xo = gx1 + c_ * cell; yo = y
                q = clamp(k3 * 1.2 - (r_ * 8 + c_) / 60)
                if q > 0:
                    mx = (x + xo) / 2
                    d.line([(x + cell - 4, y + 15), (mx, y + 15 + 60 * math.sin(c_ + r_)), (xo, yo + 15)], fill=mix(d._bg, (200, 215, 225), 0.8), width=2)
                    d.ellipse([xo, yo, xo + cell - 4, yo + cell - 4], fill=mix(d._bg, cols[ch_], q))
        d.text((gx0 + 130, gy0 + 250), "what the tip sees", font=ital(30), fill=mix(d._bg, MUTED, k2), anchor="mm")
        d.text((gx1 + 130, gy0 + 250), "what the eye sees", font=ital(30), fill=mix(d._bg, MUTED, k3), anchor="mm")
        chip(d, 620, 720, "Same order at both ends = a coherent bundle", k3, fill=SAGE, ink=CREAM)
    return d
def k_hirsch(img, d, sc, t):
    d.text((110, 175), "Basil Hirschowitz", font=serif(72), fill=mix(d._bg, FG, ease(t / 0.5)))
    d.text((110, 275), "1925–2013 · gastroenterologist, University of Michigan", font=ital(38), fill=mix(d._bg, TERRA, ease((t - 0.2) / 0.5)))
    d.text((110, 335), "No public-domain photograph available", font=sans(22, "Medium"), fill=mix(d._bg, MUTED, ease((t - 0.4) / 0.5)))
    y = 410
    for b, txt in [(0, "Read Hopkins and Kapany"), (1, "Peters and Curtiss: coated glass fibre"), (2, "Feb 1957: down his own throat"), (3, "May 1957: reads a phone book")]:
        chip(d, 110, y, txt, k_at(sc, t, b), fill=(250, 225, 215) if b == 2 else SAND, ink=RED if b == 2 else FG); y += 100
    k = k_at(sc, t, 3, 0.8)
    cx, cy, R = 1460, 600, 300
    if k > 0:
        d.ellipse([cx - R - 14, cy - R - 14, cx + R + 14, cy + R + 14], fill=mix(d._bg, INK, k))
        page = Image.new("RGB", (2 * R, 2 * R), (246, 240, 222)); pd = ImageDraw.Draw(page)
        pd.text((40, 60), "TELEPHONE DIRECTORY", font=sans(34, "Bold"), fill=(40, 40, 40))
        rnd = random.Random(5)
        for i in range(12):
            yy = 130 + i * 36; name = rnd.choice(["Adams", "Baker", "Carter", "Davis", "Evans", "Foster", "Grant", "Hughes"]) + ", " + rnd.choice("ABCDEFGHJK") + "."
            pd.text((40, yy), name, font=sans(26, "Medium"), fill=(40, 40, 40)); pd.text((2 * R - 40, yy), f"{rnd.randint(2000, 9999)}", font=sans(26, "Medium"), fill=(40, 40, 40), anchor="ra")
        # honeycomb fibre pattern
        ov = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for yy in range(0, 2 * R, 9):
            for xx in range(0, 2 * R, 10):
                od.ellipse([xx + (5 if (yy // 9) % 2 else 0), yy, xx + 3 + (5 if (yy // 9) % 2 else 0), yy + 3], fill=(60, 50, 40, 70))
        page = Image.alpha_composite(page.convert("RGBA"), ov)
        m = Image.new("L", (2 * R, 2 * R), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * R, 2 * R], fill=int(255 * k))
        img.paste(page.convert("RGB"), (cx - R, cy - R), m)
        d = ImageDraw.Draw(img); d._bg = BG
        d.text((cx, cy + R + 50), "Illustration: the view through a fibrescope", font=sans(22, "Medium"), fill=MUTED, anchor="mm")
    else:
        # glass fibre being drawn
        kk = k_at(sc, t, 1, 0.6)
        d.rounded_rectangle([cx - 60, 250, cx + 60, 420], 20, fill=mix(d._bg, (210, 230, 240), kk))
        L = 500 * clamp((t - bstart(sc, 1)) / 4)
        d.line([cx, 420, cx, 420 + L], fill=mix(d._bg, (150, 190, 210), kk), width=4)
        if kk > 0: d.text((cx + 90, 330), "glass rod drawn into a fibre", font=ital(28), fill=mix(d._bg, MUTED, kk))
    return d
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
def k_tip(img, d, sc, t):
    title(d, t, "Inside the tip")
    cx, cy, R = 1300, 560, 330
    k = ease((t - 0.2) / 0.6)
    d.ellipse([cx - R - 30, cy - R - 30, cx + R + 30, cy + R + 30], fill=mix(d._bg, (40, 44, 52), k))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=mix(d._bg, (70, 74, 84), k))
    parts = [(0, "Light guides", [(cx - 170, cy - 150, 62), (cx + 170, cy - 150, 62)], (255, 236, 170)),
             (1, "Lens and camera chip", [(cx, cy - 20, 92)], (30, 40, 70)),
             (2, "Working channel", [(cx - 120, cy + 170, 78)], (20, 20, 24)),
             (3, "Air and water nozzle", [(cx + 160, cy + 150, 34)], (180, 190, 200))]
    lab_y = [330, 450, 690, 810]
    for (b, lab, circs, col), ly in zip(parts, lab_y):
        kb = k_at(sc, t, b, 0.5)
        if kb <= 0: continue
        for (x, y, r) in circs:
            rr = r * eback(kb); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col)
            if b == 0:
                gl = 0.5 + 0.5 * math.sin(t * 4); d.ellipse([x - rr * 0.6, y - rr * 0.6, x + rr * 0.6, y + rr * 0.6], fill=mix(col, (255, 255, 255), gl))
            if b == 1: d.ellipse([x - 30, y - 50, x + 5, y - 20], fill=(120, 150, 210))
        x, y, r = circs[0]
        d.line([(x, y), (900, ly + 25)], fill=mix(d._bg, FG, kb), width=3)
        d.text((880, ly + 25), lab, font=sans(38, "Bold"), fill=mix(d._bg, FG, kb), anchor="rm")
    k2 = k_at(sc, t, 2, 1.0, 0.8)
    if k2 > 0:   # biopsy forceps peeking out
        x, y = cx - 120, cy + 170
        d.polygon([(x - 18, y), (x - 40 - 30 * math.sin(t * 3), y - 50 * k2), (x - 6, y - 10)], fill=(200, 205, 210))
        d.polygon([(x + 18, y), (x + 40 + 30 * math.sin(t * 3), y - 50 * k2), (x + 6, y - 10)], fill=(200, 205, 210))
    k3 = k_at(sc, t, 3, 0.6, 0.6)
    if k3 > 0:
        x, y = cx + 160, cy + 150
        for i in range(8):
            ph = (t * 1.2 + i / 8) % 1; d.ellipse([x - 40 - 90 * ph + 10 * math.sin(i), y - 60 - 140 * ph, x - 30 - 90 * ph + 10 * math.sin(i), y - 50 - 140 * ph], fill=(150, 200, 240))
    d.text((cx, cy + R + 70), "Illustration of a gastroscope tip", font=sans(22, "Medium"), fill=MUTED, anchor="mm")
    return d
def k_wheels(img, d, sc, t):
    title(d, t, "Steering the tip")
    hx, hy = 380, 600
    k = ease((t - 0.2) / 0.6)
    d.rounded_rectangle([hx - 90, hy - 260, hx + 90, hy + 260], 60, fill=mix(d._bg, (60, 64, 74), k))
    rot1 = k_at(sc, t, 1, 1.0) * math.sin(t * 1.3) * 0.8 + k_at(sc, t, 2, 1.0) * 1.2
    for r_, col, rr in ((150, (90, 96, 108), rot1), (105, (130, 136, 150), rot1 * 0.6)):
        d.ellipse([hx - r_, hy - 120 - r_, hx + r_, hy - 120 + r_], fill=mix(d._bg, col, k))
        for i in range(8):
            a = rr + i * math.pi / 4; d.line([hx + (r_ - 30) * math.cos(a), hy - 120 + (r_ - 30) * math.sin(a), hx + r_ * math.cos(a), hy - 120 + r_ * math.sin(a)], fill=mix(d._bg, (40, 44, 52), k), width=8)
    # shaft
    sx = hx + 90; sy = hy + 120
    d.line([sx, sy, 1300, sy], fill=mix(d._bg, (40, 44, 52), k), width=26)
    bend = k_at(sc, t, 1, 1.0) * 0.9 * math.sin(t * 1.3) + k_at(sc, t, 2, 1.2) * (math.pi - 0.9 * math.sin(t * 1.3) * k_at(sc, t, 1, 1.0))
    x, y, ang = 1300, sy, 0.0; pts = [(x, y)]
    for i in range(14):
        ang -= bend / 14; x += 26 * math.cos(ang); y += 26 * math.sin(ang); pts.append((x, y))
    for i in range(len(pts) - 1): d.line([pts[i], pts[i + 1]], fill=mix(d._bg, (60, 140, 120) if i % 2 else (40, 44, 52), k), width=26)
    # wires (dashed red/blue along shaft)
    kw = k_at(sc, t, 0, 0.6)
    if kw > 0:
        for off, col in ((-8, RED), (8, BLUE)):
            for xx in range(int(sx), 1300, 28): d.line([xx, sy + off, xx + 14, sy + off], fill=col, width=3)
        d.text((800, sy + 60), "angulation wires", font=ital(30), fill=mix(d._bg, MUTED, kw), anchor="mm")
    k2 = k_at(sc, t, 2, 0.6, 0.6)
    if k2 > 0: chip(d, 1150, 820, "Retroflexion: looking back at the cardia", k2, fill=SAGE, ink=CREAM)
    return d
def stomach_view(w, h, t):
    v = Image.new("RGB", (w, h), (120, 40, 40)); vd = ImageDraw.Draw(v)
    cx, cy = w / 2 + 20 * math.sin(t * 0.7), h / 2 + 10 * math.cos(t * 0.5)
    for i in range(9, 0, -1):
        r = i * max(w, h) / 14; vd.ellipse([cx - r * 1.2, cy - r, cx + r * 1.2, cy + r], fill=mix((60, 15, 20), (232, 140, 130), i / 9))
    for i in range(10):
        a = i * math.pi / 5 + 0.2; vd.line([cx + 40 * math.cos(a), cy + 30 * math.sin(a), cx + w * math.cos(a), cy + h * math.sin(a)], fill=(200, 100, 95), width=10)
    vd.ellipse([cx - 120, cy - 120, cx - 60, cy - 90], fill=(255, 240, 235))
    return v
def k_video(img, d, sc, t):
    title(d, t, "Video endoscopy")
    k0 = k_at(sc, t, 0, 0.6); k1 = k_at(sc, t, 1, 0.6)
    # monitor
    mx0, my0, mx1, my1 = 900, 300, 1760, 790
    d.rounded_rectangle([mx0 - 20, my0 - 20, mx1 + 20, my1 + 20], 24, fill=mix(d._bg, (30, 32, 38), max(k0, 0.001)))
    if k0 > 0:
        v = stomach_view(mx1 - mx0, my1 - my0, t)
        m = Image.new("L", v.size, int(255 * k0)); img.paste(v, (mx0, my0), m)
        d = ImageDraw.Draw(img); d._bg = BG
    d.rectangle([1300, my1 + 20, 1360, my1 + 80], fill=mix(d._bg, (30, 32, 38), k0))
    # chip at tip + cable
    d.line([200, 600, 760, 600], fill=mix(d._bg, (40, 44, 52), k0), width=22)
    d.rounded_rectangle([170, 570, 230, 630], 8, fill=mix(d._bg, (60, 140, 120), k0))
    if k0 > 0: chip(d, 110, 660, "Camera chip at the tip", k0)
    if k1 > 0:
        for i, x in enumerate((1020, 1330, 1640)):
            y = 900; d.ellipse([x - 45, y - 140, x + 45, y - 50], fill=mix(d._bg, (90, 100, 115), k1)); d.rounded_rectangle([x - 80, y - 45, x + 80, y + 40], 40, fill=mix(d._bg, (90, 100, 115), k1))
    k2 = k_at(sc, t, 2, 0.6)
    if k2 > 0: chip(d, 110, 760, "Fibres now carry light only", k2, fill=(255, 236, 170))
    return d
def ticon(d, kind, cx, cy, k, t):
    c = mix(d._bg, FG, k)
    if kind == 0:   # ESD: lesion lifted and cut
        d.rectangle([cx - 80, cy + 10, cx + 80, cy + 40], fill=mix(d._bg, (232, 160, 160), k)); d.ellipse([cx - 45, cy - 30, cx + 45, cy + 20], fill=mix(d._bg, (190, 80, 90), k))
        d.line([cx + 30, cy - 70, cx + 70, cy - 10], fill=c, width=8)
    if kind == 1:   # EUS fan
        for i in range(4): d.arc([cx - 30 - i * 25, cy - 30 - i * 25, cx + 30 + i * 25, cy + 30 + i * 25], 200, 340, fill=mix(d._bg, BLUE, k), width=5)
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=c)
    if kind == 2:   # capsule
        d.rounded_rectangle([cx - 80, cy - 34, cx + 80, cy + 34], 34, fill=mix(d._bg, (230, 232, 236), k), outline=c, width=4)
        d.ellipse([cx + 40, cy - 22, cx + 74, cy + 22], fill=mix(d._bg, (60, 140, 120), k))
    if kind == 3:   # POEM tunnel: muscle fibres cut
        for i in range(6): d.line([cx - 80, cy - 50 + i * 20, cx + 80, cy - 50 + i * 20], fill=mix(d._bg, (200, 110, 110), k), width=8)
        d.line([cx, cy - 70, cx, cy + 70], fill=mix(d._bg, BG, k), width=14)
def k_today(img, d, sc, t):
    title(d, t, "From looking to operating")
    subs = ["Early cancer removed in one piece", "Ultrasound at the tip: stage and drain", "A swallowed camera films the small bowel", "Achalasia: myotomy from inside"]
    for i, lab in enumerate(sc["items"]):
        k = k_at(sc, t, i, 0.5)
        if k <= 0: continue
        col, row = i % 2, i // 2; x = 110 + col * 860; y = 300 + row * 320; oy = (1 - eback(k)) * 40
        d.rounded_rectangle([x, y + oy, x + 800, y + 280 + oy], 26, fill=mix(d._bg, CARD, k), outline=mix(d._bg, RULE, k), width=3)
        ticon(d, i, x + 130, y + 140 + oy, k, t)
        d.text((x + 260, y + 80 + oy), lab, font=serif(60), fill=mix(d._bg, FG, k))
        ls = wrap(d, subs[i], sans(30, "Medium"), 500); yy = y + 165 + oy
        for l in ls: d.text((x + 260, yy), l, font=sans(30, "Medium"), fill=mix(d._bg, MUTED, k)); yy += 40
def k_timeline(img, d, sc, t):
    title(d, t, "Two hundred years")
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
KIND = dict(hook=k_hook, sting=k_sting, cards=k_cards, fibre=k_fibre, hirsch=k_hirsch, date=k_date, tip=k_tip, wheels=k_wheels,
            video=k_video, today=k_today, timeline=k_timeline, summary=k_summary)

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
