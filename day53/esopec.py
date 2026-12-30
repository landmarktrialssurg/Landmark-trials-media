"""Day 53 · ESOPEC Reel (Hoeppner J et al, NEJM 2025;392:323-335; ASCO 2024 LBA1). New animation kit, Upper GI theme."""
import os, sys, math
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/day49")
import motion2 as M
from motion2 import *
import motion, anat
from cross import (WALL, SPANS, SP, GEO, eso_img, paste_scaled, tumour_box, chip, hbar, heading, beams, LBG, DBG)
from PIL import Image, ImageDraw

CM = 36   # distal / junctional tumour
ARMS = [("FLOT", HL, True), ("CROSS", TERRA, False)]

def arrowhead(d, x0, y0, x1, y1):
    a = math.atan2(y1 - y0, x1 - x0); L, Wd = 24, 12
    bx, by = x1 - L * math.cos(a), y1 - L * math.sin(a)
    d.polygon([(x1, y1), (bx - Wd * math.sin(a), by + Wd * math.cos(a)), (bx + Wd * math.sin(a), by - Wd * math.cos(a))], fill=FG)

def s_hook(d, t, sc, bg):
    im = d._image
    d.text((80, 300), "Adenocarcinoma, lower oesophagus", font=ital(44), fill=mix(bg, SAGE, ease(t / .4)))
    paste_scaled(im, eso_img(ease(t / 1.4), ease((t - .6) / .8), ease((t - .8) / .8), ease((t - .7) / .8)), -40, 330, 1.0)
    d = ImageDraw.Draw(im)
    if t > 1.2: tumour_box(d, -40, 330, CM, t)
    tx, ty = -40 + GEO(CM)[0] + 36, 330 + GEO(CM)[1]; jx = 420; x1 = 556
    boxes = [(560, 470, 1000, 690), (560, 820, 1000, 1040)]
    labels = [("Chemo around surgery?", "FLOT", True), ("Chemoradiation before?", "CROSS", False)]
    k0 = M.at(sc, 1, .35, 0, t)
    if k0 > 0:
        d.line([tx, ty, tx + (jx - tx) * k0, ty], fill=FG, width=5); d.ellipse([tx - 7, ty - 7, tx + 7, ty + 7], fill=FG)
    for i, (box, (a, b, on)) in enumerate(zip(boxes, labels)):
        k = M.at(sc, 1, .45, .3 + .4 * i, t); ghost(d, box, bg, FG, k)
        if k > 0:
            x0, y0, xx1, y1 = box; s = .92 + .08 * eback(k)
            cx, cy = (x0 + xx1) / 2, (y0 + y1) / 2; hw, hh = (xx1 - x0) / 2 * s, (y1 - y0) / 2 * s
            popcard(d, [cx - hw, cy - hh, cx + hw, cy + hh], on=on and M.at(sc, 2, .3, .2, t) > .5)
            d.text((cx, cy - 34), a, font=sans(30, "Bold"), fill=INK, anchor="mm")
            d.text((cx, cy + 34), b, font=serif(64), fill=INK, anchor="mm")
            ka = ease(k); yy = cy
            xm = jx + (x1 - jx) * ka; ym = ty + (yy - ty) * ka
            d.line([jx, ty, xm, ym], fill=FG, width=5)
            if ka > .95: arrowhead(d, jx, ty, x1, yy)

def s_card(d, t, sc, bg):
    k = eback(ease(t / .5))
    popcard(d, [110, 360, W - 110, 700], on=True)
    d.text((W / 2, 480), "ESOPEC", font=serif(int(110 * (.9 + .1 * k))), fill=INK, anchor="mm")
    d.text((W / 2, 600), "FLOT versus CROSS, head to head", font=sans(34, "SemiBold"), fill=INK, anchor="mm")
    d.text((W / 2, 645), "for oesophageal adenocarcinoma", font=sans(34, "SemiBold"), fill=INK, anchor="mm")
    x = 110
    for i, c in enumerate(["NEJM 2025", "Phase 3", "25 centres, Germany"]):
        x = chip(d, x, 770, c, bg, k=ease((t - .5 - i * .25) / .4))
    x = 110
    for i, c in enumerate(["438 randomised", "2016–2020"]):
        x = chip(d, x, 860, c, bg, k=ease((t - 1.3 - i * .25) / .4))
    d.text((110, 990), "Resectable · cT1 N+ or cT2–4a, any N, M0", font=sans(30, "Medium"), fill=mix(bg, MUTED, ease((t - 2) / .5)))

