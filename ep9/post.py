ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
BOOST = {"C2": 1.15, "E3": 1.5, "F1": 1.5, "D1": 1.3, "B1": 1.2, "C1": 1.15}
import json, os, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS = 30; W, H = 1080, 1920; DUR = 32.0; NF = int(round(DUR * FPS)); END = 31.65; Q0 = 29.65
def F(t): return int(round(t * FPS)) + 1
SH = [("A1", 0.0, 1.85), ("A2", 1.85, 3.85), ("B1", 3.85, 6.03), ("B2", 6.03, 8.19), ("C1", 8.19, 9.94), ("C2", 9.94, 12.49), ("D1", 12.49, 14.61),
      ("D2", 14.61, 16.3), ("D3", 16.3, 18.5), ("E1", 18.5, 20.5), ("E2", 20.5, 22.49), ("E3", 22.49, 24.87), ("F1", 24.87, 26.6),
      ("F2", 26.6, 28.7), ("F3", 28.7, 32.0)]
OUTSIDE = {"A2", "C2", "E1", "E2"}
words = json.load(open("words.json")); EV = json.load(open("events.json"))
STINGS = [(e["t"], {"hit": 0.5, "shake": 0, "shakeL": 0, "tink": 0.1, "rumble": 0.45}.get(e["k"], 1.0)) for e in EV]
fbig = ImageFont.truetype(ANTON, 118)
frule = ImageFont.truetype(ANTON, 64)
fsmall = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", 30)
rng = np.random.default_rng(1)
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.55 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2, 0, 1) ** 1.3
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

# caption grouping: chunks of up to 3 words, breaking at punctuation
groups = []; cur = []
for w in words:
    cur.append(w)
    if (w["w"][-1] in ".,?!" and w["w"] not in ("Mr.", "Mrs.")) or len(cur) == 3:
        groups.append(cur); cur = []
if cur: groups.append(cur)

def draw_text_center(d, y, text, font, fill, stroke=8):
    bb = d.textbbox((0, 0), text, font=font, stroke_width=stroke)
    x = (W - (bb[2] - bb[0])) / 2 - bb[0]
    d.text((x, y), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))

def caption(d, t):
    g = None
    for gi, gr in enumerate(groups):
        end = groups[gi + 1][0]["s"] if gi + 1 < len(groups) else gr[-1]["e"] + 0.4
        end = min(end, gr[-1]["e"] + 0.5)
        if gr[0]["s"] - 0.03 <= t < end: g = gr; break
    if not g: return
    toks = [w["w"].upper() for w in g]
    widths = [d.textbbox((0, 0), s, font=fbig, stroke_width=9)[2] for s in toks]
    sp = 26; tot = sum(widths) + sp * (len(toks) - 1)
    lines = [list(range(len(toks)))]
    if tot > W - 120 and len(toks) > 1:
        lines = [list(range(len(toks) - 1)), [len(toks) - 1]] if len(toks) == 2 or widths[-1] > widths[0] else [[0], list(range(1, len(toks)))]
    y0 = 1180
    for li, ln in enumerate(lines):
        lw = sum(widths[i] for i in ln) + sp * (len(ln) - 1); x = (W - lw) / 2
        for i in ln:
            w = g[i]; active = w["s"] - 0.03 <= t
            nxt = g[i + 1]["s"] - 0.03 if i + 1 < len(g) else w["e"] + 0.3
            now = w["s"] - 0.03 <= t < nxt
            pop = 1.0
            col = (255, 222, 40) if now else (255, 255, 255)
            d.text((x, y0 + li * 150), toks[i], font=fbig, fill=col, stroke_width=9, stroke_fill=(0, 0, 0))
            x += widths[i] + sp

def jolt(t):
    dx = dy = 0; z = 1.0
    for ts, amp in STINGS:
        dt = t - ts
        if 0 <= dt < 0.6:
            e = math.exp(-dt * 9) * amp
            dx += 26 * e * math.sin(dt * 70); dy += 18 * e * math.cos(dt * 55); z += 0.05 * e
    if 28.7 <= t < 29.75:  # "Hold still." -- he shakes the globe you're in
        e = 0.55 + 0.45 * math.sin(math.pi * (t - 28.7) / 1.05)
        dx += 34 * e * math.sin(t * 47); dy += 26 * e * math.cos(t * 39); z += 0.04 * e
    if 9.94 <= t < 12.49:  # house shaking
        dx += 7 * math.sin(t * 61); dy += 5 * math.cos(t * 53)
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
    br = np.clip(a - 0.62, 0, 1)
    sm = Image.fromarray((br * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5))
    return np.asarray(sm.resize((W, H), Image.BILINEAR)).astype(np.float32) / 255

FQ = ImageFont.truetype(ANTON, 112)
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
def question(im, d, t):
    u = min(1, (t - Q0) / 0.25); y = 1050 + int(40 * (1 - u))
    d.rounded_rectangle((60, y - 30, W - 60, y + 400), 30, fill=(8, 8, 12))
    draw_text_center(d, y, "SHAKE IT...", FQ, (255, 255, 255), 0)
    draw_text_center(d, y + 135, "OR SMASH IT?", FQ, (255, 222, 40), 0)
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
    im = Image.open(p).convert("RGB").filter(ImageFilter.GaussianBlur(1.0))
    im = im.resize((W, H), Image.LANCZOS)
    ease = 0.5 - 0.5 * math.cos(math.pi * min(max(u, 0), 1))
    z = 1.0 + 0.06 * ease
    dx, dy, zj = jolt(t); z *= zj
    cw, ch = W / z, H / z; cx, cy = W / 2 + dx, H / 2 + dy
    im = im.crop((cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).resize((W, H), Image.BILINEAR)
    a = np.asarray(im).astype(np.float32) / 255
    a = a + bloom(a) * np.array([1.0, 0.8, 0.6]) * 0.9
    a = a * BOOST.get(shot, 1.0)
    a = a * 1.05 * np.array([0.86, 0.95, 1.12]) + np.array([0.0, 0.006, 0.025])
    lum = a.mean(2, keepdims=True); a = lum + (a - lum) * 1.1
    a = np.clip(a, 0, 1) ** 1.15
    if shot in OUTSIDE or t >= END:
        haze = np.linspace(0.0, 1.0, H)[:, None, None] ** 0.8
        a = a * (1 - 0.12 * (1 - haze)) + 0.12 * (1 - haze) * np.array([0.30, 0.36, 0.5])
        sn = snow(None, t, 0.75); a = a * (1 - sn) + sn * np.array([0.85, 0.9, 1.0])
    a = a * vig
    gn = np.asarray(Image.fromarray(((grain_bank[f % 8] * 0.5 + 0.5).clip(0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255 - 0.5
    a = a + gn[..., None] * 0.08
    for ts, amp in STINGS:
        if amp >= 1 and 0 <= t - ts < 0.08: a = a * 1.35 + 0.03
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if t < 3.75:
        d.rounded_rectangle((70, 250, W - 70, 560), 28, fill=(10, 10, 14))
        draw_text_center(d, 268, "IN THIS TOWN...", frule, (255, 60, 50), 0)
        f2 = ImageFont.truetype(ANTON, 92)
        RL = "NEVER SHAKE THE GLOBE"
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
