import sys, math
sys.path.insert(0, "/home/claude")
from brand import *
from PIL import Image, ImageDraw
W, H = 1280, 720; BGD = (38, 46, 60); YELW = (250, 205, 60); CRM = (250, 246, 236)
im = Image.new("RGB", (W, H), BGD); d = ImageDraw.Draw(im)
d.text((62, 66), "TECHNOLOGIES IN SURGERY", font=sans(36, "Bold"), fill=(241, 228, 184))
d.rounded_rectangle([62, 128, 330, 200], 16, fill=(196, 72, 60)); d.text((196, 164), "EPISODE 4", font=sans(38, "Bold"), fill=CRM, anchor="mm")
d.text((62, 255), "Surgery on", font=serif(112), fill=YELW); d.text((62, 380), "a screen", font=serif(112), fill=YELW)
d.text((62, 540), "The laparoscopic camera", font=serif(50), fill=CRM)
d.text((62, 618), "Kelling · Hopkins · Storz · Mouret", font=ital(40), fill=(190, 205, 190))
# monitor with a lap view
x0, y0, x1, y1 = 760, 90, 1230, 420
d.rounded_rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], 24, fill=(70, 78, 92))
d.rounded_rectangle([x0, y0, x1, y1], 14, fill=(18, 20, 26))
sys.path.insert(0, "/home/claude/tech/lapcam")
from lapview import base, tools
v = base(x1 - x0, y1 - y0).copy(); tools(ImageDraw.Draw(v), (0, 0, x1 - x0, y1 - y0), lambda c: c, 0.0)
im.paste(v.convert("RGB"), (x0, y0), v.split()[3]); d = ImageDraw.Draw(im)
cx = (x0 + x1) / 2
d.rectangle([cx - 20, y1 + 16, cx + 20, y1 + 80], fill=(70, 78, 92)); d.rounded_rectangle([cx - 120, y1 + 80, cx + 120, y1 + 100], 8, fill=(70, 78, 92))
# laparoscope with camera head
d.rectangle([700, 600, 1080, 624], fill=(150, 160, 172)); d.rectangle([1080, 585, 1120, 640], fill=(96, 106, 120))
d.rounded_rectangle([1120, 570, 1230, 655], 14, fill=(50, 60, 75))
d.line([1230, 612, 1270, 612, 1270, 520], fill=(50, 60, 75), width=10)
im.save("Laparoscopic_Camera_thumbnail.jpg", quality=92)
