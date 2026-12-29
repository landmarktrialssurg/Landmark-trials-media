"""Day 52 · JCOG1109 NExT Reel (Kato K et al, Lancet 2024;404:55-66). New animation kit, Upper GI theme."""
import os, sys, math
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/day49")
import motion2 as M
from motion2 import *
import motion, anat
from cross import (WALL, SPANS, SP, GEO, eso_img, paste_scaled, tumour_box, wall_tumour, chip, hbar, heading, beams, LBG, DBG)
from PIL import Image, ImageDraw

CM = 26
ARMS = [("CF", SAGE, False), ("DCF", HL, True), ("CF + RT", TERRA, False)]

def arrowhead(d, x0, y0, x1, y1):
    a = math.atan2(y1 - y0, x1 - x0); L, Wd = 24, 12
    bx, by = x1 - L * math.cos(a), y1 - L * math.sin(a)
    d.polygon([(x1, y1), (bx - Wd * math.sin(a), by + Wd * math.cos(a)), (bx + Wd * math.sin(a), by - Wd * math.cos(a))], fill=FG)

def s_hook(d, t, sc, bg):
    im = d._image
    d.text((80, 300), "Squamous cancer, before surgery", font=ital(44), fill=mix(bg, SAGE, ease(t / .4)))
    paste_scaled(im, eso_img(ease(t / 1.4), ease((t - .6) / .8), ease((t - .8) / .8), ease((t - .7) / .8)), -40, 330, 1.0)
    d = ImageDraw.Draw(im)
    if t > 1.2: tumour_box(d, -40, 330, CM, t)
    tx, ty = -40 + GEO(CM)[0] + 36, 330 + GEO(CM)[1]; jx = 420; x1 = 556
    boxes = [(560, 420, 1000, 580), (560, 620, 1000, 780), (560, 820, 1000, 980)]
    labels = [("Two drugs?", "CF", False), ("Three drugs?", "DCF", True), ("Chemoradiation?", "CF + RT", False)]
    k0 = M.at(sc, 1, .35, 0, t)
    if k0 > 0:
        d.line([tx, ty, tx + (jx - tx) * k0, ty], fill=FG, width=5); d.ellipse([tx - 7, ty - 7, tx + 7, ty + 7], fill=FG)
    for i, (box, (a, b, on)) in enumerate(zip(boxes, labels)):
        k = M.at(sc, 1, .45, .3 + .35 * i, t); ghost(d, box, bg, FG, k)
        if k > 0:
            x0, y0, xx1, y1 = box; s = .92 + .08 * eback(k)
            cx, cy = (x0 + xx1) / 2, (y0 + y1) / 2; hw, hh = (xx1 - x0) / 2 * s, (y1 - y0) / 2 * s
            popcard(d, [cx - hw, cy - hh, cx + hw, cy + hh], on=on and M.at(sc, 2, .3, .2, t) > .5)
            d.text((cx, cy - 28), a, font=sans(36, "Bold"), fill=INK, anchor="mm")
            d.text((cx, cy + 28), b, font=serif(48), fill=INK, anchor="mm")
            yy = cy; ka = ease(k)
            xm = jx + (x1 - jx) * ka; ym = ty + (yy - ty) * ka
            d.line([jx, ty, xm, ym], fill=FG, width=5)
            if ka > .95: arrowhead(d, jx, ty, x1, yy)

