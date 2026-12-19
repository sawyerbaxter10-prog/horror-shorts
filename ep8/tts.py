import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
S = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/kok/'
k = Kokoro(S + 'kokoro-v1.0.onnx', S + 'voices-v1.0.bin')
L = [("In this town, if the frozen pond knocks, never knock back.", 0.35, "rule"),
     ("Gus knocked back once. As a joke.", 0.2, "ex1"),
     ("Now Gus knocks from underneath.", 0.45, "ex1b"),
     ("Ruth knocked back twice.", 0.2, "ex2"),
     ("The whole pond knocked back.", 0.45, "ex2b"),
     ("The Hendersons never knocked at all.", 0.25, "ex3"),
     ("So it followed them home. And knocked on their door.", 0.55, "ex3b"),
     ("But Milo? Milo knocks on the ice every single night.", 0.9, "milo"),
     ("Three knocks. That's how he lets them out.", 0.4, "milo2"),
     ("And tonight, they found your door.", 2.2, "final"),
     ("Don't knock back.", 0.3, "final2")]
out = []; t = 0; meta = []
for txt, p, tag in L:
    a, sr = k.create(txt, voice="am_onyx", speed=1.0, lang="en-us")
    a = np.asarray(a, dtype=np.float32)
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(idx[0] - 200, 0):idx[-1] + 800]
    meta.append(dict(text=txt, tag=tag, start=t, end=t + len(a) / sr))
    out.append(a); out.append(np.zeros(int(p * sr), np.float32)); t += len(a) / sr + p
v = np.concatenate([np.zeros(int(0.25 * sr), np.float32)] + out)
for m in meta: m['start'] += 0.25; m['end'] += 0.25
sf.write('voice_raw.wav', v, sr); json.dump(meta, open('lines.json', 'w'), indent=1)
print(sr, len(v) / sr); [print(round(m['start'], 2), round(m['end'], 2), m['text']) for m in meta]
