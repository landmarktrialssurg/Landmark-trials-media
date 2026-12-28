"""Day 50 · César Roux carousel (7 slides) + Facebook slideshow. Upper GI theme. Photo: roux.jpg (placeholder until Ujjwal sends one)."""
import os, sys, math, subprocess
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/tools/tools")
import brand
from brand import *
import carousel as C
from carousel import W, H, MW
from PIL import Image, ImageDraw
import cairocffi as cairo

OUT = "/home/claude/day50"; TAG = "SURGEON STORIES"; NAME = "César Roux"; SHORT = "Roux"; TOTAL = 7
PHOTO = f"{OUT}/roux.jpg"
CREDIT = os.environ.get("ROUX_CREDIT", "Photo: credit to be confirmed")
if not os.path.exists(PHOTO):   # placeholder
    ph = Image.new("RGB", (800, 1000), (200, 205, 212)); pd = ImageDraw.Draw(ph)
    pd.ellipse([250, 180, 550, 480], fill=(170, 176, 186)); pd.rounded_rectangle([170, 520, 630, 1000], 160, fill=(170, 176, 186))
    pd.text((400, 940), "PHOTO TO COME", font=sans(44, "Bold"), fill=(110, 116, 126), anchor="mm"); ph.save(PHOTO)

def content(n, tag, title):
    im, d = C.slide(tag, n, TOTAL, SHORT, "Surgeon Stories")
    y = para(d, 80, 185, title, serif(76), FG, MW - 260, 6) + 40
    return im, d, y
def callout(d, y, text, on=True):
    lines = wrap(d, text, sans(36, "Bold"), MW - 80); h = 60 + len(lines) * 50
    popcard(d, [80, y, W - 80, y + h], on=on); yy = y + 30
    for l in lines: d.text((120, yy), l, font=sans(36, "Bold"), fill=INK); yy += 50
    return y + h + 40

def cs(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)
def topil(s, w, h): return Image.frombuffer("RGBA", (w, h), bytes(s.get_data()), "raw", "BGRA", 0, 1)
STOM = (0.93, 0.66, 0.62); STOM_D = (0.62, 0.30, 0.30); BOW = (0.96, 0.74, 0.62); BOW_D = (0.66, 0.38, 0.30)
def tube(c, pts, w, fill, edge):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_source_rgb(*edge); c.set_line_width(w + 8); c.stroke_preserve(); c.set_source_rgb(*fill); c.set_line_width(w); c.stroke()
def roux_y_diagram(w=920, h=520):
    s, c = cs(w, h)
    # gastric remnant / oesophagus at top
    tube(c, [(300, 20), (300, 120)], 46, (0.93, 0.75, 0.70), STOM_D)
    c.move_to(240, 120); c.curve_to(200, 220, 280, 300, 380, 280); c.curve_to(460, 260, 440, 160, 360, 120); c.close_path()
    c.set_source_rgb(*STOM); c.fill_preserve(); c.set_source_rgb(*STOM_D); c.set_line_width(4); c.stroke()
    # Roux limb from remnant down to Y
    tube(c, [(360, 270), (420, 330), (520, 380), (600, 430)], 40, BOW, BOW_D)
    # biliopancreatic limb joining at Y
    tube(c, [(140, 360), (260, 420), (420, 450), (600, 440)], 40, BOW, BOW_D)
    # common channel
    tube(c, [(600, 438), (760, 450), (880, 490)], 40, BOW, BOW_D)
    c.set_source_rgb(0.1, 0.1, 0.1); c.arc(600, 438, 9, 0, 6.3); c.fill()
    return topil(s, w, h)
def antethoracic_diagram(w=920, h=560):
    s, c = cs(w, h)
    # body outline (front view, simplified)
    c.set_source_rgb(0.92, 0.88, 0.84); c.move_to(300, 0); c.line_to(620, 0); c.line_to(700, 560); c.line_to(220, 560); c.close_path(); c.fill()
    # blocked oesophagus (dashed inside chest)
    c.set_source_rgb(0.62, 0.30, 0.30); c.set_line_width(14); c.set_dash([18, 14]); c.move_to(460, 20); c.line_to(470, 360); c.stroke(); c.set_dash([])
    c.set_source_rgb(0.75, 0.2, 0.2); c.set_line_width(6)
    for d_ in (-18, 18): c.move_to(450 + d_, 180 - 18); c.line_to(470 - d_, 180 + 18); c.stroke()
    # stomach
    c.move_to(470, 360); c.curve_to(420, 440, 520, 520, 610, 470); c.curve_to(660, 420, 560, 360, 480, 355); c.close_path()
    c.set_source_rgb(*STOM); c.fill_preserve(); c.set_source_rgb(*STOM_D); c.set_line_width(4); c.stroke()
    # jejunal loop under the skin of the chest, from neck to stomach
    tube(c, [(460, 40), (380, 90), (330, 200), (330, 330), (380, 430), (470, 450)], 30, BOW, BOW_D)
    return topil(s, w, h)

