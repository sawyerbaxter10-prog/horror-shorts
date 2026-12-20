ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
BOOST = {}
import json, os, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS = 30; W, H = 1080, 1920; DUR = 48.5; NF = int(round(DUR * FPS)); END = 48.05; Q0 = 45.15
def F(t): return int(round(t * FPS)) + 1
SH = [("A1", 0.0, 1.4), ("A2", 1.4, 2.9), ("B1", 2.9, 4.4), ("B2", 4.4, 5.85), ("B3", 5.85, 7.5), ("B4", 7.5, 9.07), ("B5a", 9.07, 10.5), ("B5b", 10.5, 11.95),
      ("C1a", 11.95, 13.3), ("C1b", 13.3, 14.67), ("C2", 14.67, 17.32), ("C3a", 17.32, 18.9), ("C3b", 18.9, 20.44), ("D1a", 20.44, 22.2), ("D1b", 22.2, 23.43),
      ("D2a", 23.43, 24.33), ("D2b", 24.33, 25.66), ("D3", 25.66, 28.82), ("E1a", 28.82, 30.0), ("E1b", 30.0, 32.12), ("E2", 32.12, 33.6), ("E3", 33.6, 36.31),
      ("F1a", 36.31, 37.7), ("F1b", 37.7, 39.14), ("F2a", 39.14, 40.6), ("F2b", 40.6, 42.37), ("F3", 42.37, 48.5)]
OUTSIDE = {"A2", "C2", "E1", "E2"}
words = json.load(open("words.json")); EV = json.load(open("events.json"))
_w2 = []
for w in words:
    w = dict(w); w["w"] = {"Mister": "Mr.", "Missus": "Mrs."}.get(w["w"], w["w"]); _w2.append(w)
words = _w2
HOT = {"neighbor", "neighbor's", "name", "names", "milo", "two", "blinks", "rosa", "first", "remember", "waved", "guessed", "nine", "sale", "pie", "gone", "my", "never", "kept"}
STINGS = [(e["t"], {"hit": 0.5, "whoosh": 0.15, "rumble": 0.45}.get(e["k"], 1.0)) for e in EV]
fbig = ImageFont.truetype(ANTON, 136)
frule = ImageFont.truetype(ANTON, 64)
fsmall = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", 30)
rng = np.random.default_rng(1)
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.38 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2, 0, 1) ** 1.3
vig = vig[..., None].astype(np.float32)
grain_bank = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(8)]

def src_for(f):
    """global frame f (1-based) -> rendered png"""
    t = (f - 1) / FPS
    for n, a, b in SH:
        if a <= t < b:
            fa = F(a); fb = F(b) - 1
            have = sorted(int(x[2:6]) for x in os.listdir(f"fr/{n}") if x.endswith(".png") and os.path.getsize(f"fr/{n}/" + x) > 0)
            le = [h for h in have if h <= min(f, fb)]; r = le[-1] if le else have[0]
            return f"fr/{n}/f_{r:04d}.png", n, (t - a) / (b - a), (a, b)
    raise ValueError(t)

def grade(im, warm=False):
    a = np.asarray(im).astype(np.float32) / 255
    a = a * 1.3 * (np.array([1.05, 0.98, 0.95]) if warm else np.array([0.82, 0.95, 1.18])) + np.array([0.0, 0.006, 0.03])  # cool grade
    lum = a.mean(2, keepdims=True); a = lum + (a - lum) * 1.15
    a = np.clip(a, 0, 1) ** 1.12
    return a

def draw_text_center(d, y, text, font, fill, stroke=8):
    bb = d.textbbox((0, 0), text, font=font, stroke_width=stroke)
    x = (W - (bb[2] - bb[0])) / 2 - bb[0]
    d.text((x, y), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))

def caption(d, t):
    """one word at a time (reference style), keywords in yellow, quick pop-in"""
    cur = None
    for i, w in enumerate(words):
        end = min(words[i + 1]["s"] if i + 1 < len(words) else w["e"] + 0.4, w["e"] + 0.45)
        if w["s"] - 0.03 <= t < end: cur = w; break
    if not cur: return
    tok = cur["w"].upper().strip(",")
    key = cur["w"].lower().strip(".,?!")
    col = (255, 222, 40) if key in HOT else (255, 255, 255)
    u = min(1, (t - cur["s"] + 0.03) / 0.08); sz = int(136 * (0.86 + 0.14 * u))
    fnt = fbig if sz == 136 else ImageFont.truetype(ANTON, sz)
    bb = d.textbbox((0, 0), tok, font=fnt, stroke_width=10)
    x = (W - (bb[2] - bb[0])) / 2 - bb[0]; y = 1170 - (bb[3] - bb[1]) / 2
    d.text((x + 6, y + 8), tok, font=fnt, fill=(0, 0, 0), stroke_width=10, stroke_fill=(0, 0, 0))
    d.text((x, y), tok, font=fnt, fill=col, stroke_width=10, stroke_fill=(0, 0, 0))

def jolt(t):
    dx = dy = 0; z = 1.0
    for ts, amp in STINGS:
        dt = t - ts
        if 0 <= dt < 0.6:
            e = math.exp(-dt * 9) * amp
            dx += 26 * e * math.sin(dt * 70); dy += 18 * e * math.cos(dt * 55); z += 0.05 * e
    if 44.64 <= t < 45.4:  # "...my name?"
        e = 1 - (t - 44.64) / 0.76
        dx += 22 * e * math.sin(t * 47); dy += 16 * e * math.cos(t * 39)
    if 32.5 <= t < 33.1:  # pie drop
        dx += 6 * math.sin(t * 61); dy += 5 * math.cos(t * 53)
    return dx, dy, z

