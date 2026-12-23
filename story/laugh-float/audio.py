"""voice + user's music bed (ducked, drops out for the villain and the cliffhanger) + synthesized SFX -> mix.wav (-14 LUFS)"""
import numpy as np, soundfile as sf, json, subprocess, pyloudnorm as pyln
from scipy import signal
SR = 48000; DUR = 74.2; N = int(SR * DUR); rng = np.random.default_rng(7)
t = np.arange(N) / SR

# ---------- voice ----------
v, vsr = sf.read('voice_raw.wav'); v = signal.resample_poly(v, 2, 1)
v = np.pad(v[:N], (0, max(0, N - len(v))))
b, a = signal.butter(2, 90 / (SR / 2), 'high'); v = signal.lfilter(b, a, v)
env = np.sqrt(signal.lfilter([1 / 480], [1, -1 + 1 / 480], v ** 2) + 1e-9)
g = np.minimum(1, (0.14 / np.maximum(env, 1e-4)) ** 0.35); v = v * g; v /= np.max(np.abs(v)) * 1.05

# ---------- music: user's track, looped with a crossfade if needed ----------
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'music.m4a', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
m = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
XF = int(SR * 1.5)
while len(m) < N:
    fade = np.linspace(0, 1, XF)[:, None]
    m = np.concatenate([m[:-XF], m[-XF:] * (1 - fade) + m[:XF] * fade, m[XF:]])
m = m[:N]; m /= np.max(np.abs(m)) + 1e-9
# level automation: full; out when the giggles stop through the villain's speech; low while the machine sucks; back up for the comeback; out for the cliffhanger; back for the end card
lvl = np.interp(t, [0, 0.3, 30.2, 30.6, 39.8, 40.4, 44.9, 45.3, 47.2, 47.5, 66.0, 66.4, 72.2, 72.35, DUR - 0.6, DUR],
                [0.0, 1, 1, 0.0, 0.0, 0.35, 0.35, 0.55, 0.55, 1, 1, 0.0, 0.0, 1, 1, 0.0])
venv = np.sqrt(signal.lfilter([1 / 2400], [1, -1 + 1 / 2400], v ** 2)); venv = signal.filtfilt(*signal.butter(1, 5 / (SR / 2)), venv)
duck = 1 - 0.62 * np.clip(venv / 0.07, 0, 1)
music = m * (lvl * duck)[:, None] * 0.30

# ---------- SFX ----------
def env_ad(L, a=0.003, d=8.0):
    tt = np.arange(L) / SR; e = np.exp(-tt * d); na = max(1, int(a * SR)); e[:na] *= np.linspace(0, 1, na); return e
def sweep(f0, f1, L, kind='sin'):
    tt = np.arange(L) / SR; f = f0 * (f1 / f0) ** (tt / (L / SR)); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) if kind == 'sin' else (signal.sawtooth(ph) if kind == 'saw' else np.sign(np.sin(ph)))
