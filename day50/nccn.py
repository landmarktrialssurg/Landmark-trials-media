"""Day 50 · NCCN Esophageal and EGJ Cancers v4.2026 guideline Reel. New animation kit, Upper GI theme.
Verified: v4.2026 released 16 Sep 2026 (AJMC); JNCCN Insights v4.2026 (J Natl Compr Canc Netw 2026;24(9)); v1.2026 (10 Dec 2025):
distress assessment, T1b depth quantified, FLOT category 1 preferred for EAC, MIE recommendation strengthened, biomarker testing standardised.
v4.2026: FLOT+durvalumab preferred, CPS>=1/TAP>=1%: cat 1 EGJ, 2A oesophageal; CPS<1 and diffuse type upgraded 2B->2A; footnote no OS
advantage in diffuse type (MATTERHORN); 4 zanidatamab regimens first-line HER2+; antidiarrhoeal prophylaxis with zanidatamab."""
import os, sys, math
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/day49")
import motion2 as M
from motion2 import *
import motion, anat
from cross import (eso_img, paste_scaled, GEO, tumour_box, WALL, SPANS, SP, wall_tumour, chip, hbar, heading, LBG, DBG, _od)
from PIL import Image, ImageDraw
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

def glands(d, cx, cy, t, bg, k):
    for i in range(6):
        a = i / 6 * 6.283 + .3; x = cx + 60 * math.cos(a); y = cy + 60 * math.sin(a); r = 30 * eback(clamp(k * 1.5 - i * .1))
        if r <= 0: continue
        d.ellipse([x - r, y - r, x + r, y + r], fill=mix(bg, (214, 150, 180), 1), outline=(130, 60, 100), width=3)
        d.ellipse([x - r * .45, y - r * .45, x + r * .45, y + r * .45], fill=mix(bg, (250, 235, 240), 1))

def s_open(d, t, sc, bg):
    d.text((80, 300), "Oesophageal adenocarcinoma: NCCN's preferred route", font=sans(32, "Bold"), fill=mix(bg, FG, ease(t / .4)))
    popcard(d, [80, 360, W - 80, 520], on=True)
    d.text((W / 2, 440), "Perioperative FLOT", font=serif(80), fill=INK, anchor="mm")
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0:
        txt = "not chemoradiation (CROSS)"; w = d.textlength(txt, font=ital(52))
        d.text((80, 580), txt, font=ital(52), fill=mix(bg, TERRA, k1))
        d.line([80, 612, 80 + w * ease((t - sc.beat_t[1][0] - .3) / .5), 612], fill=TERRA, width=5)
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        glands(d, 230, 820, t, bg, k2)
        d.text((380, 770), "Version 4.2026", font=sans(40, "Bold"), fill=mix(bg, FG, k2))
        d.text((380, 825), "the one your MDT uses now", font=sans(34, "Medium"), fill=mix(bg, MUTED, k2))
    k3 = M.at(sc, 3, .45, 0, t)
    if k3 > 0:
        x = chip(d, 80, 960, "Category 1", bg, on=True, k=k3); x = chip(d, x, 960, "after ESOPEC", bg, k=k3); chip(d, x, 960, "since v1.2026", bg, k=k3)

def s_card(d, t, sc, bg):
    k = eback(ease(t / .5))
    popcard(d, [100, 350, W - 100, 760], on=True)
    d.text((W / 2, 470), "NCCN", font=serif(int(140 * (.92 + .08 * k))), fill=INK, anchor="mm")
    d.text((W / 2, 580), "Esophageal and Esophagogastric", font=sans(38, "Bold"), fill=INK, anchor="mm")
    d.text((W / 2, 630), "Junction Cancers", font=sans(38, "Bold"), fill=INK, anchor="mm")
    d.text((W / 2, 700), "Version 4.2026 · released 16 September 2026", font=sans(28, "Medium"), fill=INK, anchor="mm")
    x = 100
    for i, c in enumerate(["Updated several times a year", "Categories 1, 2A, 2B"]):
        x = chip(d, x, 820, c, bg, k=ease((t - .6 - i * .25) / .4))

