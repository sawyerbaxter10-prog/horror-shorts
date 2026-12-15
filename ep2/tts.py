import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
S='/tmp/claude-0/-home-claude-horror-shorts/ef86813e-e941-5330-a150-17c14bdcf430/scratchpad/kok/'
k=Kokoro(S+'kokoro-v1.0.onnx',S+'voices-v1.0.bin')
L=[("In this town, if footprints in the snow lead to your door, and none lead away, you never open it.",0.45,"rule"),
("Mr. Hale opened his. Nobody there.",0.2,"ex1"),("Just wet footprints. Heading down his hallway.",0.5,"ex1b"),
("Mrs. Ortega shoveled hers away.",0.2,"ex2"),("By morning, they were back. On her roof.",0.5,"ex2b"),
("Old Pete followed his backwards.",0.2,"ex3"),("They started under his own bedroom window.",0.55,"ex3b"),
("But Milo? Milo opens every door in town.",0.25,"milo"),("Because every set of footprints is his.",1.15,"milo2"),
("Relax. Your door is still locked.",0.35,"final"),("He used the window.",0.3,"final2")]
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
