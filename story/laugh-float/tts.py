"""Kokoro TTS, three voices. Narrator Ollie = am_michael, Biscuit (hamster) = af_nicole pitched up (resample), Doctor Frown = bm_george (lowered)."""
import json, sys, numpy as np, soundfile as sf
from scipy import signal
from kokoro_onnx import Kokoro
S = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/models/'
k = Kokoro(S + 'kokoro-v1.0.onnx', S + 'voices-v1.0.bin')
V = {"N": ("am_michael", 1.08, 1.0), "P": ("af_nicole", 0.95, 1.38), "D": ("bm_george", 0.9, 0.9)}
# (speaker, text, pause after, tag)
L = [("N", "In this town... every time you laugh, you float.", 0.3, "rule"),
     ("N", "A little giggle? You float a little. A big belly laugh? Bye-bye!", 0.3, "rule2"),
     ("N", "That's why everybody here wears heavy boots.", 0.3, "boots"),
     ("N", "I'm Ollie. And this is Biscuit, my tiny hamster.", 0.15, "intro"),
     ("P", "Tickle time!", 0.3, "cp1"),
     ("N", "Tickle number one... at breakfast.", 0.15, "t1"),
     ("N", "I floated straight up. My cereal floated with me.", 0.3, "cereal"),
     ("P", "Tickle time!", 0.25, "cp2"),
     ("N", "Tickle number two... the ice cream man.", 0.15, "t2"),
     ("N", "He laughed so hard, his whole truck floated away.", 0.3, "truck"),
     ("N", "Tickle number three... Grandma. She floated over the rooftops... and kept knitting.", 0.45, "t3"),
     ("N", "Then the giggles stopped.", 0.35, "stop"),
     ("N", "Doctor Frown rolled in on his giant Grump Machine.", 0.3, "doc"),
     ("D", "No more laughing! Everyone stays on the ground... forever!", 0.35, "villain"),
     ("N", "His machine sucked every giggle out of town.", 0.2, "suck"),
     ("N", "Even the ice cream truck came crashing down.", 0.4, "down"),
     ("N", "Then Biscuit climbed up onto the machine...", 0.15, "climb"),
     ("P", "Tickle time!", 0.25, "cp3"),
     ("N", "He tickled Doctor Frown, right on his feet.", 0.2, "feet"),
     ("N", "Doctor Frown snorted... then giggled... then laughed his biggest laugh ever.", 0.25, "laugh"),
     ("N", "He floated up, machine and all. And every giggle burst back out.", 0.3, "burst"),
     ("D", "Put me down! This is... actually fun!", 0.3, "fun"),
     ("N", "The whole town laughed... and floated, all together.", 0.35, "win"),
     ("N", "But Doctor Frown floated so high... he bumped the moon. And the moon... started laughing.", 0.6, "cliff")]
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
