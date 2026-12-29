"""Day 51 · ASCO guideline: Treatment of Locally Advanced Esophageal Carcinoma (Shah MA et al, JCO 2020;38:2677-94)
+ 2021 rapid recommendation update (adjuvant nivolumab, JCO 2021). Status current, last updated 19 Jul 2023 (ASCO).
Recs: 1 multimodality (moderate/strong); T2N0 surgery alone may be considered (low risk: well differentiated, <2 cm, reliable staging);
2 adeno: preop CRT or periop chemo (moderate/strong); CRT if bulky/proximal extension, chemo for smaller GOJ without proximal extension;
transhiatal -> CRT preferred; FLOT standard regimen. 3 SCC: preop CRT or definitive CRT (moderate/strong); complete responders:
surveillance + salvage where practised; cervical: definitive CRT; shared decision making. 2021: nivolumab after nCRT + surgery,
no pCR (ypT1+ or ypN1+), ECOG 0-1 (moderate/strong)."""
import os, sys, math
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/day49"); sys.path.insert(0, "/home/claude/day50")
import motion2 as M
from motion2 import *
import motion, anat
from cross import (eso_img, paste_scaled, GEO, tumour_box, chip, hbar, heading, beams, LBG, DBG, _od)
from cm577 import tcell, tumourcell, receptor, antibody
from PIL import Image, ImageDraw
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

def s_open(d, t, sc, bg):
    d.text((80, 300), "Locally advanced squamous cancer: ASCO says", font=sans(32, "Bold"), fill=mix(bg, FG, ease(t / .4)))
    popcard(d, [80, 360, W - 80, 520], on=True)
    d.text((W / 2, 440), "Surgery is optional", font=serif(80), fill=INK, anchor="mm")
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0:
        d.text((80, 580), "Chemoradiation alone is an", font=ital(50), fill=mix(bg, TERRA, k1))
        d.text((80, 645), "equal, strong option", font=ital(50), fill=mix(bg, TERRA, k1))
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        txt = "Sounds new?"; d.text((80, 790), txt, font=serif(70), fill=mix(bg, FG, k2))
        w = d.textlength(txt, font=serif(70))
        d.line([80, 875, 80 + w * ease((t - sc.beat_t[2][0] - .3) / .5), 875], fill=HL, width=8)
    k3 = M.at(sc, 3, .45, 0, t)
    if k3 > 0:
        x = chip(d, 80, 960, "Since 2020", bg, on=True, k=k3); x = chip(d, x, 960, "17 RCTs", bg, k=k3); chip(d, x, 960, "Still current", bg, k=k3)

def s_card(d, t, sc, bg):
    k = eback(ease(t / .5))
    popcard(d, [100, 350, W - 100, 760], on=True)
    d.text((W / 2, 465), "ASCO", font=serif(int(140 * (.92 + .08 * k))), fill=INK, anchor="mm")
    d.text((W / 2, 580), "Treatment of Locally Advanced", font=sans(38, "Bold"), fill=INK, anchor="mm")
    d.text((W / 2, 630), "Esophageal Carcinoma", font=sans(38, "Bold"), fill=INK, anchor="mm")
    d.text((W / 2, 700), "J Clin Oncol 2020 · rapid update 2021", font=sans(28, "Medium"), fill=INK, anchor="mm")
    x = 100
    for i, c in enumerate(["17 RCTs, 1999–2019", "Evidence: moderate"]):
        x = chip(d, x, 820, c, bg, k=ease((t - .6 - i * .25) / .4))
    x = 100
    for i, c in enumerate(["Strength: strong", "Current, updated 2023"]):
        x = chip(d, x, 910, c, bg, on=(i == 0), k=ease((t - 1.2 - i * .25) / .4))

