import json, os, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS = 30; W, H = 1080, 1920; DUR = 31.6; NF = int(round(DUR * FPS))
def F(t): return int(round(t * FPS)) + 1
SH = [("A", 0.0, 4.45), ("B", 4.45, 6.45), ("C1", 6.45, 9.4), ("C2", 9.4, 11.55), ("D1", 11.55, 13.4), ("D2", 13.4, 16.15),
      ("E1", 16.15, 18.6), ("E2", 18.6, 22.0), ("F1", 22.0, 25.4), ("F2", 25.4, 28.7), ("G", 28.7, 31.0)]
words = json.load(open("words.json")); EV = json.load(open("events.json"))
STINGS = [(e["t"], 1.0 if e["k"] != "hit" else 0.5) for e in EV]
fbig = ImageFont.truetype("fonts/Anton.ttf", 118)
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
    a = a * 1.3 * (np.array([1.05, 0.98, 0.95]) if warm else np.array([0.82, 0.95, 1.18])) + np.array([0.0, 0.006, 0.03])  # cool grade
    lum = a.mean(2, keepdims=True); a = lum + (a - lum) * 1.15
    a = np.clip(a, 0, 1) ** 1.12
    return a

# caption grouping: chunks of up to 3 words, breaking at punctuation
groups = []; cur = []
for w in words:
    cur.append(w)
    if w["w"][-1] in ".,?!" or len(cur) == 3:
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

def make_card(red):
    c = Image.new("RGBA", (640, 470), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rectangle((0, 0, 639, 469), fill=(232, 226, 205, 255))
    for y in range(120, 460, 46): d.line((30, y, 610, y), fill=(160, 175, 210, 255), width=2)
    hf = ImageFont.truetype("fonts/Caveat.ttf", 58); hf.set_variation_by_axes([700])
    ink = (25, 30, 80, 255)
    d.text((360, 22), "Dec 15", font=hf, fill=(170, 20, 20, 255) if red else ink)
    if red: d.ellipse((340, 20, 560, 100), outline=(190, 20, 20, 255), width=5)
    d.text((40, 120), "Dear Dale,", font=hf, fill=ink)
    d.text((70, 205), "see you tomorrow.", font=hf, fill=ink)
    d.text((300, 340), "- Dale", font=hf, fill=ink)
    return c.rotate(-4, expand=True, resample=Image.BICUBIC)
CARD = [make_card(False), make_card(True)]

_POL = {}
def polaroid():
    if "p" not in _POL:
        src = Image.open("fr/D2/f_0403.png").convert("RGB")
        src = Image.fromarray((np.clip(grade(src) * 1.8, 0, 1) * 255).astype(np.uint8))
        ph = src.crop((40, 300, 500, 760)).resize((480, 480), Image.LANCZOS)
        c = Image.new("RGBA", (540, 640), (238, 236, 228, 255)); c.paste(ph, (30, 30))
        dd = ImageDraw.Draw(c); hf = ImageFont.truetype("fonts/Caveat.ttf", 50); hf.set_variation_by_axes([700])
        dd.text((150, 540), "sweet dreams", font=hf, fill=(30, 30, 40, 255))
        _POL["p"] = c.rotate(3, expand=True, resample=Image.BICUBIC)
    return _POL["p"]

def frame(f):
    t = (f - 1) / FPS
    p, shot, u, ab = src_for(f)
    im = Image.open(p).convert("RGB").filter(ImageFilter.GaussianBlur(1.25))
    im = im.resize((W, H), Image.LANCZOS)
    # slow eased push per shot
    ease = 0.5 - 0.5 * math.cos(math.pi * min(max(u, 0), 1))
    z = 1.0 + 0.06 * ease if shot != "A" or t < 31.0 else 1.0
    if t >= 31.0: z = 1.0
    dx, dy, zj = jolt(t); z *= zj
    cw, ch = W / z, H / z; cx, cy = W / 2 + dx, H / 2 + dy
    im = im.crop((cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).resize((W, H), Image.BILINEAR)
    a = grade(im, warm=(shot == "D2")) * vig
    if shot == "D2": a = a * 1.5
    gn = np.asarray(Image.fromarray(((grain_bank[f % 8] * 0.5 + 0.5).clip(0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255 - 0.5
    a = a + gn[..., None] * 0.09
    # quick flash on big stings
    for ts, amp in STINGS:
        if amp >= 1 and 0 <= t - ts < 0.08: a = a * 1.35 + 0.03
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if 13.4 <= t < 14.68:
        u2 = min(1, (t - 13.4) / 0.22); e2 = 1 - (1 - u2) ** 3; pc = polaroid()
        im.paste(pc, ((W - pc.width) // 2 + int(dx), int(430 + (1 - e2) * 1000 + dy)), pc)
    if 7.5 <= t < 9.4:
        u2 = min(1, (t - 7.5) / 0.25); e2 = 1 - (1 - u2) ** 3
        card = CARD[1 if t >= 8.25 else 0]
        x = (W - card.width) // 2 + int(dx); y = int(560 + (1 - e2) * 900 + dy)
        im.paste(card, (x, y), card)
    d = ImageDraw.Draw(im)
    if t < 4.45:
        al = min(1, t / 0.2)
        # rule banner
        d.rounded_rectangle((70, 250, W - 70, 520), 26, fill=(10, 10, 14))
        draw_text_center(d, 268, "IN THIS TOWN...", frule, (255, 60, 50), 0)
        draw_text_center(d, 352, "IF YOUR MAILBOX FLAG GOES UP", ImageFont.truetype("fonts/Anton.ttf", 56), (255, 255, 255), 0)
        draw_text_center(d, 422, "AT NIGHT, NEVER OPEN IT.", ImageFont.truetype("fonts/Anton.ttf", 56), (255, 255, 255), 0)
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
