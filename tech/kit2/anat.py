"""Anatomy and histology drawing (cairo, antialiased) for Reels and long-form.
True-to-anatomy colours are used here; everything else stays in the brand palette."""
import math, random, cairocffi as cairo
import numpy as np
from PIL import Image

def surf(w, h): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)
def to_pil(s):
    w, h = s.get_width(), s.get_height()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w]
    rgba = a[..., [2, 1, 0, 3]].copy()
    al = rgba[..., 3:4].astype(np.float32) / 255.0
    nz = al > 0; rgba[..., :3] = np.where(nz, np.clip(rgba[..., :3] / np.maximum(al, 1e-3), 0, 255), 0).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")
def rgb(c, a=1.0): return (c[0] / 255, c[1] / 255, c[2] / 255, a)
def setc(ctx, c, a=1.0): ctx.set_source_rgba(*rgb(c, a))

# ---------------------------------------------------------------- palettes (anatomical)
MUSCLE = (205, 112, 108); MUSCLE_D = (160, 72, 74); MUSCLE_L = (232, 160, 152)
CART = (214, 226, 232); CART_D = (150, 170, 182); AORTA = (196, 52, 52); AORTA_D = (140, 30, 36)
STOM = (226, 138, 132); DIAPH = (176, 92, 82); BONE = (236, 228, 210); BONE_D = (196, 184, 160)
FAT = (246, 222, 140); MUCOSA = (238, 170, 170)
# H&E
EOS = (236, 168, 196); EOS_L = (246, 208, 222); EOS_D = (214, 120, 160); HEM = (92, 58, 140); HEM_D = (60, 36, 100)
COLL = (240, 196, 210); RBC = (210, 60, 70); MM = (214, 120, 150); FATC = (252, 244, 236)

# ---------------------------------------------------------------- oesophagus, frontal schematic
CM0, CM1 = 15.0, 40.0          # cricopharyngeus .. oesophagogastric junction (cm from incisors)
def eso_geom(x0, y0, H):
    """map cm from incisors -> (x centre, y). Oesophagus deviates slightly left (viewer's right) low down."""
    def at(cm):
        f = (cm - CM0) / (CM1 - CM0); y = y0 + f * H
        dx = 0
        if cm > 22: dx -= 10 * math.sin(min(1, (cm - 22) / 6) * math.pi / 2)      # pushed right by arch
        if cm > 30: dx += 46 * ((cm - 30) / 10) ** 1.4                          # curves to the left to the hiatus
        return x0 + dx, y
    return at
