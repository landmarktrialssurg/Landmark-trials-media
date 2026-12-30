"""Day 53 · NICE NG83 Oesophago-gastric cancer: assessment and management in adults (published 24 Jan 2018; last updated 4 Jul 2023;
reviewed 3 Nov 2026). June 2025 exceptional surveillance after ESOPEC/Neo-AEGIS: rec 1.4.7 not changed."""
import os, sys, math
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/day49"); sys.path.insert(0, "/home/claude/day51")
import motion2 as M
from motion2 import *
import motion, anat
from cross import (eso_img, paste_scaled, GEO, chip, hbar, heading, LBG, DBG)
from asco import node, arrow
from PIL import Image, ImageDraw

def s_open(d, t, sc, bg):
    d.text((80, 300), "After ESOPEC, NICE says", font=sans(34, "Bold"), fill=mix(bg, FG, ease(t / .4)))
    popcard(d, [80, 360, W - 80, 560], on=True)
    d.text((W / 2, 425), "Chemo or CRT:", font=serif(66), fill=INK, anchor="mm")
    d.text((W / 2, 500), "offer a choice", font=serif(66), fill=INK, anchor="mm")
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0:
        txt = "Sounds new?"; d.text((80, 640), txt, font=serif(70), fill=mix(bg, FG, k1))
        w = d.textlength(txt, font=serif(70))
        d.line([80, 725, 80 + w * ease((t - sc.beat_t[1][0] - .3) / .5), 725], fill=HL, width=8)
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        d.text((80, 800), "Same advice since 2018.", font=ital(48), fill=mix(bg, TERRA, k2))
        d.text((80, 865), "Checked again in June 2025.", font=ital(48), fill=mix(bg, TERRA, k2))
        x = chip(d, 80, 980, "NICE NG83", bg, on=True, k=M.at(sc, 2, .45, .4, t)); chip(d, x, 980, "Not changed", bg, k=M.at(sc, 2, .45, .6, t))

def s_card(d, t, sc, bg):
    k = eback(ease(t / .5))
    popcard(d, [100, 350, W - 100, 770], on=True)
    d.text((W / 2, 450), "NICE NG83", font=serif(int(110 * (.92 + .08 * k))), fill=INK, anchor="mm")
    d.text((W / 2, 570), "Oesophago-gastric cancer:", font=sans(40, "Bold"), fill=INK, anchor="mm")
    d.text((W / 2, 625), "assessment and management in adults", font=sans(34, "Bold"), fill=INK, anchor="mm")
    d.text((W / 2, 705), "Published 2018 · last updated 2023", font=sans(28, "Medium"), fill=INK, anchor="mm")
    x = 100
    for i, c in enumerate(["Oesophagus", "Junction", "Stomach"]):
        x = chip(d, x, 830, c, bg, k=ease((t - .6 - i * .25) / .4))
    chip(d, 100, 920, "Reviewed again November 2026", bg, k=ease((t - 1.4) / .4))

def s_team(d, t, sc, bg):
    heading(d, t, "1 · Who treats", "Specialist teams")
    rows = [(0, "Specialist oesophago-gastric MDT", "for localised, non-metastatic disease"), (1, "Curative resections", "in a specialist unit, by specialist surgeons")]
    for i, (b, a, sub) in enumerate(rows):
        k = M.at(sc, b, .45, .2, t)
        if k <= 0: continue
        y = 460 + i * 230; popcard(d, [80, y + 10 * (1 - k), W - 80, y + 190 + 10 * (1 - k)], on=(i == 1))
        d.text((120, y + 50), a, font=sans(38, "Bold"), fill=INK); d.text((120, y + 115), sub, font=sans(30, "Medium"), fill=INK)
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        d.text((80, 960), "Staging", font=serif(52), fill=mix(bg, FG, k2))
        x = chip(d, 80, 1040, "PET-CT if radical treatment planned", bg, on=True, k=k2, f=sans(27, "Bold"))
        chip(d, 80, 1120, "No EUS just to tell T2 from T3", bg, k=M.at(sc, 2, .45, .3, t), f=sans(27, "Bold"))

