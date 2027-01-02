"""Laparoscopic view styled on a real lap chole field (reference from Ujjwal, 2 Jan 2027): round scope field, mauve glossy liver
(right lobe left, segment 4 right), lavender-blue gallbladder with red serosal vessels and fundus retracted cephalad out of view,
neck with Mascagni's lymph node, Rouvière's sulcus, umbilical fissure with fat, duodenum below, black instrument shafts."""
import math, random, cairocffi as cairo
from PIL import Image, ImageFilter
_CACHE = {}
def _c(col): return [v / 255 for v in col]
def _lg(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops: g.add_color_stop_rgba(o, *_c(col[:3]), col[3] if len(col) > 3 else 1)
    c.set_source(g)
def _rg(c, cx, cy, r0, r1, stops, fx=None, fy=None):
    g = cairo.RadialGradient(cx if fx is None else fx, cy if fy is None else fy, r0, cx, cy, r1)
    for o, col in stops: g.add_color_stop_rgba(o, *_c(col[:3]), col[3] if len(col) > 3 else 1)
    c.set_source(g)
def _blob(c, x, y, rx, ry, rot, stops):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); _rg(c, 0, 0, 0, 1, stops); c.arc(0, 0, 1, 0, 6.3); c.fill(); c.restore()
def _path(c, pts):
    c.new_path(); c.move_to(*pts[0])
    for q in pts[1:]: c.curve_to(*q)
    c.close_path()
