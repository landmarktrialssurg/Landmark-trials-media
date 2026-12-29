"""Day 52 · Japanese Classification of Esophageal Cancer, 12th edition (Japan Esophageal Society 2022; English Parts I-II,
Esophagus 2024;21:179-215 and Part II). Source: PMC11199297 (Part I General principles + N/M definitions)."""
import os, sys, math
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/day49")
import motion2 as M
from motion2 import *
import motion, anat
from cross import (WALL, SPANS, SP, GEO, eso_img, paste_scaled, chip, hbar, heading, LBG, DBG)
from PIL import Image, ImageDraw

def s_open(d, t, sc, bg):
    d.text((80, 300), "The Japan Esophageal Society now", font=sans(34, "Bold"), fill=mix(bg, FG, ease(t / .4)))
    popcard(d, [80, 360, W - 80, 560], on=True)
    d.text((W / 2, 425), "Counts lymph nodes,", font=serif(66), fill=INK, anchor="mm")
    d.text((W / 2, 500), "not stations", font=serif(66), fill=INK, anchor="mm")
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0:
        txt = "Sounds new?"; d.text((80, 640), txt, font=serif(70), fill=mix(bg, FG, k1))
        w = d.textlength(txt, font=serif(70))
        d.line([80, 725, 80 + w * ease((t - sc.beat_t[1][0] - .3) / .5), 725], fill=HL, width=8)
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        d.text((80, 800), "TNM has counted for years.", font=ital(48), fill=mix(bg, TERRA, k2))
        d.text((80, 865), "Japan joined in 2022.", font=ital(48), fill=mix(bg, TERRA, k2))
        chip(d, 80, 980, "12th edition", bg, on=True, k=M.at(sc, 2, .45, .4, t))

def s_card(d, t, sc, bg):
    k = eback(ease(t / .5))
    popcard(d, [100, 350, W - 100, 770], on=True)
    d.text((W / 2, 440), "Japanese Classification", font=serif(int(64 * (.92 + .08 * k))), fill=INK, anchor="mm")
    d.text((W / 2, 520), "of Esophageal Cancer", font=serif(int(64 * (.92 + .08 * k))), fill=INK, anchor="mm")
    d.text((W / 2, 620), "12th edition", font=sans(44, "Bold"), fill=INK, anchor="mm")
    d.text((W / 2, 700), "Japan Esophageal Society · 2022", font=sans(30, "Medium"), fill=INK, anchor="mm")
    x = 100
    for i, c in enumerate(["English: Esophagus 2024", "Parts I and II"]):
        x = chip(d, x, 830, c, bg, k=ease((t - .6 - i * .25) / .4))
    chip(d, 100, 920, "7 years after the 11th edition", bg, k=ease((t - 1.2) / .4))

def s_n(d, t, sc, bg):
    heading(d, t, "1 · N by number", "As in TNM")
    rows = [("N0", 0, "No regional nodes"), ("N1", 2, "1–2 nodes"), ("N2", 6, "3–6 nodes"), ("N3", 7, "7 or more")]
    for i, (nm, n, lab) in enumerate(rows):
        k = M.at(sc, min(i, len(sc.beat_t) - 1) if i < 2 else 1, .45, (i - 1) * .5 if i >= 2 else 0, t); y = 460 + i * 160
        if k <= 0: continue
        on = nm == "N3"
        popcard(d, [80, y, 260, y + 120], on=on)
        d.text((170, y + 60), nm, font=serif(60), fill=INK, anchor="mm")
        for j in range(n):
            kj = ease((k * 1.6) - j * .12)
            if kj <= 0: continue
            x = 320 + j * 62; r = 22 * kj
            d.ellipse([x - r, y + 60 - r, x + r, y + 60 + r], fill=TERRA if n else SAGE)
        if nm == "N3": d.text((320 + 7 * 62 - 10, y + 60), "+", font=sans(50, "Bold"), fill=FG, anchor="lm")
        d.text((W - 80, y + 60), lab, font=sans(32, "Bold"), fill=mix(bg, FG, k), anchor="rm")
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0: chip(d, 80, 1120, "Station groups by tumour site: dropped", bg, k=k2, f=sans(28, "Bold"))

