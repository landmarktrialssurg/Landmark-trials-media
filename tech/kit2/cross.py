"""Day 49 · CROSS trial Reel (NEJM 2012) in the new animation kit. Upper GI theme (powder blue + yellow pop)."""
import os, sys, math, random
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2")
import motion2 as M
from motion2 import *
import motion, anat
from PIL import Image, ImageDraw

_od = ImageDraw.Draw
def _pd(im, mode=None):
    dd = _od(im, mode); dd._image = im; return dd
ImageDraw.Draw = _pd

LBG = BG; DBG = INKBG
GREEN = (62, 128, 88)

# ---------- anatomy helpers
EX, EY, EH = 300, 140, 520
_C = {}
def eso_img(show=1, airway=1, aorta=1, stomach=1, key=""):
    k = (round(show, 2), round(airway, 2), round(aorta, 2), round(stomach, 2), key)
    if k not in _C:
        s, ctx = anat.surf(700, 900)
        anat.draw_eso(ctx, EX, EY, EH, show=show, airway=airway, aorta=aorta, stomach=stomach, spine=0.0, ss=0.62)
        _C[k] = anat.to_pil(s)
        if len(_C) > 300: _C.clear()
    return _C[k]
GEO = anat.eso_geom(EX, EY, EH)

def tumour_box(d, ox, oy, cm, t, scale=1.0, col=None):
    x, y = GEO(cm); x = ox + x * scale; y = oy + y * scale
    r = (30 + 3 * math.sin(t * 6)) * scale
    d.rounded_rectangle([x - r, y - r * 1.35, x + r, y + r * 1.35], 10, outline=col or RED, width=6)
    return x, y

def paste_scaled(im, src, ox, oy, scale):
    if scale != 1.0: src = src.resize((int(src.width * scale), int(src.height * scale)), Image.LANCZOS)
    im.paste(src, (int(ox), int(oy)), src)

WALL, SPANS = anat.wall_bg(620, "oesophagus")
SP = {k: (y0, y1) for _, k, y0, y1 in SPANS}
def wall_tumour(depth, width=250, fib=0.0):
    base = Image.new("RGBA", (620, WALL.height + 40), LBG + (255,)); base.alpha_composite(WALL)
    s = anat.cairo.ImageSurface.create_for_data(bytearray(base.tobytes("raw", "BGRA")), anat.cairo.FORMAT_ARGB32, base.width, base.height)
    c = anat.cairo.Context(s)
    if fib > 0:   # pale fibrous scar where the tumour was
        import random as R; R.seed(4)
        c.set_source_rgba(0.93, 0.84, 0.86, 0.85 * fib)
        c.move_to(330 - 120, 0); c.curve_to(300, 40, 300, SP["mpl"][1] - 20, 330, SP["mpl"][1] - 10)
        c.curve_to(360, SP["mpl"][1] - 20, 360, 40, 330 + 120, 0); c.close_path(); c.fill()
        c.set_line_width(1.6)
        for i in range(70):
            x = 330 + R.uniform(-95, 95) * (1 - R.random() * 0.3); y = R.uniform(8, SP["mpl"][1] - 30)
            if abs(x - 330) > 120 * (1 - y / (SP["mpl"][1] + 10)): continue
            c.set_source_rgba(0.80, 0.52, 0.62, 0.7 * fib); c.move_to(x - 14, y); c.curve_to(x - 4, y - 4, x + 4, y + 4, x + 14, y); c.stroke()
            if i % 3 == 0:
                c.set_source_rgba(0.35, 0.22, 0.55, 0.8 * fib); c.save(); c.translate(x, y); c.scale(5, 1.8); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.fill()
    if depth > 2 and width > 4: anat.tumour(c, 330, 0, depth, width, 0, nests=depth < WALL.height)
    return anat.to_pil(s)

def chip(d, x, y, text, bg, on=False, f=None, k=1.0):
    if k <= 0: return x
    f = f or sans(32, "Bold"); w = d.textlength(text, font=f) + 48; yy = y + 14 * (1 - ease(k))
    if on and POP:
        d.rounded_rectangle([x + 5, yy + 5, x + w + 5, yy + 69], 32, fill=INK)
        d.rounded_rectangle([x, yy, x + w, yy + 64], 32, fill=HL, outline=INK, width=4); col = INK
    else:
        d.rounded_rectangle([x, yy, x + w, yy + 64], 32, fill=mix(bg, CARD, k), outline=mix(bg, FG, 0.25 * k), width=2); col = mix(bg, FG, k)
    d.text((x + w / 2, yy + 32), text, font=f, fill=col, anchor="mm")
    return x + w + 18

