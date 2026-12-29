"""Day 52 · Hiroshi Akiyama carousel (7 slides) + Facebook slideshow.
Sources: SANU member page; Akiyama H et al, Ann Surg 1981;194:438-446 and 1994;220:364-373; Udagawa, Juntendo Med J 2008; Ann Gastroenterol Surg 2020 (3FL review)."""
import os, sys, subprocess
os.environ["ORGAN"] = "Upper GI"
sys.path.insert(0, "/home/claude/kit2"); sys.path.insert(0, "/home/claude/tools/tools")
import brand
from brand import *
import carousel as C
from carousel import W, H, MW
from PIL import Image, ImageDraw
import cairocffi as cairo

OUT = "/home/claude/day52"; TAG = "SURGEON STORIES"; NAME = "Hiroshi Akiyama"; SHORT = "Akiyama"; TOTAL = 7
PHOTO = f"{OUT}/akiyama.jpg"; PHOTO7 = f"{OUT}/akiyama7.jpg"
CREDIT = os.environ.get("AKIYAMA_CREDIT", "credit to be confirmed")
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

def three_fields(w=920, h=640):
    """Front view: neck, chest, abdomen fields with node stations; recurrent laryngeal nerve chain in yellow."""
    s, c = cs(w, h)
    c.set_source_rgb(0.93, 0.89, 0.85)
    c.move_to(400, 0); c.line_to(520, 0); c.line_to(530, 90); c.curve_to(640, 100, 730, 130, 750, 200); c.line_to(730, 640); c.line_to(190, 640); c.line_to(170, 200)
    c.curve_to(190, 130, 280, 100, 390, 90); c.close_path(); c.fill()
    # oesophagus
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(*STOM_D); c.set_line_width(40); c.move_to(462, 20); c.curve_to(458, 200, 470, 380, 500, 500); c.stroke()
    c.set_source_rgb(*ESO); c.set_line_width(32); c.move_to(462, 20); c.curve_to(458, 200, 470, 380, 500, 500); c.stroke()
    c.set_source_rgb(*STOM); c.arc(540, 540, 60, 0, 6.3); c.fill()
    # recurrent laryngeal nerves (yellow, black edge)
    for path in (lambda: (c.move_to(430, 20), c.line_to(430, 180), c.curve_to(430, 210, 400, 215, 395, 200)),
                 lambda: (c.move_to(494, 20), c.line_to(494, 230), c.curve_to(494, 270, 530, 270, 530, 245))):
        c.set_line_width(9); c.set_source_rgb(0.08, 0.08, 0.08); path(); c.stroke()
        c.set_line_width(5); c.set_source_rgb(1.0, 0.84, 0.04); path(); c.stroke()
    # fields
    fields = [(20, 150, (0.36, 0.55, 0.78)), (180, 430, (0.76, 0.44, 0.35)), (440, 630, (0.28, 0.46, 0.38))]
    for y0, y1, col in fields:
        c.set_source_rgba(*col, 0.13); c.rectangle(180, y0, 560, y1 - y0); c.fill()
        c.set_source_rgba(*col, 0.9); c.set_line_width(3); c.set_dash([12, 8]); c.rectangle(180, y0, 560, y1 - y0); c.stroke(); c.set_dash([])
    # nodes
    c.set_source_rgb(0.35, 0.42, 0.62)
    for x, y in [(380, 70), (545, 70), (360, 120), (560, 125), (410, 210), (520, 260), (440, 300), (500, 340), (430, 390), (520, 470), (580, 470), (600, 600), (470, 600)]:
        c.arc(x, y, 10, 0, 6.3); c.fill()
    return topil(s, w, h)

slides = []
slides.append(C.cover(NAME, "1931–2012", "The surgeon who opened the third field",
                      photo=PHOTO if HAVE_PHOTO else None, total=TOTAL, short=SHORT, tag=TAG))
im, d, y = content(2, "WHO HE WAS", "A Tokyo surgeon with one focus")
bullets(d, 80, y, ["Born in Chiba, Japan, in 1931",
                   "Led oesophageal surgery at Toranomon Hospital, Tokyo, for decades, and later became its director",
                   "Professor at the University of Tokyo from 1986",
                   "Trained a generation of Japanese oesophageal surgeons"], sans(38), MW)
