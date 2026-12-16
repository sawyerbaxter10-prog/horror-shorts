import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
S='/tmp/claude-0/-home-claude-horror-shorts/c63b617f-103a-56f5-a5ef-70de27701ff0/scratchpad/kok/'
k=Kokoro(S+'kokoro-v1.0.onnx',S+'voices-v1.0.bin')
L=[("In this town, if your car is running in the driveway, and you never started it, you don't get in.",0.45,"rule"),
("Mr. Dale got in anyway. The doors locked themselves.",0.2,"ex1"),("Then the radio started saying his name.",0.5,"ex1b"),
("Mrs. Kim pulled the keys out. It kept running.",0.2,"ex2"),("Headlights aimed right at her bedroom.",0.5,"ex2b"),
("Old Gus looked through the windshield.",0.2,"ex3"),("Somebody was in the driver's seat. Wearing his coat.",0.55,"ex3b"),
("But Milo? Milo gets in every single time.",0.25,"milo"),("Because Milo is the one who starts them.",1.15,"milo2"),
("Hear that? That's your engine.",0.35,"final"),("He saved you the front seat.",0.3,"final2")]
out=[];t=0;meta=[]
for txt,p,tag in L:
    a,sr=k.create(txt,voice="am_onyx",speed=1.0,lang="en-us")
    a=np.asarray(a,dtype=np.float32)
    idx=np.where(np.abs(a)>0.01)[0]; a=a[max(idx[0]-200,0):idx[-1]+800]
    meta.append(dict(text=txt,tag=tag,start=t,end=t+len(a)/sr))
    out.append(a); out.append(np.zeros(int(p*sr),np.float32)); t+=len(a)/sr+p
v=np.concatenate([np.zeros(int(0.3*sr),np.float32)]+out)
for m in meta: m['start']+=0.3; m['end']+=0.3
sf.write('voice_raw.wav',v,sr); json.dump(meta,open('lines.json','w'),indent=1)
print(sr,len(v)/sr); [print(round(m['start'],2),round(m['end'],2),m['text']) for m in meta]
