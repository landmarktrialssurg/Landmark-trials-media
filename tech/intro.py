"""Series intro for Technologies in Surgery (~11.5 s, 1920x1080). Builds intro_voice.wav and Technologies_in_Surgery_Intro.mp4."""
import sys, math, random, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude"); sys.path.insert(0, "/home/claude/tech/electro")
from brand import *
from PIL import Image, ImageDraw, ImageFilter
W, H, FPS = 1920, 1080, 30
NAVY = (24, 32, 46); CREAM = (250, 246, 236); YEL = (250, 205, 60); RED = (196, 72, 60); TEAL = (90, 170, 160); GOLDW = (255, 236, 180)
LINES = [(0.25, "Jet fighters."), (1.45, "Submarines."), (2.65, "Space stations."), (3.85, "Factory floors."), (5.05, "Lucky accidents."),
         (6.45, "Many of the tools in your operating theatre were never meant for surgery."), (10.65, "This is Technologies in Surgery."), (12.85, "Subscribe to know more.")]
ICONS = [("AEROSPACE", "jet"), ("MILITARY", "sub"), ("SPACE", "rocket"), ("INDUSTRY", "gear"), ("ACCIDENTAL DISCOVERY", "bulb")]
SLAM = 10.55
SUB = SLAM + 2.25
DUR = SLAM + 4.9
def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def eback(x): x = clamp(x); s = 1.7; x -= 1; return x * x * ((s + 1) * x + s) + 1
def mixc(a, b, t): t = clamp(t); return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
# ---------------- icons (drawn around 0,0 at scale s)
def poly(d, pts, cx, cy, s, rot, col):
    c, si = math.cos(rot), math.sin(rot)
    d.polygon([(cx + s * (x * c - y * si), cy + s * (x * si + y * c)) for x, y in pts], fill=col)
def draw_icon(d, kind, cx, cy, s, col, t, rot=0.0):
    if kind == "jet":
        poly(d, [(0, -100), (14, -40), (14, 0), (95, 45), (95, 62), (14, 40), (10, 80), (34, 98), (34, 108), (0, 100), (-34, 108), (-34, 98), (-10, 80), (-14, 40), (-95, 62), (-95, 45), (-14, 0), (-14, -40)], cx, cy, s, rot + math.pi / 2, col)
    elif kind == "sub":
        d.rounded_rectangle([cx - 110 * s, cy - 28 * s, cx + 110 * s, cy + 28 * s], int(28 * s), fill=col)
        d.rounded_rectangle([cx - 20 * s, cy - 58 * s, cx + 25 * s, cy - 20 * s], int(8 * s), fill=col)
        for i in range(3):
            r = (40 + 40 * ((t * 1.2 + i / 3) % 1)) * s; a = 1 - ((t * 1.2 + i / 3) % 1)
            d.arc([cx + 110 * s - r, cy - r, cx + 110 * s + r, cy + r], -50, 50, fill=mixc(NAVY, col, a), width=max(2, int(6 * s)))
    elif kind == "rocket":
        poly(d, [(0, -110), (26, -60), (26, 50), (52, 90), (26, 80), (16, 95), (-16, 95), (-26, 80), (-52, 90), (-26, 50), (-26, -60)], cx, cy, s, rot, col)
        fl = 20 + 12 * math.sin(t * 30)
        poly(d, [(-12, 96), (12, 96), (0, 96 + fl * 2)], cx, cy, s, rot, YEL)
    elif kind == "gear":
        n = 10; pts = []
        for i in range(n * 2):
            a = i * math.pi / n + t * 1.5; r = 90 if i % 2 == 0 else 70
            pts += [(r * math.cos(a - 0.12), r * math.sin(a - 0.12)), (r * math.cos(a + 0.12), r * math.sin(a + 0.12))]
        poly(d, pts, cx, cy, s, 0, col); d.ellipse([cx - 32 * s, cy - 32 * s, cx + 32 * s, cy + 32 * s], fill=NAVY)
    elif kind == "bulb":
        d.ellipse([cx - 60 * s, cy - 95 * s, cx + 60 * s, cy + 25 * s], fill=col)
        d.rounded_rectangle([cx - 30 * s, cy + 15 * s, cx + 30 * s, cy + 70 * s], int(8 * s), fill=col)
        for i in range(8):
            a = i * math.pi / 4 + 0.3; L = (20 + 10 * math.sin(t * 8 + i)) * s
            d.line([cx + math.cos(a) * 85 * s, cy - 35 * s + math.sin(a) * 85 * s, cx + math.cos(a) * (85 * s + L), cy - 35 * s + math.sin(a) * (85 * s + L)], fill=YEL, width=max(2, int(6 * s)))
