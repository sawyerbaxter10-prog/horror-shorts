import numpy as np, soundfile as sf, json, pyloudnorm as pyln
from scipy import signal
SR=48000; DUR=31.6; N=int(SR*DUR); rng=np.random.default_rng(3)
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
d=d*0.6+wind*0.6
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
    elif kind=='big':
        L=int(SR*3.5); tt=np.arange(L)/SR
        s=np.sin(2*np.pi*(80*np.exp(-tt*1.5)+25)*tt)*np.exp(-tt*1.3)*1.5
        for f in [233,246.9,349,370,523,554]:
            s+=0.14*np.sin(2*np.pi*f*tt+rng.uniform(0,6))*np.exp(-tt*0.9)
        n=rng.standard_normal(L); s+=signal.lfilter(*signal.butter(2,[1500/(SR/2),9000/(SR/2)],'band'),n)*np.exp(-tt*3)*0.7
    elif kind=='bell':
        L=int(SR*2.5); tt=np.arange(L)/SR; s=np.zeros(L)
        for off,f in [(0,659.3),(0.42,523.3)]:
            i0=int(off*SR); u=tt[:L-i0]
            s[i0:]+=0.35*(np.sin(2*np.pi*f*u)+0.4*np.sin(2*np.pi*f*2.76*u))*np.exp(-u*3)
        s*=1.0
    s[:48]*=np.linspace(0,1,48)
    j=min(N,i+len(s)); out[i:j]+=s[:j-i]; return out
EV=json.load(open('events.json'))
fx=sum(burst(e['t'],e['k']) for e in EV)
# reverb-ish tail for fx
ir=rng.standard_normal(int(SR*1.6))*np.exp(-np.arange(int(SR*1.6))/SR*3.5); ir/=np.sqrt(np.sum(ir**2))
fx=fx+0.35*signal.fftconvolve(fx,ir)[:N]
# near-silence before final line: drop drone 27.75-28.8
qe=np.ones(N)
for (a,bq,val) in [(27.7,27.95,0.08)]:
    pass
qs=np.interp(t,[0,26.7,27.0,27.85,28.1,DUR],[1,1,0.05,0.05,0.5,0.5])
# duck under voice
venv=np.sqrt(signal.lfilter([1/2400],[1,-1+1/2400],v**2)); venv=signal.filtfilt(*signal.butter(1,6/(SR/2)),venv)
duck=1-0.55*np.clip(venv/0.08,0,1)
# phone buzz pulses during Burt's ignored calls
bz=np.zeros(N)
for k in range(5):
    t0=15.7+k*0.48; i=int(t0*SR); L=int(0.28*SR); tt=np.arange(L)/SR
    bz[i:i+L]+=np.sign(np.sin(2*np.pi*150*tt))*0.25*np.sin(np.pi*tt/0.28)
bz=signal.lfilter(*signal.butter(2,900/(SR/2)),bz)
bed=d*0.10*qs*duck + fx*0.35*np.maximum(duck,0.75) + bz*0.12
mix=v*0.9+bed
# end fade last 0.25s to avoid pop at loop
mix*=np.interp(t,[0,0.03,DUR-0.25,DUR],[0,1,1,0.0])
meter=pyln.Meter(SR); L=meter.integrated_loudness(mix); mix=pyln.normalize.loudness(mix,L,-14.0)
from scipy.ndimage import minimum_filter1d, uniform_filter1d
for _ in range(3):
    g=np.minimum(1,0.85/np.maximum(np.abs(mix),1e-6)); g=minimum_filter1d(g,481); g=uniform_filter1d(g,481); g=minimum_filter1d(g,481)
    mix=mix*g; L2=meter.integrated_loudness(mix); mix=pyln.normalize.loudness(mix,L2,-14.0)
g=np.minimum(1,0.89/np.maximum(np.abs(mix),1e-6)); g=minimum_filter1d(g,481); g=uniform_filter1d(g,481); mix=np.clip(mix*g,-0.95,0.95)
print('LUFS before',L,'after',meter.integrated_loudness(mix),'peak',np.max(np.abs(mix)))
mix=mix*10**(-3.01/20)
sf.write("mix.wav",np.stack([mix,mix],1).astype(np.float32),SR,subtype='PCM_24')