def s_card(d, t, sc, bg):
    k = eback(ease(t / .5))
    popcard(d, [110, 360, W - 110, 700], on=True)
    d.text((W / 2, 470), "JCOG1109", font=serif(int(100 * (.9 + .1 * k))), fill=INK, anchor="mm")
    d.text((W / 2, 560), "the NExT trial", font=ital(44), fill=INK, anchor="mm")
    d.text((W / 2, 640), "Three ways to prepare for oesophagectomy", font=sans(32, "SemiBold"), fill=INK, anchor="mm")
    x = 110
    for i, c in enumerate(["Lancet 2024", "Phase 3", "44 centres, Japan"]):
        x = chip(d, x, 770, c, bg, k=ease((t - .5 - i * .25) / .4))
    x = 110
    for i, c in enumerate(["601 randomised", "2012–2018"]):
        x = chip(d, x, 860, c, bg, k=ease((t - 1.3 - i * .25) / .4))
    d.text((110, 990), "Thoracic SCC · stage IB–III, not T4 (UICC 7th)", font=sans(30, "Medium"), fill=mix(bg, MUTED, ease((t - 2) / .5)))

def s_arms(d, t, sc, bg):
    heading(d, t, "Three arms, then surgery", "1 : 1 : 1")
    rows = [("CF", "×2, every 3 weeks", "Cisplatin 80 mg/m² + 5-FU 800 mg/m² × 5 days", SAGE, 2, False, "199"),
            ("DCF", "×3, every 3 weeks", "Docetaxel 70 + cisplatin 70 + 5-FU 750 mg/m²", HL, 3, True, "202"),
            ("CF + RT", "×2, every 4 weeks", "Cisplatin 75 + 5-FU 1000 mg/m² × 4 days + 41.4 Gy", TERRA, 2, False, "200")]
    for i, (nm, cyc, dose, col, n, on, num) in enumerate(rows):
        k = M.at(sc, i, .5, .1, t); y = 450 + i * 230
        if k <= 0: continue
        dy = 12 * (1 - k)
        d.text((80, y + dy), nm, font=serif(58), fill=mix(bg, FG, k))
        d.text((W - 80, y + 20 + dy), f"n = {num}", font=sans(28, "Bold"), fill=mix(bg, MUTED, k), anchor="ra")
        for j in range(n):
            kj = ease((t - sc.beat_t[i][0] - .3 - j * .2) / .3) if i < len(sc.beat_t) else 0
            if kj <= 0: continue
            x = 330 + j * 96; yy = y + 30
            if on and POP:
                d.rounded_rectangle([x + 4, yy + 4, x + 80, yy + 60], 14, fill=INK)
                d.rounded_rectangle([x, yy, x + 76, yy + 56], 14, fill=HL, outline=INK, width=3)
            else: d.rounded_rectangle([x, yy, x + 76, yy + 56], 14, fill=col)
        if nm == "CF + RT":
            kr = ease((t - sc.beat_t[2][0] - .9) / .4)
            if kr > 0:
                d.rounded_rectangle([330, y + 98, 330 + 300 * kr, y + 116], 9, fill=HL, outline=INK, width=2)
        d.text((330 + n * 96 + 20, y + 58 + dy), cyc, font=sans(28, "Bold"), fill=mix(bg, FG, k), anchor="lm")
        d.text((80, y + 140 + dy), dose, font=sans(28, "Medium"), fill=mix(bg, MUTED, k))
    k3 = M.at(sc, 3, .45, 0, t)
    if k3 > 0: chip(d, 80, 1110, "Then oesophagectomy with lymph node dissection", bg, on=True, k=k3, f=sans(28, "Bold"))

def bars3(d, t, sc, bg, vals, b0, top=640, base_y=1060, fmt="{:.1f}%", maxv=100, delay=.2):
    for i, ((nm, col, on), v) in enumerate(zip(ARMS, vals)):
        k = M.at(sc, b0, 1.0, delay + .25 * i, t); x = 140 + i * 300; h = (base_y - top) * v / maxv * ease(k)
        if on and POP:
            d.rounded_rectangle([x + 6, base_y - h + 6, x + 226, base_y + 6], 16, fill=INK)
            d.rounded_rectangle([x, base_y - h, x + 220, base_y], 16, fill=HL, outline=INK, width=4)
        else: d.rounded_rectangle([x, base_y - h, x + 220, base_y], 16, fill=col)
        d.text((x + 110, base_y - h - 46), fmt.format(v * ease(k)), font=serif(56), fill=FG, anchor="mm")
        d.text((x + 110, base_y + 40), nm, font=sans(30, "Bold"), fill=mix(bg, FG, ease(t / .5)), anchor="mm")
    d.line([100, base_y, W - 100, base_y], fill=FG, width=3)