def or_lamp(img, cx, cy, s, k, t):
    if k <= 0: return
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    R = 230 * s
    gd.ellipse([cx - R * 1.6, cy - R * 1.6, cx + R * 1.6, cy + R * 1.6], fill=GOLDW + (int(110 * k),))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(70)))
    d = ImageDraw.Draw(img)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=mixc(NAVY, (210, 214, 220), k))
    d.ellipse([cx - R * 0.86, cy - R * 0.86, cx + R * 0.86, cy + R * 0.86], fill=mixc(NAVY, (60, 68, 82), k))
    for i in range(6):
        a = i * math.pi / 3 + 0.2
        x, y = cx + math.cos(a) * R * 0.5, cy + math.sin(a) * R * 0.5; r = R * 0.22
        tw = 0.85 + 0.15 * math.sin(t * 5 + i)
        d.ellipse([x - r, y - r, x + r, y + r], fill=mixc(NAVY, mixc(GOLDW, (255, 255, 255), tw), k))
    r = R * 0.2; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=mixc(NAVY, (255, 255, 255), k))
    d.rounded_rectangle([cx - 14 * s, cy - R - 200 * s, cx + 14 * s, cy - R], int(8 * s), fill=mixc(NAVY, (170, 176, 186), k))
def frame(t):
    img = Image.new("RGBA", (W, H), NAVY + (255,)); d = ImageDraw.Draw(img)
    # subtle grid
    for x in range(0, W, 80): d.line([x, 0, x, H], fill=(30, 40, 56))
    for y in range(0, H, 80): d.line([0, y, W, y], fill=(30, 40, 56))
    slots = [(W * (i + 1) / 6, 470) for i in range(5)]
    conv = eio((t - 6.3) / 1.6)          # icons fly to centre
    for i, (lab, kind) in enumerate(ICONS):
        st = LINES[i][0] - 0.1; k = eback((t - st) / 0.45)
        if k <= 0: continue
        sx, sy = slots[i]
        x = sx + (W / 2 - sx) * conv; y = sy + (470 - sy) * conv
        sc = 1.3 * (0.95 if i == 4 else 1.0) * (1 - 0.7 * conv) * max(0.01, k)
        hot = clamp(1 - (t - st - 0.4) / 0.8)  # flash on arrival
        col = mixc(CREAM, YEL, hot)
        draw_icon(d, kind, x, y, sc, mixc(NAVY, col, 1 - conv * 0.9), t)
        la = ease((t - st - 0.1) / 0.4) * (1 - conv)
        if la > 0:
            f = sans(30, "Bold"); d.text((sx, 660 + (1 - la) * 20), lab, font=f, fill=mixc(NAVY, TEAL, la), anchor="ma") if True else None
    # converge -> OR lamp
    lk = ease((t - 7.8) / 0.8)
    or_lamp(img, W / 2, 470 - 40 * ease((t - 8.4) / 1.2), 1.0 - 0.25 * ease((t - 8.4) / 1.2), lk, t)
    d = ImageDraw.Draw(img)
    # words of the long line
    wk = ease((t - 6.5) / 0.6) * (1 - ease((t - (SLAM - 0.25)) / 0.4))
    if wk > 0:
        d.text((W / 2, 800), "Many of the tools in your operating theatre", font=ital(52), fill=mixc(NAVY, CREAM, wk), anchor="ma")
        d.text((W / 2, 870), "were never meant for surgery.", font=ital(52), fill=mixc(NAVY, YEL, wk), anchor="ma")
    # title slam
    tk = (t - SLAM)
    if tk > 0:
        s = 1 + 0.6 * (1 - ease(tk / 0.35))
        a = clamp(tk / 0.2)
        T = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); td = ImageDraw.Draw(T)
        td.text((W / 2, 40), "TECHNOLOGIES", font=serif(132), fill=CREAM + (int(255 * a),), anchor="ma")
        td.text((W / 2, 190), "IN  SURGERY", font=sans(64, "Bold"), fill=YEL + (int(255 * a),), anchor="ma")
        T = T.resize((int(W * s), int(300 * s)), Image.BICUBIC)
        img.alpha_composite(T, (int(W / 2 - T.width / 2), int(770 - T.height / 2 + 40)))
        d = ImageDraw.Draw(img)
        sk = ease((tk - 0.6) / 0.6) * (1 - ease((t - SUB) / 0.3))
        if sk > 0:
            d.text((W / 2, 1010), "Borrowed from war, space, industry and chance.  Adapted to save lives.", font=sans(32, "Medium"), fill=mixc(NAVY, TEAL, sk), anchor="ma")
    # subscribe button
    bk = eback((t - SUB - 0.15) / 0.45)
    if bk > 0:
        clicked = t > SUB + 1.25
        bw, bh = 520 * bk, 104 * bk; cx, cy = W / 2 - 40, 1000
        col = (110, 116, 128) if clicked else (215, 40, 40)
        press = 0.94 if SUB + 1.15 < t < SUB + 1.35 else 1.0
        bw *= press; bh *= press
        d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], int(bh / 2), fill=col)
        if bk > 0.6:
            d.text((cx, cy), "SUBSCRIBED" if clicked else "SUBSCRIBE", font=sans(int(48 * press), "Bold"), fill=CREAM, anchor="mm")
        # bell
        bx, by = cx + 330, cy; sw = math.sin((t - SUB - 1.3) * 25) * 0.35 * clamp(1 - (t - SUB - 1.3) / 0.8) if clicked else 0
        if bk > 0.6:
            def R(x, y):
                c, si = math.cos(sw), math.sin(sw); return (bx + x * c - (y + 30) * si, by - 30 + x * si + (y + 30) * c)
            d.polygon([R(-30, 25), R(-24, -15), R(-12, -32), R(12, -32), R(24, -15), R(30, 25)], fill=YEL if clicked else CREAM)
            d.ellipse([bx - 8, by + 26, bx + 8, by + 42], fill=YEL if clicked else CREAM)
        # cursor
        ck = ease((t - SUB - 0.5) / 0.6)
        if ck > 0 and t < SUB + 2.2:
            px = W / 2 + 420 - 300 * ck; py = 1120 - 100 * ck
            d.polygon([(px, py), (px, py + 50), (px + 13, py + 38), (px + 24, py + 60), (px + 33, py + 55), (px + 22, py + 34), (px + 40, py + 34)], fill=CREAM, outline=NAVY)
            if SUB + 1.15 < t < SUB + 1.6:
                r = 20 + 60 * (t - SUB - 1.15) / 0.45; d.ellipse([px - r, py - r, px + r, py + r], outline=CREAM, width=3)
    # flash at slam
    fl = clamp(1 - abs(t - (SLAM + 0.05)) / 0.12)
    if fl > 0:
        ov = Image.new("RGBA", (W, H), (255, 250, 230, int(170 * fl))); img.alpha_composite(ov)
    # fade out tail
    fo = clamp((t - (DUR - 0.5)) / 0.5)
    if fo > 0: img.alpha_composite(Image.new("RGBA", (W, H), NAVY + (int(255 * fo),)))
    return img.convert("RGB")