def s_adeno(d, t, sc, bg):
    heading(d, t, "2 · Adenocarcinoma", "Oesophagus and junction")
    node(d, (340, 440, 740, 540), "Resectable", None, bg, M.at(sc, 0, .45, .2, t), on=True)
    arrow(d, 480, 545, 280, 640, M.at(sc, 0, .5, .6, t)); arrow(d, 600, 545, 800, 640, M.at(sc, 0, .5, .8, t))
    node(d, (80, 650, 500, 770), "Chemotherapy", "before, or before and after", bg, M.at(sc, 0, .45, 1.0, t))
    node(d, (580, 650, 1000, 770), "Chemoradiation", "before surgery", bg, M.at(sc, 0, .45, 1.2, t))
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0:
        popcard(d, [80, 830, W - 80, 1000], on=False)
        d.text((120, 870), "June 2025 surveillance", font=sans(34, "Bold"), fill=INK)
        d.text((120, 925), "New trials reviewed: no change", font=sans(30, "Medium"), fill=INK)
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0: chip(d, 80, 1060, "Discuss the options; encourage trials", bg, on=True, k=k2, f=sans(28, "Bold"))

def s_scc(d, t, sc, bg):
    heading(d, t, "3 · Squamous and stomach")
    node(d, (80, 440, 1000, 540), "Squamous, resectable", None, bg, M.at(sc, 0, .45, .2, t), on=True)
    node(d, (80, 580, 520, 690), "Radical CRT", "no surgery", bg, M.at(sc, 0, .45, .6, t))
    node(d, (560, 580, 1000, 690), "CRT, then surgery", None, bg, M.at(sc, 0, .45, .8, t))
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0: chip(d, 80, 740, "T1b N0 squamous: definitive CRT or surgery", bg, k=k1, f=sans(28, "Bold"))
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        node(d, (80, 850, 1000, 960), "Stomach: chemotherapy before and after surgery", None, bg, k2)
        chip(d, 80, 1010, "No chemo before? Consider it after", bg, k=M.at(sc, 2, .45, .4, t), f=sans(28, "Bold"))

def s_surg(d, t, sc, bg):
    heading(d, t, "4 · The operation", "and after it")
    items = [(0, "Open, minimally invasive or hybrid", "oesophagectomy: consider any"), (1, "Two-field lymphadenectomy", "for oesophagectomy · D2 for gastrectomy"),
             (2, "Feed straight away", "enteral or parenteral, after radical surgery")]
    for i, (b, a, sub) in enumerate(items):
        k = M.at(sc, b, .45, .2, t)
        if k <= 0: continue
        y = 450 + i * 210; popcard(d, [80, y + 10 * (1 - k), W - 80, y + 170 + 10 * (1 - k)], on=(i == 1))
        d.text((120, y + 45), a, font=sans(36, "Bold"), fill=INK); d.text((120, y + 105), sub, font=sans(28, "Medium"), fill=INK)