def draw_eso(ctx, x0, y0, H, show=1.0, airway=1.0, aorta=1.0, stomach=1.0, spine=0.35, w=54, ss=1.0):
    at = eso_geom(x0, y0, H)
    # spine (faint, behind)
    if spine > 0:
        for i in range(13):
            yy = y0 - 120 + i * (H + 240) / 12
            setc(ctx, BONE, spine); rr(ctx, x0 - 46, yy, 92, (H + 240) / 12 - 12, 12); ctx.fill()
            setc(ctx, BONE_D, spine * 0.8); ctx.set_line_width(2); rr(ctx, x0 - 46, yy, 92, (H + 240) / 12 - 12, 12); ctx.stroke()
    # descending aorta (posterior, left of spine = viewer's right) + arch
    if aorta > 0:
        ya, yb, yc = at(22)[1], at(39)[1], at(25)[1]
        def apath():
            ctx.move_to(x0 - 66, yc + 30)
            ctx.curve_to(x0 - 74, ya + 20, x0 - 64, ya - 70, x0 - 10, ya - 78)
            ctx.curve_to(x0 + 60, ya - 84, x0 + 96, ya - 40, x0 + 92, ya + 40)
            ctx.curve_to(x0 + 88, ya + 260, x0 + 70, yb - 160, x0 + 36, yb + 30)
        g = cairo.LinearGradient(x0 - 100, 0, x0 + 120, 0); g.add_color_stop_rgba(0, *rgb(AORTA_D, aorta)); g.add_color_stop_rgba(0.5, *rgb(AORTA, aorta)); g.add_color_stop_rgba(1, *rgb(AORTA_D, aorta))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        apath(); setc(ctx, AORTA_D, aorta); ctx.set_line_width(62); ctx.stroke()
        apath(); ctx.set_source(g); ctx.set_line_width(56); ctx.stroke()
        apath(); setc(ctx, (255, 255, 255), 0.22 * aorta); ctx.set_line_width(8); ctx.stroke()
    # oesophagus tube
    if show > 0:
        cmE = CM0 + (CM1 - CM0) * show
        pts = [at(CM0 + i * (cmE - CM0) / 60) for i in range(61)]
        L = [(x - w / 2, y) for x, y in pts]; R = [(x + w / 2, y) for x, y in reversed(pts)]
        g = cairo.LinearGradient(x0 - w, 0, x0 + w, 0)
        g.add_color_stop_rgb(0, *rgb(MUSCLE_D)[:3]); g.add_color_stop_rgb(0.35, *rgb(MUSCLE_L)[:3]); g.add_color_stop_rgb(1, *rgb(MUSCLE_D)[:3])
        poly(ctx, L + R); ctx.set_source(g); ctx.fill_preserve(); setc(ctx, MUSCLE_D); ctx.set_line_width(2.5); ctx.stroke()
        # longitudinal muscle striations
        setc(ctx, MUSCLE_D, 0.35); ctx.set_line_width(1.5)
        for k in (-0.3, 0, 0.3):
            ctx.move_to(*[(x + k * w, y) for x, y in pts[:1]][0])
            for x, y in pts[1:]: ctx.line_to(x + k * w, y)
            ctx.stroke()
        # pharynx funnel above cricopharyngeus
        xt, yt = at(CM0)
        g2 = cairo.LinearGradient(xt - 80, 0, xt + 80, 0); g2.add_color_stop_rgb(0, *rgb(MUSCLE_D)[:3]); g2.add_color_stop_rgb(0.4, *rgb(MUSCLE_L)[:3]); g2.add_color_stop_rgb(1, *rgb(MUSCLE_D)[:3])
        poly(ctx, [(xt - 80, yt - 110), (xt + 80, yt - 110), (xt + w / 2, yt + 4), (xt - w / 2, yt + 4)]); ctx.set_source(g2); ctx.fill()
    # stomach + diaphragm
    if stomach > 0:
        xg, yg = at(CM1)
        ctx.save(); ctx.translate(xg, yg); ctx.scale(ss, ss); ctx.translate(-xg, -yg)
        setc(ctx, DIAPH, stomach); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x0 - 300, yg + 40); ctx.curve_to(x0 - 220, yg - 130, x0 - 60, yg - 110, xg - w / 2 - 6, yg - 30); ctx.stroke()
        ctx.move_to(xg + w / 2 + 6, yg - 30); ctx.curve_to(x0 + 160, yg - 150, x0 + 330, yg - 120, x0 + 380, yg + 40); ctx.stroke()
        g = cairo.RadialGradient(xg + 120, yg + 90, 20, xg + 120, yg + 120, 230); g.add_color_stop_rgba(0, *rgb(MUSCLE_L, stomach)); g.add_color_stop_rgba(1, *rgb(STOM, stomach))
        ctx.move_to(xg - w / 2, yg - 10)
        ctx.curve_to(xg - w / 2, yg + 60, xg - 10, yg + 150, xg + 40, yg + 230)
        ctx.curve_to(xg + 120, yg + 330, xg + 330, yg + 260, xg + 300, yg + 120)
        ctx.curve_to(xg + 290, yg + 10, xg + 200, yg - 70, xg + 120, yg - 40)
        ctx.curve_to(xg + 80, yg - 20, xg + w / 2, yg - 20, xg + w / 2, yg - 10); ctx.close_path()
        ctx.set_source(g); ctx.fill_preserve(); setc(ctx, MUSCLE_D, stomach); ctx.set_line_width(2.5); ctx.stroke()
        ctx.restore()
    # trachea and bronchi (anterior: drawn over, semi-transparent)
    if airway > 0:
        xt, ytop = at(CM0); ycar = at(25)[1]
        tw = 66
        setc(ctx, CART, 0.82 * airway); rr(ctx, x0 - tw / 2 - 2, ytop - 60, tw, ycar - ytop + 60, 26); ctx.fill()
        setc(ctx, CART_D, airway); ctx.set_line_width(2.5); rr(ctx, x0 - tw / 2 - 2, ytop - 60, tw, ycar - ytop + 60, 26); ctx.stroke()
        # cricoid
        setc(ctx, CART_D, airway); rr(ctx, x0 - tw / 2 - 8, ytop - 20, tw + 12, 26, 10); ctx.fill()
        # rings
        setc(ctx, CART_D, 0.8 * airway); ctx.set_line_width(4)
        y = ytop + 18
        while y < ycar - 10:
            ctx.move_to(x0 - tw / 2 + 4, y); ctx.curve_to(x0 - 10, y + 7, x0 + 6, y + 7, x0 + tw / 2 - 8, y); ctx.stroke(); y += 20
        # main bronchi (right = viewer's left, steeper and shorter)
        for side, ang, L in ((-1, 0.55, 190), (1, 1.0, 250)):
            ex = x0 + side * L * math.sin(ang); ey = ycar + L * math.cos(ang)
            setc(ctx, CART, 0.82 * airway); ctx.set_line_width(44); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(x0 - 2, ycar - 10); ctx.line_to(ex, ey); ctx.stroke()
            setc(ctx, CART_D, 0.7 * airway); ctx.set_line_width(3)
            for k in range(1, 7):
                f = k / 7; cx, cy = x0 + (ex - x0) * f, ycar + (ey - ycar) * f
                nx, ny = math.cos(ang) * side, -math.sin(ang)
                ctx.move_to(cx - 18 * nx * side, cy - 18 * ny * side * -1); ctx.line_to(cx + 18 * nx * side, cy + 18 * ny * side * -1); ctx.stroke()
    return at
