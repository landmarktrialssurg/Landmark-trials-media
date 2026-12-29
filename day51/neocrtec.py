"""Day 51 · NEOCRTEC5010 Reel (JCO 2018; long-term JAMA Surg 2021). New animation kit, Upper GI theme."""
import os, sys, math, random
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/day49")
import motion2 as M
from motion2 import *
import motion, anat
from cross import (WALL, SPANS, SP, GEO, eso_img, paste_scaled, tumour_box, wall_tumour, chip, hbar, heading, beams, LBG, DBG)
from PIL import Image, ImageDraw

CM = 26   # mid-thoracic tumour position along the drawn oesophagus

def s_hook(d, t, sc, bg):
    im = d._image
    d.text((80, 300), "Squamous cell cancer, nodes involved", font=ital(44), fill=mix(bg, SAGE, ease(t / .4)))
    paste_scaled(im, eso_img(ease(t / 1.4), ease((t - .6) / .8), ease((t - .8) / .8), ease((t - .7) / .8)), -40, 330, 1.0)
    d = ImageDraw.Draw(im)
    if t > 1.2: tumour_box(d, -40, 330, CM, t)
    boxes = [(560, 470, 1000, 690), (560, 820, 1000, 1040)]
    labels = [("Straight to", "surgery?", False), ("Chemoradiation", "first?", True)]
    for i, (box, (a, b, on)) in enumerate(zip(boxes, labels)):
        k = M.at(sc, i + 1, .45, 0, t); ghost(d, box, bg, FG, k)
        if k > 0:
            x0, y0, x1, y1 = box; s = .92 + .08 * eback(k)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hw, hh = (x1 - x0) / 2 * s, (y1 - y0) / 2 * s
            popcard(d, [cx - hw, cy - hh, cx + hw, cy + hh], on=on and M.at(sc, 2, .3, .6, t) > .5)
            d.text((cx, cy - 34), a, font=sans(40, "Bold"), fill=INK, anchor="mm")
            d.text((cx, cy + 30), b, font=serif(52), fill=INK, anchor="mm")
    tx, ty = -40 + GEO(CM)[0] + 36, 330 + GEO(CM)[1]; jx = 420; x1 = 556
    k0 = M.at(sc, 1, .35, 0, t)
    if k0 > 0:
        d.line([tx, ty, tx + (jx - tx) * k0, ty], fill=FG, width=5)
        d.ellipse([tx - 7, ty - 7, tx + 7, ty + 7], fill=FG)
    for i, yy in enumerate((580, 930)):
        k = M.at(sc, i + 1, .5, .3, t)
        if k > 0:
            xm = jx + (x1 - jx) * k; ym = ty + (yy - ty) * k
            d.line([jx, ty, xm, ym], fill=FG, width=5)
            if k > .95:
                a = math.atan2(yy - ty, x1 - jx); L, Wd = 24, 12
                bx, by = x1 - L * math.cos(a), yy - L * math.sin(a)
                d.polygon([(x1, yy), (bx - Wd * math.sin(a), by + Wd * math.cos(a)), (bx + Wd * math.sin(a), by - Wd * math.cos(a))], fill=FG)

def s_card(d, t, sc, bg):
    k = eback(ease(t / .5))
    popcard(d, [110, 360, W - 110, 700], on=True)
    d.text((W / 2, 480), "NEOCRTEC5010", font=serif(int(88 * (.9 + .1 * k))), fill=INK, anchor="mm")
    d.text((W / 2, 600), "Chemoradiation, then surgery, versus", font=sans(34, "SemiBold"), fill=INK, anchor="mm")
    d.text((W / 2, 645), "surgery alone, for squamous cancer", font=sans(34, "SemiBold"), fill=INK, anchor="mm")
    x = 110
    for i, c in enumerate(["JCO 2018", "Phase 3", "8 centres, China"]):
        x = chip(d, x, 770, c, bg, k=ease((t - .5 - i * .25) / .4))
    x = 110
    for i, c in enumerate(["451 randomised", "Age 18–70"]):
        x = chip(d, x, 860, c, bg, k=ease((t - 1.3 - i * .25) / .4))
    d.text((110, 990), "Thoracic SCC · cT1–4 N1 M0 or cT4 N0 M0", font=sans(30, "Medium"), fill=mix(bg, MUTED, ease((t - 2) / .5)))