def s_arms(d, t, sc, bg):
    heading(d, t, "Two strategies", "1 : 1")
    # FLOT: 4 cycles, surgery, 4 cycles
    k0 = M.at(sc, 0, .5, .1, t); y = 450
    if k0 > 0:
        d.text((80, y), "FLOT", font=serif(60), fill=mix(bg, FG, k0)); d.text((W - 80, y + 20), "n = 221", font=sans(28, "Bold"), fill=mix(bg, MUTED, k0), anchor="ra")
        for j in range(9):
            kj = ease((t - sc.beat_t[0][0] - .3 - j * .15) / .3)
            if kj <= 0: continue
            x = 80 + j * 100; yy = y + 100
            if j == 4:
                popcard(d, [x - 6, yy - 6, x + 92, yy + 66], on=False); d.text((x + 43, yy + 30), "OP", font=sans(26, "Bold"), fill=INK, anchor="mm")
            else:
                d.rounded_rectangle([x + 4, yy + 4, x + 84, yy + 64], 14, fill=INK); d.rounded_rectangle([x, yy, x + 80, yy + 60], 14, fill=HL, outline=INK, width=3)
        d.text((80, y + 200), "4 cycles before + 4 after, every 2 weeks", font=sans(28, "Bold"), fill=mix(bg, FG, k0))
        d.text((80, y + 240), "5-FU 2600 · leucovorin 200 · oxaliplatin 85 · docetaxel 50 mg/m²", font=sans(26, "Medium"), fill=mix(bg, MUTED, k0))
    k1 = M.at(sc, 1, .5, .1, t); y = 780
    if k1 > 0:
        d.text((80, y), "CROSS", font=serif(60), fill=mix(bg, FG, k1)); d.text((W - 80, y + 20), "n = 217", font=sans(28, "Bold"), fill=mix(bg, MUTED, k1), anchor="ra")
        for j in range(5):
            kj = ease((t - sc.beat_t[1][0] - .3 - j * .15) / .3)
            if kj > 0: d.rounded_rectangle([80 + j * 100, y + 100, 160 + j * 100, y + 160], 14, fill=TERRA)
        kr = ease((t - sc.beat_t[1][0] - 1.1) / .5)
        if kr > 0: d.rounded_rectangle([80, y + 172, 80 + 480 * kr, y + 190], 9, fill=HL, outline=INK, width=2)
        kop = ease((t - sc.beat_t[1][0] - 1.5) / .4)
        if kop > 0: popcard(d, [600, y + 94, 700, y + 166], on=False); d.text((650, y + 130), "OP", font=sans(26, "Bold"), fill=INK, anchor="mm")
        d.text((80, y + 220), "Carboplatin AUC 2 + paclitaxel 50 weekly × 5 + 41.4 Gy", font=sans(26, "Medium"), fill=mix(bg, MUTED, k1))

def bars2(d, t, sc, bg, vals, b0, top=640, base_y=1060, fmt="{:.1f}%", maxv=100):
    for i, ((nm, col, on), v) in enumerate(zip(ARMS, vals)):
        k = M.at(sc, b0, 1.0, .2 + .3 * i, t); x = 200 + i * 400; h = (base_y - top) * v / maxv * ease(k)
        if on and POP:
            d.rounded_rectangle([x + 6, base_y - h + 6, x + 246, base_y + 6], 16, fill=INK)
            d.rounded_rectangle([x, base_y - h, x + 240, base_y], 16, fill=HL, outline=INK, width=4)
        else: d.rounded_rectangle([x, base_y - h, x + 240, base_y], 16, fill=col)
        d.text((x + 120, base_y - h - 46), fmt.format(v * ease(k)), font=serif(60), fill=FG, anchor="mm")
        d.text((x + 120, base_y + 40), nm, font=sans(32, "Bold"), fill=mix(bg, FG, ease(t / .5)), anchor="mm")
    d.line([140, base_y, W - 140, base_y], fill=FG, width=3)