def s_m(d, t, sc, bg):
    im = d._image
    heading(d, t, "2 · Neck nodes move to M1a", "Distant, but still worth dissecting")
    sc_a = .62; ox, oy = 0, 430
    paste_scaled(im, eso_img(), ox, oy, sc_a)
    d = ImageDraw.Draw(im)
    k = M.at(sc, 0, .6, .3, t)
    for (x, y) in [(150, 470), (330, 470), (130, 520), (350, 525)]:
        r = 16 * eback(k) if k > 0 else 0
        if r > 0: d.ellipse([x - r, y - r, x + r, y + r], fill=mix(TERRA, HL, M.at(sc, 1, .5, 0, t)), outline=INK, width=3)
    kk = M.at(sc, 0, .45, .5, t)
    if kk > 0:
        d.line([370, 495, 520, 495], fill=FG, width=3)
        popcard(d, [530, 440, W - 80, 560], on=M.at(sc, 1, .3, 0, t) > .5)
        d.text((560, 470), "Supraclavicular", font=sans(32, "Bold"), fill=INK)
        d.text((560, 512), "now M1a", font=serif(40), fill=INK)
    k2 = M.at(sc, 1, .45, .4, t)
    if k2 > 0:
        d.text((530, 620), "M1a", font=serif(56), fill=mix(bg, FG, k2))
        d.text((530, 690), "Outside the region, but", font=sans(30, "Medium"), fill=mix(bg, FG, k2))
        d.text((530, 730), "dissection may help", font=sans(30, "Medium"), fill=mix(bg, FG, k2))
    k3 = M.at(sc, 2, .45, 0, t)
    if k3 > 0:
        d.text((530, 820), "M1b", font=serif(56), fill=mix(bg, FG, k3))
        d.text((530, 890), "Any other distant node,", font=sans(30, "Medium"), fill=mix(bg, FG, k3))
        d.text((530, 930), "or organ metastasis", font=sans(30, "Medium"), fill=mix(bg, FG, k3))
        chip(d, 80, 1080, "106pre, 106tbR, 112aoP: M1b", bg, k=k3, f=sans(28, "Bold"))
    d.text((W / 2, 1185), "Schematic, not to scale", font=sans(22, "Medium"), fill=mix(bg, FG, .55), anchor="mm")

def s_t1(d, t, sc, bg):
    im = d._image
    heading(d, t, "3 · Depth of early cancer", "Six levels before muscle")
    ox, oy = 120, 440; sm = SP["sm"]
    wall = WALL.crop((0, 0, 620, SP["mpc"][1] + 20)); im.paste(wall, (ox, oy), wall)
    d = ImageDraw.Draw(im)
    thirds = [(sm[0] + (sm[1] - sm[0]) * i / 3, sm[0] + (sm[1] - sm[0]) * (i + 1) / 3) for i in range(3)]
    levels = [("EP", SP["epi_sq"]), ("LPM", SP["lp"]), ("MM", SP["mm"]), ("SM1", thirds[0]), ("SM2", thirds[1]), ("SM3", thirds[2])]
    labys = []; last = -1e9
    for nm, (y0, y1) in levels:
        yy = max(oy + (y0 + y1) / 2, last + 40); labys.append(yy); last = yy
    for i, (nm, (y0, y1)) in enumerate(levels):
        k = M.at(sc, 0 if i < 3 else 1, .4, (i % 3) * .3, t)
        if k <= 0: continue
        ym = oy + (y0 + y1) / 2; yl = labys[i]
        d.line([ox + 630, oy + y0 + 2, ox + 630, oy + y1 - 2], fill=FG, width=4)
        d.line([ox + 630, ym, ox + 660, ym, ox + 690, yl, ox + 705, yl], fill=FG, width=3)
        d.text((ox + 715, yl), nm, font=sans(30, "Bold"), fill=mix(bg, FG, k), anchor="lm")
        if nm in ("SM1", "SM2", "SM3"):
            d.line([ox, oy + y0, ox + 620, oy + y0], fill=mix(bg, FG, k * .5), width=2)
    for i, (lab, (a, b)) in enumerate([("T1a", (SP["epi_sq"][0], SP["mm"][1])), ("T1b", (sm[0], sm[1]))]):
        k = M.at(sc, i, .4, .9, t)
        if k <= 0: continue
        d.line([ox - 20, oy + a + 4, ox - 20, oy + b - 4], fill=TERRA, width=6)
        d.text((ox - 34, oy + (a + b) / 2), lab, font=sans(30, "Bold"), fill=mix(bg, TERRA, k), anchor="rm")
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        chip(d, 80, 1000, "Endoscopic SCC specimen: SM1 = 200 µm or less", bg, on=True, k=k2, f=sans(28, "Bold"))
        chip(d, 80, 1085, "Adenocarcinoma: SM2 beyond 500 µm", bg, k=M.at(sc, 2, .45, .3, t), f=sans(28, "Bold"))
    d.text((W / 2, 1185), "Schematic H&E, not to scale", font=sans(22, "Medium"), fill=mix(bg, FG, .55), anchor="mm")

