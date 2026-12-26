"""Day 49 · JES 2022 oesophageal cancer practice guidelines Reel (Esophagus 2023). New animation kit, Upper GI theme."""
import os, sys, math
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/day49")
import motion2 as M
from motion2 import *
import motion, anat
from cross import (eso_img, paste_scaled, GEO, tumour_box, WALL, SPANS, SP, wall_tumour, chip, hbar, heading, LBG, DBG, _od)
from PIL import Image, ImageDraw

GREEN = (62, 128, 88)

def rec_card(d, box, bg, k, text, strength, ev, cons, on=False, f=None):
    """Recommendation card: statement + strength / evidence / consensus chips."""
    if k <= 0: return
    x0, y0, x1, y1 = box; yy = y0 + 16 * (1 - ease(k))
    popcard(d, [x0, yy, x1, y1 - (y0 - yy)], on=on)
    f = f or sans(36, "Bold"); ty = yy + 30
    for l in wrap(d, text, f, x1 - x0 - 70): d.text((x0 + 36, ty), l, font=f, fill=INK); ty += f.size + 12
    cx = x0 + 36
    for lab, val in (("Strength", strength), ("Evidence", ev), ("Agreement", cons)):
        s = f"{lab}: {val}"; w = d.textlength(s, font=sans(26, "Bold")) + 34
        d.rounded_rectangle([cx, y1 - (y0 - yy) - 66, cx + w, y1 - (y0 - yy) - 22], 22, fill=CARD if on else SAND, outline=INK, width=2)
        d.text((cx + w / 2, y1 - (y0 - yy) - 44), s, font=sans(26, "Bold"), fill=INK, anchor="mm"); cx += w + 12

# ---------------- scenes
def s_open(d, t, sc, bg):
    im = d._image
    k0 = ease(t / 0.4)
    d.text((80, 300), "Before oesophagectomy, Japan's default is", font=sans(36, "Bold"), fill=mix(bg, FG, k0))
    popcard(d, [80, 360, W - 80, 520], on=True)
    d.text((W / 2, 440), "Chemotherapy: DCF", font=serif(80), fill=INK, anchor="mm")
    k1 = M.at(sc, 1, 0.45, 0, t)
    if k1 > 0:
        d.text((80, 580), "not chemoradiation (CROSS)", font=ital(52), fill=mix(bg, TERRA, k1))
        x0 = 80; w = d.textlength("not chemoradiation (CROSS)", font=ital(52))
        d.line([x0, 612, x0 + w * ease((t - sc.beat_t[1][0] - 0.3) / 0.5), 612], fill=TERRA, width=5)
    k2 = M.at(sc, 2, 0.45, 0, t)
    if k2 > 0:
        hexcells(d, 230, 800, t - sc.beat_t[2][0], bg, FG)
        d.text((420, 760), "Built mainly on", font=sans(34, "Medium"), fill=mix(bg, FG, k2))
        d.text((420, 810), "squamous cell carcinoma", font=sans(40, "Bold"), fill=mix(bg, FG, k2))
    k3 = M.at(sc, 3, 0.45, 0, t)
    if k3 > 0:
        x = chip(d, 80, 960, "Evidence A", bg, on=True, k=k3); x = chip(d, x, 960, "84% agreement", bg, k=k3); chip(d, x, 960, "Esophagus 2023", bg, k=k3)

def s_card(d, t, sc, bg):
    k = eback(ease(t / 0.5))
    popcard(d, [100, 350, W - 100, 760], on=True)
    d.text((W / 2, 460), "JES 2022", font=serif(int(130 * (0.92 + 0.08 * k))), fill=INK, anchor="mm")
    d.text((W / 2, 570), "Esophageal Cancer Practice", font=sans(38, "Bold"), fill=INK, anchor="mm")
    d.text((W / 2, 620), "Guidelines, Japan Esophageal Society", font=sans(38, "Bold"), fill=INK, anchor="mm")
    d.text((W / 2, 690), "Kitagawa et al. · Esophagus 2023; parts 1 and 2", font=sans(28, "Medium"), fill=INK, anchor="mm")
    x = 100
    for i, c in enumerate(["Clinical questions", "Votes on every one", "Open access"]):
        x = chip(d, x, 820, c, bg, k=ease((t - 0.6 - i * 0.25) / 0.4))

