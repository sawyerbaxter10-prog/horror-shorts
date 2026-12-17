import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
S = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/kok/'
k = Kokoro(S + 'kokoro-v1.0.onnx', S + 'voices-v1.0.bin')
L = [("In this town, if your Christmas lights spell a word, never read it.", 0.35, "rule"),
     ("Mr. Dale's lights spelled hello. He read it out loud.", 0.2, "ex1"),
     ("By morning, they spelled thanks. Dale was gone.", 0.45, "ex1b"),
     ("Mrs. Kim's lights spelled look up.", 0.25, "ex2"),
     ("She did.", 0.55, "ex2b"),
     ("Old Gus unplugged his.", 0.3, "ex3"),
     ("They spelled his name anyway.", 0.55, "ex3b"),
     ("But Milo? Milo reads every word. Out loud.", 0.25, "milo"),
     ("And every night, the lights spell back: sorry, Milo.", 1.1, "milo2"),
     ("Your lights just spelled something.", 0.9, "final"),
     ("And you already read it.", 0.3, "final2")]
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
