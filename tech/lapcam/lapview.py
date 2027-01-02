"""Anatomically styled laparoscopic view of the liver and gallbladder (cairo). Returns an RGBA PIL image."""
import math, cairocffi as cairo
from PIL import Image
_CACHE = {}
def _grad(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops: g.add_color_stop_rgb(o, *[v / 255 for v in col])
    c.set_source(g)
def _rgrad(c, cx, cy, r0, r1, stops, fx=None, fy=None):
    g = cairo.RadialGradient(fx if fx is not None else cx, fy if fy is not None else cy, r0, cx, cy, r1)
    for o, col in stops:
        if len(col) == 4: g.add_color_stop_rgba(o, col[0] / 255, col[1] / 255, col[2] / 255, col[3])
        else: g.add_color_stop_rgb(o, *[v / 255 for v in col])
    c.set_source(g)
def base(w, h):
    key = (w, h)
    if key in _CACHE: return _CACHE[key]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    c.scale(w / 800.0, h / 450.0)
    # rounded screen clip
    r = 18; c.new_path(); c.arc(800 - r, r, r, -math.pi / 2, 0); c.arc(800 - r, 450 - r, r, 0, math.pi / 2); c.arc(r, 450 - r, r, math.pi / 2, math.pi); c.arc(r, r, r, math.pi, 1.5 * math.pi); c.close_path(); c.clip()
    c.set_source_rgb(0.05, 0.05, 0.06); c.paint()
    # peritoneal background: parietal peritoneum, warm pink
    _rgrad(c, 400, 230, 20, 420, [(0, (222, 150, 140)), (1, (120, 50, 48))]); c.rectangle(0, 0, 800, 450); c.fill()
    # diaphragm/ anterior wall shadow at top
    _grad(c, 0, 0, 0, 90, [(0, (90, 35, 35)), (1, (170, 90, 85))]); c.rectangle(0, 0, 800, 80); c.fill()
    # --- LIVER: right lobe and segment IV fill the upper field, rounded lobar convexities, free edge low
    c.new_path(); c.move_to(-20, 20); c.line_to(820, 20); c.line_to(820, 300)
    c.curve_to(760, 318, 700, 300, 640, 290)       # right lobe edge (lateral)
    c.curve_to(560, 280, 470, 300, 400, 312)       # edge beneath the gallbladder bed
    c.curve_to(330, 322, 280, 300, 230, 296)       # segment IV edge
    c.curve_to(160, 292, 80, 310, -20, 300); c.close_path()
    _grad(c, 0, 20, 0, 320, [(0, (88, 26, 26)), (0.6, (126, 40, 36)), (1, (150, 54, 46))]); c.fill_preserve()
    c.set_source_rgba(0.3, 0.08, 0.08, 0.9); c.set_line_width(2.5); c.stroke()
    # lobar convexity shading
    for (x, y, rx, ry, a) in [(620, 150, 220, 90, 0.16), (230, 170, 150, 70, 0.12)]:
        c.save(); c.translate(x, y); c.scale(rx, ry); _rgrad(c, 0, 0, 0, 1, [(0, (255, 225, 220, a)), (1, (255, 225, 220, 0))]); c.arc(0, 0, 1, 0, 6.3); c.fill(); c.restore()
    # falciform ligament / ligamentum teres: fatty fold descending to the liver edge at left
    c.new_path(); c.move_to(120, 20); c.curve_to(135, 120, 150, 220, 160, 298); c.set_line_width(22); c.set_source_rgb(0.92, 0.8, 0.52); c.stroke()
    c.new_path(); c.move_to(120, 20); c.curve_to(135, 120, 150, 220, 160, 298); c.set_line_width(7); c.set_source_rgb(0.98, 0.9, 0.7); c.stroke()
    # --- OMENTUM (fatty lobules, lower left) and DUODENUM (pink, lower middle)
    c.new_path(); c.move_to(-20, 350); c.curve_to(100, 330, 200, 350, 270, 395); c.curve_to(300, 420, 300, 470, 300, 470); c.line_to(-20, 470); c.close_path()
    _grad(c, 0, 330, 0, 450, [(0, (238, 206, 120)), (1, (205, 160, 80))]); c.fill()
    for (x, y, rr) in [(30, 380, 24), (90, 365, 28), (150, 390, 26), (215, 410, 26), (70, 425, 28), (250, 440, 22), (150, 440, 26)]:
        _rgrad(c, x - 6, y - 6, 2, rr, [(0, (252, 232, 160)), (1, (220, 176, 90))]); c.arc(x, y, rr, 0, 6.3); c.fill()
    c.new_path(); c.move_to(240, 470); c.curve_to(300, 400, 420, 380, 520, 395); c.curve_to(600, 408, 650, 440, 670, 470); c.close_path()
    _grad(c, 0, 380, 0, 470, [(0, (226, 150, 140)), (1, (180, 100, 95))]); c.fill()
    # hepatoduodenal ligament fat behind Calot's triangle
    c.new_path(); c.move_to(250, 300); c.curve_to(300, 330, 330, 360, 340, 400); c.line_to(230, 400); c.close_path()
    c.set_source_rgba(0.9, 0.76, 0.5, 0.8); c.fill()
    # --- COMMON BILE DUCT (vertical, pale green-yellow) and CYSTIC DUCT joining it; CYSTIC ARTERY above
    c.new_path(); c.move_to(252, 300); c.curve_to(262, 345, 272, 385, 284, 440); c.set_line_width(26); c.set_source_rgb(0.78, 0.8, 0.56); c.stroke()
    c.new_path(); c.move_to(366, 350); c.curve_to(336, 358, 300, 362, 268, 362); c.set_line_width(15); c.set_source_rgb(0.86, 0.82, 0.6); c.stroke()
    c.new_path(); c.move_to(256, 324); c.curve_to(300, 330, 340, 326, 380, 312); c.set_line_width(6); c.set_source_rgb(0.74, 0.16, 0.16); c.stroke()
    # --- GALLBLADDER: fundus retracted up over the liver (top right), body down-left, Hartmann's pouch pulled laterally
    c.new_path()
    c.move_to(370, 346)                         # neck (narrow), into the cystic duct
    c.curve_to(352, 318, 372, 290, 404, 292)    # Hartmann's pouch bulge
    c.curve_to(430, 294, 450, 270, 480, 240)    # upper border of the body
    c.curve_to(520, 196, 560, 150, 610, 122)    # widening toward the fundus
    c.curve_to(660, 96, 720, 118, 722, 170)     # broad fundus dome
    c.curve_to(724, 220, 680, 250, 630, 270)
    c.curve_to(560, 300, 500, 330, 450, 350)    # lower border of the body
    c.curve_to(420, 362, 392, 366, 370, 346); c.close_path()
    _rgrad(c, 620, 190, 10, 240, [(0, (156, 182, 126)), (0.55, (112, 144, 98)), (1, (70, 98, 74))], fx=600, fy=170); c.fill_preserve()
    c.set_source_rgba(0.18, 0.28, 0.18, 0.95); c.set_line_width(2.5); c.stroke()
    # serosal vessels
    c.set_source_rgba(0.72, 0.25, 0.25, 0.55); c.set_line_width(1.6)
    for pts in [((420, 322), (490, 290), (560, 240), (640, 190)), ((460, 340), (540, 312), (610, 280), (690, 220)), ((470, 280), (530, 220), (590, 170), (660, 130))]:
        c.new_path(); c.move_to(*pts[0]); c.curve_to(*pts[1], *pts[2], *pts[3]); c.stroke()
    c.save(); c.translate(650, 150); c.rotate(-0.5); c.scale(55, 18); _rgrad(c, 0, 0, 0, 1, [(0, (240, 255, 230, 0.35)), (1, (240, 255, 230, 0))]); c.arc(0, 0, 1, 0, 6.3); c.fill(); c.restore()
    # peritoneal fold (cut edge) along the gallbladder-liver junction
    c.new_path(); c.move_to(404, 292); c.curve_to(480, 300, 580, 285, 690, 240); c.set_line_width(3); c.set_source_rgba(0.95, 0.85, 0.8, 0.6); c.stroke()
    # scope vignette (circular field)
    _rgrad(c, 400, 225, 300, 450, [(0, (0, 0, 0, 0)), (0.55, (0, 0, 0, 0.6)), (1, (0, 0, 0, 1))]); c.rectangle(0, 0, 800, 450); c.fill()
    im = Image.frombuffer("RGBA", (w, h), bytes(s.get_data()), "raw", "BGRA", 0, 1).copy()
    _CACHE[key] = im; return im
def tools(d, box, k_mix, t=0.0):
    """Instruments in PIL: fundus grasper from upper right, Hartmann's-pouch grasper from lower left."""
    x0, y0, x1, y1 = box; sx, sy = (x1 - x0) / 800.0, (y1 - y0) / 450.0
    P = lambda x, y: (x0 + x * sx, y0 + y * sy)
    sw = math.sin(t * 2) * 5
    col, dk = k_mix((205, 212, 220)), k_mix((70, 78, 90)); w = max(3, int(16 * sx)); j = max(2, int(6 * sx))
    for (a, b, tip1, tip2) in [((820, 20), (712 + sw, 126), (696 + sw, 118), (706 + sw, 142)),     # fundus grasper, cephalad
                               ((820, 450), (392 - sw, 318), (378 - sw, 306), (380 - sw, 328)),   # Hartmann's pouch, lateral
                               ((120, -20), (318 + sw, 338), (306 + sw, 350), (326 + sw, 352))]:  # dissector in Calot's triangle
        d.line([P(*a), P(*b)], fill=dk, width=w + 4); d.line([P(*a), P(*b)], fill=col, width=w)
        d.line([P(*b), P(*tip1)], fill=dk, width=j); d.line([P(*b), P(*tip2)], fill=dk, width=j)