# ---------------- audio
SR = 48000
def tts():
    import audio as A
    out = np.zeros(int(DUR * SR), np.float32)
    import scipy.signal as ss
    for st, txt in LINES:
        speed = 1.12 if len(txt) > 40 else 1.0
        a = A.say(txt, speed); a = ss.resample_poly(a, 2, 1).astype(np.float32)
        if txt.startswith("This is"): a *= 1.15
        i = int(st * SR); out[i:i + len(a)] += a[:len(out) - i]
        print(f"{txt!r} ends {st + len(a) / SR:.2f}")
    return out
def sfx():
    n = int(DUR * SR); t = np.arange(n) / SR; out = np.zeros(n)
    rng = np.random.default_rng(5)
    def whoosh(t0, L=0.5, g=0.18):
        m = int(L * SR); x = rng.standard_normal(m); y = np.zeros(m); s = 0
        for i in range(m):
            a = 0.01 + 0.3 * (i / m) ** 1.5; s += a * (x[i] - s); y[i] = s
        env = np.sin(np.pi * np.linspace(0, 1, m)) ** 2; i0 = max(0, int(t0 * SR)); out[i0:i0 + m] += (g * y * env)[:len(out[i0:i0 + m])]
    def tick(t0, f=1200, g=0.25):
        m = int(0.25 * SR); tt = np.arange(m) / SR; i0 = int(t0 * SR)
        out[i0:i0 + m] += g * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 18)
    for i in range(5): whoosh(LINES[i][0] - 0.45); tick(LINES[i][0] - 0.05, 900 + 150 * i)
    # riser 6.3 -> 9.45
    a, b = int(6.3 * SR), int(SLAM * SR); tt = np.arange(b - a) / SR; f = 80 + 300 * (tt / tt[-1]) ** 2
    ph = 2 * np.pi * np.cumsum(f) / SR; out[a:b] += 0.12 * np.sin(ph) * (tt / tt[-1]) ** 1.5 + 0.05 * np.sin(2 * ph) * (tt / tt[-1]) ** 2
    nz = rng.standard_normal(b - a); out[a:b] += 0.04 * nz * (tt / tt[-1]) ** 3
    # impact at 9.45: sub boom + noise burst + bright chord
    i0 = int(SLAM * SR); m = int(2.6 * SR); tt = np.arange(m) / SR
    boom = 0.6 * np.sin(2 * np.pi * (55 + 40 * np.exp(-tt * 8)) * tt) * np.exp(-tt * 2.2)
    burst = 0.25 * rng.standard_normal(m) * np.exp(-tt * 14)
    chord = sum(0.07 * np.sin(2 * np.pi * fr * tt) * np.exp(-tt * 1.1) for fr in (261.6, 329.6, 392.0, 523.3))
    out[i0:i0 + m] += (boom + burst + chord)[:n - i0]
    tick(SUB + 1.2, 1800, 0.3); tick(SUB + 1.3, 2400, 0.2)
    # low pad under everything
    out += 0.035 * np.sin(2 * np.pi * 55 * t) * np.clip(t / 1.5, 0, 1) * np.clip((SLAM - t) / 0.3, 0, 1)
    return out.astype(np.float32)
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for tt in sys.argv[2].split(","): frame(float(tt)).save(f"still_{tt}.jpg", quality=85)
        sys.exit()
    v = tts(); fx = sfx(); mix = v + fx
    fo = int(0.5 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
    mix /= max(1e-6, np.abs(mix).max()) / 0.9
    sf.write("intro.wav", np.stack([mix, mix], 1), SR)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "intro.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", "Technologies_in_Surgery_Intro.part.mp4"], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    import os; os.replace("Technologies_in_Surgery_Intro.part.mp4", "Technologies_in_Surgery_Intro.mp4")
