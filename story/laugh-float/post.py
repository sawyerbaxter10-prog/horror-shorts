"""1080x1920 upscale + glossy grade + jolts + one-word captions + hook title + 'Follow for Episode 2' card -> video.mp4"""
import json, os, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
POP = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FPS = 30; W, H = 1080, 1920; D3 = 72.2; DUR = 74.2; NF = int(round(DUR * FPS))
def F(t): return int(round(t * FPS)) + 1
exec(open("shots_list.py").read())          # SH = [(name, t0, t1), ...]
words = json.load(open("words.json")); EV = json.load(open("events.json")); LINES = json.load(open("lines.json"))
CP = {l["tag"] for l in LINES if l["tag"].startswith("cp")}
HIT = {"crash": 1.0, "thud": 0.8, "sting": 0.9, "sting_big": 1.2, "boing_big": 0.4, "pop_big": 0.6, "pop_huge": 1.0, "stomp": 0.35, "splat": 0.3, "horn": 0.3, "thunder": 1.2, "fwump": 0.25, "flip": 0.4, "bonk": 1.0, "pop_big": 0.5}
STINGS = [(e["t"], HIT[e["k"]]) for e in EV if e["k"] in HIT]
fcap = {s: ImageFont.truetype(ANTON, s) for s in range(80, 200, 4)}
yy, xx = np.mgrid[0:H, 0:W]
vig = (1 - 0.16 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2, 0, 1) ** 1.4)[..., None].astype(np.float32)

def src_for(f):
    t = (f - 1) / FPS
    for n, a, b in SH:
        if a <= t < b or (n == SH[-1][0] and t >= a):
            fb = F(b) - 1; ff = min(f, fb)
            p = f"fr/{n}/f_{ff:04d}.png"
            if not os.path.exists(p) or os.path.getsize(p) == 0: raise FileNotFoundError(p)
            return p, (t - a) / (b - a)
    raise ValueError(t)