def s_pall(d, t, sc, bg):
    heading(d, t, "5 · Palliation", "Dysphagia, not for cure")
    im = d._image
    sc_a = .62; ox, oy = -10, 430
    paste_scaled(im, eso_img(), ox, oy, sc_a); d = ImageDraw.Draw(im)
    k0 = M.at(sc, 0, .6, .2, t)
    if k0 > 0:
        x, y = GEO(30); x = ox + x * sc_a; y = oy + y * sc_a
        h = 120 * ease(k0)
        d.rounded_rectangle([x - 16, y - h / 2, x + 16, y + h / 2], 8, outline=(80, 90, 104), width=5)
        for j in range(int(h // 14)): d.line([x - 16, y - h / 2 + j * 14, x + 16, y - h / 2 + j * 14 + 14], fill=(80, 90, 104), width=2)
    k0b = M.at(sc, 0, .45, .5, t)
    if k0b > 0:
        popcard(d, [520, 450, W - 80, 610], on=True)
        d.text((550, 490), "Stent", font=sans(36, "Bold"), fill=INK); d.text((550, 545), "for immediate relief", font=sans(30, "Medium"), fill=INK)
    k1 = M.at(sc, 1, .45, 0, t)
    if k1 > 0:
        popcard(d, [520, 650, W - 80, 810], on=False)
        d.text((550, 690), "2023: no routine", font=sans(34, "Bold"), fill=INK); d.text((550, 745), "radiotherapy after stent", font=sans(30, "Medium"), fill=INK)
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        popcard(d, [520, 850, W - 80, 1010], on=False)
        d.text((550, 890), "Unless bleeding", font=sans(34, "Bold"), fill=INK); d.text((550, 945), "then consider it", font=sans(30, "Medium"), fill=INK)
    d.text((W / 2, 1185), "Schematic, not to scale", font=sans(22, "Medium"), fill=mix(bg, FG, .55), anchor="mm")

def s_take(d, t, sc, bg):
    d.text((W / 2, 360), "Take-home", font=serif(90), fill=mix(bg, CREAM, ease(t / .4)), anchor="mm")
    items = [("Adenocarcinoma", "chemo or CRT: offer a choice"), ("Squamous", "radical CRT, or CRT then surgery"),
             ("Specialist teams", "MDT review · specialist surgeons"), ("Two-field", "lymphadenectomy for oesophagectomy")]
    for i, (a, b) in enumerate(items):
        k = ease((t - .4 - i * .5) / .45); y = 470 + i * 160
        card(d, (100, y, W - 100, y + 130), bg, (58, 70, 88), k)
        if k > 0:
            d.ellipse([140, y + 53, 164, y + 77], fill=HL)
            d.text((190, y + 44), a, font=sans(40, "Bold"), fill=mix(bg, CREAM, k), anchor="lm")
            d.text((190, y + 92), b, font=sans(28, "Medium"), fill=mix(bg, (190, 205, 220), k), anchor="lm")

SCENES = [
 motion.Scene(LBG, [("After ESOPEC, the NICE guideline still says: for oesophageal adenocarcinoma, offer a choice between chemotherapy and chemoradiation.", "Offer a *choice*"),
                    ("Sounds new?", "Sounds *new?*"),
                    ("It has said this since twenty eighteen. In June twenty twenty-five, NICE looked again, and kept it.", "Since *2018* · kept in 2025")], s_open, hold=.3),
 motion.Scene(LBG, [("NICE guideline N G eighty-three: oesophago-gastric cancer, assessment and management in adults.", "*NICE NG83*"),
                    ("Published in twenty eighteen, last updated in twenty twenty-three, and reviewed again in November twenty twenty-six.", "Updated *2023*")], s_card, hold=.4),
 motion.Scene(LBG, [("Point one. Localised disease is reviewed by a specialist oesophago-gastric team.", "Specialist *MDT*"),
                    ("Curative resections are done in specialist units, by specialist surgeons.", "Specialist *surgeons*"),
                    ("Staging: PET C T before radical treatment. And no endoscopic ultrasound just to tell T two from T three.", "*PET-CT* · not EUS for T2 vs T3")], s_team, hold=.4),
 motion.Scene(LBG, [("Point two. Resectable adenocarcinoma of the oesophagus or junction: offer a choice. Chemotherapy before, or before and after, surgery. Or chemoradiation before surgery.", "Chemo *or* CRT"),
                    ("In June twenty twenty-five, NICE reviewed the new trials, and did not change this.", "2025: *no change*"),
                    ("Discuss the options, and encourage trials.", "Discuss · *trials*")], s_adeno, hold=.4),
 motion.Scene(LBG, [("Point three. Resectable squamous cancer: radical chemoradiation, or chemoradiation then surgery.", "Squamous: *two* paths"),
                    ("For T one B N zero squamous cancer: definitive chemoradiation or surgery.", "T1b N0: CRT *or* surgery"),
                    ("Stomach cancer: chemotherapy before and after surgery.", "Stomach: *perioperative* chemo")], s_scc, hold=.4),
 motion.Scene(LBG, [("Point four. Open, minimally invasive or hybrid oesophagectomy: any can be considered.", "Open · MIE · *hybrid*"),
                    ("Consider two-field lymphadenectomy for oesophagectomy, and D two for gastrectomy.", "*Two-field* · D2"),
                    ("And start enteral or parenteral feeding straight after surgery.", "Feed *straight away*")], s_surg, hold=.4),
 motion.Scene(LBG, [("Point five. For dysphagia without curative intent, a stent gives immediate relief.", "*Stent* for dysphagia"),
                    ("Since twenty twenty-three: do not routinely give radiotherapy after the stent.", "No *routine* radiotherapy"),
                    ("Consider it only if there is bleeding.", "Unless *bleeding*")], s_pall, hold=.4),
 motion.Scene(DBG, [("Take-home. Adenocarcinoma: offer chemotherapy or chemoradiation. Squamous: radical chemoradiation, or chemoradiation then surgery. Specialist teams, and two-field dissection.", "Offer a *choice*"),
                    ("Tomorrow: another head-to-head, from Ireland. Neo-AEGIS.", "Tomorrow: *Neo-AEGIS*")], s_take, dark=True),
]
M.STATE["scenes"] = SCENES; M.STATE["pill"] = "OESOPHAGUS 5"
ARGS = dict(organ="Oesophagus", label="Landmark Trials · Guidelines", footer_l="NICE NG83 · 2018, updated 2023", accent=HL, accent_ink=INK)
if __name__ == "__main__":
    st = [0.35, 0.97] if "stills" in sys.argv else None
    out = motion.render(SCENES, "/home/claude/day53/Day53_NICE_NG83_Reel.mp4", "/home/claude/day53/w_nice", stills=st, **ARGS)
    if st is None:
        motion.cover(SCENES, 1, "/home/claude/day53/NICE_cover.jpg", ARGS["organ"], ARGS["label"], ARGS["footer_l"])
    print(out)
