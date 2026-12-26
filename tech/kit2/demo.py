"""Style demo: Oesophageal cancer, where is it and how deep (new animation kit)."""
import sys, math
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude")
import motion2 as M
from motion2 import *
import anat
from PIL import Image, ImageDraw
BG_L = BG; BG_D = INKBG
# ---------- cached anatomy layers
_C = {}
def eso_img(show, airway, aorta, stomach):
    key = (round(show, 2), round(airway, 2), round(aorta, 2), round(stomach, 2))
    if key not in _C:
        s, ctx = anat.surf(700, 900)
        anat.draw_eso(ctx, EX, EY, EH, show=show, airway=airway, aorta=aorta, stomach=stomach, spine=0.0, ss=0.62)
        _C[key] = anat.to_pil(s)
        if len(_C) > 400: _C.clear()
    return _C[key]
ESO_X, ESO_Y = 90, 330            # paste offset
EX, EY, EH = 300, 140, 520
def cm_y(cm): return ESO_Y + EY + (cm - 15) / 25 * EH
WALL, SPANS = anat.wall_bg(620, "oesophagus")
WX, WY = 400, 330
def wall_with_tumour(depth, extra=0):
    base = Image.new("RGBA", (620, WALL.height + 140), BG_L + (255,)); base.alpha_composite(WALL)
    s = anat.cairo.ImageSurface.create_for_data(bytearray(base.tobytes("raw", "BGRA")), anat.cairo.FORMAT_ARGB32, base.width, base.height)
    c = anat.cairo.Context(s); anat.tumour(c, 330, 0, depth, 250, 0, nests=depth < WALL.height)
    return anat.to_pil(s)
# ---------- scene drawers
def s_title(d, t, sc, bg):
    im = d._image
    d.text((W / 2, 430), "Oesophageal", font=serif(110), fill=mix(bg, CREAM, ease(t / 0.5)), anchor="mm")
    d.text((W / 2, 545), "cancer", font=serif(110), fill=mix(bg, CREAM, ease((t - 0.1) / 0.5)), anchor="mm")
    d.text((W / 2, 660), "Where is it, and how deep?", font=ital(54), fill=mix(bg, (241, 228, 184), ease((t - 0.3) / 0.5)), anchor="mm")
    hexcells(d, W / 2, 900, t, bg, mix(bg, CREAM, 0.9))
    k = M.at(sc, 0, 0.5, 1.2, t)
    if k > 0:
        d.rounded_rectangle([W / 2 - 230, 1090, W / 2 + 230, 1160], 35, fill=mix(bg, CREAM, k))
        d.text((W / 2, 1125), "Squamous cell carcinoma", font=sans(32, "Bold"), fill=mix(CREAM, FG, k), anchor="mm")
def s_questions(d, t, sc, bg):
    d.text((W / 2, 370), "Three questions", font=serif(84), fill=mix(bg, FG, ease(t / 0.4)), anchor="mm")
    d.text((W / 2, 455), "before any oesophagectomy", font=ital(46), fill=mix(bg, SAGE, ease((t - 0.2) / 0.4)), anchor="mm")
    items = [("Where is it?", RED), ("How deep does it go?", RED), ("What does it touch?", RED)]
    for i, (txt, dot) in enumerate(items):
        box = (100, 560 + i * 180, W - 100, 700 + i * 180)
        k = M.at(sc, i, 0.45, 0, t)
        ghost(d, box, bg, FG, k); card(d, box, bg, CARD, k, txt, FG, dot)
    # magnifier icon drifting
    x = 860 + 20 * math.sin(t * 2); y = 1110 + 10 * math.cos(t * 2)