def bp(x, lo, hi): return signal.lfilter(*signal.butter(2, [lo / (SR / 2), min(hi, 23000) / (SR / 2)], 'band'), x)
def lp(x, hi): return signal.lfilter(*signal.butter(2, hi / (SR / 2)), x)
def noise(L): return rng.standard_normal(L)
def sec(s): return int(SR * s)
def snd(k):
    if k in ('pop', 'pop_s', 'pop_big'):
        L = sec(0.12 if k != 'pop_big' else 0.35); f0 = {'pop': 380, 'pop_s': 650, 'pop_big': 180}[k]
        s = sweep(f0, f0 * 2.4, L) * env_ad(L, 0.001, 30 if k != 'pop_big' else 9)
        s += bp(noise(L), 1500, 6000) * env_ad(L, 0.001, 120) * 0.4
        return s * (0.55 if k == 'pop_s' else 0.8)
    if k in ('boing', 'boing_s', 'boing_big'):
        dur = {'boing': 0.45, 'boing_s': 0.25, 'boing_big': 0.8}[k]; L = sec(dur); tt = np.arange(L) / SR
        f = (160 if k == 'boing_big' else 230) * (1 + 0.6 * tt / dur) * (1 + 0.35 * np.exp(-tt * 6) * np.sin(2 * np.pi * 14 * tt))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(L, 0.002, 4.5 / dur)
        return s * (0.45 if k == 'boing_s' else 0.75)
    if k in ('whoosh', 'whoosh_s', 'whoosh_big', 'wind', 'rise'):
        dur = {'whoosh': 0.6, 'whoosh_s': 0.3, 'whoosh_big': 1.4, 'wind': 1.3, 'rise': 1.9}[k]; L = sec(dur); tt = np.arange(L) / SR
        n = noise(L); out = np.zeros(L); step = 960
        for i in range(0, L, step):
            u = i / L
            fc = {'whoosh': 400 + 2600 * u, 'whoosh_s': 800 + 3000 * u, 'whoosh_big': 2400 - 2000 * u, 'wind': 300 + 200 * np.sin(u * 6), 'rise': 200 + 1800 * u}[k]
            out[i:i + step] = bp(n[i:i + step], fc, fc * 2.3)
        s = out * np.sin(np.pi * tt / dur) ** 2 * (1.6 if k != 'wind' else 0.9)
        if k == 'rise': s += 0.25 * sweep(180, 700, L) * np.sin(np.pi * tt / dur * 0.5) ** 2
        return s
    if k == 'chime':
        L = sec(1.4); tt = np.arange(L) / SR; s = np.zeros(L)
        for i, f in enumerate([1568, 1976, 2349, 3136]):
            o = sec(0.06 * i); s[o:] += 0.25 * np.sin(2 * np.pi * f * tt[:L - o]) * np.exp(-tt[:L - o] * 4)
        return s
    if k in ('ding', 'ding_big'):
        L = sec(1.2); tt = np.arange(L) / SR
        s = 0.5 * np.sin(2 * np.pi * 1760 * tt) * np.exp(-tt * 5) + 0.2 * np.sin(2 * np.pi * 3520 * tt) * np.exp(-tt * 8)
        if k == 'ding_big':
            o = sec(0.12); s[o:] += 0.5 * np.sin(2 * np.pi * 2217 * tt[:L - o]) * np.exp(-tt[:L - o] * 4)
        return s
    if k == 'squeak': L = sec(0.15); return sweep(1100, 1900, L) * env_ad(L, 0.005, 12) * 0.35
    if k == 'cricket':
        L = sec(1.0); s = np.zeros(L); tt = np.arange(sec(0.04)) / SR
        for g_ in (0.0, 0.45):
            for j in range(3):
                o = sec(g_ + j * 0.06); s[o:o + len(tt)] += np.sin(2 * np.pi * 4600 * tt) * np.sin(np.pi * tt / 0.04) * 0.25
        return s
    if k in ('crash', 'thud', 'stomp', 'splat'):
        L = sec({'crash': 1.0, 'thud': 0.5, 'stomp': 0.3, 'splat': 0.35}[k]); tt = np.arange(L) / SR
        s = np.sin(2 * np.pi * (60 + 120 * np.exp(-tt * 18)) * tt) * np.exp(-tt * (6 if k == 'crash' else 12)) * 1.1
        s += lp(noise(L), 1200 if k != 'splat' else 800) * np.exp(-tt * (25 if k != 'splat' else 14)) * (1.2 if k != 'stomp' else 0.6)
        if k == 'crash':
            for j in range(12):
                o = rng.integers(0, L - sec(0.1)); ll = sec(0.08); ttt = np.arange(ll) / SR
                s[o:o + ll] += 0.3 * np.sin(2 * np.pi * rng.uniform(300, 900) * ttt) * np.exp(-ttt * 40)
        return s * (0.9 if k != 'stomp' else 0.8)
    if k in ('creak', 'wobble'):
        L = sec(0.5 if k == 'creak' else 1.2); tt = np.arange(L) / SR
        s = bp(signal.sawtooth(2 * np.pi * (95 + 25 * np.sin(2 * np.pi * 3 * tt)) * tt), 300, 2500) * np.sin(np.pi * tt / (L / SR)) * 0.35
        return s * (1 if k == 'creak' else 0.45)
    if k == 'slide': L = sec(0.3); return bp(noise(L), 1500, 5000) * np.sin(np.pi * np.arange(L) / L) * 0.35
    if k == 'clank':
        L = sec(0.25); tt = np.arange(L) / SR
        return sum(a_ * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, a_, d in [(880, 0.25, 25), (2310, 0.15, 35), (3720, 0.08, 45)])
    if k == 'squawk':
        L = sec(0.4); tt = np.arange(L) / SR
        f = 900 - 300 * tt / 0.4 + 60 * np.sin(2 * np.pi * 28 * tt)
        return bp(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR), 600, 3500) * np.sin(np.pi * tt / 0.4) ** 0.5 * 0.5
    if k == 'snatch': return np.concatenate([snd('whoosh_s')[:sec(0.2)], snd('pop')]) * 0.9
    if k == 'tweet':
        L = sec(1.0); s = np.zeros(L)
        for j in range(4):
            ll = sec(0.09); o = sec(0.2 * j + 0.05); s[o:o + ll] += sweep(2600, 3600, ll) * np.sin(np.pi * np.arange(ll) / ll) * 0.22
        return s
    if k == 'scratch':
        L = sec(0.45); tt = np.arange(L) / SR; n = noise(L); out = np.zeros(L)
        for i in range(0, L, 480):
            fc = 600 + 2400 * abs(np.sin(2 * np.pi * 3.2 * i / SR)); out[i:i + 480] = bp(n[i:i + 480], fc, fc * 1.8)
        return out * np.sin(np.pi * tt / 0.45) * 1.6
    if k == 'engine':
        L = sec(2.1); tt = np.arange(L) / SR
        s = lp(signal.sawtooth(2 * np.pi * (48 - 10 * tt / 2.1) * tt), 400) * 0.7 + lp(noise(L), 300) * 0.4
        return s * np.minimum(1, tt * 2) * np.minimum(1, (2.1 - tt) * 3)
    if k == 'horn':
        L = sec(0.5); tt = np.arange(L) / SR
        s = lp(np.sign(np.sin(2 * np.pi * 330 * tt)) + np.sign(np.sin(2 * np.pi * 415 * tt)), 2500) * 0.18
        return s * np.minimum(1, tt * 40) * np.minimum(1, (0.5 - tt) * 20)
    if k == 'brake': L = sec(0.4); tt = np.arange(L) / SR; return np.sin(2 * np.pi * (2300 + 80 * np.sin(2 * np.pi * 25 * tt)) * tt) * np.sin(np.pi * tt / 0.4) * 0.12
    if k in ('sting_s', 'sting', 'sting_big'):
        dur = {'sting_s': 0.8, 'sting': 1.4, 'sting_big': 2.4}[k]; L = sec(dur); tt = np.arange(L) / SR
        s = np.sin(2 * np.pi * (55 + 40 * np.exp(-tt * 8)) * tt) * np.exp(-tt * 2.5) * 0.9
        for f in [146.8, 174.6, 220, 293.7]:  # D minor brass-ish
            s += 0.12 * lp(signal.sawtooth(2 * np.pi * f * tt + rng.uniform(0, 6)), 1800) * np.exp(-tt * (3.0 / dur))
        s += bp(noise(L), 3000, 9000) * np.exp(-tt * 12) * 0.4
        return s * (0.7 if k == 'sting_s' else 1.0)
    if k == 'gasp':
        L = sec(0.6); tt = np.arange(L) / SR; n = noise(L)
        return (bp(n, 700, 1300) + 0.6 * bp(n, 2200, 3000)) * np.sin(np.pi * tt / 0.6) ** 2 * 0.6
    if k == 'boop': L = sec(0.16); return sweep(700, 420, L) * env_ad(L, 0.004, 10) * 0.4
    if k == 'cheer':
        L = sec(1.8); tt = np.arange(L) / SR; s = np.zeros(L)
        for j in range(14):
            fc = rng.uniform(500, 1100); o = rng.integers(0, sec(0.3)); ll = L - o
            s[o:] += bp(noise(ll), fc, fc * 1.6) * (1 + 0.5 * np.sin(2 * np.pi * rng.uniform(3, 6) * tt[:ll])) * 0.12
        for j in range(30):
            o = rng.integers(0, L - sec(0.03)); ll = sec(0.02); s[o:o + ll] += bp(noise(ll), 1200, 5000) * 0.25
        return s * np.minimum(1, tt * 6) * np.minimum(1, (1.8 - tt) * 2.5)
    if k == 'rumble_s': L = sec(0.8); tt = np.arange(L) / SR; return lp(noise(L), 150) * 4 * np.sin(np.pi * tt / 0.8)
    if k == 'dark':
        L = sec(2.6); tt = np.arange(L) / SR
        s = (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 65.4 * tt) + 0.3 * lp(signal.sawtooth(2 * np.pi * 110 * tt), 600))
        return s * np.minimum(1, tt * 3) * np.minimum(1, (2.6 - tt) * 1.5) * 0.45
    if k in ('stretch', 'stretch_s'):
        dur = 1.1 if k == 'stretch' else 0.45; L = sec(dur); tt = np.arange(L) / SR
        f = 180 + 260 * (tt / dur) ** 1.3 + 18 * np.sin(2 * np.pi * 7 * tt)
        s = lp(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR, 0.3), 1400) * np.sin(np.pi * tt / dur) ** 0.7 * 0.22
        return s
    if k == 'pop_huge':
        L = sec(0.9); tt = np.arange(L) / SR
        s = np.sin(2 * np.pi * (70 + 260 * np.exp(-tt * 12)) * tt) * np.exp(-tt * 5) * 1.2
        s += lp(noise(L), 3000) * np.exp(-tt * 9) * 0.9
        return s
    if k == 'whistle':
        L = sec(0.5); tt = np.arange(L) / SR
        s = np.sin(2 * np.pi * (2900 + 220 * np.sign(np.sin(2 * np.pi * 28 * tt))) * tt) * 0.25 + bp(noise(L), 2500, 3800) * 0.08
        return s * np.minimum(1, tt * 60) * np.minimum(1, (0.5 - tt) * 15)
    if k == 'bark':
        L = sec(0.22); tt = np.arange(L) / SR; f = 520 - 900 * tt
        s = bp(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR), 400, 2600) * np.exp(-tt * 14) * 0.8 + bp(noise(L), 800, 2500) * np.exp(-tt * 30) * 0.3
        return s
    if k == 'wah':
        out = []
        for j, f0 in enumerate((392, 370, 349, 311)):
            dur = 0.28 if j < 3 else 0.7; L = sec(dur); tt = np.arange(L) / SR
            f = f0 * (1 + (0.02 * np.sin(2 * np.pi * 6 * tt) if j == 3 else 0))
            out.append(lp(signal.sawtooth(2 * np.pi * f * tt), 1500) * np.sin(np.pi * tt / dur) ** 0.4 * 0.28)
        return np.concatenate(out)
    if k == 'squish':
        L = sec(0.3); tt = np.arange(L) / SR
        return (lp(noise(L), 900) * 1.4 + 0.4 * sweep(300, 120, L)) * np.sin(np.pi * tt / 0.3) * 0.6
    if k == 'chew':
        L = sec(2.0); s = np.zeros(L)
        for j in range(9):
            o = sec(0.2 * j + rng.uniform(0, 0.05)); ll = sec(0.12); tt = np.arange(ll) / SR
            s[o:o + ll] += lp(noise(ll), 700) * np.sin(np.pi * tt / 0.12) * 0.5
        return s
    if k == 'hum':
        L = sec(2.0); tt = np.arange(L) / SR
        return (np.sin(2 * np.pi * 220 * tt) + 0.5 * np.sin(2 * np.pi * 233 * tt)) * np.minimum(1, tt * 2) * np.minimum(1, (2.0 - tt) * 2) * 0.12
    if k == 'rain_s':
        L = sec(1.8); tt = np.arange(L) / SR; s = bp(noise(L), 2500, 9000) * 0.25
        for j in range(60):
            o = rng.integers(0, L - sec(0.02)); ll = sec(0.01); s[o:o + ll] += bp(noise(ll), 3000, 8000) * 0.5
        return s * np.minimum(1, tt * 8) * np.minimum(1, (1.8 - tt) * 3)
    if k == 'fwump':
        L = sec(0.35); tt = np.arange(L) / SR
        return (lp(noise(L), 900) * 1.6 + 0.5 * sweep(140, 70, L)) * np.sin(np.pi * tt / 0.35) ** 0.6 * 0.7
    if k == 'flip': return np.concatenate([snd('whoosh_s'), snd('pop')[:sec(0.1)] * 1.2])
    if k == 'click':
        L = sec(0.06); tt = np.arange(L) / SR
        return (bp(noise(L), 2000, 7000) + np.sin(2 * np.pi * 1800 * tt)) * np.exp(-tt * 120) * 0.8
    if k == 'clap':
        L = sec(0.12); tt = np.arange(L) / SR
        return bp(noise(L), 900, 4500) * np.exp(-tt * 45) * 1.1
    if k == 'thunder':
        L = sec(3.0); tt = np.arange(L) / SR
        crack = bp(noise(L), 800, 7000) * np.exp(-tt * 14) * 1.2
        rum = lp(noise(L), 120) * 7 * np.minimum(1, tt * 6) * np.exp(-tt * 1.1) * (1 + 0.5 * np.sin(2 * np.pi * 3 * tt))
        return (crack + rum) * 0.9
    if k == 'scramble':
        L = sec(1.2); s = np.zeros(L)
        for j in range(16):
            o = sec(0.07 * j + rng.uniform(0, 0.02)); ll = sec(0.05); tt = np.arange(ll) / SR
            s[o:o + ll] += lp(noise(ll), 900) * np.exp(-tt * 60) * 0.8
        return s
    if k == 'rain': return np.zeros(10)
    if k in ('giggle', 'giggle_o', 'laugh_m', 'laugh_big', 'moon_laugh'):
        n, gap, ln, f0, dec = {'giggle': (6, 0.1, 0.07, 720, 1.0), 'giggle_o': (5, 0.12, 0.08, 470, 0.97), 'laugh_m': (6, 0.15, 0.1, 210, 0.97),
                               'laugh_big': (8, 0.16, 0.12, 170, 0.96), 'moon_laugh': (6, 0.22, 0.17, 85, 0.97)}[k]
        L = sec(gap * n + 0.3); s = np.zeros(L)
        for j in range(n):
            ll = sec(ln); tt = np.arange(ll) / SR; f = f0 * dec ** j * (1 + 0.04 * np.sin(2 * np.pi * 9 * tt))
            ph = np.cumsum(f) / SR; saw = 2 * (ph % 1) - 1
            v = bp(saw, 600, 1300) + 0.6 * bp(saw, 1700, 2800) + 0.25 * bp(noise(ll), 2000, 5000)
            v *= np.sin(np.pi * tt / ln) ** 1.5
            o = sec(gap * j + rng.uniform(0, 0.01)); s[o:o + ll] += v
        return s / (np.max(np.abs(s)) + 1e-9) * (0.6 if k != 'moon_laugh' else 0.9)
    if k == 'tickle':
        L = sec(0.6); s = np.zeros(L)
        for j in range(10):
            ll = sec(0.035); tt = np.arange(ll) / SR; f = rng.uniform(1800, 3200)
            o = sec(0.055 * j); s[o:o + ll] += (np.sin(2 * np.pi * f * tt * (1 + 2 * tt)) * 0.5 + bp(noise(ll), 3000, 7000) * 0.5) * np.sin(np.pi * tt / 0.035)
        return s * 0.5
    if k == 'tiptoe':
        L = sec(0.05); tt = np.arange(L) / SR; return bp(noise(L), 2500, 6000) * np.exp(-tt * 90) * 0.35
    if k == 'bubbles':
        L = sec(0.9); s = np.zeros(L)
        for j in range(9):
            ll = sec(0.06); o = sec(rng.uniform(0, 0.8)); f = rng.uniform(500, 1100)
            o = min(o, L - ll); s[o:o + ll] += sweep(f, f * 2.2, ll) * env_ad(ll, 0.001, 40)
        return s * 0.5
    if k == 'knit':
        L = sec(0.6); s = np.zeros(L)
        for j in range(4):
            ll = sec(0.03); tt = np.arange(ll) / SR; o = sec(0.14 * j); s[o:o + ll] += bp(noise(ll), 3000, 8000) * np.exp(-tt * 150)
        return s * 0.5
    if k in ('vacuum_on', 'vacuum'):
        dur = 0.9 if k == 'vacuum_on' else 2.0; L = sec(dur); tt = np.arange(L) / SR; out = np.zeros(L); n = noise(L)
        for i in range(0, L, 960):
            u = i / L; fc = (300 + 1500 * u) if k == 'vacuum_on' else (1000 + 300 * np.sin(u * 20))
            out[i:i + 960] = bp(n[i:i + 960], fc, fc * 2.5)
        whine = np.sin(2 * np.pi * np.cumsum((500 + 500 * np.minimum(tt / 0.6, 1)) * (1 + 0.02 * np.sin(2 * np.pi * 6 * tt))) / SR) * 0.15
        return (out * 1.2 + whine) * np.sin(np.pi * np.minimum(tt / dur, 1)) ** 0.5 * np.minimum(1, (dur - tt) / 0.15)
    if k == 'slurp':
        L = sec(0.55); tt = np.arange(L) / SR; f = 900 - 600 * tt / 0.55
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bp(noise(L), 600, 2400) * 0.6) * np.sin(np.pi * tt / 0.55) * (0.6 + 0.4 * np.sin(2 * np.pi * 25 * tt)) * 0.7
    if k == 'snort':
        L = sec(0.28); tt = np.arange(L) / SR
        return bp(noise(L), 120, 700) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 38 * tt))) * np.sin(np.pi * tt / 0.28) * 1.6
    if k == 'bonk':
        L = sec(0.6); tt = np.arange(L) / SR
        return (np.sin(2 * np.pi * 310 * tt) + 0.6 * np.sin(2 * np.pi * 470 * tt) + 0.3 * np.sin(2 * np.pi * 820 * tt)) * np.exp(-tt * 9) * 0.8 + bp(noise(L), 1000, 5000) * np.exp(-tt * 80) * 0.5
    raise KeyError(k)