# early cancer: depth subclassification on the H&E wall
DEPTHS = [("EP", 30), ("LPM", SP["lp"][1] - 8), ("MM", SP["mm"][1] - 2), ("SM", SP["sm"][1] - 30)]
def s_early(d, t, sc, bg):
    im = d._image
    heading(d, t, "1 · Early cancer: how deep?")
    cur = 0
    for b in range(len(sc.beat_t)):
        if M.at(sc, b, 0.1, 0, t) > 0: cur = b
    stage = [0, 1, 3, 3][min(cur, 3)]
    prev = DEPTHS[max(0, stage - 1)][1]; tgt = DEPTHS[stage][1]
    kk = M.at(sc, cur, 1.0, 0.2, t)
    depth = prev + (tgt - prev) * kk if stage else 8 + (DEPTHS[0][1] - 8) * ease(t / 1.2)
    _x = wall_tumour(depth, 230); im.paste(_x, (300, 420), _x)
    d = ImageDraw.Draw(im)
    for i, (nm, key, y0, y1) in enumerate(SPANS[:5]):
        lab = {"epi_sq": "EP", "lp": "LPM", "mm": "MM", "sm": "SM", "mpc": "MP"}[key]
        leader(d, (280, 420 + (y0 + y1) / 2), (305, 420 + (y0 + y1) / 2), lab, ease((t - .3 - i * .1) / .4), bg, FG, f=sans(23, "Bold"), anchor="rm")
    # verdict panel on the right
    k1 = M.at(sc, 1, .45, .2, t)
    if k1 > 0:
        chip(d, 80, 905, "EP / LPM: endoscopic resection", bg, on=True, k=k1, f=sans(30, "Bold"))
    k2 = M.at(sc, 2, .45, .2, t)
    if k2 > 0:
        popcard(d, [80, 1000 - 10 * (1 - k2), W - 80, 1160 - 10 * (1 - k2)], on=False)
        d.text((110, 1045 - 10 * (1 - k2)), "pT1a-MM or pT1b-SM: add surgery or CRT", font=sans(32, "Bold"), fill=INK, anchor="lm")
    k3 = M.at(sc, 3, .45, .1, t)
    if k3 > 0:
        x = chip(d, 110, 1080, "Evidence C", bg, k=k3, f=sans(26, "Bold")); chip(d, x, 1080, "89.3% agreement", bg, k=k3, f=sans(26, "Bold"))
    d.text((W / 2, 1185), "Schematic H&E, not to scale · EP epithelium · LPM lamina propria · MM muscularis mucosae", font=sans(20, "Medium"), fill=mix(bg, FG, 0.55), anchor="mm")

def fork(d, t, sc, bg, k, x0, y0, items, root):
    """Root box with arrows to option boxes."""
    rw = 420; popcard(d, [W / 2 - rw / 2, y0, W / 2 + rw / 2, y0 + 100], on=False)
    d.text((W / 2, y0 + 50), root, font=sans(38, "Bold"), fill=INK, anchor="mm")
    n = len(items); bw = (W - 160 - (n - 1) * 40) / n
    for i, (lab, sub, ok, kb) in enumerate(items):
        bx = 80 + i * (bw + 40); by = y0 + 260
        if kb <= 0: continue
        sx, sy = W / 2, y0 + 100; ex, ey = bx + bw / 2, by
        d.line([sx, sy, sx + (ex - sx) * ease(kb), sy + (ey - sy) * ease(kb)], fill=FG, width=4)
        popcard(d, [bx, by, bx + bw, by + 250], on=ok)
        para(d, bx + 26, by + 26, lab, sans(36, "Bold"), INK, bw - 110, 6)
        para(d, bx + 26, by + 150, sub, sans(26, "Medium"), INK, bw - 52, 4)
        verdict(d, bx + bw - 48, by + 50, ok, M.at(sc, i + 1, .5, .6, t), bg if not ok else HL)

