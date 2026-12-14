import json, os, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS = 30; W, H = 1080, 1920; DUR = 31.6; NF = int(round(DUR * FPS))
def F(t): return int(round(t * FPS)) + 1
import importlib
SH = [("A",0.0,4.43),("B1",4.43,6.13),("B2",6.13,8.83),("B3",8.83,10.44),("C1",10.44,12.37),("C2",12.37,14.14),("C3",14.14,15.55),
      ("D1",15.55,18.05),("D2",18.05,19.83),("D3",19.83,21.29),("E1",21.29,23.65),("E2",23.65,26.12),("E3",26.12,27.93),("G",27.93,31.0)]
WARM = {"B1","B2","C1","C2","D1"}
words = json.load(open("words.json")); EV = json.load(open("events.json"))
STINGS = [(e["t"], {"hit": 0.5, "bell": 0.25}.get(e["k"], 1.0)) for e in EV]
fbig = ImageFont.truetype("fonts/Anton.ttf", 112)
frule = ImageFont.truetype("fonts/Anton.ttf", 64)
fsmall = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", 30)
rng = np.random.default_rng(1)
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.55 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2, 0, 1) ** 1.3
vig = vig[..., None].astype(np.float32)
grain_bank = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(8)]

def src_for(f):
    """global frame f (1-based) -> rendered png"""
    t = (f - 1) / FPS
    if t >= 31.0: return "fr/A/f_0001.png", "A", 0.0, None
    for n, a, b in SH:
        if a <= t < b or (n == "G" and t < 31.0 and t >= a):
            fa = F(a); fb = F(b) - 1
            r = fa + 2 * ((f - fa) // 2); r = min(r, fb if (fb - fa) % 2 == 0 else fb - 1)
            return f"fr/{n}/f_{r:04d}.png", n, (t - a) / (b - a), (a, b)
    raise ValueError(t)

def grade(im, warm=False):
    a = np.asarray(im).astype(np.float32) / 255
    a = a * 1.45 * (np.array([1.05, 0.98, 0.95]) if warm else np.array([0.82, 0.95, 1.18])) + np.array([0.0, 0.006, 0.03])  # cool grade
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
    return dx, dy, z

def rr(c, box, r, fill): ImageDraw.Draw(c).rounded_rectangle(box, r, fill=fill)
def call_card():
    c = Image.new("RGBA", (560, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, 559, 599), 48, fill=(18, 20, 28, 245), outline=(70, 75, 90, 255), width=4)
    f1 = ImageFont.truetype(POP, 34); f2 = ImageFont.truetype(POP, 92); f3 = ImageFont.truetype(POP, 30)
    def ct(y, t, f, col):
        bb = d.textbbox((0, 0), t, font=f); d.text(((560 - bb[2]) / 2, y), t, font=f, fill=col)
    ct(50, "Incoming call", f1, (170, 175, 190)); ct(110, "Me", f2, (255, 255, 255)); ct(240, "mobile", f3, (150, 155, 170))
    d.ellipse((90, 400, 210, 520), fill=(220, 40, 40)); d.ellipse((350, 400, 470, 520), fill=(40, 190, 80))
    d.rectangle((120, 452, 180, 468), fill=(255, 255, 255)); d.rectangle((380, 452, 440, 468), fill=(255, 255, 255)); d.rectangle((402, 430, 418, 490), fill=(255, 255, 255))
    return c
def missed_card():
    c = Image.new("RGBA", (860, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, 859, 189), 36, fill=(235, 235, 240, 240))
    d.rounded_rectangle((30, 40, 140, 150), 26, fill=(40, 190, 80)); d.rectangle((60, 88, 110, 102), fill=(255, 255, 255))
    d.text((170, 30), "Phone", font=ImageFont.truetype(POP, 30), fill=(90, 90, 100))
    d.text((170, 75), "40 missed calls from Me", font=ImageFont.truetype(POP, 44), fill=(20, 20, 25))
    return c
POP = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
CALL = call_card(); MISSED = missed_card()

def frame(f):
    t = (f - 1) / FPS
    p, shot, u, ab = src_for(f)
    im = Image.open(p).convert("RGB").filter(ImageFilter.GaussianBlur(1.25))
    im = im.resize((W, H), Image.LANCZOS)
    # slow eased push per shot
    ease = 0.5 - 0.5 * math.cos(math.pi * min(max(u, 0), 1))
    z = 1.0 + 0.05 * ease
    if t >= 31.0: z = 1.0
    dx, dy, zj = jolt(t); z *= zj
    cw, ch = W / z, H / z; cx, cy = W / 2 + dx, H / 2 + dy
    im = im.crop((cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).resize((W, H), Image.BILINEAR)
    a = grade(im, warm=(shot in WARM)) * vig
    gn = np.asarray(Image.fromarray(((grain_bank[f % 8] * 0.5 + 0.5).clip(0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255 - 0.5
    a = a + gn[..., None] * 0.09
    # quick flash on big stings
    for ts, amp in STINGS:
        if amp >= 1 and 0 <= t - ts < 0.08: a = a * 1.35 + 0.03
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if 1.5 <= t < 4.43:
        u2 = min(1, (t - 1.5) / 0.25); e2 = 1 - (1 - u2) ** 3
        sh = int(6 * math.sin(t * 60)) if int(t * 2.5) % 2 == 0 else 0
        im.paste(CALL, ((W - CALL.width) // 2 + sh + int(dx), int(650 + (1 - e2) * 1300 + dy)), CALL)
    if 16.9 <= t < 18.05:
        u2 = min(1, (t - 16.9) / 0.2); e2 = 1 - (1 - u2) ** 3
        im.paste(MISSED, ((W - MISSED.width) // 2 + int(dx), int(620 - (1 - e2) * 800 + dy)), MISSED)
    d = ImageDraw.Draw(im)
    if t < 4.43 or t >= 31.0:
        # rule banner
        d.rounded_rectangle((70, 250, W - 70, 520), 26, fill=(10, 10, 14))
        draw_text_center(d, 268, "IN THIS TOWN...", frule, (255, 60, 50), 0)
        draw_text_center(d, 352, "IF YOUR PHONE RINGS FROM", ImageFont.truetype("fonts/Anton.ttf", 56), (255, 255, 255), 0)
        draw_text_center(d, 422, "YOUR OWN NUMBER, NEVER PICK UP.", ImageFont.truetype("fonts/Anton.ttf", 56), (255, 255, 255), 0)
        draw_text_center(d, 545, "a fictional story", fsmall, (200, 200, 210), 3)
    if t < 31.0: caption(d, t)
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