def s_anatomy(d, t, sc, bg):
    im = d._image
    d.text((80, 300), "1 · Where is it?", font=serif(66), fill=mix(bg, FG, ease(t / 0.4)))
    show = ease(t / 1.6); air = ease((t - 1.0) / 0.8); aor = ease((t - 1.4) / 0.8); sto = ease((t - 1.2) / 0.8)
    _x = eso_img(show, air, aor, sto); im.paste(_x, (ESO_X, ESO_Y), _x)
    d = ImageDraw.Draw(im)
    # ruler: cm from incisors
    rx = 720; kr = ease((t - 0.6) / 1.0)
    if kr > 0:
        y0, y1 = cm_y(15), cm_y(15) + (cm_y(40) - cm_y(15)) * kr
        d.line([rx, y0, rx, y1], fill=FG, width=3)
        for cm in (15, 20, 25, 30, 40):
            y = cm_y(cm)
            if y <= y1:
                d.line([rx - 12, y, rx, y], fill=FG, width=3); d.text((rx - 20, y), f"{cm}", font=sans(24, "Bold"), fill=FG, anchor="rm")
        d.text((rx, cm_y(15) - 46), "cm from incisors", font=sans(22, "Medium"), fill=mix(bg, FG, 0.6), anchor="mm")
    k1 = M.at(sc, 1, 0.5, 0, t)
    segs = [(15, 20, "Cervical", "15–20 cm", SAGE), (20, 25, "Upper thoracic", "20–25 cm", SAGE), (25, 30, "Middle thoracic", "25–30 cm", RED), (30, 40, "Lower thoracic", "30–40 cm", SAGE)]
    for j, (a, b, nm, sub, col) in enumerate(segs):
        bracket(d, rx + 40, cm_y(a), cm_y(b), M.at(sc, 1, 0.5, j * 0.35, t), col if M.at(sc, 2, 0.3, 0, t) > 0 or j != 2 else SAGE, nm, sub, bg)
    k2 = M.at(sc, 2, 0.5, 0.3, t)
    if k2 > 0:
        at = anat.eso_geom(EX, EY, EH); x, y = at(28); x += ESO_X; y += ESO_Y
        r = 34 + 4 * math.sin(t * 6)
        d.rounded_rectangle([x - r, y - r * 1.3, x + r, y + r * 1.3], 10, outline=RED, width=6)
        leader(d, (x + 60, y + 150), (x + r, y + 20), "Tumour at 28 cm", k2, bg, RED, anchor="lm", col=RED)
    # structure labels
    kl = ease((t - 2.2) / 0.6)
    leader(d, (80, cm_y(18)), (ESO_X + EX - 28, cm_y(18)), "Trachea", kl, bg, FG, anchor="lm")
    leader(d, (80, cm_y(23)), (ESO_X + EX - 70, cm_y(23)), "Aortic arch", kl, bg, FG, anchor="lm")
    leader(d, (80, cm_y(28)), (ESO_X + EX - 16, cm_y(28) + 40), "Oesophagus", kl, bg, FG, anchor="lm")
    leader(d, (80, cm_y(41.5)), (ESO_X + EX - 120, cm_y(39.8)), "Diaphragm", kl, bg, FG, anchor="lm")
    d.text((W / 2, 1185), "Schematic, not to scale · distances from the incisors (AJCC 8th edition)", font=sans(22, "Medium"), fill=mix(bg, FG, 0.55), anchor="mm")