def s_pcr(d, t, sc, bg):
    im = d._image
    heading(d, t, "Complete response", "No tumour left in the specimen")
    bars3(d, t, sc, bg, [2.2, 18.6, 36.7], 0, top=560, maxv=45)
    k = M.at(sc, 1, .45, 0, t)
    if k > 0: chip(d, 80, 1135, "Radiation cleared the most tumour", bg, on=True, k=k, f=sans(28, "Bold"))

def verdict(d, x, y, ok, k):
    if k <= 0: return
    r = 34 * eback(k); col = SAGE if ok else TERRA
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    if ok: d.line([x - 14, y, x - 3, y + 12, x + 16, y - 12], fill=CREAM, width=7)
    else: d.line([x - 12, y - 12, x + 12, y + 12], fill=CREAM, width=7); d.line([x - 12, y + 12, x + 12, y - 12], fill=CREAM, width=7)

def s_os(d, t, sc, bg):
    heading(d, t, "3-year overall survival", "Primary end point")
    bars3(d, t, sc, bg, [62.6, 72.1, 68.3], 0, top=520, maxv=80)
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0:
        chip(d, 80, 1135, "DCF: HR 0.68, P = 0.006", bg, on=True, k=k1, f=sans(27, "Bold"))
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        chip(d, 540, 1135, "CF + RT: HR 0.84, P = 0.12", bg, k=k2, f=sans(27, "Bold"))

def s_pfs(d, t, sc, bg):
    heading(d, t, "3-year progression-free survival")
    bars3(d, t, sc, bg, [47.7, 61.8, 58.5], 0, top=520, maxv=80)
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0:
        chip(d, 80, 1135, "DCF · HR 0.67", bg, on=True, k=k1, f=sans(28, "Bold"))
        chip(d, 380, 1135, "CF + RT · HR 0.77, CI crosses 1", bg, k=M.at(sc, 1, .45, .3, t), f=sans(28, "Bold"))

def s_tox(d, t, sc, bg):
    heading(d, t, "The price", "Grade 3–4 neutropenia")
    bars3(d, t, sc, bg, [23, 85, 45], 0, top=560, fmt="{:.0f}%")
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0:
        d.text((80, 1140), "Febrile neutropenia", font=sans(32, "Bold"), fill=mix(bg, FG, k1))
        x = 400
        for i, (nm, v, on) in enumerate([("CF", "1%", False), ("DCF", "16%", True), ("CF + RT", "5%", False)]):
            x = chip(d, x, 1125, f"{nm} {v}", bg, on=on, k=M.at(sc, 1, .4, .2 * i, t), f=sans(28, "Bold"))