def s_split(d, t, sc, bg):
    im = d._image
    heading(d, t, "1 · Histology splits the path")
    sc_a = .55; ox, oy = 350, 420
    paste_scaled(im, eso_img(), ox, oy, sc_a)
    d = ImageDraw.Draw(im)
    k0 = M.at(sc, 0, .5, .2, t); k1 = M.at(sc, 1, .5, .2, t)
    if k0 > 0:
        x, y = tumour_box(d, ox, oy, 26, t, sc_a)
        hexcells(d, 170, 560, t - sc.beat_t[0][0], bg, FG)
        leader(d, (80, 690), (x - 30, y), "Squamous", k0, bg, FG, anchor="lm")
        popcard(d, [60, 760, 520, 960], on=False)
        d.text((290, 810), "Preoperative", font=sans(34, "Bold"), fill=INK, anchor="mm")
        d.text((290, 870), "chemoradiation", font=serif(46), fill=INK, anchor="mm")
        d.text((290, 925), "CROSS", font=sans(28, "Bold"), fill=INK, anchor="mm")
    if k1 > 0:
        x, y = tumour_box(d, ox, oy, 39, t + 1, sc_a)
        glands(d, 900, 560, t, bg, k1)
        leader(d, (1000, 690), (x + 30, y), "Adeno", k1, bg, FG, anchor="rm")
        popcard(d, [560, 760, 1020, 960], on=True)
        d.text((790, 810), "Perioperative", font=sans(34, "Bold"), fill=INK, anchor="mm")
        d.text((790, 870), "FLOT", font=serif(56), fill=INK, anchor="mm")
        d.text((790, 925), "Category 1, preferred", font=sans(28, "Bold"), fill=INK, anchor="mm")
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0: d.text((W / 2, 1020), "Squamous cell carcinoma: chemoradiation remains the standard before surgery", font=sans(26, "Medium"), fill=mix(bg, MUTED, k2), anchor="mm")
    d.text((W / 2, 1185), "Schematic, not to scale", font=sans(22, "Medium"), fill=mix(bg, FG, .55), anchor="mm")

def s_durva(d, t, sc, bg):
    heading(d, t, "2 · PD-L1 adds durvalumab", "FLOT + durvalumab: preferred")
    rows = [("PD-L1 CPS 1+ or TAP 1%+", [("Junction", "Category 1", True), ("Oesophagus", "Category 2A", False)], 0),
            ("CPS below 1 · diffuse type", [("Upgraded", "2B to 2A", False)], 1)]
    y = 470
    for lab, cells, b in rows:
        k = M.at(sc, b, .5, .2, t)
        if k <= 0: y += 280; continue
        d.text((80, y), lab, font=sans(36, "Bold"), fill=mix(bg, FG, k))
        x = 80
        for a, c, on in cells:
            popcard(d, [x, y + 60, x + 440, y + 220], on=on)
            d.text((x + 30, y + 105), a, font=sans(32, "Bold"), fill=INK, anchor="lm"); d.text((x + 30, y + 170), c, font=serif(46), fill=INK, anchor="lm"); x += 480
        y += 280
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0: chip(d, 80, 1060, "Footnote: diffuse type, no OS gain in MATTERHORN", bg, k=k2, f=sans(28, "Bold"))

def s_nivo(d, t, sc, bg):
    im = d._image
    heading(d, t, "3 · Tumour left after CROSS?")
    depth = SP["mpc"][1] + 10
    _x = wall_tumour(depth, 200, fib=.55).crop((0, 0, 620, 440)); im.paste(_x, (230, 400), _x)
    d = ImageDraw.Draw(im)
    k = M.at(sc, 0, .5, .3, t)
    if k > 0:
        popcard(d, [80, 880, W - 80, 1040], on=True)
        d.text((120, 925), "Adjuvant nivolumab for 1 year", font=serif(48), fill=INK, anchor="lm")
        d.text((120, 995), "after CRT + R0 resection with residual disease", font=sans(30, "Bold"), fill=INK, anchor="lm")
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0:
        x = chip(d, 80, 1080, "Category 1", bg, k=k1); chip(d, x, 1080, "CheckMate 577", bg, k=k1)
    d.text((W / 2, 1185), "Schematic H&E, not to scale", font=sans(22, "Medium"), fill=mix(bg, FG, .55), anchor="mm")