def hbar(d, x, y, w, frac, col, k, bg, label, val, h=74, track=None, on=False):
    vx = x + w; w = w - 170
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=track or SAND)
    ww = max(h, w * frac * ease(k))
    if on and POP:
        d.rounded_rectangle([x, y, x + ww, y + h], 18, fill=HL, outline=INK, width=4); tc = INK
    else:
        d.rounded_rectangle([x, y, x + ww, y + h], 18, fill=col); tc = CREAM
    d.text((x + 26, y + h / 2), label, font=sans(30, "Bold"), fill=tc, anchor="lm")
    d.text((vx, y + h / 2), val, font=sans(40, "Bold"), fill=FG, anchor="rm")

def heading(d, t, text, sub=None, bg=LBG, y=300):
    d.text((80, y), text, font=serif(64), fill=mix(bg, FG, ease(t / 0.4)))
    if sub: d.text((80, y + 84), sub, font=ital(38), fill=mix(bg, SAGE, ease((t - 0.15) / 0.4)))

# ---------- scenes
def s_hook(d, t, sc, bg):
    im = d._image
    d.text((80, 300), "Resectable oesophageal cancer", font=ital(44), fill=mix(bg, SAGE, ease(t / 0.4)))
    show = ease(t / 1.4)
    paste_scaled(im, eso_img(show, ease((t - .6) / .8), ease((t - .8) / .8), ease((t - .7) / .8)), -40, 330, 1.0)
    d = ImageDraw.Draw(im)
    if t > 1.2: tumour_box(d, -40, 330, 33, t)
    boxes = [(560, 470, 1000, 690), (560, 820, 1000, 1040)]
    labels = [("Straight to", "surgery?", False), ("Chemoradiation", "first?", True)]
    for i, (box, (a, b, on)) in enumerate(zip(boxes, labels)):
        k = M.at(sc, i + 1, 0.45, 0, t); ghost(d, box, bg, FG, k)
        if k > 0:
            x0, y0, x1, y1 = box; s = 0.92 + 0.08 * eback(k)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hw, hh = (x1 - x0) / 2 * s, (y1 - y0) / 2 * s
            popcard(d, [cx - hw, cy - hh, cx + hw, cy + hh], on=on and M.at(sc, 2, 0.3, 0.6, t) > 0.5)
            d.text((cx, cy - 34), a, font=sans(40, "Bold"), fill=INK, anchor="mm")
            d.text((cx, cy + 30), b, font=serif(52), fill=INK, anchor="mm")
    # arrows from tumour to the two choices
    for i, yy in enumerate((580, 930)):
        k = M.at(sc, i + 1, 0.5, 0.2, t)
        if k > 0:
            x0, y0 = 400, 330 + GEO(33)[1]; x1 = 545
            xm = x0 + (x1 - x0) * k; ym = y0 + (yy - y0) * k
            d.line([x0, y0, xm, ym], fill=FG, width=4)
            if k > 0.95: d.polygon([(x1, yy), (x1 - 18, yy - 10), (x1 - 18, yy + 10)], fill=FG)

def s_card(d, t, sc, bg):
    k = eback(ease(t / 0.5))
    popcard(d, [110, 360, W - 110, 720], on=True)
    d.text((W / 2, 490), "CROSS", font=serif(int(150 * (0.9 + 0.1 * k))), fill=INK, anchor="mm")
    d.text((W / 2, 615), "ChemoRadiotherapy for Oesophageal", font=sans(34, "SemiBold"), fill=INK, anchor="mm")
    d.text((W / 2, 660), "cancer followed by Surgery Study", font=sans(34, "SemiBold"), fill=INK, anchor="mm")
    x = 110
    for i, c in enumerate(["NEJM 2012", "Phase 3 RCT", "8 Dutch centres"]):
        x = chip(d, x, 790, c, bg, k=ease((t - 0.5 - i * 0.25) / 0.4))
    x = 110
    for i, c in enumerate(["368 randomised", "Oesophagus + GOJ"]):
        x = chip(d, x, 880, c, bg, k=ease((t - 1.3 - i * 0.25) / 0.4))
    k2 = ease((t - 2.0) / 0.5)
    d.text((110, 1010), "Eligible: cT1N1M0 or cT2–3N0–1M0 (TNM 6th ed.)", font=sans(30, "Medium"), fill=mix(bg, MUTED, k2))

