import numpy as np, soundfile as sf, json, re
v,sr=sf.read('voice_raw.wav'); L=json.load(open('lines.json'))
hop=int(sr*0.01); e=np.array([np.sqrt(np.mean(v[i:i+hop]**2)) for i in range(0,len(v)-hop,hop)])
def syl(w):
    w0=w.lower(); w=w.lower().strip(".,?!'"); n=len(re.findall(r'[aeiouy]+',w)); 
    if w.endswith('e') and n>1 and not w.endswith('le'): n-=1
    return {"milo":2,"milo?":2,"mister":2,"missus":2,"dobbs":1,"reyes":2,"pastor":2,"eleven":3,"eighth":1,"eight.":1,"counted":2,"waiting":2,"behind":2,"porch.":1,"silly":2,"twenty.":2,"lawn.":1,"every":2,"morning,":2,"morning.":2,"less.":1,"didn't":2,"today,":2,"loud.":1,"i'll":1,"again.":2,"seven.":2,"years.":1,"there's":1,"people":2,"stop.":1,"town,":1,"said...":1,"wait.":1,"one":1,"rule.":1,"he's":1,"nine.":1,"fits":1}.get(w0,max(1,n))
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