def s_rec1(d, t, sc, bg):
    heading(d, t, "1 · Treat with more than one", "Multimodality therapy for all")
    boxes = [("Chemo", TERRA), ("Radiation", HL), ("Surgery", SAGE)]
    for i, (lab, col) in enumerate(boxes):
        k = M.at(sc, 0, .5, .3 + i * .3, t)
        if k <= 0: continue
        cx = 230 + i * 310; cy = 600; r = 120 * eback(k)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=INK if col == HL else None, width=4)
        d.text((cx, cy), lab, font=sans(34, "Bold"), fill=INK if col == HL else CREAM, anchor="mm")
        if i < 2 and k > .8: d.text((cx + 155, cy), "+", font=sans(60, "Bold"), fill=FG, anchor="mm")
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0:
        popcard(d, [80, 800 + 10 * (1 - k1), W - 80, 1060 + 10 * (1 - k1)], on=False)
        y = 840 + 10 * (1 - k1)
        d.text((120, y), "Exception: cT2 N0", font=sans(38, "Bold"), fill=INK)
        d.text((120, y + 60), "Surgery alone may be considered", font=sans(32, "Medium"), fill=INK)
        d.text((120, y + 105), "if low risk: well differentiated,", font=sans(32, "Medium"), fill=INK)
        d.text((120, y + 150), "under 2 cm, reliable staging", font=sans(32, "Medium"), fill=INK)
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0: chip(d, 80, 1100, "Decide in the tumour board", bg, on=True, k=k2, f=sans(28, "Bold"))

def s_rec2(d, t, sc, bg):
    im = d._image
    heading(d, t, "2 · Adenocarcinoma", "CRT before surgery, or FLOT around it")
    sc_a = .62; ox, oy = -10, 440
    paste_scaled(im, eso_img(), ox, oy, sc_a)
    d = ImageDraw.Draw(im)
    k1 = M.at(sc, 1, .45, 0, t); k2 = M.at(sc, 2, .45, 0, t)
    if k1 > 0:   # bulky with proximal extension
        x, y = GEO(31); x = ox + x * sc_a; y = oy + y * sc_a
        d.rounded_rectangle([x - 34, y - 90, x + 34, y + 60], 12, outline=RED, width=6)
        d.line([x + 40, y - 20, 470, 620], fill=FG, width=3)
        popcard(d, [480, 520, W - 80, 720], on=True)
        d.text((510, 560), "Bulky, extends upward", font=sans(32, "Bold"), fill=INK)
        d.text((510, 615), "Preoperative CRT", font=serif(50), fill=INK)
    if k2 > 0:   # small GOJ tumour
        x, y = GEO(39); x = ox + x * sc_a; y = oy + y * sc_a
        d.rounded_rectangle([x - 26, y - 26, x + 26, y + 26], 10, outline=SAGE, width=6)
        d.line([x + 30, y, 470, 860], fill=FG, width=3)
        popcard(d, [480, 760, W - 80, 960], on=False)
        d.text((510, 800), "Small, at the junction", font=sans(32, "Bold"), fill=INK)
        d.text((510, 855), "Perioperative FLOT", font=serif(50), fill=INK)
    k3 = M.at(sc, 3, .45, 0, t)
    if k3 > 0:
        x = chip(d, 80, 990, "Transhiatal resection: CRT preferred", bg, k=k3, f=sans(28, "Bold"))
        chip(d, 80, 1075, "Regimen of choice: FLOT", bg, on=True, k=M.at(sc, 3, .45, .4, t), f=sans(28, "Bold"))
    d.text((W / 2, 1185), "Schematic, not to scale", font=sans(22, "Medium"), fill=mix(bg, FG, .55), anchor="mm")

def node(d, box, text, sub, bg, k, on=False):
    if k <= 0: return
    x0, y0, x1, y1 = box; dy = 10 * (1 - k)
    popcard(d, [x0, y0 + dy, x1, y1 + dy], on=on)
    d.text(((x0 + x1) / 2, (y0 + y1) / 2 - (18 if sub else 0) + dy), text, font=sans(32, "Bold"), fill=INK, anchor="mm")
    if sub: d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 24 + dy), sub, font=sans(24, "Medium"), fill=INK, anchor="mm")
def arrow(d, x0, y0, x1, y1, k):
    if k <= 0: return
    xm = x0 + (x1 - x0) * k; ym = y0 + (y1 - y0) * k
    d.line([x0, y0, xm, ym], fill=FG, width=4)
    if k > .95:
        a = math.atan2(y1 - y0, x1 - x0)
        d.polygon([(x1, y1), (x1 - 18 * math.cos(a) + 10 * math.sin(a), y1 - 18 * math.sin(a) - 10 * math.cos(a)),
                   (x1 - 18 * math.cos(a) - 10 * math.sin(a), y1 - 18 * math.sin(a) + 10 * math.cos(a))], fill=FG)