FL = rng.uniform(0, 1, (420, 5)).astype(np.float32)  # x, y, speed, size, phase
def snow(im, t, amt=1.0):
    ov = Image.new("L", (W, H), 0); d = ImageDraw.Draw(ov)
    for i, (x0, y0, sp, sz, ph) in enumerate(FL[: int(420 * amt)]):
        near = sz > 0.82
        v = (90 + 160 * sp) * (2.0 if near else 1.0)
        y = (y0 * (H + 80) + v * t) % (H + 80) - 40
        x = (x0 * W + 40 * math.sin(t * (0.8 + ph) + ph * 6) + 25 * t) % W
        r = 7 + 6 * sp if near else 2 + 3 * sz
        d.ellipse((x - r, y - r, x + r, y + r), fill=int(150 if near else 205))
    ov = ov.filter(ImageFilter.GaussianBlur(2.2))
    a = np.asarray(ov).astype(np.float32)[..., None] / 255 * 0.8
    return a

def bloom(a):
    br = np.clip(a - 0.93, 0, 1) * 6
    sm = Image.fromarray((br * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5))
    return np.asarray(sm.resize((W, H), Image.BILINEAR)).astype(np.float32) / 255

FQ = ImageFont.truetype(ANTON, 112)
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
def question(im, d, t):
    u = min(1, (t - Q0) / 0.25); y = 1050 + int(40 * (1 - u))
    d.rounded_rectangle((60, y - 30, W - 60, y + 400), 30, fill=(8, 8, 12))
    draw_text_center(d, y, "WHAT NAME WOULD", ImageFont.truetype(ANTON, 96), (255, 255, 255), 0)
    draw_text_center(d, y + 135, "YOU GIVE HER?", FQ, (255, 222, 40), 0)
    e = Image.new("RGBA", (140, 140)); ImageDraw.Draw(e).text((0, 0), "\U0001F447", font=EMO, embedded_color=True)
    e = e.resize((110, 110), Image.LANCZOS); im.paste(e, (W // 2 - 55, y + 275), e)

def frame(f):
    t = (f - 1) / FPS
    if t >= END:
        u = min(1, (t - END) / (DUR - 1 / FPS - END))
        a = np.asarray(frame_raw(f, t)).astype(np.float32); b = np.asarray(frame_raw(1, 0.0, plain=True)).astype(np.float32)
        im = Image.fromarray((a * (1 - u) + b * u).astype(np.uint8))
        if u < 0.6: question(im, ImageDraw.Draw(im), t)
        return im
    return frame_raw(f, t)

def frame_raw(f, t, plain=False):
    p, shot, u, ab = src_for(f)
    im = Image.open(p).convert("RGB").filter(ImageFilter.GaussianBlur(0.6))
    im = im.resize((W, H), Image.LANCZOS)
    ease = 0.5 - 0.5 * math.cos(math.pi * min(max(u, 0), 1))
    z = 1.0 + 0.06 * ease
    dx, dy, zj = jolt(t); z *= zj
    cw, ch = W / z, H / z; cx, cy = W / 2 + dx, H / 2 + dy
    im = im.crop((cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).resize((W, H), Image.BILINEAR)
    a = np.asarray(im).astype(np.float32) / 255
    a = a + bloom(a) * np.array([1.0, 0.95, 0.85]) * 0.5
    a = a * np.array([1.03, 1.0, 0.96])
    if shot == "E3": a = a * np.array([1.12, 0.93, 0.78])  # sunset
    lum = a.mean(2, keepdims=True); a = lum + (a - lum) * 1.22
    a = np.clip(a, 0, 1) ** 1.06
    sn = snow(None, t, 0.3); a = a * (1 - sn * 0.7) + sn * 0.7 * np.array([1.0, 1.0, 1.0])
    a = a * vig
    gn = np.asarray(Image.fromarray(((grain_bank[f % 8] * 0.5 + 0.5).clip(0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255 - 0.5
    a = a + gn[..., None] * 0.05
    for ts, amp in STINGS:
        if amp >= 1 and 0 <= t - ts < 0.07: a = a * 0.55
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if t < 3.45:
        d.rounded_rectangle((70, 250, W - 70, 560), 28, fill=(10, 10, 14))
        draw_text_center(d, 268, "IN THIS TOWN...", frule, (255, 60, 50), 0)
        f2 = ImageFont.truetype(ANTON, 92)
        RL = "NEVER TELL HER YOUR NAME"
        draw_text_center(d, 372, RL, f2 if d.textlength(RL, font=f2) < W - 180 else ImageFont.truetype(ANTON, 80), (255, 255, 255), 0)
        draw_text_center(d, 590, "a fictional story", fsmall, (200, 200, 210), 3)
    if plain: return im
    if t < Q0: caption(d, t)
    else: question(im, d, t)
    return im

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for tt in sys.argv[1:]:
            frame(F(float(tt))).save(f"test/post_{tt}.jpg", quality=90)
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30", "video_tmp.mp4"], stdin=subprocess.PIPE)
    for f in range(1, NF + 1):
        ff.stdin.write(frame(f).tobytes())
    ff.stdin.close(); ff.wait()
    os.rename("video_tmp.mp4", "video.mp4"); print("ok")
