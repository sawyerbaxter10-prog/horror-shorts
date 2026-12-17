import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=2560,1440
im=Image.open('raw.png').convert('RGB')
a=np.asarray(im).astype(np.float32)/255
br=np.clip(a-0.6,0,1); bl=np.asarray(Image.fromarray((br*255).astype(np.uint8)).resize((W//8,H//8)).filter(ImageFilter.GaussianBlur(6)).resize((W,H))).astype(np.float32)/255
a=a+bl*np.array([1,.8,.6])*0.9
a=a*np.array([0.8,0.92,1.15])*0.95
lum=a.mean(2,keepdims=True); a=lum+(a-lum)*1.1; a=np.clip(a,0,1)**1.15
yy,xx=np.mgrid[0:H,0:W]
# darken left side for text legibility
lg=np.clip((1700-xx)/1300,0,1)[...,None]; a=a*(1-0.55*lg)
vig=1-0.6*np.clip(((xx-W/2)/(W*0.6))**2+((yy-H/2)/(H*0.62))**2,0,1)**1.4; a=a*vig[...,None]
rng=np.random.default_rng(2); a=a+rng.normal(0,0.025,(H,W,1)).astype(np.float32)
im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
# snow
ov=Image.new('L',(W,H),0); d=ov.ImageDraw if False else ImageDraw.Draw(ov); random.seed(4)
for i in range(700):
    x,y=random.uniform(0,W),random.uniform(0,H); r=random.choice([2,3,3,4,6,9])
    d.ellipse((x-r,y-r,x+r,y+r),fill=random.randint(110,210))
ov=ov.filter(ImageFilter.GaussianBlur(1.8)); im=Image.composite(Image.new('RGB',(W,H),(215,225,245)),im,ov.point(lambda v:int(v*0.7)))
d=ImageDraw.Draw(im)
A='/home/claude/horror-shorts/ep/fonts/Anton.ttf'; P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
def fit(txt,path,size,maxw):
    while True:
        f=ImageFont.truetype(path,size)
        if d.textbbox((0,0),txt,font=f)[2]<=maxw: return f
        size-=4
X=560
f1=ImageFont.truetype(A,66); f2=fit("WHISPERS AFTER DARK",A,150,1080); f3=fit("A new creepy town rule every night.",P,44,1080)
def glow_text(xy,txt,f,fill,gcol,rad=14):
    g=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g); gd.text(xy,txt,font=f,fill=gcol); g=g.filter(ImageFilter.GaussianBlur(rad))
    im.paste(g,(0,0),g); ImageDraw.Draw(im).text(xy,txt,font=f,fill=fill,stroke_width=3,stroke_fill=(0,0,0))
glow_text((X,535),"IN THIS TOWN…",f1,(255,60,50),(255,40,30,200))
glow_text((X,612),"WHISPERS AFTER DARK",f2,(245,245,250),(150,170,255,140),18)
d=ImageDraw.Draw(im)
y3=612+d.textbbox((0,0),"W",font=f2)[3]+22
d.text((X,y3),"A new creepy town rule every night.",font=f3,fill=(235,215,90))
im.save('YouTube banner - Whispers After Dark.png')
# safe-area preview
pv=im.copy(); pd=ImageDraw.Draw(pv); pd.rectangle(((W-1546)//2,(H-423)//2,(W+1546)//2,(H+423)//2),outline=(0,255,0),width=4); pv.resize((1280,720)).save('preview.jpg',quality=85)
print(y3)
