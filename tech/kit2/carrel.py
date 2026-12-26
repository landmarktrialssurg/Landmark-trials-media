"""Day 49 · Alexis Carrel carousel (7 slides, 1080x1350) + Facebook slideshow. Upper GI theme."""
import os, sys, math, subprocess
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/tools/tools")
import brand
from brand import *
import carousel as C
from carousel import W, H, MW
from PIL import Image, ImageDraw
import cairocffi as cairo

OUT = "/home/claude/day49"; TAG = "NOBEL LAUREATES"; NAME = "Alexis Carrel"; SHORT = "Carrel"; TOTAL = 7
PHOTO = f"{OUT}/carrel.jpg"
CREDIT = "Bain News Service, George Grantham Bain Collection, Library of Congress (public domain), via Wikimedia Commons"

def content(n, tag, title):
    im, d = C.slide(tag, n, TOTAL, SHORT, "Nobel Laureates")
    y = para(d, 80, 185, title, serif(76), FG, MW - 260, 6) + 40
    return im, d, y

def callout(d, y, text, on=True, h=None):
    lines = wrap(d, text, sans(36, "Bold"), MW - 80); h = h or 60 + len(lines) * 50
    popcard(d, [80, y, W - 80, y + h], on=on)
    yy = y + 30
    for l in lines: d.text((120, yy), l, font=sans(36, "Bold"), fill=INK); yy += 50
    return y + h + 40

slides = []
# 1 cover
slides.append(C.cover(NAME, "1873–1944", "He taught surgery to sew blood vessels", photo=PHOTO, crop=(170, 250, 830, 1100), total=TOTAL, short=SHORT, tag=TAG))
# 2 who he was
im, d, y = content(2, "WHO HE WAS", "A young surgeon from Lyon")
bullets(d, 80, y, ["Born in Sainte-Foy-lès-Lyon, France, in 1873", "Studied medicine at the University of Lyon",
                   "Left France for Chicago, working with Charles Guthrie", "Joined the new Rockefeller Institute, New York, in 1906"], sans(38), MW)
slides.append(im)
# 3 1894
im, d, y = content(3, "1894", "A president bleeds to death")
y = callout(d, y, "President Sadi Carnot was stabbed in Lyon. His torn portal vein could not be repaired.")
para(d, 80, y, "Carrel decided vessels must be sewn. He practised with the finest needles and thread, reportedly with lessons from an embroideress, and published his method in 1902.", sans(38), FG, MW, 12)
slides.append(im)

# 4 triangulation diagram (cairo)
def tri_diagram(w=920, h=470):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    def rgb(t, a=1): c.set_source_rgba(t[0] / 255, t[1] / 255, t[2] / 255, a)
    cy = 190; xs = [150, 460, 770]; R = 105
    # 1: round cut vessel end with 3 stay sutures
    vessel_out = (176, 52, 48); vessel_in = (236, 160, 150)
    for i, cx in enumerate(xs):
        if i == 0:
            rgb(vessel_out); c.arc(cx, cy, R, 0, 2 * math.pi); c.fill(); rgb(vessel_in); c.arc(cx, cy, R - 22, 0, 2 * math.pi); c.fill()
            pts = [(cx + R * math.cos(a), cy + R * math.sin(a)) for a in (-math.pi / 2, math.pi / 6, 5 * math.pi / 6)]
        else:
            k = 1.0
            pts = [(cx + (R + 25) * math.cos(a), cy + (R + 25) * math.sin(a)) for a in (-math.pi / 2, math.pi / 6, 5 * math.pi / 6)]
            rgb(vessel_out); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path(); c.set_line_width(22); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
            rgb(vessel_in); c.fill()
        # stay sutures
        for (px, py) in pts:
            ang = math.atan2(py - cy, px - cx); ex, ey = px + 55 * math.cos(ang), py + 55 * math.sin(ang)
            c.set_source_rgb(0.08, 0.08, 0.08); c.set_line_width(4); c.move_to(px, py); c.line_to(ex, ey); c.stroke()
            c.arc(ex, ey, 7, 0, 2 * math.pi); c.fill()
        if i == 2:   # running suture along each straight side
            c.set_source_rgb(0.08, 0.08, 0.08); c.set_line_width(3)
            for a, b in ((0, 1), (1, 2), (2, 0)):
                (x0, y0), (x1, y1) = pts[a], pts[b]
                for q in range(1, 7):
                    f = q / 7; mx, my = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
                    nx, ny = -(y1 - y0), (x1 - x0); L = math.hypot(nx, ny); nx, ny = nx / L * 16, ny / L * 16
                    c.move_to(mx - nx, my - ny); c.line_to(mx + nx, my + ny); c.stroke()
    # arrows
    c.set_source_rgb(47 / 255, 58 / 255, 74 / 255); c.set_line_width(5)
    for x in (300, 610):
        c.move_to(x - 25, cy); c.line_to(x + 15, cy); c.stroke(); c.move_to(x + 25, cy); c.line_to(x + 8, cy - 12); c.line_to(x + 8, cy + 12); c.close_path(); c.fill()
    return Image.frombuffer("RGBA", (w, h), bytes(s.get_data()), "raw", "BGRA", 0, 1)