def base(w, h):
    key = (w, h)
    if key in _CACHE: return _CACHE[key]
    S = 2; W0, H0 = 800, 450
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * S, h * S); c = cairo.Context(s); c.scale(w * S / W0, h * S / H0)
    rnd = random.Random(7)
    # --- parietal peritoneum / abdominal wall background: purple-pink with fine vessels
    _rg(c, 400, 250, 30, 460, [(0, (196, 128, 150)), (0.7, (150, 86, 112)), (1, (92, 46, 66))]); c.paint()
    c.set_line_width(1.2)
    for _ in range(40):
        x, y = rnd.uniform(0, 800), rnd.uniform(0, 450); c.set_source_rgba(0.55, 0.15, 0.2, 0.35); c.new_path(); c.move_to(x, y)
        for _ in range(3): x += rnd.uniform(-40, 40); y += rnd.uniform(-25, 25); c.line_to(x, y)
        c.stroke()
    # --- LIVER: right lobe (left of image) + segment 4 (right), soft mauve-brown, one continuous mass
    # right lobe (left of image): big rounded dome, lower edge bulging over the hepatoduodenal area
    RL = [(-20, 90), (80, 50, 250, 40, 380, 70), (460, 90, 500, 160, 505, 240), (510, 300, 500, 350, 470, 388),
          (420, 420, 300, 440, 180, 444), (80, 448, -10, 430, -20, 400), (-40, 300, -40, 180, -20, 90)]
    _path(c, RL)
    _rg(c, 250, 240, 20, 330, [(0, (178, 112, 114)), (0.55, (154, 92, 96)), (0.9, (120, 66, 74)), (1, (96, 50, 60))], fx=200, fy=180); c.fill_preserve()
    c.set_source_rgba(0.32, 0.12, 0.18, 0.7); c.set_line_width(2.2); c.stroke()
    # segment 4 (right of the gallbladder): its own dome, up to the umbilical fissure
    S4 = [(560, 70), (640, 46, 760, 50, 830, 90), (840, 200, 830, 300, 800, 350), (760, 384, 700, 388, 640, 378),
          (600, 372, 575, 362, 560, 340), (545, 300, 540, 200, 545, 140), (548, 110, 552, 86, 560, 70)]
    _path(c, S4)
    _rg(c, 680, 210, 15, 230, [(0, (184, 120, 122)), (0.6, (158, 96, 100)), (1, (110, 60, 70))], fx=660, fy=170); c.fill_preserve()
    c.set_source_rgba(0.32, 0.12, 0.18, 0.7); c.set_line_width(2.2); c.stroke()
    # gallbladder bed shadow between the two
    _blob(c, 525, 220, 40, 190, 0, [(0, (70, 30, 44, 0.55)), (1, (70, 30, 44, 0))])
    for pts in [((380, 74), (450, 96), (494, 160), (500, 236)), ((30, 404), (120, 440), (260, 440), (400, 424)), ((640, 376), (700, 386), (760, 380), (800, 352))]:
        c.new_path(); c.move_to(*pts[0]); c.curve_to(*pts[1], *pts[2], *pts[3]); c.set_line_width(3); c.set_source_rgba(1, 0.92, 0.94, 0.35); c.stroke()
    # capsule mottling
    for _ in range(60):
        _blob(c, rnd.uniform(40, 780), rnd.uniform(80, 420), rnd.uniform(10, 36), rnd.uniform(6, 20), rnd.uniform(0, 3), [(0, (196, 136, 140, 0.16)), (1, (196, 136, 140, 0))])
    # Rouvière's sulcus: dark oblique cleft on the right lobe (lower left)
    c.new_path(); c.move_to(260, 410); c.curve_to(320, 404, 380, 398, 440, 392); c.set_line_width(6); c.set_source_rgba(0.28, 0.1, 0.16, 0.8); c.stroke()
    c.new_path(); c.move_to(264, 404); c.curve_to(324, 398, 382, 392, 440, 386); c.set_line_width(2.5); c.set_source_rgba(0.95, 0.85, 0.9, 0.45); c.stroke()
    # umbilical fissure + ligamentum teres with yellowish fat at the right edge
    for (x, y, r) in [(760, 300, 34), (782, 340, 36), (770, 380, 30), (790, 260, 28)]:
        _blob(c, x, y, r, r * 0.9, 0, [(0, (246, 218, 160, 0.95)), (0.7, (232, 192, 132, 0.8)), (1, (232, 192, 132, 0))])
    c.new_path(); c.move_to(720, 250); c.curve_to(740, 300, 745, 350, 735, 392); c.set_line_width(5); c.set_source_rgba(0.3, 0.1, 0.15, 0.6); c.stroke()
    # hepatoduodenal ligament / Calot fat below the gallbladder neck
    for (x, y, rx, ry) in [(500, 400, 46, 30), (548, 394, 42, 28), (600, 404, 44, 30), (530, 430, 50, 30), (590, 436, 46, 28), (470, 428, 36, 26)]:
        _blob(c, x, y, rx, ry, 0.1, [(0, (240, 214, 170, 0.95)), (0.7, (226, 190, 146, 0.85)), (1, (210, 160, 130, 0))])
    # common bile duct (pale, greenish) at the base of segment 4, hepatic artery beside it
    c.new_path(); c.move_to(585, 372); c.curve_to(590, 395, 585, 420, 575, 450); c.set_line_width(16); c.set_source_rgb(0.80, 0.80, 0.66); c.stroke()
    c.new_path(); c.move_to(620, 378); c.curve_to(640, 395, 650, 420, 650, 450); c.set_line_width(7); c.set_source_rgb(0.80, 0.36, 0.36); c.stroke()
    # duodenum (enteric) rising from the bottom, right of centre
    _path(c, [(430, 470), (470, 420, 560, 400, 640, 412), (720, 424, 780, 450, 800, 470)])
    _rg(c, 620, 470, 20, 200, [(0, (214, 150, 150)), (1, (168, 104, 110))]); c.fill()
    c.set_source_rgba(0.7, 0.35, 0.4, 0.5); c.set_line_width(1.2)
    for i in range(6):
        c.new_path(); c.move_to(480 + i * 50, 470); c.curve_to(490 + i * 50, 445, 500 + i * 50, 430, 515 + i * 50, 420); c.stroke()
    # --- GALLBLADDER: body running up out of the field (fundus retracted cephalad), neck narrowing to Calot's triangle
    gb = [(430, -10), (480, -20, 560, -20, 600, -5), (620, 60, 630, 140, 615, 210), (600, 260, 570, 290, 560, 318),
          (552, 336, 548, 350, 540, 362), (530, 372, 516, 372, 506, 360), (498, 340, 492, 320, 480, 300),
          (450, 250, 420, 180, 418, 110), (416, 60, 420, 20, 430, -10)]
    _path(c, gb)
    _lg(c, 420, 0, 620, 0, [(0, (128, 140, 176)), (0.45, (168, 178, 210)), (0.8, (150, 160, 196)), (1, (112, 122, 160))]); c.fill_preserve()
    c.save(); c.clip()
    # red serosal vessel network
    rv = random.Random(11)
    for trunk in [((440, 20), 0.35), ((600, 30), 2.6), ((470, 200), 0.6), ((590, 180), 2.5), ((520, 60), 1.4)]:
        (x, y), a = trunk
        def branch(x, y, a, L, wdt, depth):
            if depth == 0 or L < 6: return
            n = 4; c.new_path(); c.move_to(x, y)
            for _ in range(n):
                a += rv.uniform(-0.35, 0.35); x += math.cos(a) * L / n; y += math.sin(a) * L / n; c.line_to(x, y)
            c.set_source_rgba(0.62, 0.16, 0.22, 0.75); c.set_line_width(wdt); c.stroke()
            branch(x, y, a + rv.uniform(0.3, 0.8), L * 0.62, wdt * 0.7, depth - 1); branch(x, y, a - rv.uniform(0.3, 0.8), L * 0.6, wdt * 0.7, depth - 1)
        branch(x, y, a, 110, 2.6, 4)
    # glossy wet sheen along the GB
    _blob(c, 540, 150, 30, 120, 0.05, [(0, (240, 245, 255, 0.45)), (1, (240, 245, 255, 0))])
    _blob(c, 555, 250, 14, 40, 0.3, [(0, (255, 255, 255, 0.5)), (1, (255, 255, 255, 0))])
    c.restore()
    _path(c, gb); c.set_source_rgba(0.3, 0.3, 0.45, 0.7); c.set_line_width(1.8); c.stroke()
    # peritoneal fold at the neck + Mascagni's lymph node
    _blob(c, 548, 336, 15, 20, 0.2, [(0, (226, 176, 164)), (0.8, (200, 144, 136)), (1, (200, 144, 136, 0))])
    c.new_path(); c.move_to(506, 360); c.curve_to(520, 380, 540, 384, 560, 376); c.set_line_width(10); c.set_source_rgba(0.88, 0.78, 0.62, 0.9); c.stroke()
    # cystic duct into the fat, towards the bile duct
    c.new_path(); c.move_to(525, 372); c.curve_to(540, 392, 560, 400, 584, 398); c.set_line_width(9); c.set_source_rgb(0.86, 0.80, 0.62); c.stroke()
    # wet specular highlights across the liver and bowel
    for (cx_, cy_, n_, sp) in [(300, 150, 10, 60), (690, 190, 12, 40), (560, 410, 8, 50), (150, 260, 6, 50), (610, 300, 6, 30)]:
        for _ in range(n_):
            x, y = cx_ + rnd.gauss(0, sp), cy_ + rnd.gauss(0, sp * 0.5); r = rnd.uniform(1.2, 3.8)
            _blob(c, x, y, r * 2.4, r, -0.2, [(0, (255, 255, 255, 0.95)), (1, (255, 255, 255, 0))])
    # a few larger soft glints like the reference
    for (x, y, rx, ry) in [(690, 180, 22, 7), (330, 380, 18, 5), (600, 420, 14, 5)]:
        _blob(c, x, y, rx, ry, -0.2, [(0, (255, 255, 255, 0.9)), (0.5, (255, 255, 255, 0.35)), (1, (255, 255, 255, 0))])
    # circular scope field with dark surround
    c.new_path(); c.rectangle(0, 0, W0, H0); c.new_sub_path(); c.arc(400, 225, 265 * 1.55, 0, 2 * math.pi)
    # (ellipse-like round field: draw mask separately)
    im = Image.frombuffer("RGBA", (w * S, h * S), bytes(s.get_data()), "raw", "BGRA", 0, 1).copy()
    # camera-like finish: slight softening, fine sensor grain, inner vignette
    import numpy as _np
    im = im.filter(ImageFilter.GaussianBlur(0.8 * S))
    a = _np.asarray(im).astype(_np.float32)
    g = _np.random.default_rng(3).normal(0, 4.0, a.shape[:2])[..., None]
    a[..., :3] = _np.clip(a[..., :3] + g, 0, 255)
    yy, xx = _np.mgrid[0:a.shape[0], 0:a.shape[1]]
    rr_ = _np.hypot((xx - a.shape[1] / 2) / (a.shape[1] * 0.49), (yy - a.shape[0] / 2) / (a.shape[1] * 0.49))
    a[..., :3] *= _np.clip(1.08 - 0.35 * rr_ ** 2, 0.55, 1.0)[..., None]
    im = Image.fromarray(a.astype(_np.uint8), "RGBA")
    # round field mask (true circle sized to the height, slight feather), like a real scope image
    m = Image.new("L", im.size, 0); from PIL import ImageDraw as _D
    R = int(w * S * 0.49); cx, cy = w * S // 2, h * S // 2
    _D.Draw(m).ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(3 * S))
    out = Image.new("RGBA", im.size, (8, 8, 10, 255)); out.paste(im, (0, 0), m)
    rr = int(18 * S * w / 800); fm = Image.new("L", im.size, 0); _D.Draw(fm).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], rr, fill=255)
    out.putalpha(fm)
    out = out.resize((w, h), Image.LANCZOS)
    _CACHE[key] = out; return out
def tools(d, box, k_mix, t=0.0):
    """Black instrument shafts like the reference: fundus grasper from upper left, Hartmann's grasper from the right."""
    x0, y0, x1, y1 = box; sx, sy = (x1 - x0) / 800.0, (y1 - y0) / 450.0
    P = lambda x, y: (x0 + x * sx, y0 + y * sy)
    sw = math.sin(t * 2) * 4
    blk, hi, jaw = k_mix((24, 24, 28)), k_mix((110, 110, 120)), k_mix((150, 156, 164))
    w = max(3, int(22 * sx)); j = max(2, int(7 * sx))
    for (a, b, tip1, tip2) in [((-20, 150), (425 + sw, 40), (440 + sw, 30), (444 + sw, 48)),
                               ((820, 160), (560 - sw, 300), (548 - sw, 290), (548 - sw, 312))]:
        d.line([P(*a), P(*b)], fill=blk, width=w)
        d.line([P(a[0], a[1] - 5), P(b[0], b[1] - 5)], fill=hi, width=max(1, int(3 * sx)))
        d.line([P(*b), P(*tip1)], fill=jaw, width=j); d.line([P(*b), P(*tip2)], fill=jaw, width=j)