def s_t1b(d, t, sc, bg):
    im = d._image
    heading(d, t, "4 · Early cancer: depth")
    k = M.at(sc, 1, 1.2, .2, t)
    depth = 30 + (SP["mm"][1] - 30) * ease(t / 1.5) if k <= 0 else SP["mm"][1] + (SP["sm"][1] - 40 - SP["mm"][1]) * ease(k)
    _x = wall_tumour(depth, 220).crop((0, 0, 620, 440)); im.paste(_x, (300, 400), _x)
    d = ImageDraw.Draw(im)
    for i, (nm, key, y0, y1) in enumerate(SPANS[:5]):
        lab = {"epi_sq": "EP", "lp": "LP", "mm": "MM", "sm": "SM", "mpc": "MP"}[key]
        leader(d, (280, 400 + (y0 + y1) / 2), (305, 400 + (y0 + y1) / 2), lab, ease((t - .3 - i * .1) / .4), bg, FG, f=sans(23, "Bold"), anchor="rm")
    ks = M.at(sc, 1, .5, 0, t)
    if ks > 0:   # submucosa in thirds
        y0, y1 = SP["sm"]
        for j in range(1, 3):
            yy = 400 + y0 + (y1 - y0) * j / 3; d.line([300, yy, 920, yy], fill=mix(bg, INK, ks), width=2)
        for j, lab in enumerate(["sm1", "sm2", "sm3"]):
            d.text((935, 400 + y0 + (y1 - y0) * (j + .5) / 3), lab, font=sans(24, "Bold"), fill=mix(bg, FG, ks), anchor="lm")
    k0 = M.at(sc, 0, .45, .2, t)
    if k0 > 0: chip(d, 80, 880, "T1a: endoscopic resection", bg, on=True, k=k0, f=sans(30, "Bold"))
    if ks > 0: chip(d, 80, 970, "T1b: depth of submucosal invasion now recorded", bg, k=ks, f=sans(28, "Bold"))
    d.text((W / 2, 1185), "Schematic H&E, not to scale", font=sans(22, "Medium"), fill=mix(bg, FG, .55), anchor="mm")

def s_surg(d, t, sc, bg):
    heading(d, t, "5 · Surgery and beyond")
    items = [(0, "Minimally invasive oesophagectomy", "recommendation strengthened"), (1, "Distress screening", "now part of the workflow"),
             (2, "Biomarkers standardised", "HER2, PD-L1, MSI/MMR"), (2, "New: zanidatamab", "first-line, HER2-positive adenocarcinoma")]
    for i, (b, a, s) in enumerate(items):
        k = M.at(sc, b, .45, (i % 2) * .5 if b == 2 else .2, t); y = 450 + i * 170
        if k <= 0: continue
        popcard(d, [80, y + 10 * (1 - k), W - 80, y + 140 + 10 * (1 - k)], on=(i == 0))
        d.text((120, y + 50), a, font=sans(38, "Bold"), fill=INK, anchor="lm"); d.text((120, y + 100), s, font=sans(30, "Medium"), fill=INK, anchor="lm")

def s_take(d, t, sc, bg):
    d.text((W / 2, 360), "Take-home", font=serif(90), fill=mix(bg, CREAM, ease(t / .4)), anchor="mm")
    items = [("Squamous", "chemoradiation, then surgery"), ("Adenocarcinoma", "perioperative FLOT, category 1"),
             ("PD-L1 positive", "FLOT plus durvalumab"), ("Tumour left after CRT", "one year of nivolumab")]
    for i, (a, b) in enumerate(items):
        k = ease((t - .4 - i * .5) / .45); y = 470 + i * 160
        card(d, (100, y, W - 100, y + 130), bg, (58, 70, 88), k)
        if k > 0:
            d.ellipse([140, y + 53, 164, y + 77], fill=HL)
            d.text((190, y + 44), a, font=sans(40, "Bold"), fill=mix(bg, CREAM, k), anchor="lm")
            d.text((190, y + 92), b, font=sans(28, "Medium"), fill=mix(bg, (190, 205, 220), k), anchor="lm")

