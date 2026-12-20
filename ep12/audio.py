import numpy as np, soundfile as sf, json, pyloudnorm as pyln
from scipy import signal
SR=48000; DUR=46.5; N=int(SR*DUR); rng=np.random.default_rng(3)
v,vsr=sf.read('voice_raw.wav'); 
v=signal.resample_poly(v,2,1)  # 24k->48k
v=v[:N]; v=np.pad(v,(0,N-len(v)))
# voice: highpass 80, gentle compression
b,a=signal.butter(2,80/(SR/2),'high'); v=signal.lfilter(b,a,v)
env=np.sqrt(signal.lfilter([1/480],[1,-1+1/480],v**2)+1e-9)
g=np.minimum(1,(0.12/np.maximum(env,1e-4))**0.4); v=v*g; v/=np.max(np.abs(v))*1.05
t=np.arange(N)/SR
# drone
d=np.zeros(N)
for f,amp in [(41.2,0.5),(41.6,0.4),(61.7,0.25),(82.4,0.12),(87.3,0.08)]:
    d+=amp*np.sin(2*np.pi*f*t+rng.uniform(0,6))
noise=rng.standard_normal(N); b,a=signal.butter(2,[200/(SR/2),900/(SR/2)],'band'); wind=signal.lfilter(b,a,noise)
wind*=0.5+0.5*np.sin(2*np.pi*0.13*t)**2
hiss=signal.lfilter(*signal.butter(2,[3000/(SR/2),9000/(SR/2)],'band'),rng.standard_normal(N))*0.15*(0.6+0.4*np.sin(2*np.pi*0.21*t))
d=d*0.6+wind*0.6+hiss
d*= (0.7+0.3*np.sin(2*np.pi*0.07*t))
def fade(x,a,bb):
    e=np.ones(N); e[:int(a*SR)]=np.linspace(0,1,int(a*SR)); return x*e
d=fade(d,1.2,0)
def burst(t0,kind):
    out=np.zeros(N); i=int(t0*SR); L=int(SR*2.5); tt=np.arange(L)/SR
    if kind=='hit':
        s=np.sin(2*np.pi*(55*np.exp(-tt*3)+30)*tt)*np.exp(-tt*4)*1.0
        s+=signal.lfilter(*signal.butter(2,400/(SR/2)),rng.standard_normal(L))*np.exp(-tt*25)*1.5
    elif kind=='sting':
        s=np.sin(2*np.pi*(70*np.exp(-tt*2)+28)*tt)*np.exp(-tt*2.2)*1.2
        for f in [311,329.6,466,493.9,739]:
            s+=0.12*np.sin(2*np.pi*f*tt+rng.uniform(0,6))*np.exp(-tt*1.6)*(1+0.5*np.sin(2*np.pi*6*tt))
        n=rng.standard_normal(L); s+=signal.lfilter(*signal.butter(2,[2000/(SR/2),7000/(SR/2)],'band'),n)*np.exp(-tt*6)*0.5
    elif kind=='knock':
        L=int(SR*0.6); tt=np.arange(L)/SR
        s=np.sin(2*np.pi*150*tt)*np.exp(-tt*28)*1.3+np.sin(2*np.pi*330*tt)*np.exp(-tt*35)*0.5+np.sin(2*np.pi*1850*tt)*np.exp(-tt*45)*0.12
        s+=signal.lfilter(*signal.butter(2,1500/(SR/2)),rng.standard_normal(L))*np.exp(-tt*140)*2.2
        s*=rng.uniform(0.75,1.0)
    elif kind=='dknock':
        L=int(SR*0.6); tt=np.arange(L)/SR
        s=np.sin(2*np.pi*105*tt)*np.exp(-tt*30)*1.6+np.sin(2*np.pi*210*tt)*np.exp(-tt*40)*0.7
        s+=signal.lfilter(*signal.butter(2,[300/(SR/2),2200/(SR/2)],'band'),rng.standard_normal(L))*np.exp(-tt*90)*3.0
    elif kind=='big':
        L=int(SR*3.5); tt=np.arange(L)/SR
        s=np.sin(2*np.pi*(80*np.exp(-tt*1.5)+25)*tt)*np.exp(-tt*1.3)*1.5
        for f in [233,246.9,349,370,523,554]:
            s+=0.14*np.sin(2*np.pi*f*tt+rng.uniform(0,6))*np.exp(-tt*0.9)
        n=rng.standard_normal(L); s+=signal.lfilter(*signal.butter(2,[1500/(SR/2),9000/(SR/2)],'band'),n)*np.exp(-tt*3)*0.7
    elif kind in ('shake','shakeL'):
        L=int(SR*(0.75 if kind=='shake' else 1.5)); tt=np.arange(L)/SR
        n=signal.lfilter(*signal.butter(2,[2500/(SR/2),9000/(SR/2)],'band'),rng.standard_normal(L))
        s=n*(0.5+0.5*np.sign(np.sin(2*np.pi*(7 if kind=='shake' else 11)*tt)))*np.minimum(1,(L/SR-tt)*4)*0.8
        for k in range(int(L/SR*14)):
            j=rng.integers(0,L-4000); f=rng.uniform(2500,5200); tk=np.arange(4000)/SR
            s[j:j+4000]+=0.18*np.sin(2*np.pi*f*tk)*np.exp(-tk*60)
    elif kind=='tick':
        L=int(SR*0.15); tt=np.arange(L)/SR
        s=np.sin(2*np.pi*1400*tt)*np.exp(-tt*90)*0.7+signal.lfilter(*signal.butter(2,2000/(SR/2),'high'),rng.standard_normal(L))*np.exp(-tt*300)*0.8
    elif kind=='tink':
        L=int(SR*1.2); tt=np.arange(L)/SR
        s=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*d) for f,a,d in [(2093,0.5,6),(3136,0.3,9),(4700,0.2,14)])
        s+=signal.lfilter(*signal.butter(2,3000/(SR/2),'high'),rng.standard_normal(L))*np.exp(-tt*200)*0.6
    elif kind=='whoosh':
        L=int(SR*1.1); tt=np.arange(L)/SR
        n=rng.standard_normal(L); out2=np.zeros(L)
        for k in range(0,L,960):
            fc=300+2600*(k/L); b2,a2=signal.butter(2,[fc/(SR/2),min(fc*2.2,20000)/(SR/2)],'band')
            seg=signal.lfilter(b2,a2,n[k:k+960]); out2[k:k+960]=seg
        s=out2*np.sin(np.pi*tt/1.1)**2*1.4
    elif kind=='rumble':
        L=int(SR*2.6); tt=np.arange(L)/SR
        s=signal.lfilter(*signal.butter(2,120/(SR/2)),rng.standard_normal(L))*6*np.minimum(1,tt*3)*np.minimum(1,(2.6-tt)*2)
        s+=0.3*np.sin(2*np.pi*38*tt)*np.minimum(1,tt*3)*np.minimum(1,(2.6-tt)*2)
    s[:48]*=np.linspace(0,1,48)
    j=min(N,i+len(s)); out[i:j]+=s[:j-i]; return out