def rr(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2); ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()
def poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path()

# ---------------------------------------------------------------- GI wall (histology, lengthwise section)
LAYERS = {
 "oesophagus": [("Stratified squamous epithelium", "epi_sq", 70), ("Lamina propria", "lp", 46), ("Muscularis mucosae", "mm", 16),
                ("Submucosa", "sm", 92), ("Muscularis propria: circular", "mpc", 74), ("Muscularis propria: longitudinal", "mpl", 60), ("Adventitia (no serosa)", "adv", 70)],
 "stomach":    [("Columnar epithelium, gastric pits", "epi_col", 80), ("Lamina propria", "lp", 30), ("Muscularis mucosae", "mm", 14), ("Submucosa", "sm", 86),
                ("Muscularis propria", "mpc", 110), ("Subserosa", "ss", 44), ("Serosa", "ser", 12)],
 "colon":      [("Crypts of Lieberkühn", "epi_cr", 86), ("Lamina propria", "lp", 26), ("Muscularis mucosae", "mm", 14), ("Submucosa", "sm", 86),
                ("Muscularis propria: circular", "mpc", 66), ("Muscularis propria: longitudinal", "mpl", 48), ("Subserosa", "ss", 40), ("Serosa", "ser", 12)],
 "gallbladder":[("Columnar epithelium (folds)", "epi_gb", 64), ("Lamina propria", "lp", 40), ("Muscle layer (thin, loose)", "mgb", 50),
                ("Perimuscular connective tissue", "pmc", 110), ("Serosa or liver", "ser", 14)],
}
def wall_bg(w, organ, seed=3):
    """Static texture of the wall; returns (PIL RGBA, [(name, key, y0, y1)])."""
    lay = LAYERS[organ]; tot = sum(h for *_, h in lay); sc = 1.0
    Ht = int(tot * sc); s, ctx = surf(w, Ht); rnd = random.Random(seed); y = 0; spans = []
    for name, key, h in lay:
        h = int(h * sc); spans.append((name, key, y, y + h)); _layer(ctx, key, 0, y, w, h, rnd, organ); y += h
    return to_pil(s), spans
