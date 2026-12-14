import json, numpy as np, soundfile as sf, sys
from kokoro_onnx import Kokoro
S='/tmp/claude-0/-home-claude-horror-shorts/910611a9-4298-50cf-99e0-f62513fb575b/scratchpad/kok/'
k=Kokoro(S+'kokoro-v1.0.onnx',S+'voices-v1.0.bin')
# (text, pause_after_seconds, tag)
L=[("In this town, if your phone rings from your own number, you never pick up.",0.45,"rule"),
("Mr. Hale picked up.",0.15,"ex1"),("His own voice whispered, don't turn around.",0.2,"ex1b"),
("He turned around.",0.5,"ex1c"),
("Mrs. Ortiz picked up.",0.15,"ex2"),("She heard herself screaming.",0.2,"ex2b"),("From upstairs.",0.5,"ex2c"),
("Old Burt let it ring. Forty times.",0.2,"ex3"),("Then his doorbell rang.",0.2,"ex3b"),("It was him.",0.55,"ex3c"),
("But Milo? Milo always picks up.",0.25,"milo"),
("Last night, his own voice was crying.",0.2,"milo2"),("It said...",1.1,"milo3"),
("Please. Let me back in.",0.3,"final")]
voice=sys.argv[1] if len(sys.argv)>1 else "am_onyx"
out=[];t=0;meta=[]
for txt,p,tag in L:
    a,sr=k.create(txt,voice=voice,speed=0.97,lang="en-us")
    a=np.asarray(a,dtype=np.float32)
    idx=np.where(np.abs(a)>0.01)[0]; a=a[max(idx[0]-200,0):idx[-1]+800]
    meta.append(dict(text=txt,tag=tag,start=t,end=t+len(a)/sr))
    out.append(a); out.append(np.zeros(int(p*sr),np.float32)); t+=len(a)/sr+p
v=np.concatenate([np.zeros(int(0.3*sr),np.float32)]+out)
for m in meta: m['start']+=0.3; m['end']+=0.3
sf.write('voice_raw.wav',v,sr); json.dump(meta,open('lines.json','w'),indent=1)
print(sr,len(v)/sr); [print(round(m['start'],2),round(m['end'],2),m['text']) for m in meta]
