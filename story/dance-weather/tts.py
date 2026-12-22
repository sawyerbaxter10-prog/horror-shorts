"""Kokoro TTS, three voices. Narrator am_michael, Puff = af_sky pitched up (resample), Baron Von Drizzle = bm_fable (lowered)."""
import json, sys, numpy as np, soundfile as sf
from scipy import signal
from kokoro_onnx import Kokoro
S = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/models/'
k = Kokoro(S + 'kokoro-v1.0.onnx', S + 'voices-v1.0.bin')
V = {"N": ("am_michael", 1.08, 1.0), "P": ("af_sky", 0.92, 1.36), "D": ("bm_fable", 0.88, 0.92)}
# (speaker, text, pause after, tag)
L = [("N", "In this town, the best dancer... controls the weather.", 0.3, "rule"),
     ("N", "Win the Saturday dance-off, and you get the golden weather remote.", 0.25, "remote"),
     ("N", "My best friend Puff is a tiny cloud.", 0.15, "puff"),
     ("P", "Wiggle wiggle!", 0.25, "cp1"),
     ("N", "That's the only dance tip Puff knows.", 0.35, "tip"),
     ("N", "Dance move number one... the worm.", 0.2, "m1"),
     ("N", "It rained. But only on me.", 0.2, "rain"),
     ("P", "Wiggle wiggle!", 0.25, "cp2"),
     ("N", "Dance move number two... I spun so fast, I made a tornado.", 0.15, "m2"),
     ("N", "It stole every sock in town.", 0.3, "socks"),
     ("N", "Dance move number three... the moonwalk. And it rained pancakes.", 0.15, "m3"),
     ("N", "The mailman caught one with his face.", 0.45, "mail"),
     ("N", "Then the sky turned gray.", 0.3, "gray"),
     ("N", "Baron Von Drizzle stepped out of his umbrella shop.", 0.3, "baron"),
     ("D", "When I win, it rains forever... and everyone buys my umbrellas!", 0.35, "villain"),
     ("N", "He danced with ten spinning umbrellas. Honestly? Amazing.", 0.25, "umb"),
     ("N", "Thunder boomed... and everybody ran.", 0.4, "thunder"),
     ("N", "Then Puff floated up onto the stage...", 0.15, "stage"),
     ("P", "Wiggle wiggle!", 0.3, "cp3"),
     ("N", "So the whole town wiggled. Kids. Grandpas. Even the mailman.", 0.25, "town"),
     ("N", "We wiggled so hard... the clouds wiggled too. And the sun burst out.", 0.25, "sun"),
     ("N", "Every umbrella flipped inside out.", 0.2, "flip"),
     ("D", "My beautiful umbrellas!", 0.35, "sad"),
     ("N", "I won the golden weather remote.", 0.35, "win"),
     ("N", "But when I pressed the big red button... the clouds opened. And a giant eye looked down at us.", 0.8, "cliff")]
SR = 24000; out = []; t = 0.25; meta = []
for spk, txt, p, tag in L:
    vo, sp, pitch = V[spk]
    a, sr = k.create(txt, voice=vo, speed=sp, lang="en-us"); assert sr == SR
    a = np.asarray(a, dtype=np.float32)
    if pitch != 1.0:  # resample: plays back faster/slower and higher/lower
        up, dn = 100, int(round(100 * pitch)); a = signal.resample_poly(a, up, dn).astype(np.float32)
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(idx[0] - 200, 0):idx[-1] + 800]
    a *= 0.9 / np.max(np.abs(a))
    meta.append(dict(text=txt, tag=tag, spk=spk, start=t, end=t + len(a) / SR))
    out.append(a); out.append(np.zeros(int(p * SR), np.float32)); t += len(a) / SR + p
v = np.concatenate([np.zeros(int(0.25 * SR), np.float32)] + out)
sf.write('voice_raw.wav', v, SR); json.dump(meta, open('lines.json', 'w'), indent=1)
print(len(v) / SR); [print(f"{m['start']:6.2f} {m['end']:6.2f} {m['spk']} {m['text']}") for m in meta]
