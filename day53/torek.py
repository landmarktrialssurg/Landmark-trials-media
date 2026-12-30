"""Day 53 · Franz Torek carousel. Sources: Ellis H, Br J Hosp Med 2008;69:529; Dubecz A, Schwartz SI, Ann Thorac Surg 2008;85:1497-9; Kun L, Thorac Cardiovasc Surg 2013;61:460-3; PubMed 28035515 (insufflation anaesthesia)."""
import os, sys, subprocess
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/tools/tools")
import brand
from brand import *
import carousel as C
from carousel import W, H, MW
from PIL import Image, ImageDraw
import cairocffi as cairo

OUT = "/home/claude/day53"; TAG = "SURGEON STORIES"; NAME = "Franz Torek"; SHORT = "Torek"; TOTAL = 7
PHOTO = f"{OUT}/torek.jpg"; PHOTO7 = f"{OUT}/torek7.jpg"
CREDIT = os.environ.get("TOREK_CREDIT", "credit to be confirmed")
HAVE_PHOTO = os.path.exists(PHOTO)
if not os.path.exists(PHOTO7):
    ph = Image.new("RGB", (800, 1000), (200, 205, 212)); pd = ImageDraw.Draw(ph)
    pd.ellipse([250, 180, 550, 480], fill=(170, 176, 186)); pd.rounded_rectangle([170, 520, 630, 1000], 160, fill=(170, 176, 186))
    pd.text((400, 940), "PHOTO TO COME", font=sans(44, "Bold"), fill=(110, 116, 126), anchor="mm"); ph.save(PHOTO7)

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
STOM = (0.93, 0.66, 0.62); STOM_D = (0.62, 0.30, 0.30); ESO = (0.90, 0.72, 0.68)

def torek_op(w=920, h=640):
    """Front view: oesophagus removed from the chest; cervical oesophagostomy and gastrostomy joined by an external rubber tube."""
    s, c = cs(w, h)
    c.set_source_rgb(0.93, 0.89, 0.85)
    c.move_to(400, 0); c.line_to(520, 0); c.line_to(530, 90); c.curve_to(640, 100, 730, 130, 750, 200); c.line_to(730, 640); c.line_to(190, 640); c.line_to(170, 200)
    c.curve_to(190, 130, 280, 100, 390, 90); c.close_path(); c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    # stump in neck to a stoma on the left side of the neck (viewer's right)
    c.set_source_rgb(*STOM_D); c.set_line_width(36); c.move_to(462, 0); c.curve_to(462, 50, 480, 80, 520, 95); c.stroke()
    c.set_source_rgb(*ESO); c.set_line_width(28); c.move_to(462, 0); c.curve_to(462, 50, 480, 80, 520, 95); c.stroke()
    # missing thoracic oesophagus (dashed ghost)
    c.set_source_rgba(0.6, 0.3, 0.3, 0.5); c.set_line_width(4); c.set_dash([10, 10]); c.move_to(462, 110); c.curve_to(458, 250, 470, 380, 500, 470); c.stroke(); c.set_dash([])
    # stomach with gastrostomy
    c.set_source_rgb(*STOM_D); c.arc(540, 520, 74, 0, 6.3); c.fill(); c.set_source_rgb(*STOM); c.arc(540, 520, 66, 0, 6.3); c.fill()
    c.set_source_rgb(*STOM_D); c.set_line_width(14); c.move_to(590, 500); c.line_to(660, 470); c.stroke()
    # external rubber tube from neck stoma to gastrostomy, outside the chest wall
    c.set_line_width(14); c.set_source_rgb(0.08, 0.08, 0.08)
    path = lambda: (c.move_to(525, 95), c.curve_to(780, 120, 840, 330, 660, 470))
    path(); c.stroke(); c.set_line_width(8); c.set_source_rgb(1.0, 0.84, 0.04); path(); c.stroke()
    # left thoracotomy incision (on patient's left = viewer's right), yellow/black
    for lw, col in ((14, (0.08, 0.08, 0.08)), (7, (0.93, 0.62, 0.55))):
        c.set_line_width(lw); c.set_source_rgb(*col); c.move_to(560, 330); c.curve_to(620, 300, 680, 270, 720, 220); c.stroke()
    return topil(s, w, h)

slides = []
slides.append(C.cover(NAME, "1861–1938", "The first to remove a cancer of the thoracic oesophagus",
                      photo=PHOTO if HAVE_PHOTO else None, total=TOTAL, short=SHORT, tag=TAG))