def _nuc(ctx, x, y, rx, ry, a=0.0, c=HEM):
    ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); setc(ctx, c); ctx.fill()
def _layer(ctx, key, x, y, w, h, rnd, organ):
    if key == "epi_sq":
        setc(ctx, EOS); ctx.rectangle(x, y, w, h); ctx.fill()
        for i in range(int(w * h / 110)):
            yy = y + rnd.uniform(0, h); f = (yy - y) / h      # f=0 surface (flat cells) .. 1 basal (round, crowded)
            rx = 5 - 1.5 * f + rnd.uniform(-0.5, 0.5); ry = 1.6 + 2.6 * f
            _nuc(ctx, x + rnd.uniform(0, w), yy, rx, ry, rnd.uniform(-0.15, 0.15), HEM if f > 0.2 else EOS_D)
        setc(ctx, EOS_L, 0.7); ctx.rectangle(x, y, w, 6); ctx.fill()
        # wavy basement membrane (rete pegs)
        setc(ctx, HEM_D, 0.6); ctx.set_line_width(2)
        ctx.move_to(x, y + h)
        for xx in range(0, int(w) + 1, 6): ctx.line_to(x + xx, y + h - 6 * (0.5 + 0.5 * math.sin(xx / 22)))
        ctx.stroke()
    elif key in ("epi_col", "epi_cr", "epi_gb"):
        setc(ctx, EOS_L); ctx.rectangle(x, y, w, h); ctx.fill()
        n = int(w / (26 if key != "epi_gb" else 60))
        for i in range(n):
            cx = x + (i + 0.5) * w / n
            if key == "epi_gb":   # mucosal folds
                ctx.move_to(cx - 26, y + h); ctx.curve_to(cx - 26, y + 10, cx + 26, y + 10, cx + 26, y + h); setc(ctx, EOS); ctx.fill()
                for k in range(9):
                    a = math.pi * (k + 0.5) / 9; _nuc(ctx, cx - 20 * math.cos(a), y + h - (h - 18) * math.sin(a) * 0.9, 2.2, 4, 0, HEM)
            else:
                d = h * (0.85 if key == "epi_cr" else 0.55)
                setc(ctx, (250, 236, 240)); rr(ctx, cx - 5, y, 10, d, 5); ctx.fill()
                for k in range(int(d / 9)):
                    _nuc(ctx, cx - 8, y + 6 + k * 9, 2, 3.5, 0, HEM); _nuc(ctx, cx + 8, y + 6 + k * 9, 2, 3.5, 0, HEM)
                if key == "epi_cr":
                    for k in range(int(d / 20)): setc(ctx, (255, 255, 255), 0.8); ctx.arc(cx + rnd.choice((-8, 8)), y + 12 + k * 20, 3, 0, 6.3); ctx.fill()
    elif key == "lp":
        setc(ctx, (244, 210, 222)); ctx.rectangle(x, y, w, h); ctx.fill()
        for i in range(int(w * h / 260)): _nuc(ctx, x + rnd.uniform(0, w), y + rnd.uniform(0, h), 2.2, 2.2, 0, HEM)
        for i in range(int(w / 140)):
            cx, cy = x + rnd.uniform(0, w), y + rnd.uniform(6, h - 6); setc(ctx, RBC, 0.8); ctx.arc(cx, cy, 4, 0, 6.3); ctx.fill()
    elif key == "mm" or key == "mgb":
        setc(ctx, MM if key == "mm" else (226, 150, 178)); ctx.rectangle(x, y, w, h); ctx.fill()
        for i in range(int(w * h / 90)): _nuc(ctx, x + rnd.uniform(0, w), y + rnd.uniform(1, h - 1), 6, 1.2, rnd.uniform(-0.1, 0.1), HEM)
        if key == "mgb":
            for i in range(int(w / 50)):
                setc(ctx, (246, 222, 232)); ctx.arc(x + rnd.uniform(0, w), y + rnd.uniform(8, h - 8), rnd.uniform(5, 9), 0, 6.3); ctx.fill()
    elif key in ("sm", "pmc", "ss"):
        setc(ctx, (248, 226, 232)); ctx.rectangle(x, y, w, h); ctx.fill()
        setc(ctx, COLL, 1); ctx.set_line_width(2)
        for i in range(int(w * h / 900)):
            cx, cy = x + rnd.uniform(0, w), y + rnd.uniform(4, h - 4); L = rnd.uniform(20, 50)
            ctx.move_to(cx, cy); ctx.curve_to(cx + L / 3, cy - 6, cx + 2 * L / 3, cy + 6, cx + L, cy); ctx.stroke()
        for i in range(int(w * h / 500)): _nuc(ctx, x + rnd.uniform(0, w), y + rnd.uniform(2, h - 2), 3.2, 1.3, rnd.uniform(-0.3, 0.3), HEM)
        for i in range(max(1, int(w / (240 if key == "sm" else 320)))):   # vessels
            cx, cy, r = x + rnd.uniform(20, w - 20), y + rnd.uniform(14, h - 14), rnd.uniform(7, 12)
            setc(ctx, EOS_D); ctx.set_line_width(3); ctx.arc(cx, cy, r, 0, 6.3); ctx.stroke()
            for k in range(3): setc(ctx, RBC); ctx.arc(cx + rnd.uniform(-r / 2, r / 2), cy + rnd.uniform(-r / 2, r / 2), 2.6, 0, 6.3); ctx.fill()
        if key == "sm" and organ == "oesophagus":   # submucosal glands
            for i in range(int(w / 300)):
                cx, cy = x + rnd.uniform(30, w - 30), y + rnd.uniform(24, h - 24)
                for k in range(6):
                    a = k * 1.05; setc(ctx, (236, 214, 238)); ctx.arc(cx + 12 * math.cos(a), cy + 9 * math.sin(a), 7, 0, 6.3); ctx.fill()
        if key in ("ss", "pmc"):
            for i in range(int(w / 70)):
                setc(ctx, FATC); ctx.set_line_width(1.5); cx, cy = x + rnd.uniform(0, w), y + rnd.uniform(10, h - 10); r = rnd.uniform(8, 14)
                ctx.arc(cx, cy, r, 0, 6.3); ctx.fill_preserve(); setc(ctx, EOS_D, 0.6); ctx.stroke()
    elif key == "mpc":   # circular layer cut lengthwise: fibres seen end-on
        setc(ctx, (222, 128, 160)); ctx.rectangle(x, y, w, h); ctx.fill()
        for i in range(int(w * h / 70)):
            _nuc(ctx, x + rnd.uniform(0, w), y + rnd.uniform(1, h - 1), 2.2, 2.2, 0, HEM)
        setc(ctx, (196, 100, 136), 0.5); ctx.set_line_width(1.5)
        for i in range(int(w / 40)):
            cx = x + rnd.uniform(0, w); ctx.move_to(cx, y); ctx.line_to(cx + rnd.uniform(-10, 10), y + h); ctx.stroke()
    elif key == "mpl":   # longitudinal layer: fibres along the section
        setc(ctx, (212, 112, 148)); ctx.rectangle(x, y, w, h); ctx.fill()
        for i in range(int(w * h / 80)): _nuc(ctx, x + rnd.uniform(0, w), y + rnd.uniform(1, h - 1), 7, 1.3, rnd.uniform(-0.08, 0.08), HEM)
    elif key == "adv":
        setc(ctx, (250, 236, 226)); ctx.rectangle(x, y, w, h); ctx.fill()
        setc(ctx, COLL); ctx.set_line_width(2.2)
        for i in range(int(w * h / 600)):
            cx, cy = x + rnd.uniform(0, w), y + rnd.uniform(3, h - 3); L = rnd.uniform(30, 70)
            ctx.move_to(cx, cy); ctx.curve_to(cx + L / 3, cy - 8, cx + 2 * L / 3, cy + 8, cx + L, cy); ctx.stroke()
        for i in range(int(w / 60)):
            cx, cy, r = x + rnd.uniform(0, w), y + rnd.uniform(14, h - 10), rnd.uniform(9, 15)
            setc(ctx, FATC); ctx.arc(cx, cy, r, 0, 6.3); ctx.fill_preserve(); setc(ctx, EOS_D, 0.5); ctx.set_line_width(1.5); ctx.stroke()
    elif key == "ser":
        setc(ctx, (250, 236, 240)); ctx.rectangle(x, y, w, h); ctx.fill()
        for i in range(int(w / 12)): _nuc(ctx, x + i * 12 + 6, y + h / 2, 5, 1.4, 0, HEM)

