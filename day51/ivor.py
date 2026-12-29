"""Day 51 · Ivor Lewis carousel (7 slides) + Facebook slideshow. Upper GI theme. Photo placeholder until Ujjwal sends one.
Sources: Dictionary of Welsh Biography (biography.wales); Plarr's Lives (RCS England); LITFL; Rucker et al, Ann Thorac Surg 2024."""
import os, sys, subprocess
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/tools/tools")
import brand
from brand import *
import carousel as C
from carousel import W, H, MW
from PIL import Image, ImageDraw
import cairocffi as cairo

OUT = "/home/claude/day51"; TAG = "SURGEON STORIES"; NAME = "Ivor Lewis"; SHORT = "Lewis"; TOTAL = 7
PHOTO = f"{OUT}/lewis.jpg"; PHOTO7 = f"{OUT}/lewis7.jpg"
CREDIT = os.environ.get("LEWIS_CREDIT", "credit to be confirmed")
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

def two_incisions(w=920, h=600):
    """Front view: stage 1 upper midline laparotomy, stage 2 right thoracotomy; gastric tube up into the right chest."""
    s, c = cs(w, h)
    # torso
    c.set_source_rgb(0.93, 0.89, 0.85)
    c.move_to(330, 0); c.curve_to(250, 20, 190, 60, 180, 140); c.line_to(200, 600); c.line_to(720, 600); c.line_to(740, 140)
    c.curve_to(730, 60, 670, 20, 590, 0); c.close_path(); c.fill()
    # ribs (light)
    c.set_source_rgba(0.80, 0.74, 0.70, 0.8); c.set_line_width(5)
    for i in range(6):
        y = 110 + i * 40
        c.move_to(450, y); c.curve_to(380, y + 10, 300, y + 30, 230, y + 60); c.stroke()
        c.move_to(470, y); c.curve_to(540, y + 10, 620, y + 30, 690, y + 60); c.stroke()
    # oesophagus remnant + gastric tube pulled up on the patient's right (viewer's left)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(*STOM_D); c.set_line_width(42); c.move_to(455, 30); c.line_to(452, 150); c.stroke()
    c.set_source_rgb(*ESO); c.set_line_width(34); c.move_to(455, 30); c.line_to(452, 150); c.stroke()
    c.move_to(452, 150); c.curve_to(440, 240, 470, 360, 520, 470)
    c.set_source_rgb(*STOM_D); c.set_line_width(66); c.stroke_preserve(); c.set_source_rgb(*STOM); c.set_line_width(58); c.stroke()
    # anastomosis in the chest
    c.set_source_rgb(0.15, 0.15, 0.15)
    for dx in (-18, -6, 6, 18): c.arc(452 + dx, 152, 3.5, 0, 6.3); c.fill()
    # incisions (yellow with black border)
    def cut(path):
        c.set_line_width(16); c.set_source_rgb(0.08, 0.08, 0.08); path(); c.stroke()
        c.set_line_width(9); c.set_source_rgb(1.0, 0.84, 0.04); path(); c.stroke()
    cut(lambda: (c.move_to(460, 330), c.line_to(460, 560)))                                   # laparotomy
    cut(lambda: (c.move_to(300, 250), c.curve_to(260, 210, 230, 160, 220, 110)))             # right thoracotomy
    return topil(s, w, h)

slides = []
slides.append(C.cover(NAME, "1895–1982", "Two incisions that changed oesophageal surgery",
                      photo=PHOTO if HAVE_PHOTO else None, total=TOTAL, short=SHORT, tag=TAG))
im, d, y = content(2, "WHO HE WAS", "A farmer's son from Wales")
bullets(d, 80, y, ["Born 27 October 1895 in Llanddeusant, Carmarthenshire, the only child of a farmer",
                   "Preclinical studies in Cardiff, then University College Hospital, London",
                   "Liston Gold Medal; MB BS 1921, MD 1924, MS 1930",
                   "Resident surgical officer at Lewisham Hospital, 1922–30"], sans(38), MW)
