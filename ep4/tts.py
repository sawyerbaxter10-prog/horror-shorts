import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
S='/tmp/claude-0/-home-claude-horror-shorts/f07e8c2e-ccf6-5c60-ab54-7f4b7d3d3c5c/scratchpad/kok/'
k=Kokoro(S+'kokoro-v1.0.onnx',S+'voices-v1.0.bin')
L=[("In this town, if carolers sing at your door after midnight, you don't open it.",0.45,"rule"),
("Mr. Hale opened it anyway. They stopped singing.",0.2,"ex1"),("The next night, there was one more caroler.",0.5,"ex1b"),
("Mrs. Ortiz turned off every light.",0.2,"ex2"),("They kept singing. From inside her chimney.",0.5,"ex2b"),
("Old Ray peeked through the blinds.",0.2,"ex3"),("None of them had mouths. The singing didn't stop.",0.55,"ex3b"),
("But Milo? Milo opens the door every single time.",0.25,"milo"),("Because Milo is the one who taught them the song.",1.15,"milo2"),
("Listen. They're on your street now.",0.35,"final"),("And tonight, the song has your name in it.",0.3,"final2")]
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
