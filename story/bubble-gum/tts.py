"""Kokoro TTS, three voices. Narrator am_michael, Bean = af_nicole pitched up (resample), Count Chewla = bm_george."""
import json, sys, numpy as np, soundfile as sf
from scipy import signal
from kokoro_onnx import Kokoro
S = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/models/'
k = Kokoro(S + 'kokoro-v1.0.onnx', S + 'voices-v1.0.bin')
V = {"N": ("am_michael", 1.08, 1.0), "B": ("af_nicole", 0.9, 1.32), "C": ("bm_george", 0.9, 0.93)}
# (speaker, text, pause after, tag)
L = [("N", "In this town, whoever blows the biggest bubble... gets the keys to the candy factory.", 0.35, "rule"),
     ("N", "I've been practicing for one whole year.", 0.15, "year"),
     ("N", "And my little cousin Bean is my coach.", 0.15, "coach"),
     ("B", "Chew harder!", 0.25, "cp1"),
     ("N", "That's the only tip Bean knows.", 0.4, "tip"),
     ("N", "Bubble number one... popped all over my face.", 0.2, "b1"),
     ("N", "My eyebrows are still pink.", 0.2, "brows"),
     ("B", "Chew harder!", 0.25, "cp2"),
     ("N", "Bubble number two got so big... it lifted me off the ground.", 0.2, "b2"),
     ("N", "I floated right past my teacher's window. She still gave me homework.", 0.4, "float"),
     ("N", "Bubble number three popped on Mister Waffles.", 0.15, "b3"),
     ("N", "Mister Waffles is a dog. Now he's a pink dog.", 0.45, "dog"),
     ("N", "Then the whole street went quiet.", 0.3, "quiet"),
     ("N", "Count Chewla rolled in with a bubble machine.", 0.3, "count"),
     ("C", "Out of my way, tiny chewers. Machines always win!", 0.35, "villain"),
     ("N", "His bubble was so big... it blocked out the sun.", 0.4, "sun"),
     ("N", "Then Bean climbed on the fountain...", 0.15, "fountain"),
     ("B", "Chew harder!", 0.3, "cp3"),
     ("N", "So the whole town chewed. Grandmas. Babies. Even Mister Waffles.", 0.3, "town"),
     ("N", "We stuck it all together... and I blew.", 0.3, "blew"),
     ("N", "Our bubble bumped his bubble... and his popped.", 0.3, "bump"),
     ("C", "Somebody... unstick me!", 0.35, "stuck"),
     ("N", "I got the golden keys.", 0.35, "keys"),
     ("N", "But when we opened the factory... a giant bubble rolled out. And someone was inside it.", 0.8, "cliff")]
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