def s_bottom(d, t, sc, bg):
    d.text((W / 2, 360), "Bottom line", font=serif(90), fill=mix(bg, CREAM, ease(t / .4)), anchor="mm")
    items = [("Three drugs beat two", "3-year survival 72.1% vs 62.6%"), ("Radiation: more complete responses", "36.7%, but no survival gain"),
             ("DCF costs neutropenia", "grade 3–4: 85%, vs 23% with CF"), ("New standard in Japan", "for stage IB–III squamous cancer")]
    for i, (a, b) in enumerate(items):
        k = M.at(sc, min(i // 2, len(sc.beat_t) - 1), .45, (i % 2) * .6, t); y = 480 + i * 160
        card(d, (100, y, W - 100, y + 130), bg, (58, 70, 88), k)
        if k > 0:
            d.ellipse([140, y + 53, 164, y + 77], fill=HL)
            d.text((190, y + 44), a, font=sans(38, "Bold"), fill=mix(bg, CREAM, k), anchor="lm")
            d.text((190, y + 92), b, font=sans(28, "Medium"), fill=mix(bg, (190, 205, 220), k), anchor="lm")

SCENES = [
 motion.Scene(LBG, [("Squamous cancer of the oesophagus. You are going to operate. What comes first?", "What comes *first?*"),
                    ("Two drugs? Three drugs? Or chemotherapy with radiation?", "Two, three, or *radiation?*"),
                    ("One Japanese trial tested all three.", "One trial, *three* arms")], s_hook, hold=.3),
 motion.Scene(LBG, [("This is J C O G eleven oh nine, the Next trial. The Lancet, twenty twenty-four.", "*JCOG1109* · Lancet 2024"),
                    ("A phase three trial at forty-four Japanese centres. Six hundred and one patients, stage one B to three, squamous cell carcinoma.", "*601* randomised")], s_card, hold=.4),
 motion.Scene(LBG, [("Arm one: cisplatin and five F U. Two cycles. The Japanese standard.", "*CF* · the standard"),
                    ("Arm two: C F plus docetaxel. Three cycles.", "*DCF* · three drugs"),
                    ("Arm three: cisplatin and five F U, with forty-one point four gray of radiation.", "CF + *41.4 Gy*"),
                    ("Then oesophagectomy with lymph node dissection.", "Then *surgery*")], s_arms, hold=.4),
 motion.Scene(LBG, [("Complete pathological response: two point two percent with C F. Eighteen point six with D C F. Thirty-six point seven with radiation.", "*36.7%* with radiation"),
                    ("Radiation cleared the most tumour. But did it help patients live longer?", "But did it *help?*")], s_pcr, hold=.4),
 motion.Scene(LBG, [("Three-year overall survival: sixty-two point six percent with C F, seventy-two point one with D C F, sixty-eight point three with radiation.", "*72.1%* with DCF"),
                    ("Three drugs beat two. Hazard ratio zero point six eight. P equals zero point zero zero six.", "DCF: HR *0.68*"),
                    ("Radiation did not. Hazard ratio zero point eight four. P equals zero point one two.", "Radiation: *not* significant")], s_os, hold=.4),
 motion.Scene(LBG, [("Three-year progression-free survival: forty-seven point seven, sixty-one point eight, and fifty-eight point five percent.", "*61.8%* with DCF"),
                    ("Hazard ratio zero point six seven for D C F.", "DCF: HR *0.67*")], s_pfs, hold=.4),
 motion.Scene(LBG, [("The price. Grade three or four neutropenia: twenty-three percent with C F, eighty-five with D C F, forty-five with radiation.", "Neutropenia *85%*"),
                    ("Febrile neutropenia: one, sixteen, and five percent.", "Febrile *16%*")], s_tox, hold=.4),
 motion.Scene(DBG, [("Bottom line. Three drugs before surgery beat two. Radiation cleared more tumour, but did not add survival.", "*Three drugs* beat two"),
                    ("D C F is now Japan's standard. Coming up: the surgeon who opened the third field, Hiroshi Akiyama. Then the Japanese Classification of Esophageal Cancer.", "Today: *Akiyama* · *JES*")], s_bottom, dark=True),
]
M.STATE["scenes"] = SCENES; M.STATE["pill"] = "OESOPHAGUS 4"
ARGS = dict(organ="Oesophagus", label="Landmark Trials · Surgical GI", footer_l="JCOG1109 NExT · Lancet 2024", accent=HL, accent_ink=INK)
if __name__ == "__main__":
    st = [0.35, 0.97] if "stills" in sys.argv else None
    out = motion.render(SCENES, "/home/claude/day52/Day52_JCOG1109_Reel.mp4", "/home/claude/day52/w_jcog", stills=st, **ARGS)
    if st is None:
        motion.cover(SCENES, 1, "/home/claude/day52/JCOG_cover.jpg", ARGS["organ"], ARGS["label"], ARGS["footer_l"])
    print(out)
