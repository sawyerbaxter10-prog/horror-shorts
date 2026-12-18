import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
S = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/kok/'
k = Kokoro(S + 'kokoro-v1.0.onnx', S + 'voices-v1.0.bin')
L = [("In this town, never look at the driver of the midnight snowplow.", 0.35, "rule"),
     ("Dale peeked through his blinds.", 0.2, "ex1"),
     ("By morning, Dale was driving the plow.", 0.45, "ex1b"),
     ("Ruth just glanced. For one second.", 0.2, "ex2"),
     ("Now there are two in the cab.", 0.45, "ex2b"),
     ("The Parkers never looked.", 0.25, "ex3"),
     ("So the driver got out. And stood right behind them.", 0.55, "ex3b"),
     ("But Milo? Milo stares at the driver every single night.", 0.25, "milo"),
     ("And every night, the driver looks away first.", 1.1, "milo2"),
     ("You already looked at him.", 0.9, "final"),
     ("In the first second of this video.", 0.3, "final2")]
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