def s_path(d, t, sc, bg):
    heading(d, t, "At surgery", "Complete pathological response")
    bars2(d, t, sc, bg, [19.3, 13.5], 0, top=600, maxv=25)
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0:
        x = chip(d, 80, 1135, "Operated: 191 vs 180", bg, k=k1, f=sans(27, "Bold"))
        chip(d, x, 1135, "R0: 180 vs 171", bg, k=M.at(sc, 1, .45, .3, t), f=sans(27, "Bold"))

def s_os(d, t, sc, bg):
    heading(d, t, "3-year overall survival", "Primary end point")
    bars2(d, t, sc, bg, [57.4, 50.7], 0, top=560, maxv=70)
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0: chip(d, 80, 1135, "HR 0.70 · 95% CI 0.53–0.92 · P = 0.01", bg, on=True, k=k1, f=sans(28, "Bold"))

def s_median(d, t, sc, bg):
    heading(d, t, "Median overall survival", "Months")
    bars2(d, t, sc, bg, [66, 37], 0, top=600, fmt="{:.0f}", maxv=75)
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0: chip(d, 80, 1135, "29 months longer with FLOT", bg, on=True, k=k1, f=sans(28, "Bold"))

def s_long(d, t, sc, bg):
    heading(d, t, "Five years on")
    cy = 760
    for i, ((nm, col, on), v) in enumerate(zip(ARMS, [50.6, 38.7])):
        k = M.at(sc, 0, 1.2, .2 + .3 * i, t); x = W / 2 + (-250 if i == 0 else 250); r = 170
        d.ellipse([x - r, cy - r, x + r, cy + r], outline=SAND, width=34)
        if k > 0: d.arc([x - r, cy - r, x + r, cy + r], -90, -90 + 360 * v / 100 * ease(k), fill=HL if (on and POP) else col, width=34)
        d.text((x, cy - 10), f"{v * ease(k):.1f}%", font=serif(66), fill=FG, anchor="mm")
        d.text((x, cy + 230), nm, font=sans(32, "Bold"), fill=mix(bg, FG, ease(t / .5)), anchor="mm")
    d.text((W / 2, 480), "Five-year overall survival", font=sans(32, "Bold"), fill=mix(bg, FG, ease(t / .5)), anchor="mm")
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0: chip(d, 80, 1090, "3-year PFS 51.6% vs 35.0% · HR 0.66", bg, on=True, k=k1, f=sans(28, "Bold"))

def s_safe(d, t, sc, bg):
    heading(d, t, "Safety", "No price paid at surgery")
    d.text((80, 440), "90-day postoperative mortality", font=sans(34, "Bold"), fill=mix(bg, FG, ease(t / .4)))
    ka, kb = M.at(sc, 0, .8, .2, t), M.at(sc, 0, .8, .4, t)
    hbar(d, 80, 500, W - 160, .031 / .07, HL, ka, bg, "FLOT", f"{3.1 * ka:.1f}%", on=True)
    hbar(d, 80, 595, W - 160, .056 / .07, TERRA, kb, bg, "CROSS", f"{5.6 * kb:.1f}%")
    k = M.at(sc, 1, .4, 0, t)
    d.text((80, 760), "Grade 3 or worse adverse events", font=sans(34, "Bold"), fill=mix(bg, FG, k))
    if k > 0:
        k1, k2 = M.at(sc, 1, .8, .2, t), M.at(sc, 1, .8, .4, t)
        hbar(d, 80, 820, W - 160, .58, HL, k1, bg, "FLOT", f"{58 * k1:.0f}%", on=True)
        hbar(d, 80, 915, W - 160, .50, TERRA, k2, bg, "CROSS", f"{50 * k2:.0f}%")
    k3 = M.at(sc, 2, .45, 0, t)
    if k3 > 0: chip(d, 80, 1060, "FLOT: neutropenia 19.8%, diarrhoea 6.8%", bg, k=k3, f=sans(27, "Bold"))