def font(sz): return fcap[max(80, min(196, int(sz) // 4 * 4))]

def text_c(d, cx, cy, txt, fnt, fill, stroke=10, shadow=True):
    bb = d.textbbox((0, 0), txt, font=fnt, stroke_width=stroke)
    x = cx - (bb[2] - bb[0]) / 2 - bb[0]; y = cy - (bb[3] - bb[1]) / 2 - bb[1]
    if shadow: d.text((x + 6, y + 8), txt, font=fnt, fill=(0, 0, 0), stroke_width=stroke, stroke_fill=(0, 0, 0))
    d.text((x, y), txt, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))

def caption(d, t):
    cur = None
    for i, w in enumerate(words):
        end = min(words[i + 1]["s"] if i + 1 < len(words) else w["e"] + 0.4, w["e"] + 0.45)
        if w["s"] - 0.03 <= t < end: cur = w; break
    if not cur or t >= D3: return
    tok = cur["w"].upper().rstrip(",")
    cp = cur["tag"] in CP
    base = 168 if cp else 128
    u = min(1, (t - cur["s"] + 0.03) / 0.09); sc = 0.78 + 0.22 * u + (0.08 * math.sin(u * math.pi) if cp else 0)
    fnt = font(base * sc)
    while d.textlength(tok, font=fnt) > W - 110 and fnt.size > 80: fnt = font(fnt.size - 8)
    text_c(d, W / 2, 1230, tok, fnt, (255, 216, 0) if cp else (255, 255, 255), 12 if cp else 10)

def jolt(t):
    dx = dy = 0; z = 1.0
    for ts, amp in STINGS:
        dt = t - ts
        if 0 <= dt < 0.6:
            e = math.exp(-dt * 9) * amp; dx += 24 * e * math.sin(dt * 70); dy += 16 * e * math.cos(dt * 55); z += 0.04 * e
    return dx, dy, z

def bloom(a):
    br = np.clip(a - 0.85, 0, 1) * 4
    sm = Image.fromarray((br * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(4))
    return np.asarray(sm.resize((W, H), Image.BILINEAR)).astype(np.float32) / 255

def title(im, d, t):
    if t >= 2.95: return
    a = 1.0 if t < 2.65 else 1 - (t - 2.65) / 0.3
    u = min(1, t / 0.25); y0 = 1450 + int(30 * (1 - u))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle((70, y0, W - 70, y0 + 340), 40, fill=(20, 24, 60, int(215 * a)), outline=(255, 255, 255, int(230 * a)), width=6)
    od.rounded_rectangle((90, y0 + 10, W - 90, y0 + 40), 15, fill=(255, 255, 255, int(28 * a)))
    im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
    if a > 0.5:
        text_c(d, W / 2, y0 + 80, "IN THIS TOWN...", font(96), (255, 216, 0), 8, False)
        text_c(d, W / 2, y0 + 188, "EVERY TIME YOU LAUGH", font(80), (255, 255, 255), 7, False)
        text_c(d, W / 2, y0 + 275, "YOU FLOAT", font(96), (255, 255, 255), 7, False)

def grade(im, t):
    a = np.asarray(im).astype(np.float32) / 255
    a = a + bloom(a) * np.array([1.0, 0.95, 0.85]) * 0.25
    a = a * np.array([1.03, 1.0, 0.97]) * 1.0
    lum = a.mean(2, keepdims=True); a = lum + (a - lum) * 1.18
    a = np.clip(a, 0, 1) ** 1.02 * vig
    for ts, amp in STINGS:
        if amp >= 0.8 and 0 <= t - ts < 0.05: a = a * 0.5 + 0.5
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def frame_3d(f, t):
    p, u = src_for(f)
    im = Image.open(p).convert("RGB").filter(ImageFilter.MedianFilter(3)).resize((W, H), Image.LANCZOS)
    dx, dy, z = jolt(t)
    if z != 1.0 or dx or dy:
        cw, ch = W / z, H / z; cx, cy = W / 2 + dx, H / 2 + dy
        im = im.crop((cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).resize((W, H), Image.BILINEAR)
    return grade(im, t)

LAST = None
def end_card(t):
    global LAST
    if LAST is None:
        LAST = frame_3d(F(D3) - 1, D3 - 1 / FPS).filter(ImageFilter.GaussianBlur(16))
        a = np.asarray(LAST).astype(np.float32) * 0.55; LAST = Image.fromarray(a.astype(np.uint8))
    im = LAST.copy(); d = ImageDraw.Draw(im)
    u = min(1, (t - D3) / 0.35); s = 1 + 0.25 * math.exp(-6 * u) * math.cos(9 * u) if u > 0 else 0.3
    s = max(0.3, (0.4 + 0.6 * min(1, u * 2.2)) * (1 + 0.12 * math.sin(min(1, u) * math.pi)))
    bw, bh = int(860 * s), int(430 * s); cx, cy = W // 2, 900
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    x0, y0 = cx - bw // 2, cy - bh // 2
    od.rounded_rectangle((x0 + 10, y0 + 16, x0 + bw + 10, y0 + bh + 16), int(70 * s), fill=(0, 0, 0, 150))
    grad = np.zeros((bh, bw, 4), np.uint8); g = np.linspace(0, 1, bh)[:, None]
    grad[..., 0] = 255; grad[..., 1] = (215 - 95 * g).astype(np.uint8); grad[..., 2] = (40 - 30 * g).clip(0, 255).astype(np.uint8); grad[..., 3] = 255
    gi = Image.fromarray(grad, "RGBA"); mask = Image.new("L", (bw, bh), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, bw - 1, bh - 1), int(70 * s), fill=255)
    ov.paste(gi, (x0, y0), mask)
    od.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), int(70 * s), outline=(30, 20, 10, 255), width=max(4, int(10 * s)))
    od.rounded_rectangle((x0 + int(30 * s), y0 + int(18 * s), x0 + bw - int(30 * s), y0 + int(120 * s)), int(50 * s), fill=(255, 255, 255, 90))
    im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
    if u > 0.15:
        text_c(d, cx, cy - int(70 * s), "FOLLOW", font(170 * s), (255, 255, 255), max(4, int(10 * s)))
        text_c(d, cx, cy + int(105 * s), "FOR EPISODE 2", font(104 * s), (255, 255, 255), max(4, int(8 * s)))
        # bouncing arrow
        by = 1290 + int(18 * math.sin((t - D3) * 8))
        d.polygon([(cx - 70, by), (cx + 70, by), (cx, by + 90)], fill=(255, 216, 0), outline=(0, 0, 0), width=8)
    return im

def frame(f):
    t = (f - 1) / FPS
    if t >= D3: return end_card(t)
    im = frame_3d(f, t); d = ImageDraw.Draw(im)
    title(im, d, t); d = ImageDraw.Draw(im)
    caption(d, t)
    return im

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] != "all":
        os.makedirs("test", exist_ok=True)
        for tt in sys.argv[1:]: frame(F(float(tt))).save(f"test/post_{tt}.jpg", quality=88)
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30", "video_tmp.mp4"], stdin=subprocess.PIPE)
    for f in range(1, NF + 1):
        ff.stdin.write(frame(f).tobytes())
    ff.stdin.close(); ff.wait()
    os.rename("video_tmp.mp4", "video.mp4"); print("ok")
