import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
S = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/kok/'
k = Kokoro(S + 'kokoro-v1.0.onnx', S + 'voices-v1.0.bin')
# (text, pause after, tag)
L = [("In this town, never tell the new neighbor your name.", 0.45, "rule"),
     ("Mister Kemp told her his. Just to be polite.", 0.3, "ex1"),
     ("Now there are two Mister Kemps. Only one of them blinks.", 0.3, "ex1b"),
     ("His wife still isn't sure which one she kept.", 0.55, "ex1c"),
     ("Missus Alvarez only told her first name.", 0.3, "ex2"),
     ("Now the neighbor's name tag says Rosa.", 0.25, "ex2b"),
     ("And Missus Alvarez can't remember who that is.", 0.55, "ex2c"),
     ("The Pruitt brothers never said a word. They just waved.", 0.3, "ex3"),
     ("She guessed both names anyway.", 0.35, "ex3b"),
     ("Their house has been for sale for nine years.", 0.7, "ex3c"),
     ("But Milo? Milo walked right up and told her his name.", 0.35, "milo"),
     ("She dropped the pie.", 0.25, "milo2"),
     ("The moving truck was gone by sunset.", 0.7, "milo3"),
     ("Today, a new neighbor moved in across from me.", 0.35, "me"),
     ("I haven't said a word.", 1.9, "me2"),
     ("So why does her pie already say my name?", 0.3, "final")]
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