def s_rec3(d, t, sc, bg):
    heading(d, t, "3 · Squamous cell carcinoma", "Two equal, strong options")
    k0 = M.at(sc, 0, .45, .2, t)
    node(d, (340, 440, 740, 540), "Chemoradiation", None, bg, k0, on=True)
    arrow(d, 480, 545, 280, 640, M.at(sc, 0, .5, .6, t)); arrow(d, 600, 545, 800, 640, M.at(sc, 0, .5, .8, t))
    node(d, (80, 650, 500, 760), "Then surgery", "preferred if fit", bg, M.at(sc, 0, .45, 1.0, t))
    node(d, (580, 650, 1000, 760), "No surgery", "definitive CRT", bg, M.at(sc, 0, .45, 1.2, t))
    k1 = M.at(sc, 1, .45, 0, t)
    arrow(d, 790, 770, 790, 840, k1)
    node(d, (580, 850, 1000, 960), "Complete response", "watch, salvage if it returns", bg, k1)
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        im = d._image
        sm = eso_img(); paste_scaled(im, sm, 30, 800, .30)
        d = ImageDraw.Draw(im)
        x, y = GEO(19); x = 30 + x * .30; y = 800 + y * .30
        d.rounded_rectangle([x - 16, y - 22, x + 16, y + 22], 8, outline=RED, width=5)
        d.text((250, 870), "Cervical", font=sans(32, "Bold"), fill=mix(bg, FG, k2))
        d.text((250, 915), "definitive CRT", font=sans(28, "Medium"), fill=mix(bg, MUTED, k2))
    k3 = M.at(sc, 3, .45, 0, t)
    if k3 > 0: chip(d, 80, 1090, "Surgery or not: shared decision", bg, on=True, k=k3, f=sans(28, "Bold"))
    d.text((W / 2, 1185), "Schematic", font=sans(22, "Medium"), fill=mix(bg, FG, .55), anchor="mm")

def s_nivo(d, t, sc, bg):
    heading(d, t, "2021 update · nivolumab", "After CRT and surgery")
    k0 = ease((t - .2) / .5); tx, ty = 300, 700; ux, uy = 790, 700
    tcell(d, tx, ty, 140, k0, bg); tumourcell(d, ux, uy, 140, k0, bg, t, dying=M.at(sc, 1, 1.5, .6, t))
    d.text((tx, ty + 185), "T cell", font=sans(30, "Bold"), fill=mix(bg, FG, k0), anchor="mm")
    d.text((ux, uy + 185), "Residual tumour", font=sans(30, "Bold"), fill=mix(bg, FG, k0), anchor="mm")
    receptor(d, tx + 140, ty - 10, tx + 220, ty - 10, mix(bg, (60, 100, 150), k0))
    receptor(d, ux - 140, uy - 10, ux - 215, uy - 10, mix(bg, (130, 50, 90), k0))
    k1 = M.at(sc, 1, .6, 0, t)
    if k1 > 0: antibody(d, tx + 230, ty - 10 - 140 * (1 - ease(k1)), 1.1, k1, bg, ang=-1.57)
    k0b = M.at(sc, 0, .45, .3, t)
    if k0b > 0:
        x = chip(d, 80, 470, "No pCR: ypT1+ or ypN1+", bg, on=True, k=k0b, f=sans(28, "Bold"))
        chip(d, x, 470, "ECOG 0–1", bg, k=k0b, f=sans(28, "Bold"))
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        x = chip(d, 80, 1000, "Evidence: moderate", bg, k=k2, f=sans(28, "Bold"))
        chip(d, x, 1000, "Strength: strong", bg, on=True, k=k2, f=sans(28, "Bold"))
        d.text((80, 1100), "Based on CheckMate 577 (NEJM 2021)", font=sans(28, "Medium"), fill=mix(bg, MUTED, k2))
    d.text((W / 2, 1185), "Schematic", font=sans(22, "Medium"), fill=mix(bg, FG, .55), anchor="mm")

def s_take(d, t, sc, bg):
    d.text((W / 2, 360), "Take-home", font=serif(90), fill=mix(bg, CREAM, ease(t / .4)), anchor="mm")
    items = [("All locally advanced", "multimodality therapy"), ("Adenocarcinoma", "preoperative CRT or perioperative FLOT"),
             ("Squamous", "CRT then surgery, or definitive CRT"), ("Tumour left after CRT", "adjuvant nivolumab")]
    for i, (a, b) in enumerate(items):
        k = ease((t - .4 - i * .5) / .45); y = 470 + i * 160
        card(d, (100, y, W - 100, y + 130), bg, (58, 70, 88), k)
        if k > 0:
            d.ellipse([140, y + 53, 164, y + 77], fill=HL)
            d.text((190, y + 44), a, font=sans(40, "Bold"), fill=mix(bg, CREAM, k), anchor="lm")
            d.text((190, y + 92), b, font=sans(28, "Medium"), fill=mix(bg, (190, 205, 220), k), anchor="lm")