def s_stage(d, t, sc, bg):
    heading(d, t, "4 · Two stagings, not one", "Because therapy now comes first")
    k0 = M.at(sc, 0, .45, .2, t)
    for i, (nm, sub, on) in enumerate([("cStage", "before treatment", True), ("pStage", "after surgery", False)]):
        k = M.at(sc, 0, .45, .2 + .3 * i, t)
        if k <= 0: continue
        x0 = 80 + i * 480; popcard(d, [x0, 460 + 10 * (1 - k), x0 + 440, 620 + 10 * (1 - k)], on=on)
        d.text((x0 + 220, 520), nm, font=serif(60), fill=INK, anchor="mm"); d.text((x0 + 220, 585), sub, font=sans(28, "Medium"), fill=INK, anchor="mm")
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0:
        d.text((80, 700), "cT3 is split", font=sans(36, "Bold"), fill=mix(bg, FG, k1))
        x = chip(d, 80, 760, "cT3r · resectable", bg, k=k1, f=sans(30, "Bold"))
        chip(d, x, 760, "cT3br · borderline resectable", bg, on=True, k=M.at(sc, 1, .45, .3, t), f=sans(30, "Bold"))
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        d.text((80, 880), "cT4 subclasses: removed", font=sans(36, "Bold"), fill=mix(bg, FG, k2))
        d.text((80, 935), "for clinical staging", font=sans(30, "Medium"), fill=mix(bg, MUTED, k2))
    k3 = M.at(sc, 3, .45, 0, t)
    if k3 > 0: chip(d, 80, 1040, "CT size cut-offs for cN, PET as reference", bg, k=k3, f=sans(28, "Bold"))

def s_d(d, t, sc, bg):
    heading(d, t, "5 · Dissection levels", "For thoracic cancer")
    rows = [("D1", "less than D2", SAND, False), ("D2", "two-field: chest + abdomen", SAGE, False), ("D3", "D2 + neck: three-field", HL, True)]
    for i, (nm, sub, col, on) in enumerate(rows):
        k = M.at(sc, 0, .45, .2 + .35 * i, t); y = 460 + i * 150
        if k <= 0: continue
        w = 300 + i * 220
        if on and POP:
            d.rounded_rectangle([86, y + 6, 86 + w * ease(k), y + 116], 20, fill=INK)
            d.rounded_rectangle([80, y, 80 + w * ease(k), y + 110], 20, fill=HL, outline=INK, width=4); tc = INK
        else: d.rounded_rectangle([80, y, 80 + w * ease(k), y + 110], 20, fill=col); tc = INK if col == SAND else CREAM
        d.text((110, y + 55), nm, font=serif(52), fill=tc, anchor="lm")
        d.text((80 + w + 30, y + 55), sub, font=sans(30, "Bold"), fill=mix(bg, FG, k), anchor="lm") if w < 700 else d.text((220, y + 55), sub, font=sans(30, "Bold"), fill=tc, anchor="lm")
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0: chip(d, 80, 940, "Akiyama's three fields, in the rule book", bg, on=True, k=k1, f=sans(28, "Bold"))
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        chip(d, 80, 1030, "Junction cancer: joint criteria with JGCA", bg, k=k2, f=sans(28, "Bold"))
        chip(d, 80, 1110, "Updated response and recurrence criteria", bg, k=M.at(sc, 2, .45, .3, t), f=sans(28, "Bold"))

def s_take(d, t, sc, bg):
    d.text((W / 2, 360), "Take-home", font=serif(90), fill=mix(bg, CREAM, ease(t / .4)), anchor="mm")
    items = [("N by count", "1–2, 3–6, 7 or more"), ("Supraclavicular nodes", "now M1a, not regional"),
             ("cStage and pStage", "staged separately; cT3r vs cT3br"), ("D3 = three-field", "neck added to D2")]
    for i, (a, b) in enumerate(items):
        k = ease((t - .4 - i * .5) / .45); y = 470 + i * 160
        card(d, (100, y, W - 100, y + 130), bg, (58, 70, 88), k)
        if k > 0:
            d.ellipse([140, y + 53, 164, y + 77], fill=HL)
            d.text((190, y + 44), a, font=sans(40, "Bold"), fill=mix(bg, CREAM, k), anchor="lm")
            d.text((190, y + 92), b, font=sans(28, "Medium"), fill=mix(bg, (190, 205, 220), k), anchor="lm")