EV=json.load(open('events.json'))
fx=sum(burst(e['t'],e['k']) for e in EV)
# reverb-ish tail for fx
ir=rng.standard_normal(int(SR*1.6))*np.exp(-np.arange(int(SR*1.6))/SR*3.5); ir/=np.sqrt(np.sum(ir**2))
fx=fx+0.35*signal.fftconvolve(fx,ir)[:N]
# near-silence from "I haven't said a word" through the final line until the last sting
qs=np.interp(t,[0,37.2,37.8,41.3,41.42,DUR],[1,1,0.04,0.04,0.7,0.7])
# duck under voice
venv=np.sqrt(signal.lfilter([1/2400],[1,-1+1/2400],v**2)); venv=signal.filtfilt(*signal.butter(1,6/(SR/2)),venv)
duck=1-0.55*np.clip(venv/0.08,0,1)
bed=d*0.10*qs*duck + fx*0.35*np.maximum(duck,0.75)
mix=v*0.9+bed
# end fade last 0.25s to avoid pop at loop
mix*=np.interp(t,[0,0.02,DUR-0.35,DUR-0.01,DUR],[0,1,1,0.0,0.0])
meter=pyln.Meter(SR); L=meter.integrated_loudness(mix); mix=pyln.normalize.loudness(mix,L,-14.0)
from scipy.ndimage import minimum_filter1d, uniform_filter1d
for _ in range(3):
    g=np.minimum(1,0.85/np.maximum(np.abs(mix),1e-6)); g=minimum_filter1d(g,481); g=uniform_filter1d(g,481); g=minimum_filter1d(g,481)
    mix=mix*g; L2=meter.integrated_loudness(mix); mix=pyln.normalize.loudness(mix,L2,-14.0)
g=np.minimum(1,0.89/np.maximum(np.abs(mix),1e-6)); g=minimum_filter1d(g,481); g=uniform_filter1d(g,481); mix=np.clip(mix*g,-0.95,0.95)
print('LUFS before',L,'after',meter.integrated_loudness(mix),'peak',np.max(np.abs(mix)))
L3=meter.integrated_loudness(np.stack([mix,mix],1)); mix=mix*10**((-14.0-L3)/20); print('stereo LUFS',L3,'peak',np.max(np.abs(mix)))
sf.write('mix.wav',np.stack([mix,mix],1).astype(np.float32),SR,subtype='PCM_24')