def s_bottom(d, t, sc, bg):
    d.text((W / 2, 360), "Bottom line", font=serif(90), fill=mix(bg, CREAM, ease(t / .4)), anchor="mm")
    items = [("FLOT beat CROSS", "median survival 66 vs 37 months"), ("Five-year survival 51% vs 39%", "the gap held"),
             ("No worse at surgery", "90-day deaths 3.1% vs 5.6%"), ("For adenocarcinoma only", "squamous cancer: not tested")]
    for i, (a, b) in enumerate(items):
        k = M.at(sc, min(i // 2, len(sc.beat_t) - 1), .45, (i % 2) * .6, t); y = 480 + i * 160
        card(d, (100, y, W - 100, y + 130), bg, (58, 70, 88), k)
        if k > 0:
            d.ellipse([140, y + 53, 164, y + 77], fill=HL)
            d.text((190, y + 44), a, font=sans(38, "Bold"), fill=mix(bg, CREAM, k), anchor="lm")
            d.text((190, y + 92), b, font=sans(28, "Medium"), fill=mix(bg, (190, 205, 220), k), anchor="lm")

SCENES = [
 motion.Scene(LBG, [("Adenocarcinoma of the lower oesophagus. You will operate. What comes first?", "What comes *first?*"),
                    ("Chemotherapy around surgery, or chemoradiation before it?", "*FLOT* or *CROSS?*"),
                    ("For years, both were standard. Then Germany tested them head to head.", "Head to *head*")], s_hook, hold=.3),
 motion.Scene(LBG, [("This is ESOPEC. The New England Journal of Medicine, twenty twenty-five.", "*ESOPEC* · NEJM 2025"),
                    ("A phase three trial at twenty-five German centres. Four hundred and thirty-eight patients with resectable adenocarcinoma.", "*438* randomised")], s_card, hold=.4),
 motion.Scene(LBG, [("FLOT: four cycles of chemotherapy before surgery, and four after, every two weeks.", "*FLOT* · 4 + 4 cycles"),
                    ("CROSS: weekly carboplatin and paclitaxel for five weeks, with forty-one point four gray, then surgery.", "*CROSS* · 41.4 Gy")], s_arms, hold=.4),
 motion.Scene(LBG, [("No tumour left at surgery in nineteen point three percent with FLOT, versus thirteen point five with CROSS.", "pCR *19.3%* vs 13.5%"),
                    ("Similar numbers reached surgery, and had a clear margin.", "Surgery and *R0*: similar")], s_path, hold=.4),
 motion.Scene(LBG, [("Three-year overall survival: fifty-seven point four percent with FLOT, versus fifty point seven with CROSS.", "*57.4%* vs 50.7%"),
                    ("Hazard ratio zero point seven zero. P equals zero point zero one.", "HR *0.70*")], s_os, hold=.4),
 motion.Scene(LBG, [("Median overall survival: sixty-six months, versus thirty-seven.", "*66* vs 37 months"),
                    ("Twenty-nine months longer with FLOT.", "*29 months* longer")], s_median, hold=.4),
 motion.Scene(LBG, [("At five years: fifty point six percent alive with FLOT, versus thirty-eight point seven.", "*50.6%* vs 38.7%"),
                    ("And three-year progression-free survival: fifty-one point six, versus thirty-five percent.", "PFS *51.6%* vs 35%")], s_long, hold=.4),
 motion.Scene(LBG, [("Ninety-day mortality after surgery: three point one percent with FLOT, five point six with CROSS.", "90-day deaths *3.1%* vs 5.6%"),
                    ("Grade three or worse side effects: fifty-eight percent, versus fifty.", "Grade 3+: *58%* vs 50%"),
                    ("Mostly neutropenia and diarrhoea with FLOT.", "Neutropenia · *diarrhoea*")], s_safe, hold=.4),
 motion.Scene(DBG, [("Bottom line. For resectable adenocarcinoma, FLOT beat CROSS: a median of sixty-six months against thirty-seven.", "*FLOT* beat CROSS"),
                    ("Coming up: Franz Torek, who removed the first thoracic oesophageal cancer, in nineteen thirteen. Then the NICE guideline.", "Today: *Torek* · *NICE*")], s_bottom, dark=True),
]
M.STATE["scenes"] = SCENES; M.STATE["pill"] = "OESOPHAGUS 5"
ARGS = dict(organ="Oesophagus", label="Landmark Trials · Surgical GI", footer_l="ESOPEC · NEJM 2025", accent=HL, accent_ink=INK)
if __name__ == "__main__":
    st = [0.35, 0.97] if "stills" in sys.argv else None
    out = motion.render(SCENES, "/home/claude/day53/Day53_ESOPEC_Reel.mp4", "/home/claude/day53/w_eso", stills=st, **ARGS)
    if st is None:
        motion.cover(SCENES, 1, "/home/claude/day53/ESOPEC_cover.jpg", ARGS["organ"], ARGS["label"], ARGS["footer_l"])
    print(out)