im, d, y = content(4, "THE TRIANGULATION", "Three stitches turn a circle into a triangle")
dg = tri_diagram(); im.paste(dg, (80, y + 10), dg)
for x, lab in ((230, "Three stay sutures"), (540, "Pull: a triangle"), (850, "Sew 3 straight sides")):
    d.text((x, y + 370), lab, font=sans(30, "Bold"), fill=FG, anchor="mm")
para(d, 80, y + 440, "Straight edges are easy to sew evenly, with the inner layers turned to meet each other. The principle is still taught for vascular anastomosis.", sans(36), FG, MW, 10)
d.text((80, H - 175), "Schematic", font=sans(26, "Medium"), fill=MUTED)
slides.append(im)
# 5 Nobel 1912
im, d, y = content(5, "NOBEL PRIZE · 1912", "Vessels, organs, and the war")
y = callout(d, y, "Nobel Prize 1912: for his work on vascular suture and the transplantation of blood vessels and organs")
bullets(d, 80, y, ["World War I: the Carrel–Dakin method, wounds irrigated with Dakin's antiseptic solution",
                   "1930s: an organ perfusion pump built with aviator Charles Lindbergh"], sans(38), MW)
slides.append(im)
# 6 legacy
im, d, y = content(6, "LEGACY", "A brilliant and troubling legacy")
y = bullets(d, 80, y, ["Every vascular anastomosis and organ transplant builds on his suture",
                       "His 1935 book 'Man, the Unknown' promoted eugenics",
                       "In 1941 he led a Vichy-backed foundation; he died in Paris in 1944, before facing collaboration charges"], sans(38), MW)
d.line([80, y, W - 80, y], fill=RULE, width=3)
d.text((80, y + 40), "Follow for a story every day", font=ital(44), fill=SAGE)
slides.append(im)
# 7 photo
slides.append(C.photo_slide(NAME, SHORT, PHOTO, 7, TOTAL, "Dr. Alexis Carrel, photographed by the Bain News Service", CREDIT, tag=TAG, box_h=820))

for i, s in enumerate(slides, 1):
    s.save(f"{OUT}/AC_{i}.jpg", quality=92); s.save(f"{OUT}/w_ac_{i}.png")
sheet = Image.new("RGB", (360 * 7, 450), "white")
for i, s in enumerate(slides): sheet.paste(s.resize((360, 450)), (i * 360, 0))
sheet.save(f"{OUT}/AC_sheet.jpg", quality=85)

if "video" in sys.argv:   # Facebook slideshow: 1080x1920 organ canvas, 5 s per slide, 0.4 s crossfades
    files = []
    for i, s in enumerate(slides, 1):
        cv = Image.new("RGB", (1080, 1920), BG); cv.paste(s, (0, (1920 - 1350) // 2)); p = f"{OUT}/w_ac_v{i}.png"; cv.save(p); files.append(p)
    args = []; [args.extend(["-loop", "1", "-t", "5.4", "-i", f]) for f in files]
    fc = ""; last = "[0:v]"; off = 5.0
    for i in range(1, 7):
        fc += f"{last}[{i}:v]xfade=transition=fade:duration=0.4:offset={off:.1f}[x{i}];"; last = f"[x{i}]"; off += 5.0
    fc = fc.rstrip(";")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", fc, "-map", last, "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "20", "-pix_fmt", "yuv420p", f"{OUT}/AC_slideshow.tmp.mp4"], check=True)
    os.rename(f"{OUT}/AC_slideshow.tmp.mp4", f"{OUT}/AC_slideshow.mp4")
print("ok")