def tumour(ctx, cx, top, depth, width, t, seed=9, nests=True):
    """Invasive squamous/adeno carcinoma: a lobulated mass from the surface to `depth` px, with detached nests at the front."""
    rnd = random.Random(seed)
    if depth <= 2: return
    n = 48; pts = []
    for i in range(n + 1):
        f = i / n; a = math.pi * f
        x = cx - width / 2 + width * f
        lob = 1 + 0.10 * math.sin(i * 0.9 + seed) + 0.06 * math.sin(i * 2.1 + 1.3 * seed)
        pts.append((x, top + depth * (math.sin(a) ** 0.75) * lob))
    def outline():
        ctx.move_to(cx - width / 2, top)
        for k in range(1, len(pts) - 1, 2):
            x1, y1 = pts[k]; x2, y2 = pts[k + 1]; ctx.curve_to(x1, y1, x1, y1, x2, y2)
        ctx.line_to(cx + width / 2, top); ctx.close_path()
    def cells(x0, y0, x1, y1, dens=55):
        for i in range(int((x1 - x0) * (y1 - y0) / dens)):
            _nuc(ctx, rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(3, 5), rnd.uniform(2.6, 4.4), rnd.uniform(0, 3), HEM_D if rnd.random() < 0.6 else HEM)
    outline(); ctx.save(); ctx.clip(); setc(ctx, (212, 150, 196)); ctx.paint(); cells(cx - width / 2, top, cx + width / 2, top + depth * 1.2)
    for i in range(int(width * depth / 12000)):
        x, y = cx - width / 3 + rnd.uniform(0, 2 * width / 3), top + rnd.uniform(14, max(16, depth - 14))
        for r, c in ((13, (240, 160, 196)), (8, (248, 196, 218)), (3.5, (226, 126, 172))): setc(ctx, c); ctx.arc(x, y, r, 0, 6.3); ctx.fill()
    ctx.restore(); outline(); setc(ctx, HEM_D, 0.85); ctx.set_line_width(2.5); ctx.stroke()
    if nests and depth > 30:
        for i in range(7):
            f = rnd.uniform(0.25, 0.75); x = cx - width / 2 + width * f
            y = top + depth * (math.sin(math.pi * f) ** 0.5) + rnd.uniform(6, 26)
            rx, ry = rnd.uniform(10, 18), rnd.uniform(7, 12)
            ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 6.3); ctx.restore()
            setc(ctx, (212, 150, 196)); ctx.fill_preserve(); setc(ctx, HEM_D, 0.8); ctx.set_line_width(1.6); ctx.stroke()
            for k in range(4): _nuc(ctx, x + rnd.uniform(-rx * 0.6, rx * 0.6), y + rnd.uniform(-ry * 0.5, ry * 0.5), 3, 2.6, 0, HEM_D)