SCENES = [
 motion.Scene(LBG, [("The Japan Esophageal Society now counts lymph nodes, instead of grouping them by station.", "Count *nodes*, not stations"),
                    ("Sounds new?", "Sounds *new?*"),
                    ("T N M has counted nodes for years. Japan joined in its twelfth edition, in twenty twenty-two.", "Japan joined in *2022*")], s_open, hold=.3),
 motion.Scene(LBG, [("The Japanese Classification of Esophageal Cancer, twelfth edition. The English version appeared in the journal Esophagus in twenty twenty-four, in two parts.", "*12th edition* · JES"),
                    ("It came seven years after the eleventh edition.", "*7 years* after the 11th")], s_card, hold=.4),
 motion.Scene(LBG, [("Point one. N is now the number of positive regional nodes.", "N by *number*"),
                    ("N one: one or two. N two: three to six. N three: seven or more.", "*1–2*, *3–6*, *7+*"),
                    ("Grouping stations by tumour location is gone. Thoracic cancers share one set of regional nodes.", "Station groups: *gone*")], s_n, hold=.4),
 motion.Scene(LBG, [("Point two. Supraclavicular nodes are no longer regional.", "Supraclavicular: *not* regional"),
                    ("They are M one A: outside the region, but dissection may still help.", "Now *M1a*"),
                    ("M one B covers other distant nodes and organ metastases.", "*M1b*: everything else distant")], s_m, hold=.4),
 motion.Scene(LBG, [("Point three. Depth. T one A splits into epithelium, lamina propria and muscularis mucosae.", "T1a: *EP*, *LPM*, *MM*"),
                    ("T one B splits the submucosa into thirds: S M one, two and three.", "T1b: *SM1–3*"),
                    ("On an endoscopic specimen of squamous cancer, S M one means two hundred micrometres or less.", "SM1: *200 µm* or less")], s_t1, hold=.4),
 motion.Scene(LBG, [("Point four. Clinical and pathological stage are now separate tables, because treatment before surgery is standard.", "*cStage* and *pStage*"),
                    ("Clinical T three is split: resectable, and borderline resectable.", "*cT3r* vs *cT3br*"),
                    ("The T four subclasses were dropped from clinical staging.", "cT4 subclasses: *dropped*"),
                    ("And C T size cut-offs guide clinical N, with PET as reference.", "CT cut-offs for *cN*")], s_stage, hold=.4),
 motion.Scene(LBG, [("Point five. For thoracic cancer, D two is two-field dissection. D three adds the neck.", "*D3* = three-field"),
                    ("Akiyama's three fields, written into the rule book.", "*Akiyama's* fields"),
                    ("Junction cancer criteria were agreed with the Japanese Gastric Cancer Association.", "Junction: shared with *JGCA*")], s_d, hold=.4),
 motion.Scene(DBG, [("Take-home. Count the nodes. Supraclavicular is M one A. Stage before and after treatment separately. D three means three fields.", "*Count* the nodes"),
                    ("Tomorrow: FLOT against CROSS, for adenocarcinoma. E S O P E C.", "Tomorrow: *ESOPEC*")], s_take, dark=True),
]
M.STATE["scenes"] = SCENES; M.STATE["pill"] = "OESOPHAGUS 4"
ARGS = dict(organ="Oesophagus", label="Landmark Trials · Guidelines", footer_l="Japanese Classification, 12th ed · JES 2022", accent=HL, accent_ink=INK)
if __name__ == "__main__":
    st = [0.35, 0.97] if "stills" in sys.argv else None
    out = motion.render(SCENES, "/home/claude/day52/Day52_JES12_Classification_Reel.mp4", "/home/claude/day52/w_jes", stills=st, **ARGS)
    if st is None:
        motion.cover(SCENES, 1, "/home/claude/day52/JES12_cover.jpg", ARGS["organ"], ARGS["label"], ARGS["footer_l"])
    print(out)
