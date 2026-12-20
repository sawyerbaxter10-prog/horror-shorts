import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
S = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/kok/'
k = Kokoro(S + 'kokoro-v1.0.onnx', S + 'voices-v1.0.bin')
# (text, pause after, tag, speed)
L = [("In this town, never count the people at the bus stop.", 0.45, "rule", 1.05),
     ("Mister Dobbs counted six.", 0.3, "ex1", 1.0),
     ("Then he counted again. Seven.", 0.3, "ex1b", 0.95),
     ("He's been waiting for the bus for eleven years.", 0.55, "ex1c", 1.0),
     ("Missus Reyes counted from her front porch.", 0.3, "ex2", 1.0),
     ("Eight.", 0.35, "ex2b", 0.9),
     ("The eighth one was standing right behind her.", 0.55, "ex2c", 1.0),
     ("Pastor Bell said it was a silly rule. He counted twenty.", 0.3, "ex3", 1.0),
     ("The bus stop only fits nine.", 0.25, "ex3b", 1.0),
     ("The rest were standing on his lawn.", 0.7, "ex3c", 0.95),
     ("But Milo? Milo counts them every morning. Out loud.", 0.35, "milo", 1.0),
     ("And every morning, there's one less.", 0.7, "milo2", 0.95),
     ("Today, I walked past the bus stop. I didn't count.", 0.35, "me", 1.0),
     ("But Milo looked right at me, and said...", 0.6, "me2", 0.95),
     ("Eight.", 1.6, "me3", 0.85),
     ("Go back and count them. I'll wait.", 0.3, "final", 0.92)]
out = []; t = 0; meta = []
for txt, p, tag, sp in L:
    a, sr = k.create(txt, voice="am_onyx", speed=sp, lang="en-us")
    a = np.asarray(a, dtype=np.float32)
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(idx[0] - 200, 0):idx[-1] + 800]
    meta.append(dict(text=txt, tag=tag, start=t, end=t + len(a) / sr))
    out.append(a); out.append(np.zeros(int(p * sr), np.float32)); t += len(a) / sr + p
v = np.concatenate([np.zeros(int(0.2 * sr), np.float32)] + out)
for m in meta: m['start'] += 0.2; m['end'] += 0.2
sf.write('voice_raw.wav', v, sr); json.dump(meta, open('lines.json', 'w'), indent=1)
print(sr, len(v) / sr); [print(round(m['start'], 2), round(m['end'], 2), m['text']) for m in meta]