def s_stage1(d, t, sc, bg):
    heading(d, t, "2 · cStage I (cT1bN0)")
    fork(d, t, sc, bg, 1, 0, 420, [("Oesophagectomy", "Weak recommendation", True, M.at(sc, 1, .5, 0, t)),
                                   ("Definitive CRT", "If the patient wants to keep the oesophagus; salvage if needed", True, M.at(sc, 2, .5, 0, t))], "cT1bN0M0")
    k = M.at(sc, 2, .45, 1.0, t)
    if k > 0: x = chip(d, 80, 1000, "Evidence C", bg, k=k); chip(d, x, 1000, "92.3% agreement", bg, k=k)

def s_stage23(d, t, sc, bg):
    heading(d, t, "3 · cStage II / III")
    rec_card(d, (80, 420, W - 80, 690), bg, M.at(sc, 0, .5, .2, t), "Primary surgery rather than definitive chemoradiation", "weak", "C", "100%", on=False)
    rec_card(d, (80, 740, W - 80, 1080), bg, M.at(sc, 1, .5, .2, t), "Before surgery: DCF (docetaxel, cisplatin, 5-FU)", "strong", "A", "84%", on=True, f=sans(40, "Bold"))
    k = M.at(sc, 2, .45, .2, t)
    if k > 0: d.text((80, 1110), "CF or CF with radiotherapy: options for some, e.g. older patients", font=sans(28, "Medium"), fill=mix(bg, MUTED, k))

def drug(d, cx, cy, lab, col, k, bg):
    if k <= 0: return
    s = eback(k); w, h = 150 * s, 66 * s
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], h / 2, fill=col, outline=INK, width=3)
    d.line([cx, cy - h / 2, cx, cy + h / 2], fill=INK, width=3)
    if k > .6: d.text((cx, cy + h / 2 + 30), lab, font=sans(28, "Bold"), fill=FG, anchor="mm")

def s_dcf(d, t, sc, bg):
    heading(d, t, "Why DCF?", "Three drugs beat two in JCOG1109")
    for i, (lab, col) in enumerate([("Docetaxel", HL), ("Cisplatin", CARD), ("5-FU", CARD)]):
        drug(d, 230 + i * 310, 520, lab, col, M.at(sc, 0, .5, i * .3, t), bg)
    k = M.at(sc, 1, .5, 0, t)
    if k > 0:
        rows = [("DCF", "3 drugs", True), ("CF + radiotherapy", "", False), ("CF", "2 drugs", False)]
        for j, (a, b, on) in enumerate(rows):
            kj = M.at(sc, 1, .45, j * .3, t); y = 680 + j * 120
            if kj <= 0: continue
            popcard(d, [80, y, W - 80, y + 96], on=on)
            d.text((120, y + 48), a, font=sans(38, "Bold"), fill=INK, anchor="lm")
            if b: d.text((W - 120, y + 48), b, font=sans(30, "Medium"), fill=INK, anchor="rm")
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0: d.text((80, 1060), "Squamous cell carcinoma, cStage II–III", font=ital(36), fill=mix(bg, SAGE, k2))

def s_nivo(d, t, sc, bg):
    heading(d, t, "4 · After surgery: nivolumab?", "Only when tumour is left (no pCR)")
    rows = [("After preoperative chemoradiation", "Recommend nivolumab", True, "strong · A · 81%"), ("After preoperative chemotherapy", "No evidence to recommend", False, "D · 92%")]
    for i, (a, b, ok, ch) in enumerate(rows):
        k = M.at(sc, i, .5, .2, t); y = 470 + i * 310
        if k <= 0: continue
        popcard(d, [80, y, W - 80, y + 260], on=ok)
        d.text((120, y + 60), a, font=sans(36, "Bold"), fill=INK, anchor="lm")
        d.text((120, y + 130), b, font=serif(50), fill=INK, anchor="lm")
        d.text((120, y + 205), ch, font=sans(28, "Bold"), fill=INK, anchor="lm")
        verdict(d, W - 140, y + 70, ok, M.at(sc, i, .5, 1.0, t), HL if ok else CARD, r=40)
    k2 = M.at(sc, 2, .45, .1, t)
    if k2 > 0: d.text((80, 1110), "Any histology, any PD-L1 · the CheckMate 577 setting", font=sans(28, "Medium"), fill=mix(bg, MUTED, k2))