SCENES = [
 motion.Scene(LBG, [("For oesophageal adenocarcinoma, the N C C N's preferred route is now perioperative FLOT.", "Adenocarcinoma: *FLOT*"),
                    ("Not the chemoradiation of CROSS.", "Not *chemoradiation*"),
                    ("This is version four, twenty twenty-six: the one your M D T uses now.", "Version *4.2026*"),
                    ("Category one, after the ESOPEC trial.", "*Category 1*")], s_open, hold=.3),
 motion.Scene(LBG, [("The N C C N guideline for cancers of the oesophagus and the oesophagogastric junction. Version four, released in September twenty twenty-six.", "*NCCN* · version 4.2026"),
                    ("It is updated several times a year, and grades every option: category one, two A, or two B.", "Categories *1 · 2A · 2B*")], s_card, hold=.4),
 motion.Scene(LBG, [("Point one. Histology splits the path. For squamous cell carcinoma: chemoradiation before surgery.", "Squamous: *chemoradiation*"),
                    ("For adenocarcinoma: perioperative FLOT, preferred, category one.", "Adeno: *FLOT*, category 1"),
                    ("For squamous cancer, chemoradiation remains the standard.", "Squamous: CROSS *stays*")], s_split, hold=.4),
 motion.Scene(LBG, [("Point two. P D L one adds durvalumab. FLOT plus durvalumab is preferred when C P S or T A P is one or more: category one at the junction, two A in the oesophagus.", "CPS 1+: *FLOT + durvalumab*"),
                    ("In version four, C P S below one and diffuse-type tumours moved up from two B to two A.", "Upgraded to *2A*"),
                    ("But a footnote warns: in diffuse-type tumours, MATTERHORN showed no overall survival gain.", "Diffuse: *no OS gain*")], s_durva, hold=.4),
 motion.Scene(LBG, [("Point three. If tumour is left after chemoradiation and an R zero resection: one year of adjuvant nivolumab.", "*Nivolumab* for residual disease"),
                    ("Category one, from CheckMate five seven seven, the trial you just saw.", "*Category 1* · CheckMate 577")], s_nivo, hold=.4),
 motion.Scene(LBG, [("Point four. Early cancer. T one A: endoscopic resection.", "T1a: *endoscopic* resection"),
                    ("For T one B, the guideline now asks for the depth of submucosal invasion to be measured.", "T1b: measure the *depth*")], s_t1b, hold=.4),
 motion.Scene(LBG, [("Point five. Minimally invasive oesophagectomy gets a stronger recommendation.", "*Minimally invasive* surgery"),
                    ("Screening for distress is now part of the pathway.", "Screen for *distress*"),
                    ("Biomarker testing is standardised: HER two, P D L one, and M S I. And zanidatamab is new for HER two positive advanced adenocarcinoma.", "HER2 · PD-L1 · *MSI*")], s_surg, hold=.4),
 motion.Scene(DBG, [("Take-home. Squamous: chemoradiation, then surgery. Adenocarcinoma: FLOT, with durvalumab if P D L one positive.", "Histology decides"),
                    ("Tumour left after chemoradiation: nivolumab. Tomorrow: chemoradiation in squamous cell cancer, NEOCRTEC five zero one zero.", "Tomorrow: *NEOCRTEC5010*")], s_take, dark=True),
]
M.STATE["scenes"] = SCENES; M.STATE["pill"] = "OESOPHAGUS 2"
ARGS = dict(organ="Oesophagus", label="Landmark Trials · Guidelines", footer_l="NCCN Esophageal & EGJ v4.2026", accent=HL, accent_ink=INK)
if __name__ == "__main__":
    st = [0.35, 0.97] if "stills" in sys.argv else None
    out = motion.render(SCENES, "/home/claude/day50/Day50_NCCN_Guideline_Reel.mp4", "/home/claude/day50/w_nccn", stills=st, **ARGS)
    if st is None:
        motion.cover(SCENES, 1, "/home/claude/day50/NCCN_cover.jpg", ARGS["organ"], ARGS["label"], ARGS["footer_l"])
    print(out)