random.seed(11)
DOTS = [(i, random.random()) for i in range(366)]
ARM = [1] * 178 + [0] * 188; random.shuffle(ARM)
def s_patients(d, t, sc, bg):
    heading(d, t, "366 patients analysed")
    k1 = M.at(sc, 1, 1.2, 0, t); cols = 22; sp = 38
    ia = ib = 0
    for i in range(366):
        a = ARM[i]
        gx = 100 + (i % cols) * sp; gy = 450 + (i // cols) * sp
        if a: tx = 90 + (ia % 11) * 36; ty = 470 + (ia // 11) * 36; ia += 1
        else: tx = 590 + (ib % 11) * 36; ty = 470 + (ib // 11) * 36; ib += 1
        kd = ease((t - 0.2 - i * 0.003) / 0.3)
        if kd <= 0: continue
        x = gx + (tx - gx) * k1; y = gy + (ty - gy) * k1
        col = mix(MUTED, TERRA if a else SAGE, k1)
        r = 13 * kd; d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    if k1 > 0.5:
        kk = ease((k1 - 0.5) * 2)
        d.text((290, 1120), "178", font=serif(64), fill=mix(bg, TERRA, kk), anchor="mm")
        d.text((290, 1175), "Chemoradiation, then surgery", font=sans(26, "Bold"), fill=mix(bg, FG, kk), anchor="mm")
        d.text((790, 1120), "188", font=serif(64), fill=mix(bg, SAGE, kk), anchor="mm")
        d.text((790, 1175), "Surgery alone", font=sans(26, "Bold"), fill=mix(bg, FG, kk), anchor="mm")
    k2 = M.at(sc, 2, 0.6, 0, t)
    if k2 > 0:
        y = 395; d.rounded_rectangle([80, y, W - 80, y + 34], 17, fill=SAND)
        d.rounded_rectangle([80, y, 80 + (W - 160) * 0.75 * ease(k2), y + 34], 17, fill=FG)
        d.text((96, y + 17), "Adenocarcinoma 75%", font=sans(22, "Bold"), fill=CREAM, anchor="lm")
        d.text((W - 96, y + 17), "SCC 23%", font=sans(22, "Bold"), fill=mix(bg, FG, k2), anchor="rm")

def beams(im, cx, cy, k, t):
    """Radiation fields converging on the tumour."""
    if k <= 0: return
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = _od(ov)
    for ang in (-150, -100, -30, 20, 90):
        a = math.radians(ang); L = 380
        sx, sy = cx + math.cos(a) * L, cy + math.sin(a) * L
        pr = (math.cos(a + 1.57) * 34, math.sin(a + 1.57) * 34)
        od.polygon([(sx + pr[0], sy + pr[1]), (sx - pr[0], sy - pr[1]), (cx - pr[0] * 0.5, cy - pr[1] * 0.5), (cx + pr[0] * 0.5, cy + pr[1] * 0.5)],
                   fill=(255, 214, 10, int(70 * k * (0.75 + 0.25 * math.sin(t * 5 + ang)))))
    od.ellipse([cx - 40, cy - 52, cx + 40, cy + 52], fill=(255, 214, 10, int(110 * k)))
    im.paste(Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB"))

def s_regimen(d, t, sc, bg):
    im = d._image
    heading(d, t, "The CROSS regimen")
    sc_a = 0.72; ox, oy = 10, 400
    paste_scaled(im, eso_img(), ox, oy, sc_a)
    x, y = GEO(33); cx, cy = ox + x * sc_a, oy + y * sc_a
    beams(im, cx, cy, M.at(sc, 1, 0.6, 0, t), t)
    d = ImageDraw.Draw(im)
    tumour_box(d, ox, oy, 33, t, sc_a)
    # weekly chemo drops
    X0, X1 = 560, 1000; ww = (X1 - X0) / 5
    d.text((X0, 430), "Weekly × 5", font=sans(30, "Bold"), fill=mix(bg, FG, ease(t / .4)))
    for wk in range(5):
        k = ease((t - 0.4 - wk * 0.3) / 0.4)
        if k <= 0: continue
        xx = X0 + wk * ww + ww / 2; yy = 520 - 20 * (1 - k)
        d.ellipse([xx - 26, yy - 20, xx + 26, yy + 32], fill=mix(bg, TERRA, k))
        d.polygon([(xx - 22, yy - 6), (xx + 22, yy - 6), (xx, yy - 46)], fill=mix(bg, TERRA, k))
        d.text((xx, yy + 64), f"W{wk + 1}", font=sans(24, "Bold"), fill=mix(bg, FG, k), anchor="mm")
    kc = M.at(sc, 0, 0.4, 0.8, t)
    d.text((X0, 630), "Carboplatin AUC 2", font=sans(32, "Bold"), fill=mix(bg, FG, kc))
    d.text((X0, 675), "Paclitaxel 50 mg/m²", font=sans(32, "Bold"), fill=mix(bg, FG, kc))
    kr = M.at(sc, 1, 0.5, 0, t)
    if kr > 0:
        d.rounded_rectangle([X0, 760, X0 + (X1 - X0) * ease(kr), 830], 20, fill=HL, outline=INK, width=4)
        if kr > 0.6: d.text(((X0 + X1) / 2, 795), "41.4 Gy / 23 fractions", font=sans(32, "Bold"), fill=INK, anchor="mm")
    ks = M.at(sc, 2, 0.5, 0, t)
    if ks > 0:
        d.line([X0, 900, X0 + 150 * ks, 900], fill=FG, width=4)
        d.text((X0, 935), "4–6 weeks", font=sans(26, "Medium"), fill=mix(bg, MUTED, ks))
        popcard(d, [X0 + 170, 860, X1 + 40, 950], on=False)
        d.text(((X0 + 170 + X1 + 40) / 2, 905), "Oesophagectomy", font=sans(32, "Bold"), fill=mix(CARD, INK, ks), anchor="mm")
    d.text((W / 2, 1185), "Schematic, not to scale · radiation fields illustrative", font=sans(22, "Medium"), fill=mix(bg, FG, 0.55), anchor="mm")

def s_response(d, t, sc, bg):
    im = d._image
    heading(d, t, "After chemoradiation", "What the pathologist sees")
    full_d = SP["adv"][1] - 6
    k = M.at(sc, 0, 3.0, 1.2, t)
    depth = full_d * (1 - k); width = 250 * (1 - 0.95 * k)
    _x = wall_tumour(depth, width, fib=k); im.paste(_x, (230, 470), _x)
    d = ImageDraw.Draw(im)
    for i, (nm, key, y0, y1) in enumerate(SPANS):
        if key in ("epi_sq", "sm", "mpc", "adv"):
            leader(d, (215, 470 + (y0 + y1) / 2), (240, 470 + (y0 + y1) / 2), nm.replace("Muscularis propria: ", "MP: ").replace("Stratified squamous epithelium", "Epithelium").replace(" (no serosa)", ""), ease((t - .3) / .5), bg, FG, f=sans(22, "SemiBold"), anchor="rm")
    kk = ease((k - 0.75) / 0.25)
    if kk > 0:
        chip(d, 600, 425, "ypT0N0 · no tumour left", bg, on=True, f=sans(30, "Bold"), k=kk)
        leader(d, (872, 470 + 180), (450, 470 + 180), "Fibrosis", kk, bg, FG, anchor="lm")
    k2 = M.at(sc, 1, 0.5, 0, t)
    if k2 > 0:
        y = 470 + WALL.height + 45
        hbar(d, 230, y, 620, 0.49, TERRA, k2, bg, "Squamous", "49%", h=64, on=True)
        hbar(d, 230, y + 84, 620, 0.23, TERRA, M.at(sc, 1, 0.5, 0.3, t), bg, "Adeno", "23%", h=64)
    d.text((W / 2, 1185), "Schematic H&E, not to scale · pathological complete response, CROSS", font=sans(22, "Medium"), fill=mix(bg, FG, 0.55), anchor="mm")

def s_r0(d, t, sc, bg):
    heading(d, t, "Cleaner operations")
    d.text((80, 440), "R0 resection", font=sans(36, "Bold"), fill=mix(bg, FG, ease(t / .4)))
    hbar(d, 80, 500, W - 160, 0.92, TERRA, M.at(sc, 0, .8, .2, t), bg, "CRT + surgery", f"{round(92 * M.at(sc, 0, .8, .2, t))}%", on=True)
    hbar(d, 80, 595, W - 160, 0.69, SAGE, M.at(sc, 0, .8, .4, t), bg, "Surgery alone", f"{round(69 * M.at(sc, 0, .8, .4, t))}%")
    k = M.at(sc, 1, .4, 0, t)
    d.text((80, 760), "Node-positive (ypN+)", font=sans(36, "Bold"), fill=mix(bg, FG, k))
    if k > 0:
        hbar(d, 80, 820, W - 160, 0.31, TERRA, M.at(sc, 1, .8, .2, t), bg, "CRT", f"{round(31 * M.at(sc, 1, .8, .2, t))}%", on=True)
        hbar(d, 80, 915, W - 160, 0.75, SAGE, M.at(sc, 1, .8, .4, t), bg, "Surgery alone", f"{round(75 * M.at(sc, 1, .8, .4, t))}%")
    d.text((80, 1060), "R0 = no tumour within 1 mm of the margins", font=sans(26, "Medium"), fill=mix(bg, MUTED, ease((t - 1) / .5)))

def s_os(d, t, sc, bg):
    heading(d, t, "Median overall survival", "Primary end point")
    base_y = 1080; top = 610; maxv = 50
    for i, (v, col, lab, on, dl) in enumerate([(49.4, TERRA, "CRT + surgery", True, 0.2), (24.0, SAGE, "Surgery alone", False, 0.5)]):
        k = M.at(sc, 0, 1.0, dl, t); x = 200 + i * 380; h = (base_y - top) * v / maxv * ease(k)
        if on and POP:
            d.rounded_rectangle([x + 6, base_y - h + 6, x + 246, base_y + 6], 16, fill=INK)
            d.rounded_rectangle([x, base_y - h, x + 240, base_y], 16, fill=HL, outline=INK, width=4)
        else: d.rounded_rectangle([x, base_y - h, x + 240, base_y], 16, fill=col)
        d.text((x + 120, base_y - h - 50), f"{v * ease(k):.1f}", font=serif(64), fill=FG, anchor="mm")
        d.text((x + 120, base_y + 40), lab, font=sans(28, "Bold"), fill=mix(bg, FG, ease(t / .5)), anchor="mm")
    d.line([140, base_y, W - 140, base_y], fill=FG, width=3)
    d.text((W - 140, top - 40), "months", font=sans(26, "Medium"), fill=MUTED, anchor="ra")
    k = M.at(sc, 1, .45, 0, t)
    if k > 0:
        d.rounded_rectangle([600, 560 - 10 * (1 - k), 1000, 640 - 10 * (1 - k)], 40, fill=mix(bg, FG, k))
        d.text((800, 600 - 10 * (1 - k)), "HR 0.657 · P = 0.003", font=sans(32, "Bold"), fill=mix(FG, CREAM, k), anchor="mm")
        d.text((800, 670), "95% CI 0.495–0.871", font=sans(26, "Medium"), fill=mix(bg, MUTED, k), anchor="mm")
    k3 = M.at(sc, 2, .45, 0, t)
    if k3 > 0:
        chip(d, 600, 730, "In-hospital deaths 4% vs 4%", bg, k=k3, f=sans(28, "Bold"))

def s_long(d, t, sc, bg):
    heading(d, t, "Seven years on", "Lancet Oncology 2015 · by histology")
    rows = [("Squamous cell", 81.6, 21.1, "HR 0.48", 0), ("Adenocarcinoma", 43.2, 27.1, "HR 0.73", 1)]
    for r, (lab, a, b, hr, bi) in enumerate(rows):
        y = 480 + r * 330; k0 = M.at(sc, bi, .4, 0, t)
        d.text((80, y), lab, font=sans(38, "Bold"), fill=mix(bg, FG, k0))
        if k0 > 0: chip(d, W - 80 - 190, y - 10, hr, bg, k=k0, f=sans(28, "Bold"))
        ka = M.at(sc, bi, .9, .2, t); kb = M.at(sc, bi, .9, .4, t)
        if k0 <= 0: continue
        hbar(d, 80, y + 80, W - 160, a / 90, TERRA, ka, bg, "CRT + surgery", f"{a * ease(ka):.1f} mo", on=(r == 0))
        hbar(d, 80, y + 175, W - 160, b / 90, SAGE, kb, bg, "Surgery", f"{b * ease(kb):.1f} mo")
    d.text((80, 1150), "Median follow-up 84.1 months · overall: 48.6 vs 24.0 months", font=sans(24, "Medium"), fill=mix(bg, MUTED, ease((t - 1) / .5)))

def s_bottom(d, t, sc, bg):
    d.text((W / 2, 360), "Bottom line", font=serif(90), fill=mix(bg, CREAM, ease(t / .4)), anchor="mm")
    items = [("Survival doubled", "49.4 vs 24.0 months"), ("No extra deaths", "in-hospital mortality 4% in both"), ("Biggest gain in squamous", "49% complete response"),
             ("Standard of care", "CROSS before oesophagectomy")]
    for i, (a, b) in enumerate(items):
        k = M.at(sc, min(i // 2, len(sc.beat_t) - 1), .45, (i % 2) * 0.6, t); y = 480 + i * 160
        card(d, (100, y, W - 100, y + 130), bg, (58, 70, 88), k)
        if k > 0:
            d.ellipse([140, y + 53, 164, y + 77], fill=HL)
            d.text((190, y + 44), a, font=sans(42, "Bold"), fill=mix(bg, CREAM, k), anchor="lm")
            d.text((190, y + 92), b, font=sans(28, "Medium"), fill=mix(bg, (190, 205, 220), k), anchor="lm")

SCENES = [
 motion.Scene(LBG, [("Resectable oesophageal cancer.", "Resectable *oesophageal* cancer"), ("Straight to surgery?", "Straight to *surgery?*"),
                    ("Or chemoradiation first?", "Or *chemoradiation* first?")], s_hook, hold=0.3),
 motion.Scene(LBG, [("This is the CROSS trial. New England Journal of Medicine, 2012.", "The *CROSS* trial · NEJM 2012"),
                    ("A phase three trial from eight Dutch centres. Three hundred sixty-eight patients were randomised.", "*368* randomised")], s_card, hold=0.4),
 motion.Scene(LBG, [("Three hundred sixty-six were analysed.", "*366* analysed"),
                    ("One hundred seventy-eight got chemoradiation, then surgery. One hundred eighty-eight went straight to surgery.", "*178* versus *188*"),
                    ("Three in four had adenocarcinoma.", "*75%* adenocarcinoma")], s_patients, hold=0.4),
 motion.Scene(LBG, [("Weekly carboplatin and paclitaxel, for five weeks,", "Weekly *carboplatin* + *paclitaxel*"),
                    ("with forty-one point four gray of radiation, in twenty-three fractions.", "*41.4 Gy* in 23 fractions"),
                    ("Then oesophagectomy, four to six weeks later.", "Then *oesophagectomy*")], s_regimen, hold=0.4),
 motion.Scene(LBG, [("In twenty-nine percent, no tumour was left at all. A pathological complete response.", "*29%* complete response"),
                    ("Forty-nine percent in squamous cell carcinoma. Twenty-three percent in adenocarcinoma.", "*Squamous 49%* · adeno 23%")], s_response, hold=0.5),
 motion.Scene(LBG, [("A clear margin, R zero, in ninety-two percent, versus sixty-nine.", "R0: *92%* vs 69%"),
                    ("Node-positive disease fell from seventy-five percent to thirty-one.", "Nodes: *31%* vs 75%")], s_r0, hold=0.4),
 motion.Scene(LBG, [("Median overall survival: forty-nine point four months, versus twenty-four.", "*49.4* vs 24.0 months"),
                    ("Hazard ratio, zero point six five seven. P equals zero point zero zero three.", "HR *0.657* · P = 0.003"),
                    ("And in-hospital mortality was four percent in both arms.", "Mortality *4%* in both")], s_os, hold=0.4),
 motion.Scene(LBG, [("Seven years on, the gain was largest in squamous cell carcinoma. Eighty-one point six months, versus twenty-one point one.", "Squamous: *81.6* vs 21.1 months"),
                    ("In adenocarcinoma, forty-three point two, versus twenty-seven point one.", "Adeno: *43.2* vs 27.1")], s_long, hold=0.4),
 motion.Scene(DBG, [("Bottom line. Chemoradiation before surgery doubled survival, without adding deaths.", "Survival *doubled*"),
                    ("CROSS became a standard of care. Tomorrow: what to do when tumour is left after CROSS.", "Tomorrow: tumour *left* after CROSS")], s_bottom, dark=True),
]
M.STATE["scenes"] = SCENES; M.STATE["pill"] = "PART 1 OF 3"
ARGS = dict(organ="Oesophagus", label="Landmark Trials · Surgical GI", footer_l="CROSS · NEJM 2012", accent=HL, accent_ink=INK)
if __name__ == "__main__":
    st = [0.35, 0.97] if "stills" in sys.argv else None
    out = motion.render(SCENES, "/home/claude/day49/Day49_CROSS_Reel.mp4", "/home/claude/day49/w_cross", stills=st, **ARGS)
    print(out)
