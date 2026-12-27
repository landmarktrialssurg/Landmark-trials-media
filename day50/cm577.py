"""Day 50 · CheckMate 577 Reel (NEJM 2021; final OS ASCO 2025). New animation kit, Upper GI theme."""
import os, sys, math, random
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/day49")
import motion2 as M
from motion2 import *
import motion, anat
from cross import (WALL, SPANS, SP, wall_tumour, chip, hbar, heading, LBG, DBG, _od)
from PIL import Image, ImageDraw

def s_hook(d, t, sc, bg):
    im = d._image
    d.text((80, 300), "After CROSS and oesophagectomy", font=ital(44), fill=mix(bg, SAGE, ease(t / .4)))
    depth = SP["mpc"][1] + 10
    _x = wall_tumour(depth, 200, fib=0.55); im.paste(_x.crop((0, 0, 620, 470)), (230, 380), _x.crop((0, 0, 620, 470)))
    d = ImageDraw.Draw(im)
    k0 = M.at(sc, 0, .5, .4, t)
    if k0 > 0: chip(d, 600, 360, "Residual tumour: ypT2", bg, on=True, k=k0, f=sans(30, "Bold"))
    boxes = [(80, 900, 520, 1100), (560, 900, 1000, 1100)]
    labels = [("Watch and", "wait?", False), ("Add", "nivolumab?", True)]
    for i, (box, (a, b, on)) in enumerate(zip(boxes, labels)):
        k = M.at(sc, i + 1, .45, 0, t); ghost(d, box, bg, FG, k)
        if k > 0:
            popcard(d, box, on=on and M.at(sc, 2, .3, .5, t) > .5)
            cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            d.text((cx, cy - 32), a, font=sans(36, "Bold"), fill=INK, anchor="mm"); d.text((cx, cy + 30), b, font=serif(50), fill=INK, anchor="mm")
    d.text((W / 2, 1185), "Schematic H&E, not to scale", font=sans(22, "Medium"), fill=mix(bg, FG, .55), anchor="mm")

def s_card(d, t, sc, bg):
    k = eback(ease(t / .5))
    popcard(d, [110, 360, W - 110, 700], on=True)
    d.text((W / 2, 480), "CheckMate 577", font=serif(int(110 * (.9 + .1 * k))), fill=INK, anchor="mm")
    d.text((W / 2, 600), "Adjuvant nivolumab after", font=sans(34, "SemiBold"), fill=INK, anchor="mm")
    d.text((W / 2, 645), "chemoradiation and surgery", font=sans(34, "SemiBold"), fill=INK, anchor="mm")
    x = 110
    for i, c in enumerate(["NEJM 2021", "Phase 3", "Double-blind, placebo"]):
        x = chip(d, x, 770, c, bg, k=ease((t - .5 - i * .25) / .4))
    x = 110
    for i, c in enumerate(["794 randomised 2:1", "R0 + residual disease"]):
        x = chip(d, x, 860, c, bg, k=ease((t - 1.3 - i * .25) / .4))
    d.text((110, 990), "Stage II–III oesophageal or GOJ cancer · ypT+ or ypN+", font=sans(30, "Medium"), fill=mix(bg, MUTED, ease((t - 2) / .5)))