slides.append(im)
im, d, y = content(3, "A PIONEER", "Surgeon and medical director in London")
y = callout(d, y, "1939: the first pulmonary embolectomy in Great Britain")
bullets(d, 80, y, ["Surgeon and medical director, North Middlesex Hospital",
                   "Invited to operate and teach in the United States and Europe",
                   "FRCS by election, 1948"], sans(38), MW)
slides.append(im)
im, d, y = content(4, "1946 · THE OPERATION", "Abdomen, then right chest")
dg = two_incisions(); im.paste(dg, (80, y - 30), dg)
d.text((640, y + 400), "1 · Laparotomy:", font=sans(28, "Bold"), fill=FG); d.text((640, y + 438), "free the stomach", font=ital(28), fill=MUTED)
d.text((90, y + 40), "2 · Right", font=sans(28, "Bold"), fill=FG); d.text((90, y + 78), "thoracotomy", font=sans(28, "Bold"), fill=FG)
d.text((610, y + 110), "join in the chest", font=ital(28), fill=MUTED)
para(d, 80, y + 590, "Hunterian Lecture, Royal College of Surgeons of England, 10 January 1946: resect the tumour and rebuild at once, with the stomach.", sans(34), FG, MW, 10)
d.text((80, H - 175), "Schematic", font=sans(26, "Medium"), fill=MUTED)
slides.append(im)
im, d, y = content(5, "IT SPREAD", "From London to the world")
y = callout(d, y, "1956: Humphrey Bogart had an Ivor Lewis oesophagectomy for a mid-oesophageal cancer")
bullets(d, 80, y, ["Immediate reconstruction replaced staged operations",
                   "Two standard incisions, easy to teach",
                   "Today the most used approach for oesophagectomy worldwide, now often minimally invasive"], sans(38), MW)
slides.append(im)
im, d, y = content(6, "LEGACY", "He went home to Wales")
y = bullets(d, 80, y, ["1951: moved to North Wales so his four children could have a Welsh education",
                       "Surgeon in Rhyl and at the chest hospitals of Abergele and Llangwyfan",
                       "Died 11 September 1982 in St Asaph; a memorial lecture bears his name"], sans(38), MW)
d.line([80, y, W - 80, y], fill=RULE, width=3)
d.text((80, y + 40), "Follow for a story every day", font=ital(44), fill=SAGE)
slides.append(im)
slides.append(C.photo_slide(NAME, SHORT, PHOTO7, 7, TOTAL, "Ivor Lewis, Welsh surgeon", CREDIT, tag=TAG, box_h=820))

for i, s in enumerate(slides, 1): s.save(f"{OUT}/IL_{i}.jpg", quality=92)
sheet = Image.new("RGB", (360 * 7, 450), "white")
for i, s in enumerate(slides): sheet.paste(s.resize((360, 450)), (i * 360, 0))
sheet.save(f"{OUT}/IL_sheet.jpg", quality=85)
if "video" in sys.argv:
    files = []
    for i, s in enumerate(slides, 1):
        cv = Image.new("RGB", (1080, 1920), BG); cv.paste(s, (0, (1920 - 1350) // 2)); p = f"{OUT}/w_il_v{i}.png"; cv.save(p); files.append(p)
    args = []; [args.extend(["-loop", "1", "-t", "5.4", "-i", f]) for f in files]
    fc = ""; last = "[0:v]"; off = 5.0
    for i in range(1, 7):
        fc += f"{last}[{i}:v]xfade=transition=fade:duration=0.4:offset={off:.1f}[x{i}];"; last = f"[x{i}]"; off += 5.0
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", fc.rstrip(";"), "-map", last, "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "20", "-pix_fmt", "yuv420p", f"{OUT}/IL_slideshow.tmp.mp4"], check=True)
    os.rename(f"{OUT}/IL_slideshow.tmp.mp4", f"{OUT}/IL_slideshow.mp4")
print("ok")
