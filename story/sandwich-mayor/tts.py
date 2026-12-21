"""Kokoro TTS, three voices. Narrator am_michael, Pip = am_puck pitched up (resample), Baron = bm_george."""
import json, sys, numpy as np, soundfile as sf
from scipy import signal
from kokoro_onnx import Kokoro
S = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/models/'
k = Kokoro(S + 'kokoro-v1.0.onnx', S + 'voices-v1.0.bin')
V = {"N": ("am_michael", 1.08, 1.0), "P": ("am_puck", 0.86, 1.30), "B": ("bm_george", 0.92, 0.94)}
# (speaker, text, pause after, tag)
L = [("N", "In this town, whoever builds the tallest sandwich... becomes mayor.", 0.35, "rule"),
     ("N", "Right now, our mayor is a baby. Her sandwich is one cracker.", 0.15, "baby"),
     ("N", "It's been a slow year.", 0.35, "slow"),
     ("N", "So me and my best friend Pip decided to run.", 0.15, "run"),
     ("P", "Extra pickles!", 0.25, "cp1"),
     ("N", "Pip says that about everything.", 0.4, "every"),
     ("N", "Try number one. Ham, cheese, and twelve slices of bread.", 0.15, "try1"),
     ("N", "It tipped over onto the mailman... He delivered it anyway.", 0.4, "mail"),
     ("N", "Try number two... we climbed a ladder.", 0.1, "try2"),
     ("P", "Extra pickles!", 0.15, "cp2"),
     ("N", "A seagull stole the whole top half.", 0.4, "gull"),
     ("N", "Try number three... a trampoline.", 0.15, "try3"),
     ("N", "Pip bounced so high, he landed on the roof... still holding the pickles.", 0.45, "roof"),
     ("N", "Then the music stopped.", 0.3, "stop"),
     ("N", "Baron Crumbsworth rolled into town.", 0.3, "baron"),
     ("B", "Step aside, peasants. Behold... the Crumb Tower!", 0.35, "behold"),
     ("N", "His sandwich was taller than the water tower.", 0.2, "taller"),
     ("N", "But I looked closer... it was all bread. No filling.", 0.4, "bread"),
     ("N", "Then Pip had the best idea of his life.", 0.15, "idea"),
     ("P", "Extra pickles!", 0.3, "cp3"),
     ("N", "Everyone in town brought one thing. Lettuce. Tomatoes. A whole wheel of cheese.", 0.2, "town"),
     ("N", "Pip brought... a lot of pickles.", 0.3, "lot"),
     ("N", "Our sandwich went right through the clouds.", 0.3, "clouds"),
     ("N", "The baby handed me her mayor sash.", 0.25, "sash"),
     ("B", "This isn't over! I'll be back... with toast!", 0.45, "toast"),
     ("N", "Then the sky went dark... and a giant fork came down from the clouds.", 0.8, "fork")]
SR = 24000; out = []; t = 0.25; meta = []
for spk, txt, p, tag in L:
    vo, sp, pitch = V[spk]
    a, sr = k.create(txt, voice=vo, speed=sp, lang="en-us"); assert sr == SR
    a = np.asarray(a, dtype=np.float32)
    if pitch != 1.0:  # resample: plays back faster and higher
        up, dn = 100, int(round(100 * pitch)); a = signal.resample_poly(a, up, dn).astype(np.float32)
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(idx[0] - 200, 0):idx[-1] + 800]
    a *= 0.9 / np.max(np.abs(a))
    meta.append(dict(text=txt, tag=tag, spk=spk, start=t, end=t + len(a) / SR))
    out.append(a); out.append(np.zeros(int(p * SR), np.float32)); t += len(a) / SR + p
v = np.concatenate([np.zeros(int(0.25 * SR), np.float32)] + out)
sf.write('voice_raw.wav', v, SR); json.dump(meta, open('lines.json', 'w'), indent=1)
print(len(v) / SR); [print(f"{m['start']:6.2f} {m['end']:6.2f} {m['spk']} {m['text']}") for m in meta]