im, d, y = content(2, "WHO HE WAS", "From Breslau to New York")
bullets(d, 80, y, ["Born in Breslau, Germany, in 1861",
                   "His family emigrated to New York when he was 11",
                   "Surgeon at the German Hospital, New York, now Lenox Hill Hospital",
                   "Known as a skilled and sympathetic doctor"], sans(38), MW)
slides.append(im)
im, d, y = content(3, "THE PROBLEM", "Open the chest, the lung collapses")
y = callout(d, y, "1904: Sauerbruch operated inside a negative-pressure chamber to keep the lungs open")
bullets(d, 80, y, ["In New York, Meltzer and Auer blew air down a tube into the trachea instead: insufflation",
                   "Willy Meyer and Torek, at the German Hospital, took it into the chest"], sans(38), MW)
slides.append(im)
im, d, y = content(4, "MARCH 1913", "Out through the left chest")
dg = torek_op(); im.paste(dg, (80, y - 30), dg)
d.text((90, y + 40), "Neck stoma", font=sans(28, "Bold"), fill=FG); d.text((90, y + 260), "Oesophagus", font=sans(28, "Bold"), fill=FG); d.text((90, y + 296), "removed", font=sans(28, "Bold"), fill=FG)
d.text((90, y + 520), "Gastrostomy", font=sans(28, "Bold"), fill=FG)
d.text((875, y + 120), "Rubber tube,", font=sans(26, "Bold"), fill=FG); d.text((875, y + 154), "outside", font=sans(26, "Bold"), fill=FG)
para(d, 80, y + 640, "A 67-year-old woman with cancer just below the aortic arch. No reconstruction: a tube outside the body joined her neck to her stomach.", sans(34), FG, MW, 10)
d.text((80, H - 175), "Schematic", font=sans(26, "Medium"), fill=MUTED)
slides.append(im)
im, d, y = content(5, "THE RESULT", "She lived about 13 more years")
y = callout(d, y, "The first patient to survive removal of a cancer of the thoracic oesophagus")
bullets(d, 80, y, ["She was fed through the gastrostomy, joined to her neck by the tube",
                   "Torek reported the case in 1913",
                   "1913 is called the 'annus mirabilis' of oesophageal surgery"], sans(38), MW)
slides.append(im)
im, d, y = content(6, "LEGACY", "Proof that it could be done")
y = bullets(d, 80, y, ["Joining the stomach to the oesophagus inside the chest came later: Adams and Phemister, 1938; Ivor Lewis, 1946",
                       "Wrote on why oesophageal cancer surgery failed, and how to do better",
                       "Died of heart failure on holiday in Vienna, September 1938"], sans(38), MW)
d.line([80, y, W - 80, y], fill=RULE, width=3)
d.text((80, y + 40), "Follow for a story every day", font=ital(44), fill=SAGE)
slides.append(im)
slides.append(C.photo_slide(NAME, SHORT, PHOTO7, 7, TOTAL, "Franz Torek, New York surgeon", CREDIT, tag=TAG, box_h=820))

for i, s in enumerate(slides, 1): s.save(f"{OUT}/FT_{i}.jpg", quality=92)
sheet = Image.new("RGB", (360 * 7, 450), "white")
for i, s in enumerate(slides): sheet.paste(s.resize((360, 450)), (i * 360, 0))
sheet.save(f"{OUT}/FT_sheet.jpg", quality=85)
if "video" in sys.argv:
    files = []
    for i, s in enumerate(slides, 1):
        cv = Image.new("RGB", (1080, 1920), BG); cv.paste(s, (0, (1920 - 1350) // 2)); p = f"{OUT}/w_ft_v{i}.png"; cv.save(p); files.append(p)
    args = []; [args.extend(["-loop", "1", "-t", "5.4", "-i", f]) for f in files]
    fc = ""; last = "[0:v]"; off = 5.0
    for i in range(1, 7):
        fc += f"{last}[{i}:v]xfade=transition=fade:duration=0.4:offset={off:.1f}[x{i}];"; last = f"[x{i}]"; off += 5.0
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", fc.rstrip(";"), "-map", last, "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "20", "-pix_fmt", "yuv420p", f"{OUT}/FT_slideshow.tmp.mp4"], check=True)
    os.rename(f"{OUT}/FT_slideshow.tmp.mp4", f"{OUT}/FT_slideshow.mp4")
print("ok")