def s_dcrt(d, t, sc, bg):
    heading(d, t, "5 · After definitive CRT")
    k0 = M.at(sc, 0, .5, .2, t)
    rec_card(d, (80, 420, W - 80, 640), bg, k0, "Salvage surgery for residual or recurrent disease", "weak", "C", "96.4%")
    # surveillance timeline
    k1 = M.at(sc, 1, .4, 0, t)
    if k1 > 0:
        d.text((80, 700), "Endoscopy after complete response", font=sans(34, "Bold"), fill=mix(bg, FG, k1))
        x0, x1, y = 100, W - 100, 860
        d.line([x0, y, x0 + (x1 - x0) * ease(k1), y], fill=FG, width=5)
        marks = [(0.0, "CR"), (0.08, "1 mo"), (0.45, "every 2–3 mo"), (0.62, "1 yr"), (0.95, "every 4–6 mo")]
        for j, (f, lab) in enumerate(marks):
            kj = M.at(sc, 1, .3, .3 + j * .35, t)
            if kj <= 0: continue
            x = x0 + (x1 - x0) * f; r = 12 * eback(kj)
            if lab.startswith("every"):
                d.text((x, y - 50), lab, font=sans(26, "Bold"), fill=mix(bg, FG, kj), anchor="mm")
                for q in range(4):
                    xx = x - 120 + q * 70 if f < .9 else x - 230 + q * 60
                    d.ellipse([xx - 7, y - 7, xx + 7, y + 7], fill=TERRA)
            else:
                d.ellipse([x - r, y - r, x + r, y + r], fill=FG)
                d.text((x, y + 44), lab, font=sans(26, "Bold"), fill=mix(bg, FG, kj), anchor="mm")
    k2 = M.at(sc, 2, .4, 0, t)
    if k2 > 0: d.text((80, 980), "Plus CT surveillance to catch recurrence early", font=sans(30, "Medium"), fill=mix(bg, MUTED, k2))

def s_take(d, t, sc, bg):
    d.text((W / 2, 360), "Take-home", font=serif(90), fill=mix(bg, CREAM, ease(t / .4)), anchor="mm")
    items = [("EP / LPM", "endoscopic resection"), ("cStage II–III", "surgery, with DCF first"), ("Residual tumour after CRT", "adjuvant nivolumab"),
             ("After definitive CRT", "salvage surgery is an option")]
    for i, (a, b) in enumerate(items):
        k = ease((t - .4 - i * .5) / .45); y = 470 + i * 160
        card(d, (100, y, W - 100, y + 130), bg, (58, 70, 88), k)
        if k > 0:
            d.ellipse([140, y + 53, 164, y + 77], fill=HL)
            d.text((190, y + 44), a, font=sans(40, "Bold"), fill=mix(bg, CREAM, k), anchor="lm")
            d.text((190, y + 92), b, font=sans(28, "Medium"), fill=mix(bg, (190, 205, 220), k), anchor="lm")

