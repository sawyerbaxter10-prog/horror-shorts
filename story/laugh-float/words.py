import numpy as np, soundfile as sf, json, re
v,sr=sf.read('voice_raw.wav'); L=json.load(open('lines.json'))
hop=int(sr*0.01); e=np.array([np.sqrt(np.mean(v[i:i+hop]**2)) for i in range(0,len(v)-hop,hop)])
def syl(w):
    w0=w.lower(); w=w.lower().strip(".,?!'"); n=len(re.findall(r'[aeiouy]+',w)); 
    if w.endswith('e') and n>1 and not w.endswith('le'): n-=1
    return {"giggle":2,"little":2,"belly":2,"bye-bye":2,"everybody":4,"heavy":2,"ollie":2,"biscuit":2,"hamster":2,"tickle":2,"number":2,"breakfast":2,"floated":2,"cereal":3,"ice":1,"cream":1,"laughed":1,"whole":1,"grandma":2,"rooftops":2,"knitting":2,"giggles":2,"stopped":1,"doctor":2,"frown":1,"rolled":1,"giant":2,"grump":1,"machine":2,"laughing":2,"everyone":3,"ground":1,"forever":3,"sucked":1,"every":2,"crashing":2,"climbed":1,"tickled":2,"snorted":2,"giggled":2,"biggest":2,"burst":1,"actually":4,"together":3,"bumped":1,"started":2,"float":1,"moon":1,"tiny":2}.get(w.strip("."),max(1,n))
out=[]
for ln in L:
    a,b=int(ln['start']*100),int(ln['end']*100); seg=e[a:b]
    quiet=seg<0.03*e.max()
    # find internal gaps >=12 frames
    gaps=[];i=0
    while i<len(quiet):
        if quiet[i]:
            j=i
            while j<len(quiet) and quiet[j]: j+=1
            if j-i>=7 and i>5 and j<len(quiet)-5: gaps.append((a+i,a+j))
            i=j
        else: i+=1
    chunks=[c.strip() for c in re.split(r'(?<!Mr\.)(?<!Mrs\.)(?<=[,.?!])\s+',ln['text']) if c.strip()]
    # merge chunks to match gaps count
    tot=sum(sum(syl(w)+0.6 for w in c.split()) for c in chunks); bounds=[];p=a
    for c in chunks[:-1]:
        p+=(b-a)*sum(syl(w)+0.6 for w in c.split())/tot
        near=[g for g in gaps if abs((g[0]+g[1])/2-p)<35]
        if near:
            g=min(near,key=lambda g:abs((g[0]+g[1])/2-p)); bounds.append(g)
        else: bounds.append((p,p))
    spans=[];prev=a
    for g in bounds: spans.append((prev,g[0])); prev=g[1]
    spans.append((prev,b))
    print(ln['text'],'gaps',len(gaps),'chunks',len(chunks))
    for c,(s0,s1) in zip(chunks,spans):
        ws=c.split(); tot=sum(syl(w)+0.6 for w in ws); p=s0
        for w in ws:
            d=(s1-s0)*(syl(w)+0.6)/tot; out.append(dict(w=w,s=p/100,e=(p+d)/100,tag=ln['tag'])); p+=d
json.dump(out,open('words.json','w'),indent=0)
for o in out: print(f"{o['s']:.2f} {o['w']}")