random.seed(51)
ARM = [1] * 224 + [0] * 227; random.shuffle(ARM)
def s_patients(d, t, sc, bg):
    heading(d, t, "451 patients, 1 to 1")
    k1 = M.at(sc, 1, 1.2, 0, t); cols = 30; sp = 30; ia = ib = 0
    for i in range(451):
        a = ARM[i]; gx = 95 + (i % cols) * sp; gy = 470 + (i // cols) * sp
        if a: tx = 90 + (ia % 14) * 30; ty = 470 + (ia // 14) * 30; ia += 1
        else: tx = 590 + (ib % 14) * 30; ty = 470 + (ib // 14) * 30; ib += 1
        kd = ease((t - .2 - i * .002) / .3)
        if kd <= 0: continue
        x = gx + (tx - gx) * k1; y = gy + (ty - gy) * k1; r = 11 * kd
        d.ellipse([x - r, y - r, x + r, y + r], fill=mix(MUTED, TERRA if a else SAGE, k1))
    if k1 > .5:
        kk = ease((k1 - .5) * 2)
        d.text((290, 1010), "224", font=serif(64), fill=mix(bg, TERRA, kk), anchor="mm")
        d.text((290, 1065), "Chemoradiation, then surgery", font=sans(26, "Bold"), fill=mix(bg, FG, kk), anchor="mm")
        d.text((790, 1010), "227", font=serif(64), fill=mix(bg, SAGE, kk), anchor="mm")
        d.text((790, 1065), "Surgery alone", font=sans(26, "Bold"), fill=mix(bg, FG, kk), anchor="mm")
    k2 = M.at(sc, 2, .6, 0, t)
    if k2 > 0:
        y = 395; d.rounded_rectangle([80, y, W - 80, y + 34], 17, fill=SAND)
        d.rounded_rectangle([80, y, 80 + (W - 160) * ease(k2), y + 34], 17, fill=FG)
        d.text((96, y + 17), "Squamous cell carcinoma 100%", font=sans(22, "Bold"), fill=CREAM, anchor="lm")
        chip(d, 80, 1120, "Karnofsky score 90 or more", bg, on=True, k=M.at(sc, 2, .45, .5, t), f=sans(28, "Bold"))

def s_regimen(d, t, sc, bg):
    im = d._image
    heading(d, t, "The NEOCRTEC regimen")
    sc_a = .72; ox, oy = 10, 400
    paste_scaled(im, eso_img(), ox, oy, sc_a)
    x, y = GEO(CM); cx, cy = ox + x * sc_a, oy + y * sc_a
    beams(im, cx, cy, M.at(sc, 1, .6, 0, t), t)
    d = ImageDraw.Draw(im)
    tumour_box(d, ox, oy, CM, t, sc_a)
    X0, X1 = 560, 1000
    d.text((X0, 430), "Two 3-week cycles", font=sans(30, "Bold"), fill=mix(bg, FG, ease(t / .4)))
    days = [(0, "D1"), (1, "D8"), (3, "D22"), (4, "D29")]
    ww = (X1 - X0) / 5
    for j, (slot, lab) in enumerate(days):
        k = ease((t - .4 - j * .3) / .4)
        if k <= 0: continue
        xx = X0 + slot * ww + ww / 2; yy = 520 - 20 * (1 - k)
        d.ellipse([xx - 26, yy - 20, xx + 26, yy + 32], fill=mix(bg, TERRA, k))
        d.polygon([(xx - 22, yy - 6), (xx + 22, yy - 6), (xx, yy - 46)], fill=mix(bg, TERRA, k))
        d.text((xx, yy + 64), lab, font=sans(24, "Bold"), fill=mix(bg, FG, k), anchor="mm")
    kc = M.at(sc, 0, .4, .8, t)
    d.text((X0, 630), "Vinorelbine 25 mg/m²", font=sans(32, "Bold"), fill=mix(bg, FG, kc))
    d.text((X0, 672), "days 1 and 8", font=sans(28, "Medium"), fill=mix(bg, MUTED, kc))
    d.text((X0, 718), "Cisplatin 75 mg/m² day 1", font=sans(32, "Bold"), fill=mix(bg, FG, kc))
    kr = M.at(sc, 1, .5, 0, t)
    if kr > 0:
        d.rounded_rectangle([X0, 790, X0 + (X1 - X0) * ease(kr), 860], 20, fill=HL, outline=INK, width=4)
        if kr > .6: d.text(((X0 + X1) / 2, 825), "40 Gy / 20 fractions", font=sans(32, "Bold"), fill=INK, anchor="mm")
    ks = M.at(sc, 2, .5, 0, t)
    if ks > 0:
        d.line([X0, 930, X0 + 150 * ks, 930], fill=FG, width=4)
        d.text((X0, 965), "4–6 weeks", font=sans(26, "Medium"), fill=mix(bg, MUTED, ks))
        popcard(d, [X0 + 170, 890, X1 + 40, 980], on=False)
        d.text(((X0 + 170 + X1 + 40) / 2, 935), "Oesophagectomy", font=sans(32, "Bold"), fill=mix(CARD, INK, ks), anchor="mm")
        d.text((X0, 1030), "McKeown or Ivor Lewis", font=sans(28, "Bold"), fill=mix(bg, FG, ks))
        d.text((X0, 1070), "two-field lymphadenectomy", font=sans(28, "Medium"), fill=mix(bg, MUTED, ks))
    d.text((W / 2, 1185), "Schematic, not to scale · radiation fields illustrative", font=sans(22, "Medium"), fill=mix(bg, FG, .55), anchor="mm")

def s_response(d, t, sc, bg):
    im = d._image
    heading(d, t, "After chemoradiation", "What the pathologist sees")
    full_d = SP["adv"][1] - 6
    k = M.at(sc, 0, 3.0, 1.2, t)
    depth = full_d * (1 - k); width = 250 * (1 - .95 * k)
    _x = wall_tumour(depth, width, fib=k); im.paste(_x, (230, 470), _x)
    d = ImageDraw.Draw(im)
    for i, (nm, key, y0, y1) in enumerate(SPANS):
        if key in ("epi_sq", "sm", "mpc", "adv"):
            leader(d, (215, 470 + (y0 + y1) / 2), (240, 470 + (y0 + y1) / 2), nm.replace("Muscularis propria: ", "MP: ").replace("Stratified squamous epithelium", "Epithelium").replace(" (no serosa)", ""), ease((t - .3) / .5), bg, FG, f=sans(22, "SemiBold"), anchor="rm")
    kk = ease((k - .75) / .25)
    if kk > 0:
        chip(d, 600, 425, "ypT0N0 · no tumour left", bg, on=True, f=sans(30, "Bold"), k=kk)
        leader(d, (872, 470 + 180), (450, 470 + 180), "Fibrosis", kk, bg, FG, anchor="lm")
    k2 = M.at(sc, 1, .5, 0, t)
    if k2 > 0:
        y = 470 + WALL.height + 45
        hbar(d, 230, y, 620, .432, TERRA, k2, bg, "pCR", "43.2%", h=64, on=True)
        hbar(d, 230, y + 84, 620, .826, SAGE, M.at(sc, 1, .5, .3, t), bg, "Operated", "82.6%", h=64)
    d.text((W / 2, 1185), "Schematic H&E, not to scale · pCR 80 of 185 operated", font=sans(22, "Medium"), fill=mix(bg, FG, .55), anchor="mm")

def minibar(d, x, y, w, frac, col, k, label, val, h=74):
    vx = x + w; w = w - 170
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=SAND)
    ww = max(h, w * frac * ease(k)); d.rounded_rectangle([x, y, x + ww, y + h], 18, fill=col)
    tw = d.textlength(label, font=sans(30, "Bold"))
    if ww > tw + 52: d.text((x + 26, y + h / 2), label, font=sans(30, "Bold"), fill=CREAM, anchor="lm")
    else: d.text((x + ww + 20, y + h / 2), label, font=sans(30, "Bold"), fill=FG, anchor="lm")
    d.text((vx, y + h / 2), val, font=sans(40, "Bold"), fill=FG, anchor="rm")

def s_r0(d, t, sc, bg):
    heading(d, t, "Cleaner operations")
    d.text((80, 440), "R0 resection", font=sans(36, "Bold"), fill=mix(bg, FG, ease(t / .4)))
    ka, kb = M.at(sc, 0, .8, .2, t), M.at(sc, 0, .8, .4, t)
    hbar(d, 80, 500, W - 160, .984, TERRA, ka, bg, "CRT + surgery", f"{98.4 * ka:.1f}%", on=True)
    hbar(d, 80, 595, W - 160, .912, SAGE, kb, bg, "Surgery alone", f"{91.2 * kb:.1f}%")
    k = M.at(sc, 1, .4, 0, t)
    d.text((80, 760), "Postoperative arrhythmia", font=sans(36, "Bold"), fill=mix(bg, FG, k))
    if k > 0:
        k1, k2 = M.at(sc, 1, .8, .2, t), M.at(sc, 1, .8, .4, t)
        minibar(d, 80, 820, W - 160, .13 / .15, TERRA, k1, "CRT + surgery", f"{13 * k1:.0f}%")
        minibar(d, 80, 915, W - 160, .04 / .15, SAGE, k2, "Surgery alone", f"{4 * k2:.0f}%")
    k3 = M.at(sc, 2, .45, 0, t)
    if k3 > 0: chip(d, 80, 1060, "Deaths 2.2% vs 0.4% · not significant", bg, k=k3, f=sans(28, "Bold"))

def bars2(d, t, sc, bg, a, b, la, lb, maxv, top=640, unit="months", b0=0):
    base_y = 1080
    for i, (v, col, lab, on, dl) in enumerate([(a, TERRA, la, True, .2), (b, SAGE, lb, False, .5)]):
        k = M.at(sc, b0, 1.0, dl, t); x = 200 + i * 380; h = (base_y - top) * v / maxv * ease(k)
        if on and POP:
            d.rounded_rectangle([x + 6, base_y - h + 6, x + 246, base_y + 6], 16, fill=INK)
            d.rounded_rectangle([x, base_y - h, x + 240, base_y], 16, fill=HL, outline=INK, width=4)
        else: d.rounded_rectangle([x, base_y - h, x + 240, base_y], 16, fill=col)
        d.text((x + 120, base_y - h - 50), f"{v * ease(k):.1f}", font=serif(64), fill=FG, anchor="mm")
        d.text((x + 120, base_y + 40), lab, font=sans(28, "Bold"), fill=mix(bg, FG, ease(t / .5)), anchor="mm")
    d.line([140, base_y, W - 140, base_y], fill=FG, width=3)
    d.text((W - 140, top - 60), unit, font=sans(26, "Medium"), fill=MUTED, anchor="ra")

def s_os(d, t, sc, bg):
    heading(d, t, "Median overall survival", "Primary end point")
    bars2(d, t, sc, bg, 100.1, 66.5, "CRT + surgery", "Surgery alone", 105, top=660)
    k = M.at(sc, 1, .45, 0, t)
    if k > 0:
        d.rounded_rectangle([600, 470, 1000, 550], 40, fill=mix(bg, FG, k))
        d.text((800, 510), "HR 0.71 · P = 0.025", font=sans(32, "Bold"), fill=mix(FG, CREAM, k), anchor="mm")
        d.text((800, 580), "95% CI 0.53–0.96", font=sans(26, "Medium"), fill=mix(bg, MUTED, k), anchor="mm")

def s_dfs(d, t, sc, bg):
    heading(d, t, "Disease-free survival", "Median, after R0 resection")
    bars2(d, t, sc, bg, 100.1, 41.7, "CRT + surgery", "Surgery alone", 105, top=660)
    k = M.at(sc, 1, .45, 0, t)
    if k > 0:
        d.rounded_rectangle([600, 470, 1000, 550], 40, fill=mix(bg, FG, k))
        d.text((800, 510), "HR 0.58 · P < 0.001", font=sans(32, "Bold"), fill=mix(FG, CREAM, k), anchor="mm")
        d.text((800, 580), "95% CI 0.43–0.78", font=sans(26, "Medium"), fill=mix(bg, MUTED, k), anchor="mm")
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        chip(d, 600, 640, "Grade 3–4 leukopenia 48.9%", bg, on=True, k=k2, f=sans(26, "Bold"))
        chip(d, 600, 720, "Neutropenia 45.7%", bg, k=M.at(sc, 2, .45, .4, t), f=sans(26, "Bold"))

def s_long(d, t, sc, bg):
    heading(d, t, "Five years on", "JAMA Surgery 2021")
    cx, cy, R = W / 2, 760, 230
    vals = [(59.9, TERRA, "CRT + surgery", -250, True), (49.1, SAGE, "Surgery alone", 250, False)]
    for i, (v, col, lab, dx, on) in enumerate(vals):
        k = M.at(sc, 0, 1.2, .2 + .3 * i, t); x = cx + dx; r = 170
        d.ellipse([x - r, cy - r, x + r, cy + r], outline=SAND, width=34)
        if k > 0:
            d.arc([x - r, cy - r, x + r, cy + r], -90, -90 + 360 * v / 100 * ease(k), fill=HL if (on and POP) else col, width=34)
        d.text((x, cy - 10), f"{v * ease(k):.1f}%", font=serif(66), fill=FG, anchor="mm")
        d.text((x, cy + 230), lab, font=sans(30, "Bold"), fill=mix(bg, FG, ease(t / .5)), anchor="mm")
    d.text((W / 2, 480), "Five-year overall survival", font=sans(32, "Bold"), fill=mix(bg, FG, ease(t / .5)), anchor="mm")
    k2 = M.at(sc, 1, .45, 0, t)
    if k2 > 0:
        x = chip(d, 80, 1090, "HR 0.74 · P = 0.03", bg, on=True, k=k2, f=sans(28, "Bold"))
        chip(d, x, 1090, "Follow-up 53.5 months", bg, k=M.at(sc, 1, .45, .4, t), f=sans(28, "Bold"))

def s_bottom(d, t, sc, bg):
    d.text((W / 2, 360), "Bottom line", font=serif(90), fill=mix(bg, CREAM, ease(t / .4)), anchor="mm")
    items = [("Survival up by about 34 months", "100.1 vs 66.5 months"), ("Complete response in 43%", "with only 40 Gy"),
             ("Five-year survival 60% vs 49%", "the benefit lasted"), ("Standard in Asia", "for locally advanced SCC")]
    for i, (a, b) in enumerate(items):
        k = M.at(sc, min(i // 2, len(sc.beat_t) - 1), .45, (i % 2) * .6, t); y = 480 + i * 160
        card(d, (100, y, W - 100, y + 130), bg, (58, 70, 88), k)
        if k > 0:
            d.ellipse([140, y + 53, 164, y + 77], fill=HL)
            d.text((190, y + 44), a, font=sans(40, "Bold"), fill=mix(bg, CREAM, k), anchor="lm")
            d.text((190, y + 92), b, font=sans(28, "Medium"), fill=mix(bg, (190, 205, 220), k), anchor="lm")

SCENES = [
 motion.Scene(LBG, [("Squamous cell cancer of the oesophagus, with nodes involved.", "Squamous cancer, *nodes* involved"),
                    ("Straight to surgery?", "Straight to *surgery?*"),
                    ("Or chemoradiation first?", "Or *chemoradiation* first?")], s_hook, hold=.3),
 motion.Scene(LBG, [("This is Neo C R T E C five zero one zero. Journal of Clinical Oncology, twenty eighteen.", "*NEOCRTEC5010* · JCO 2018"),
                    ("A phase three trial from eight centres in China. Four hundred fifty-one patients were randomised.", "*451* randomised")], s_card, hold=.4),
 motion.Scene(LBG, [("All had squamous cell carcinoma of the thoracic oesophagus, with lymph node spread or a T four tumour.", "Node-positive or *T4*"),
                    ("Two hundred twenty-four got chemoradiation, then surgery. Two hundred twenty-seven went straight to surgery.", "*224* versus *227*"),
                    ("Every tumour was squamous, and every patient was fit: Karnofsky score ninety or more.", "*100%* squamous")], s_patients, hold=.4),
 motion.Scene(LBG, [("Vinorelbine on days one and eight, with cisplatin on day one. Two cycles, three weeks apart.", "*Vinorelbine* + *cisplatin*"),
                    ("With forty gray of radiation, in twenty fractions.", "*40 Gy* in 20 fractions"),
                    ("Then oesophagectomy, by the McKeown or Ivor Lewis approach, with two-field lymph node dissection.", "Then *oesophagectomy*")], s_regimen, hold=.4),
 motion.Scene(LBG, [("In forty-three point two percent of those operated, no tumour was left at all.", "*43.2%* complete response"),
                    ("Eighty-three percent of the chemoradiation group went on to surgery.", "*82.6%* reached surgery")], s_response, hold=.5),
 motion.Scene(LBG, [("A clear margin, R zero, in ninety-eight point four percent, versus ninety-one point two.", "R0: *98.4%* vs 91.2%"),
                    ("Arrhythmia after surgery was more common: thirteen percent, versus four.", "Arrhythmia *13%* vs 4%"),
                    ("Treatment-related deaths: two point two percent, versus zero point four. Not significant.", "Deaths *not* significantly different")], s_r0, hold=.4),
 motion.Scene(LBG, [("Median overall survival: one hundred point one months, versus sixty-six point five.", "*100.1* vs 66.5 months"),
                    ("Hazard ratio, zero point seven one. P equals zero point zero two five.", "HR *0.71*")], s_os, hold=.4),
 motion.Scene(LBG, [("Median disease-free survival: one hundred point one months, versus forty-one point seven.", "*100.1* vs 41.7 months"),
                    ("Hazard ratio, zero point five eight. P below zero point zero zero one.", "HR *0.58*"),
                    ("The price: grade three or four leukopenia in forty-nine percent.", "Leukopenia *48.9%*")], s_dfs, hold=.4),
 motion.Scene(LBG, [("Long-term results, JAMA Surgery twenty twenty-one. Five-year survival: fifty-nine point nine percent, versus forty-nine point one.", "*59.9%* vs 49.1%"),
                    ("Hazard ratio, zero point seven four. The benefit held.", "HR *0.74* · it held")], s_long, hold=.4),
 motion.Scene(DBG, [("Bottom line. For locally advanced squamous cancer, chemoradiation before surgery added almost three years of median survival.", "Almost *3 years* more"),
                    ("Coming up: the surgeon behind the Ivor Lewis operation. Then today's guideline, from A S C O.", "Today: *Ivor Lewis* · *ASCO*")], s_bottom, dark=True),
]
M.STATE["scenes"] = SCENES; M.STATE["pill"] = "OESOPHAGUS 3"
ARGS = dict(organ="Oesophagus", label="Landmark Trials · Surgical GI", footer_l="NEOCRTEC5010 · JCO 2018", accent=HL, accent_ink=INK)
if __name__ == "__main__":
    st = [0.35, 0.97] if "stills" in sys.argv else None
    out = motion.render(SCENES, "/home/claude/day51/Day51_NEOCRTEC5010_Reel.mp4", "/home/claude/day51/w_neo", stills=st, **ARGS)
    if st is None:
        motion.cover(SCENES, 1, "/home/claude/day51/NEO_cover.jpg", ARGS["organ"], ARGS["label"], ARGS["footer_l"])
    print(out)