SCENES = [
 motion.Scene(LBG, [("In Japan, the default before oesophagectomy is chemotherapy. Three drugs.", "Japan's default: *DCF*"),
                    ("Not the chemoradiation you just saw in CROSS.", "Not *chemoradiation*"),
                    ("Because Japan's guideline is built mainly on squamous cell carcinoma.", "Built on *squamous* cancer"),
                    ("Evidence grade A, with eighty-four percent agreement.", "Evidence *A* · 84%")], s_open, hold=0.3),
 motion.Scene(LBG, [("This is the Japan Esophageal Society's 2022 practice guideline, published in Esophagus in 2023.", "*JES 2022* · Esophagus 2023"),
                    ("Every clinical question was put to a vote.", "Every question *voted*")], s_card, hold=0.4),
 motion.Scene(LBG, [("Start with early cancer. The depth of invasion decides everything.", "Early cancer: *depth*"),
                    ("Confined to the epithelium or lamina propria: endoscopic resection.", "EP / LPM: *endoscopic* resection"),
                    ("If the pathology shows muscularis mucosae or submucosal invasion, consider adding surgery or chemoradiation.", "MM / SM: add *surgery* or CRT"),
                    ("Evidence C. Agreement, eighty-nine point three percent.", "Evidence C · *89.3%*")], s_early, hold=0.4),
 motion.Scene(LBG, [("Stage one, T one B, node negative.", "cT1b *N0*"),
                    ("Surgery, an oesophagectomy, is weakly recommended.", "*Oesophagectomy*: weak"),
                    ("Definitive chemoradiation is an option for patients who want to keep the oesophagus, with salvage surgery if needed. Agreement, ninety-two point three percent.", "Or *definitive CRT* · 92.3%")], s_stage1, hold=0.4),
 motion.Scene(LBG, [("Stage two and three. Primary surgery, rather than definitive chemoradiation. A weak recommendation, with one hundred percent agreement.", "*Surgery* first · 100%"),
                    ("Before surgery: D C F. Docetaxel, cisplatin and five F U. A strong recommendation, evidence A.", "*DCF*: strong · evidence A"),
                    ("C F, or C F with radiotherapy, remain options for some, such as older patients.", "*CF* or CF-RT for some")], s_stage23, hold=0.4),
 motion.Scene(LBG, [("Why three drugs? In the JCOG one one zero nine trial,", "*JCOG1109*"),
                    ("D C F was compared with C F, and with C F plus radiotherapy.", "*DCF* vs CF vs CF-RT"),
                    ("It is the trial behind Japan's choice, in squamous cell carcinoma.", "Japan's *choice*")], s_dcf, hold=0.4),
 motion.Scene(LBG, [("After preoperative chemoradiation and surgery, if tumour is left, nivolumab is strongly recommended. Evidence A, eighty-one percent.", "After CRT: *nivolumab*"),
                    ("After preoperative chemotherapy, there is no evidence to recommend it.", "After chemo: *no evidence*"),
                    ("Regardless of histology or P D L one.", "Any *histology*")], s_nivo, hold=0.4),
 motion.Scene(LBG, [("After definitive chemoradiation, salvage surgery is weakly recommended for residual or recurrent disease.", "*Salvage* surgery: weak"),
                    ("After a complete response: endoscopy at one month, every two to three months for a year, then every four to six months.", "Endoscopy: *1* · *2–3* · *4–6* months"),
                    ("With C T to catch recurrence early.", "Plus *CT*")], s_dcrt, hold=0.4),
 motion.Scene(DBG, [("Take-home. Depth decides early cancer. Surgery with D C F for stage two and three.", "Depth · *DCF* · surgery"),
                    ("Nivolumab only when tumour is left after chemoradiation. Tomorrow: the trial behind it, CheckMate five seven seven.", "Tomorrow: *CheckMate 577*")], s_take, dark=True),
]
M.STATE["scenes"] = SCENES; M.STATE["pill"] = "PART 1 OF 3"
ARGS = dict(organ="Oesophagus", label="Landmark Trials · Guidelines", footer_l="JES 2022 · Esophagus 2023", accent=HL, accent_ink=INK)
if __name__ == "__main__":
    st = [0.35, 0.97] if "stills" in sys.argv else None
    out = motion.render(SCENES, "/home/claude/day49/Day49_JES_Guideline_Reel.mp4", "/home/claude/day49/w_jes", stills=st, **ARGS)
    print(out)
    if st is None:
        motion.cover(SCENES, 1, "/home/claude/day49/JES_cover.jpg", **{k: ARGS[k] for k in ("organ", "label", "footer_l")})
