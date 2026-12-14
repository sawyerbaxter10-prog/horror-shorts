import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
S='/tmp/claude-0/-home-claude-horror-shorts/2e91263d-1cd8-514d-9a52-d09c270f479b/scratchpad/kok/'
k=Kokoro(S+'kokoro-v1.0.onnx',S+'voices-v1.0.bin')
# (text, pause_after_seconds, tag)
L=[("In this town, if your mailbox flag goes up at night, you never open it.",0.45,"rule"),
("Mr. Dale opened his.",0.15,"ex1"),("A letter, in his own handwriting. Dated tomorrow.",0.2,"ex1b"),
("Nobody's seen him since.",0.45,"ex1c"),
("Mrs. Penn opened hers.",0.15,"ex2"),("A photo of her bed. Taken from under it.",0.45,"ex2b"),
("Old Gus opened his. It was empty.",0.2,"ex3"),("Then the flag went down.",0.15,"ex3b"),("So did Gus.",0.55,"ex3c"),
("But Milo? Milo opens every mailbox on the street.",0.25,"milo"),
("Because Milo is the one who fills them.",1.1,"milo2"),
("Oh. And yours? Your flag is up.",0.3,"final")]
out=[];t=0;meta=[]
for txt,p,tag in L:
    a,sr=k.create(txt,voice="am_onyx",speed=0.98,lang="en-us")
    a=np.asarray(a,dtype=np.float32)
    # trim silence
    idx=np.where(np.abs(a)>0.01)[0]; a=a[max(idx[0]-200,0):idx[-1]+800]
    meta.append(dict(text=txt,tag=tag,start=t,end=t+len(a)/sr))
    out.append(a); out.append(np.zeros(int(p*sr),np.float32)); t+=len(a)/sr+p
v=np.concatenate([np.zeros(int(0.3*sr),np.float32)]+out)
for m in meta: m['start']+=0.3; m['end']+=0.3
sf.write('voice_raw.wav',v,sr); json.dump(meta,open('lines.json','w'),indent=1)
print(sr,len(v)/sr); [print(round(m['start'],2),round(m['end'],2),m['text']) for m in meta]
