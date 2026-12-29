import sys, math
sys.path.insert(0, "/home/claude")
from brand import *
from PIL import Image, ImageDraw
W, H = 1280, 720; BGD = (38, 46, 60); YELW = (250, 205, 60); CRM = (250, 246, 236)
im = Image.new("RGB", (W, H), BGD); d = ImageDraw.Draw(im)
d.text((62, 66), "TECHNOLOGIES IN SURGERY", font=sans(36, "Bold"), fill=(241, 228, 184))
d.rounded_rectangle([62, 128, 330, 200], 16, fill=(196, 72, 60)); d.text((196, 164), "EPISODE 3", font=sans(38, "Bold"), fill=CRM, anchor="mm")
d.text((62, 255), "Surgical", font=serif(118), fill=YELW); d.text((62, 385), "Staplers", font=serif(118), fill=YELW)
d.text((62, 540), "From tweezers to motors", font=serif(50), fill=CRM)
d.text((62, 618), "Hültl · Petz · Ravitch · Hirsch", font=ital(40), fill=(190, 205, 190))
# right: a big B staple, and a sealed, divided bowel below
def Bv(x0, yt, yb, L, r, w, col):
    d.line([x0, yt, x0, yb], fill=col, width=w)
    for s, y in ((1, yt), (-1, yb)):
        xe = x0 + L; d.line([x0, y, xe, y], fill=col, width=w)
        pts = [(xe + r * math.sin(math.pi * i / 12), y + s * r * (1 - math.cos(math.pi * i / 12))) for i in range(13)]
        pts.append((xe - r * 1.2, y + s * 2 * r)); d.line(pts, fill=col, width=w, joint="curve")
Bv(900, 70, 410, 200, 85, 24, (230, 236, 242))
cx = 1030
for (y0, y1) in ((470, 560), (600, 690)):
    d.rounded_rectangle([cx - 230, y0, cx + 230, y1], 40, fill=(232, 160, 150), outline=(196, 110, 104), width=5)
for yy0, sgn in ((548, -1), (612, 1)):
    for r in range(3):
        yy = yy0 + sgn * r * 14; off = 12 if r % 2 else 0
        for i in range(18):
            x = cx - 210 + off + i * 24
            if x < cx + 206: d.rounded_rectangle([x, yy - 4, x + 15, yy + 4], 3, fill=(70, 78, 90))
im.save("Staplers_thumbnail.jpg", quality=92)
