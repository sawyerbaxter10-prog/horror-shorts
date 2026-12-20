import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
S = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/kok/'
k = Kokoro(S + 'kokoro-v1.0.onnx', S + 'voices-v1.0.bin')
# (text, pause after, tag)
L = [("In this town, if your shadow walks away, never follow it.", 0.45, "rule"),
     ("Mister Dale followed his. Two blocks. Into the old car wash.", 0.3, "ex1"),
     ("His shadow came out. He didn't.", 0.3, "ex1b"),
     ("Now it shovels his driveway. Every Sunday at two fourteen.", 0.55, "ex1c"),
     ("Missus Ortiz didn't follow hers. She waited eleven years.", 0.3, "ex2"),
     ("Yesterday, it came back. Taller.", 0.6, "ex2b"),
     ("The Henderson brothers followed theirs together.", 0.3, "ex3"),
     ("Now their yard has three shadows. Standing perfectly still.", 0.3, "ex3b"),
     ("Nobody's casting them.", 0.8, "ex3c"),
     ("But Milo? Milo never had a shadow. Not even at noon.", 0.4, "milo"),
     ("Yesterday, he walked down Main Street,", 0.15, "milo2"),
     ("and every shadow in town got up and followed him.", 0.7, "milo3"),
     ("Mine went too.", 0.35, "me"),
     ("So I followed it.", 1.9, "me2"),
     ("Hi. I'm the one that came back.", 0.3, "final")]
out = []; t = 0; meta = []
for txt, p, tag in L:
    a, sr = k.create(txt, voice="am_onyx", speed=1.0, lang="en-us")
    a = np.asarray(a, dtype=np.float32)
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(idx[0] - 200, 0):idx[-1] + 800]
    meta.append(dict(text=txt, tag=tag, start=t, end=t + len(a) / sr))
    out.append(a); out.append(np.zeros(int(p * sr), np.float32)); t += len(a) / sr + p
v = np.concatenate([np.zeros(int(0.2 * sr), np.float32)] + out)
for m in meta: m['start'] += 0.2; m['end'] += 0.2
sf.write('voice_raw.wav', v, sr); json.dump(meta, open('lines.json', 'w'), indent=1)
print(sr, len(v) / sr); [print(round(m['start'], 2), round(m['end'], 2), m['text']) for m in meta]