slides.append(im)
im, d, y = content(3, "THE QUESTION", "Where does squamous cancer spread?")
y = callout(d, y, "1981, Annals of Surgery: he mapped the nodes and found they reach the neck as well as the chest and abdomen")
bullets(d, 80, y, ["Especially along the recurrent laryngeal nerves",
                   "Nodes left behind in the neck meant early recurrence",
                   "His answer: clear all three fields"], sans(38), MW)
slides.append(im)
im, d, y = content(4, "THREE FIELDS", "Neck, chest and abdomen")
dg = three_fields(); im.paste(dg, (80, y - 30), dg)
for txt, yy in (("Neck", y + 40), ("Chest", y + 250), ("Abdomen", y + 510)):
    d.text((90, yy), txt, font=sans(30, "Bold"), fill=FG)
d.text((830, y + 30), "Recurrent", font=sans(26, "Bold"), fill=FG); d.text((830, y + 64), "laryngeal", font=sans(26, "Bold"), fill=FG); d.text((830, y + 98), "nerves", font=sans(26, "Bold"), fill=FG)
para(d, 80, y + 640, "Three-field lymphadenectomy adds a neck dissection to the chest and abdominal fields.", sans(34), FG, MW, 10)
d.text((80, H - 175), "Schematic", font=sans(26, "Medium"), fill=MUTED)
slides.append(im)
im, d, y = content(5, "THE PROOF", "Twenty years at Toranomon")
y = callout(d, y, "1994: 5-year survival 55.0% after three-field vs 38.3% after two-field dissection")
bullets(d, 80, y, ["717 R0 resections, 1973–1993, Annals of Surgery",
                   "Biggest difference in stage III and IV",
                   "Not randomised, and still debated in the West"], sans(38), MW)
slides.append(im)
im, d, y = content(6, "LEGACY", "The Japanese standard")
y = bullets(d, 80, y, ["Three-field dissection became standard surgery for thoracic squamous cancer in Japan",
                       "Nakayama Award, 1993; foreign member of the Serbian Academy of Sciences and Arts, 1997",
                       "Died 21 September 2012"], sans(38), MW)
d.line([80, y, W - 80, y], fill=RULE, width=3)
d.text((80, y + 40), "Follow for a story every day", font=ital(44), fill=SAGE)
slides.append(im)
slides.append(C.photo_slide(NAME, SHORT, PHOTO7, 7, TOTAL, "Hiroshi Akiyama, oesophageal surgeon", CREDIT, tag=TAG, box_h=820))

for i, s in enumerate(slides, 1): s.save(f"{OUT}/HA_{i}.jpg", quality=92)
sheet = Image.new("RGB", (360 * 7, 450), "white")
for i, s in enumerate(slides): sheet.paste(s.resize((360, 450)), (i * 360, 0))
sheet.save(f"{OUT}/HA_sheet.jpg", quality=85)
if "video" in sys.argv:
    files = []
    for i, s in enumerate(slides, 1):
        cv = Image.new("RGB", (1080, 1920), BG); cv.paste(s, (0, (1920 - 1350) // 2)); p = f"{OUT}/w_ha_v{i}.png"; cv.save(p); files.append(p)
    args = []; [args.extend(["-loop", "1", "-t", "5.4", "-i", f]) for f in files]
    fc = ""; last = "[0:v]"; off = 5.0
    for i in range(1, 7):
        fc += f"{last}[{i}:v]xfade=transition=fade:duration=0.4:offset={off:.1f}[x{i}];"; last = f"[x{i}]"; off += 5.0
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", fc.rstrip(";"), "-map", last, "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "20", "-pix_fmt", "yuv420p", f"{OUT}/HA_slideshow.tmp.mp4"], check=True)
    os.rename(f"{OUT}/HA_slideshow.tmp.mp4", f"{OUT}/HA_slideshow.mp4")
print("ok")