STAGE_DEPTH = None
def s_depth(d, t, sc, bg):
    im = d._image
    d.text((80, 300), "2 · How deep?", font=serif(66), fill=mix(bg, FG, ease(t / 0.4)))
    sp = {k: (y0, y1) for _, k, y0, y1 in SPANS}
    targets = [8, sp["mm"][1] - 4, sp["sm"][1] - 10, sp["mpl"][1] - 8, sp["adv"][1] - 6]
    names = ["", "T1a", "T1b", "T2", "T3"]
    cur = 0
    for b in range(1, 5):
        if M.at(sc, b, 0.1, 0, t) > 0: cur = b
    prev = targets[max(0, cur - 1)]; k = M.at(sc, cur, 0.9, 0.15, t) if cur else 0
    depth = prev + (targets[cur] - prev) * k if cur else 8
    _x = wall_with_tumour(depth); im.paste(_x, (WX, WY + 90), _x)
    d = ImageDraw.Draw(im)
    kl = ease((t - 0.3) / 0.8)
    for i, (nm, key, y0, y1) in enumerate(SPANS):
        ki = ease((t - 0.3 - i * 0.12) / 0.4)
        nm2 = nm.replace("Muscularis propria: ", "MP: ")
        leader(d, (WX - 24, WY + 90 + (y0 + y1) / 2), (WX + 6, WY + 90 + (y0 + y1) / 2), nm2, ki, bg, FG, f=sans(24, "SemiBold"), anchor="rm")
    d.text((WX + 310, WY + 60), "Lumen", font=sans(24, "SemiBold"), fill=mix(bg, FG, kl), anchor="mm")
    if cur:
        kk = eback(M.at(sc, cur, 0.4, 0, t))
        d.rounded_rectangle([WX + 470, WY - 10, WX + 470 + 150 * kk, WY + 60], 30, fill=RED)
        if kk > 0.6: d.text((WX + 545, WY + 25), names[cur], font=sans(40, "Bold"), fill=CREAM, anchor="mm")
    k0 = M.at(sc, 0, 0.5, 0.6, t)
    if k0 > 0 and cur == 0:
        y = WY + 90 + SPANS[-1][3] + 30
        d.rounded_rectangle([WX, y, WX + 620, y + 64], 20, fill=mix(bg, (250, 225, 215), k0))
        d.text((WX + 310, y + 32), "No serosa: only adventitia", font=sans(30, "Bold"), fill=mix(bg, RED, k0), anchor="mm")
    d.text((W / 2, 1185), "Schematic H&E, lengthwise section, not to scale · AJCC 8th edition", font=sans(22, "Medium"), fill=mix(bg, FG, 0.55), anchor="mm")
def s_neighbours(d, t, sc, bg):
    im = d._image
    d.text((80, 300), "3 · What does it touch?", font=serif(66), fill=mix(bg, FG, ease(t / 0.4)))
    full = WALL.height
    ka = M.at(sc, 1, 0.9, 0.1, t); kb = M.at(sc, 2, 0.9, 0.1, t)
    depth = full - 6 + 120 * max(ka, kb)
    _x = wall_with_tumour(depth).crop((0, 0, 620, full + 120)); im.paste(_x, (230, WY + 80), _x)
    d = ImageDraw.Draw(im)
    # neighbour boxes
    bx = [(100, WY + 80 + full + 120, 520, WY + 80 + full + 360), (560, WY + 80 + full + 120, 980, WY + 80 + full + 360)]
    txt = [("T4a", ["Pleura", "Pericardium", "Azygos vein", "Diaphragm"], True), ("T4b", ["Aorta", "Vertebral body", "Airway"], False)]
    for i, (box, (tag, lines, ok)) in enumerate(zip(bx, txt)):
        k = M.at(sc, i + 1, 0.4, 0, t); ghost(d, box, bg, FG, k)
        if k > 0:
            card(d, box, bg, CARD, k)
            d.text((box[0] + 26, box[1] + 36), tag, font=sans(38, "Bold"), fill=mix(bg, RED if not ok else (62, 128, 88), k), anchor="lm")
            for j, l in enumerate(lines): d.text((box[0] + 26, box[1] + 90 + j * 38), l, font=sans(28, "SemiBold"), fill=mix(bg, FG, k), anchor="lm")
            verdict(d, box[2] - 50, box[1] + 40, ok, M.at(sc, i + 1, 0.5, 1.2, t), bg)
            d.text((box[2] - 26, box[3] - 34), "Resectable" if ok else "Unresectable", font=sans(30, "Bold"), fill=mix(bg, (62, 128, 88) if ok else RED, M.at(sc, i + 1, 0.4, 1.5, t)), anchor="rm")
    k0 = M.at(sc, 0, 0.5, 0, t)
    d.text((80, 385), "Beyond the adventitia, the neighbour sets the stage", font=ital(34), fill=mix(bg, SAGE, k0))