random.seed(5)
ARM = [1] * 532 + [0] * 262; random.shuffle(ARM)
def s_patients(d, t, sc, bg):
    heading(d, t, "794 patients, 2 to 1")
    k1 = M.at(sc, 1, 1.2, 0, t); cols = 40; sp = 22; ia = ib = 0
    for i in range(794):
        a = ARM[i]; gx = 110 + (i % cols) * sp; gy = 470 + (i // cols) * sp
        if a: tx = 90 + (ia % 24) * 22; ty = 470 + (ia // 24) * 22; ia += 1
        else: tx = 720 + (ib % 12) * 22; ty = 470 + (ib // 12) * 22; ib += 1
        kd = ease((t - .2 - i * .0015) / .3)
        if kd <= 0: continue
        x = gx + (tx - gx) * k1; y = gy + (ty - gy) * k1; r = 8 * kd
        d.ellipse([x - r, y - r, x + r, y + r], fill=mix(MUTED, TERRA if a else SAGE, k1))
    if k1 > .5:
        kk = ease((k1 - .5) * 2)
        d.text((345, 1040), "532 nivolumab", font=sans(30, "Bold"), fill=mix(bg, TERRA, kk), anchor="mm")
        d.text((840, 1040), "262 placebo", font=sans(30, "Bold"), fill=mix(bg, SAGE, kk), anchor="mm")
    k2 = M.at(sc, 2, .6, 0, t)
    if k2 > 0:
        y = 395; d.rounded_rectangle([80, y, W - 80, y + 34], 17, fill=SAND)
        d.rounded_rectangle([80, y, 80 + (W - 160) * .71 * ease(k2), y + 34], 17, fill=FG)
        d.text((96, y + 17), "Adenocarcinoma 71%", font=sans(22, "Bold"), fill=CREAM, anchor="lm")
        d.text((W - 96, y + 17), "SCC 29%", font=sans(22, "Bold"), fill=mix(bg, FG, k2), anchor="rm")

def tcell(d, cx, cy, r, k, bg, angry=0.0):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=mix(bg, (150, 190, 225), k), outline=mix(bg, (60, 100, 150), k), width=4)
    d.ellipse([cx - r * .5, cy - r * .5, cx + r * .5, cy + r * .5], fill=mix(bg, (70, 60, 140), k))
def tumourcell(d, cx, cy, r, k, bg, t, dying=0.0):
    pts = []
    for i in range(24):
        a = i / 24 * 6.283; rr = r * (1 + .12 * math.sin(i * 3 + 1) + .06 * math.sin(t * 2 + i))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    col = mix((214, 120, 160), (230, 215, 220), dying)
    d.polygon(pts, fill=mix(bg, col, k), outline=mix(bg, (130, 50, 90), k))
    d.ellipse([cx - r * .45, cy - r * .4, cx + r * .4, cy + r * .45], fill=mix(bg, mix((80, 30, 110), (200, 190, 200), dying), k))
def receptor(d, x0, y0, x1, y1, col, w=8):
    d.line([x0, y0, x1, y1], fill=col, width=w)
def antibody(d, cx, cy, s, k, bg, ang=0):
    if k <= 0: return
    col = mix(bg, HL, k); o = mix(bg, INK, k)
    def rot(x, y): return (cx + (x * math.cos(ang) - y * math.sin(ang)) * s, cy + (x * math.sin(ang) + y * math.cos(ang)) * s)
    for seg in [((0, 0), (0, 40)), ((0, 0), (-28, -30)), ((0, 0), (28, -30))]:
        d.line([rot(*seg[0]), rot(*seg[1])], fill=o, width=int(16 * s)); d.line([rot(*seg[0]), rot(*seg[1])], fill=col, width=int(10 * s))

def s_mech(d, t, sc, bg):
    heading(d, t, "How nivolumab works")
    k0 = ease((t - .2) / .5); tx, ty = 300, 720; ux, uy = 790, 720
    tcell(d, tx, ty, 150, k0, bg); tumourcell(d, ux, uy, 150, k0, bg, t, dying=M.at(sc, 2, 1.5, .6, t))
    d.text((tx, ty + 200), "T cell", font=sans(32, "Bold"), fill=mix(bg, FG, k0), anchor="mm")
    d.text((ux, uy + 200), "Tumour cell", font=sans(32, "Bold"), fill=mix(bg, FG, k0), anchor="mm")
    k1 = M.at(sc, 0, .5, .8, t)
    if k1 > 0:   # PD-1 / PD-L1 handshake
        receptor(d, tx + 150, ty - 10, tx + 230, ty - 10, mix(bg, (60, 100, 150), k1))
        receptor(d, ux - 150, uy - 10, ux - 225, uy - 10, mix(bg, (130, 50, 90), k1))
        d.text((tx + 190, ty - 60), "PD-1", font=sans(26, "Bold"), fill=mix(bg, FG, k1), anchor="mm")
        d.text((ux - 190, uy - 60), "PD-L1", font=sans(26, "Bold"), fill=mix(bg, FG, k1), anchor="mm")
    k2 = M.at(sc, 1, .5, 0, t)
    if k2 > 0 and M.at(sc, 2, .1, 0, t) <= 0:
        d.text((W / 2, 480), "the brake is on: T cell switched off", font=ital(34), fill=mix(bg, TERRA, k2), anchor="mm")
    k3 = M.at(sc, 2, .6, 0, t)
    if k3 > 0:
        antibody(d, tx + 240, ty - 10 - 140 * (1 - ease(k3)), 1.2, k3, bg, ang=-1.57)
        d.text((W / 2, 480), "nivolumab blocks PD-1: the brake is off", font=ital(34), fill=mix(bg, SAGE, k3), anchor="mm")
        for j in range(3):
            ph = (t * .8 + j / 3) % 1
            x = tx + 160 + (ux - tx - 320) * ph; y = ty + 60 + 20 * math.sin(ph * 6)
            d.polygon([(x, y - 10), (x + 22, y), (x, y + 10)], fill=mix(bg, TERRA, k3))
    k4 = M.at(sc, 3, .5, 0, t)
    if k4 > 0:
        popcard(d, [80, 1000 - 10 * (1 - k4), W - 80, 1150 - 10 * (1 - k4)], on=False)
        d.text((110, 1040 - 10 * (1 - k4)), "240 mg every 2 weeks × 16 weeks", font=sans(32, "Bold"), fill=INK, anchor="lm")
        d.text((110, 1100 - 10 * (1 - k4)), "then 480 mg every 4 weeks · up to 1 year", font=sans(32, "Bold"), fill=INK, anchor="lm")
    d.text((W / 2, 1185), "Schematic", font=sans(22, "Medium"), fill=mix(bg, FG, .55), anchor="mm")

def bars2(d, t, sc, bg, a, b, la, lb, maxv, top=620, unit="months", b0=0):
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

def s_dfs(d, t, sc, bg):
    heading(d, t, "Disease-free survival", "Primary end point · median")
    bars2(d, t, sc, bg, 22.4, 11.0, "Nivolumab", "Placebo", 24)
    k = M.at(sc, 1, .45, 0, t)
    if k > 0:
        d.rounded_rectangle([600, 560, 1000, 640], 40, fill=mix(bg, FG, k))
        d.text((800, 600), "HR 0.69 · P < 0.001", font=sans(32, "Bold"), fill=mix(FG, CREAM, k), anchor="mm")
        d.text((800, 670), "96.4% CI 0.56–0.86", font=sans(26, "Medium"), fill=mix(bg, MUTED, k), anchor="mm")

def s_sub(d, t, sc, bg):
    heading(d, t, "By tumour type", "Median disease-free survival")
    rows = [("Squamous cell", 29.7, 11.0, "HR 0.61", 0), ("Adenocarcinoma", 19.4, 11.1, "HR 0.75", 1)]
    for r, (lab, a, b, hr, bi) in enumerate(rows):
        y = 480 + r * 330; k0 = M.at(sc, bi, .4, 0, t)
        if k0 <= 0: continue
        d.text((80, y), lab, font=sans(38, "Bold"), fill=mix(bg, FG, k0)); chip(d, W - 80 - 190, y - 10, hr, bg, k=k0, f=sans(28, "Bold"))
        ka = M.at(sc, bi, .9, .2, t); kb = M.at(sc, bi, .9, .4, t)
        hbar(d, 80, y + 80, W - 160, a / 32, TERRA, ka, bg, "Nivolumab", f"{a * ease(ka):.1f} mo", on=(r == 0))
        hbar(d, 80, y + 175, W - 160, b / 32, SAGE, kb, bg, "Placebo", f"{b * ease(kb):.1f} mo")
    k3 = M.at(sc, 2, .4, 0, t)
    if k3 > 0: chip(d, 80, 1120, "Grade 3–4 treatment-related events: 13% vs 6%", bg, k=k3, f=sans(28, "Bold"))

def s_os(d, t, sc, bg):
    heading(d, t, "Five years on", "Final analysis · ASCO 2025")
    bars2(d, t, sc, bg, 51.7, 35.3, "Nivolumab", "Placebo", 55, top=640, unit="median OS, months")
    k = M.at(sc, 1, .45, 0, t)
    if k > 0:
        d.rounded_rectangle([600, 560, 1000, 640], 40, fill=mix(bg, FG, k))
        d.text((800, 600), "HR 0.85 · not significant", font=sans(30, "Bold"), fill=mix(FG, CREAM, k), anchor="mm")
    k2 = M.at(sc, 2, .45, 0, t)
    if k2 > 0:
        x = chip(d, 80, 1135, "DFS 21.8 vs 10.8 months", bg, k=k2, f=sans(26, "Bold"))
        chip(d, x, 1135, "PD-L1 CPS 1+: HR 0.79", bg, on=True, k=M.at(sc, 2, .45, .5, t), f=sans(26, "Bold"))

def s_bottom(d, t, sc, bg):
    d.text((W / 2, 360), "Bottom line", font=serif(90), fill=mix(bg, CREAM, ease(t / .4)), anchor="mm")
    items = [("Residual tumour after CROSS", "one year of nivolumab"), ("Disease-free survival doubled", "22.4 vs 11.0 months"),
             ("Overall survival", "longer, not statistically significant"), ("Biggest gain", "squamous cell carcinoma")]
    for i, (a, b) in enumerate(items):
        k = M.at(sc, min(i // 2, len(sc.beat_t) - 1), .45, (i % 2) * .6, t); y = 480 + i * 160
        card(d, (100, y, W - 100, y + 130), bg, (58, 70, 88), k)
        if k > 0:
            d.ellipse([140, y + 53, 164, y + 77], fill=HL)
            d.text((190, y + 44), a, font=sans(40, "Bold"), fill=mix(bg, CREAM, k), anchor="lm")
            d.text((190, y + 92), b, font=sans(28, "Medium"), fill=mix(bg, (190, 205, 220), k), anchor="lm")

SCENES = [
 motion.Scene(LBG, [("After CROSS and surgery, the pathologist still finds tumour.", "Tumour *left* after CROSS"),
                    ("Do you watch and wait?", "Watch and *wait?*"),
                    ("Or add immunotherapy?", "Or add *nivolumab?*")], s_hook, hold=.3),
 motion.Scene(LBG, [("This is CheckMate five seven seven. New England Journal of Medicine, twenty twenty-one.", "*CheckMate 577* · NEJM 2021"),
                    ("A double-blind, placebo-controlled phase three trial. Seven hundred ninety-four patients, with residual disease after chemoradiation and a complete resection.", "*794* patients")], s_card, hold=.4),
 motion.Scene(LBG, [("All had stage two or three cancer of the oesophagus or the junction.", "Stage *2–3*"),
                    ("They were randomised two to one: five hundred thirty-two to nivolumab, two hundred sixty-two to placebo.", "*532* vs *262*"),
                    ("Seven in ten had adenocarcinoma.", "*71%* adenocarcinoma")], s_patients, hold=.4),
 motion.Scene(LBG, [("Tumour cells carry P D L one. It binds P D one on T cells.", "*PD-L1* binds *PD-1*"),
                    ("That puts a brake on the T cell.", "A *brake* on T cells"),
                    ("Nivolumab blocks P D one, and the T cell attacks again.", "Nivolumab *releases* the brake"),
                    ("Two hundred forty milligrams every two weeks for sixteen weeks, then four hundred eighty every four weeks, for up to one year.", "Up to *1 year*")], s_mech, hold=.4),
 motion.Scene(LBG, [("Median disease-free survival: twenty-two point four months, versus eleven.", "*22.4* vs 11.0 months"),
                    ("Hazard ratio, zero point six nine. P below zero point zero zero one.", "HR *0.69*")], s_dfs, hold=.4),
 motion.Scene(LBG, [("In squamous cell carcinoma, twenty-nine point seven months, versus eleven.", "Squamous: *29.7* vs 11.0"),
                    ("In adenocarcinoma, nineteen point four, versus eleven point one.", "Adeno: *19.4* vs 11.1"),
                    ("Serious treatment-related side effects: thirteen percent, versus six.", "Grade 3–4: *13%* vs 6%")], s_sub, hold=.4),
 motion.Scene(LBG, [("Five years on, median overall survival was fifty-one point seven months, versus thirty-five point three.", "*51.7* vs 35.3 months"),
                    ("A gain of sixteen months, but the hazard ratio of zero point eight five was not statistically significant.", "HR 0.85 · *not significant*"),
                    ("Disease-free survival was still doubled. The benefit looked larger with P D L one, C P S one or more.", "PD-L1 CPS 1+: *HR 0.79*")], s_os, hold=.4),
 motion.Scene(DBG, [("Bottom line. After CROSS and surgery, if tumour is left, one year of nivolumab doubles disease-free survival.", "Disease-free survival *doubled*"),
                    ("Overall survival was longer, but not significantly. Today's guideline: N C C N.", "Today: *NCCN*")], s_bottom, dark=True),
]
M.STATE["scenes"] = SCENES; M.STATE["pill"] = "OESOPHAGUS 2"
ARGS = dict(organ="Oesophagus", label="Landmark Trials · Surgical GI", footer_l="CheckMate 577 · NEJM 2021", accent=HL, accent_ink=INK)
if __name__ == "__main__":
    st = [0.35, 0.97] if "stills" in sys.argv else None
    out = motion.render(SCENES, "/home/claude/day50/Day50_CheckMate577_Reel.mp4", "/home/claude/day50/w_cm", stills=st, **ARGS)
    if st is None:
        motion.cover(SCENES, 1, "/home/claude/day50/CM577_cover.jpg", ARGS["organ"], ARGS["label"], ARGS["footer_l"])
    print(out)