slides = []
slides.append(C.cover(NAME, "1857–1934", "The surgeon behind the Y", photo=PHOTO, crop=(230, 250, 1050, 1300), total=TOTAL, short=SHORT, tag=TAG))
im, d, y = content(2, "WHO HE WAS", "A country boy who led Swiss surgery")
bullets(d, 80, y, ["Born in Mont-la-Ville, Switzerland, in 1857", "Trained in Bern under Theodor Kocher", "Chief surgeon in Lausanne from 1887",
                   "First holder of the chair of surgery, University of Lausanne"], sans(38), MW)
slides.append(im)
im, d, y = content(3, "1893 · THE Y", "A loop shaped like a letter Y")
dg = roux_y_diagram(); im.paste(dg, (80, y - 10), dg)
for (x, yy, lab) in ((560, y + 250, "Roux limb"), (130, y + 450, "biliopancreatic limb"), (720, y + 400, "Y join")):
    d.text((x, yy), lab, font=ital(28), fill=MUTED)
para(d, 80, y + 540, "Described in Revue de Chirurgie, 1893. Today it rebuilds the gut after gastrectomy, bile duct and pancreatic surgery, and in gastric bypass.", sans(34), FG, MW, 10)
slides.append(im)
im, d, y = content(4, "1907 · THE OESOPHAGUS", "The first oesophagus replacement")
dg = antethoracic_diagram(); im.paste(dg, (80, y - 20), dg)
d.text((170, y + 120), "jejunum under", font=ital(28), fill=MUTED); d.text((170, y + 155), "the chest skin", font=ital(28), fill=MUTED)
d.text((700, y + 160), "blocked by lye", font=ital(28), fill=MUTED)
para(d, 80, y + 560, "A boy with a caustic stricture got a jejunal loop under the skin of his chest, from neck to stomach. He lived about 40 more years.", sans(34), FG, MW, 10)
d.text((80, H - 175), "Schematic", font=sans(26, "Medium"), fill=MUTED)
slides.append(im)
im, d, y = content(5, "MORE FIRSTS", "Glands, appendix and goitre")
y = callout(d, y, "1926: the first successful removal of a phaeochromocytoma, seven months before Charles Mayo")
bullets(d, 80, y, ["Wrote on appendicitis in 1893 and 1905", "Campaigned for goitre prevention (1921)", "Opened the Clinique Rosemont in Lausanne, 1901"], sans(38), MW)
slides.append(im)
im, d, y = content(6, "LEGACY", "His name is in every Roux limb")
y = bullets(d, 80, y, ["Roux-en-Y after gastrectomy, oesophagectomy, Whipple and gastric bypass",
                       "His 1907 operation began oesophageal replacement",
                       "Lausanne's main hospital lecture hall and a street bear his name"], sans(38), MW)
d.line([80, y, W - 80, y], fill=RULE, width=3)
d.text((80, y + 40), "Follow for a story every day", font=ital(44), fill=SAGE)
slides.append(im)
slides.append(C.photo_slide(NAME, SHORT, f"{OUT}/roux7.jpg", 7, TOTAL, "César Roux, surgeon of Lausanne", CREDIT, tag=TAG, box_h=820))

for i, s in enumerate(slides, 1): s.save(f"{OUT}/CR_{i}.jpg", quality=92)
sheet = Image.new("RGB", (360 * 7, 450), "white")
for i, s in enumerate(slides): sheet.paste(s.resize((360, 450)), (i * 360, 0))
sheet.save(f"{OUT}/CR_sheet.jpg", quality=85)
if "video" in sys.argv:
    files = []
    for i, s in enumerate(slides, 1):
        cv = Image.new("RGB", (1080, 1920), BG); cv.paste(s, (0, (1920 - 1350) // 2)); p = f"{OUT}/w_cr_v{i}.png"; cv.save(p); files.append(p)
    args = []; [args.extend(["-loop", "1", "-t", "5.4", "-i", f]) for f in files]
    fc = ""; last = "[0:v]"; off = 5.0
    for i in range(1, 7):
        fc += f"{last}[{i}:v]xfade=transition=fade:duration=0.4:offset={off:.1f}[x{i}];"; last = f"[x{i}]"; off += 5.0
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", fc.rstrip(";"), "-map", last, "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "20", "-pix_fmt", "yuv420p", f"{OUT}/CR_slideshow.tmp.mp4"], check=True)
    os.rename(f"{OUT}/CR_slideshow.tmp.mp4", f"{OUT}/CR_slideshow.mp4")
print("ok")