def s_take(d, t, sc, bg):
    d.text((W / 2, 380), "Before the knife", font=serif(90), fill=mix(bg, CREAM, ease(t / 0.4)), anchor="mm")
    for i, (a, b) in enumerate([("Site", "cm from the incisors"), ("Depth", "T1a to T3"), ("Neighbours", "T4a resectable · T4b not")]):
        k = ease((t - 0.4 - i * 0.45) / 0.45); y = 520 + i * 170
        card(d, (100, y, W - 100, y + 140), bg, (58, 70, 88), k)
        if k > 0:
            d.ellipse([140, y + 58, 164, y + 82], fill=RED)
            d.text((190, y + 48), a, font=sans(44, "Bold"), fill=mix(bg, CREAM, k), anchor="lm")
            d.text((190, y + 98), b, font=sans(30, "Medium"), fill=mix(bg, (180, 200, 190), k), anchor="lm")
# hook PIL image into draw: motion.render passes d only; attach image
_orig_draw = ImageDraw.Draw
def _patched(im, mode=None):
    dd = _orig_draw(im, mode); dd._image = im; return dd
ImageDraw.Draw = _patched
SCENES = [
 motion.Scene(BG_D, [("Oesophageal cancer. Three questions decide the plan.", "Three questions decide the *plan*")], s_title, dark=True, hold=0.4),
 motion.Scene(BG_L, [("Where is it?", "Where is *it?*"), ("How deep does it go?", "How *deep* does it go?"), ("And what does it touch?", "What does it *touch?*")], s_questions, hold=0.3),
 motion.Scene(BG_L, [("The oesophagus runs from the cricopharyngeus, fifteen centimetres from the incisors, to the cardia at forty.", "From *15* to *40* cm"),
                     ("It is divided into cervical, upper, middle and lower thoracic parts.", "Cervical · upper · middle · *lower*"),
                     ("A tumour at twenty-eight centimetres, just below the carina, is middle thoracic.", "28 cm: *middle* thoracic")], s_anatomy, hold=0.5),
 motion.Scene(BG_L, [("Now depth. The oesophagus has no serosa, only adventitia.", "No *serosa*"),
                     ("Into the lamina propria or muscularis mucosae: T one A.", "*T1a*: mucosa"),
                     ("Into the submucosa: T one B.", "*T1b*: submucosa"),
                     ("Into the muscularis propria: T two.", "*T2*: muscle"),
                     ("Into the adventitia: T three.", "*T3*: adventitia")], s_depth, hold=0.5),
 motion.Scene(BG_L, [("Beyond the wall, the neighbour decides.", "The *neighbour* decides"),
                     ("Pleura, pericardium, azygos vein or diaphragm: T four A, still resectable.", "*T4a*: resectable"),
                     ("Aorta, vertebral body or airway: T four B, unresectable.", "*T4b*: unresectable")], s_neighbours, hold=0.6),
 motion.Scene(BG_D, [("Site, depth, neighbours. Answer all three before the knife.", "Site · depth · *neighbours*")], s_take, dark=True),
]
M.STATE["scenes"] = SCENES; M.STATE["pill"] = "STYLE TEST"
if __name__ == "__main__":
    stills = None
    if len(sys.argv) > 1 and sys.argv[1] == "stills": stills = [0.3, 0.75, 0.98]
    out = motion.render(SCENES, "/home/claude/kit2/Oesophagus_StyleDemo.mp4", "/home/claude/kit2/work", "Oesophagus", "Landmark Trials · Surgical GI",
                        "AJCC Cancer Staging Manual, 8th ed.", stills=stills)
    print(out)