EV = json.load(open('events.json'))
fx = np.zeros(N)
for e in EV:
    s_ = snd(e['k']); i = int(e['t'] * SR); j = min(N, i + len(s_)); fx[i:j] += s_[:j - i]
ir = rng.standard_normal(int(SR * 0.9)) * np.exp(-np.arange(int(SR * 0.9)) / SR * 6); ir /= np.sqrt(np.sum(ir ** 2))
fx = fx + 0.18 * signal.fftconvolve(fx, ir)[:N]
fx *= 0.55 * np.maximum(duck, 0.7)
# end card whoosh/pop
fx[int(72.2 * SR):int(72.2 * SR) + sec(0.3)] += snd('whoosh_s')[:sec(0.3)] * 0.5

mix = np.stack([v * 0.95 + fx, v * 0.95 + fx], 1) + music
mix *= np.interp(t, [0, 0.01, DUR - 0.05, DUR], [0, 1, 1, 0])[:, None]
meter = pyln.Meter(SR)
L0 = meter.integrated_loudness(mix); mix = pyln.normalize.loudness(mix, L0, -14.0)
from scipy.ndimage import minimum_filter1d, uniform_filter1d
for _ in range(3):
    pk = np.max(np.abs(mix), 1); g = np.minimum(1, 0.84 / np.maximum(pk, 1e-6)); g = minimum_filter1d(g, 481); g = uniform_filter1d(g, 481)
    mix = mix * g[:, None]; L2 = meter.integrated_loudness(mix); mix = pyln.normalize.loudness(mix, L2, -14.0)
pk = np.max(np.abs(mix), 1); g = np.minimum(1, 0.89 / np.maximum(pk, 1e-6)); g = minimum_filter1d(g, 241); g = uniform_filter1d(g, 241)
mix = np.clip(mix * g[:, None], -0.95, 0.95)
print('LUFS in', round(L0, 2), 'out', round(meter.integrated_loudness(mix), 2), 'peak', round(float(np.max(np.abs(mix))), 3))
sf.write('mix.wav', mix.astype(np.float32), SR, subtype='PCM_24')