SCENES = [
 motion.Scene(LBG, [("For locally advanced squamous cancer of the oesophagus, A S C O says surgery is optional.", "Surgery is *optional*"),
                    ("Chemoradiation alone is an equal, strong recommendation.", "Chemoradiation *alone*"),
                    ("Sounds new?", "Sounds *new?*"),
                    ("It has been there since twenty twenty. Built on seventeen randomised trials, and still current.", "Since *2020* · 17 RCTs")], s_open, hold=.3),
 motion.Scene(LBG, [("The A S C O guideline: Treatment of Locally Advanced Esophageal Carcinoma. Journal of Clinical Oncology, twenty twenty, with a rapid update in twenty twenty-one.", "*ASCO* · JCO 2020"),
                    ("Each main recommendation: moderate evidence, strong strength.", "Moderate evidence · *strong*")], s_card, hold=.4),
 motion.Scene(LBG, [("Point one. Every locally advanced cancer gets multimodality therapy, not surgery alone.", "*Multimodality* for all"),
                    ("One exception. For c T two N zero, surgery alone may be considered, if the tumour is well differentiated, under two centimetres, and well staged.", "cT2 N0: surgery *may* be enough"),
                    ("That call belongs to the tumour board.", "Decide in the *tumour board*")], s_rec1, hold=.4),
 motion.Scene(LBG, [("Point two. Adenocarcinoma: chemoradiation before surgery, or perioperative chemotherapy.", "Adeno: *CRT* or *chemo*"),
                    ("Bulky tumours that extend upward favour chemoradiation.", "Bulky: *chemoradiation*"),
                    ("Smaller tumours at the junction favour perioperative chemotherapy.", "Junction: *perioperative chemo*"),
                    ("For a transhiatal resection, the panel prefers chemoradiation. And FLOT is the chemotherapy regimen of choice.", "Regimen: *FLOT*")], s_rec2, hold=.4),
 motion.Scene(LBG, [("Point three. Squamous cell carcinoma: chemoradiation, then surgery, or chemoradiation without surgery. Both are strong recommendations.", "Squamous: *two* strong options"),
                    ("After a complete response, surveillance with salvage surgery may be considered, where salvage oesophagectomy is practised.", "Complete response: *watch*"),
                    ("For cervical oesophageal cancer, definitive chemoradiation.", "Cervical: *definitive CRT*"),
                    ("Whether to operate is a shared decision, weighing age, other illnesses and the patient's wishes.", "Surgery: a *shared* decision")], s_rec3, hold=.4),
 motion.Scene(LBG, [("The twenty twenty-one update. After chemoradiation and surgery, if tumour is left, and the patient is E C O G zero or one,", "Tumour *left* after surgery"),
                    ("nivolumab should be offered.", "Offer *nivolumab*"),
                    ("Moderate evidence, strong recommendation, from CheckMate five seven seven.", "From *CheckMate 577*")], s_nivo, hold=.4),
 motion.Scene(DBG, [("Take-home. Multimodality for all. Adenocarcinoma: chemoradiation or FLOT. Squamous: chemoradiation, with or without surgery.", "Histology *decides*"),
                    ("Tumour left after chemoradiation: nivolumab. Tomorrow: two drugs, three drugs, or chemoradiation, before surgery for squamous cancer. J C O G eleven oh nine.", "Tomorrow: *JCOG1109*")], s_take, dark=True),
]
M.STATE["scenes"] = SCENES; M.STATE["pill"] = "OESOPHAGUS 3"
ARGS = dict(organ="Oesophagus", label="Landmark Trials · Guidelines", footer_l="ASCO Locally Advanced Esophageal 2020/2021", accent=HL, accent_ink=INK)
if __name__ == "__main__":
    st = [0.35, 0.97] if "stills" in sys.argv else None
    out = motion.render(SCENES, "/home/claude/day51/Day51_ASCO_Guideline_Reel.mp4", "/home/claude/day51/w_asco", stills=st, **ARGS)
    if st is None:
        motion.cover(SCENES, 1, "/home/claude/day51/ASCO_cover.jpg", ARGS["organ"], ARGS["label"], ARGS["footer_l"])
    print(out)
