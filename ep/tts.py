import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
S='/tmp/claude-0/-home-claude-horror-shorts/fa7b7fc1-19dd-5de1-a6ce-7bff59023cd7/scratchpad/kok/'
k=Kokoro(S+'kokoro-v1.0.onnx',S+'voices-v1.0.bin')
L=[("In this town, if someone waves at you from a dark window, you never wave back.",0.45,"rule"),
("Mr. Hale waved back.",0.2,"ex1"),("The next night, his house went dark.",0.15,"ex1b"),
("And something inside it waved at the street.",0.45,"ex1c"),
("Mrs. Ortiz looked away instead.",0.15,"ex2"),("So every night, it waved from one house closer.",0.15,"ex2b"),
("Last night, it waved from her kitchen.",0.45,"ex2c"),
("Old Earl shut his curtains.",0.2,"ex3"),("The hand was on his side of the glass.",0.55,"ex3b"),
("But Milo? Milo waves back at every single one.",0.25,"milo"),
("And every window in town goes dark.",1.1,"milo2"),
("Except yours. Go ahead. Wave back.",0.3,"final")]
out=[];t=0;meta=[]
for txt,p,tag in L:
    a,sr=k.create(txt,voice="am_onyx",speed=0.98,lang="en-us")
    a=np.asarray(a,dtype=np.float32)
    idx=np.where(np.abs(a)>0.01)[0]; a=a[max(idx[0]-200,0):idx[-1]+800]
    meta.append(dict(text=txt,tag=tag,start=t,end=t+len(a)/sr))
    out.append(a); out.append(np.zeros(int(p*sr),np.float32)); t+=len(a)/sr+p
v=np.concatenate([np.zeros(int(0.3*sr),np.float32)]+out)
for m in meta: m['start']+=0.3; m['end']+=0.3
sf.write('voice_raw.wav',v,sr); json.dump(meta,open('lines.json','w'),indent=1)
print(sr,len(v)/sr); [print(round(m['start'],2),round(m['end'],2),m['text']) for m in meta]
