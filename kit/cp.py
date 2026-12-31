"""comp: linear exr + backdrop + smoke + glow -> 8 bit bgr 1080x1920. comp(dir,i)"""
import os as _o;BASE=_o.environ.get('KIT','/home/user/w').replace('\\','/')

import numpy as np,cv2,OpenEXR,os
FH=5.;CZ=.6;CD=13.;BOT=-.245*FH;W,H=1080,1920
def proj(p): k=CD/(CD+p[1])*H/FH;return W/2+p[0]*k,H-((p[2]-CZ)*k+(CZ-BOT)*H/FH)
def rd(f):
    c=OpenEXR.File(f,separate_channels=True).channels();k={n.split('.')[-1]:v.pixels for n,v in c.items()};return np.stack([k[z] for z in 'RGBA' if z in k],-1).astype(np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);HY=proj((0,1e6,0))[1] if 0 else H-(CZ-BOT)*H/FH
def plate():
    f=BASE+'/plate.npz'
    if os.path.exists(f): z=np.load(f);return z['L'],z['R']
    m=rd(BASE+'/dl/sky/milkyway_2020_4k.exr')[...,:3];m=cv2.GaussianBlur(cv2.medianBlur(m,3),(0,0),2.);g=np.random.default_rng(5)
    # Milky Way tilted behind the old one
    s=2.35;a=np.radians(-62);cx,cy=300,560;X,Y=(xx-cx)*np.cos(a)-(yy-cy)*np.sin(a),(xx-cx)*np.sin(a)+(yy-cy)*np.cos(a);sk=cv2.remap(m,(2048+X/s).astype(np.float32),(1024+Y/s).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);l=sk.mean(-1,keepdims=True);sk=np.maximum(l+(sk-l)*1.1-.012,0)*1.7*np.float32([.92,1.,1.12])
    st=np.zeros((H,W,3),np.float32)
    for _ in range(1500):
        x,y,b=g.uniform(2,W-3),g.uniform(2,HY),min(.05*(1-g.random())**(-1/1.5),2.5);i,j=int(x),int(y);t=g.uniform(-1,1);c=np.float32([1+.2*t,1,1-.25*t])*b
        for p,q in((0,0),(1,0),(0,1),(1,1)): st[j+q,i+p]+=c*((x-i) if p else 1-x+i)*((y-j) if q else 1-y+j)
    st=cv2.GaussianBlur(st,(0,0),.8)*3+cv2.GaussianBlur(np.maximum(st-.5,0),(0,0),4)*6
    hz=np.clip((HY+30-yy)/900,0,1)[...,None];up=np.float32([.008,.010,.013]);L=(sk+st)*np.clip(hz*3.2,0,1)**1.5+up+np.float32([.040,.044,.052])*np.exp(-np.abs(yy-HY)/260)[...,None]+np.float32([.020,.022,.027])*np.exp(-np.abs(yy-HY)/420)[...,None]
    r=np.clip((HY-yy)/HY,0,1)[...,None];R=np.float32([.80,.81,.83])*(1-r)**1.4+np.float32([.24,.255,.285])*(1-(1-r)**1.4);R=R+np.float32([.45,.45,.45])*np.exp(-np.abs(yy-HY)/110)[...,None]
    np.savez(f,L=L.astype(np.float32),R=R.astype(np.float32));return L.astype(np.float32),R.astype(np.float32)
PL,PR=plate();SIDE=np.clip((xx-W/2)/2+.5,0,1)[...,None];SMK={}
_f=np.clip((HY-yy)/300,0,1);FADE=_f*_f*(3-2*_f)          # glows end at the horizon
def halo(x,y,r): return np.hypot(xx-x,yy-y)/r
fl_=lambda d:np.exp(-d*d*1.6)*.75+np.exp(-d*1.1)*.30
PAL=dict(fire=[(0,(0,0,0)),(.12,(.10,.008,0)),(.35,(.75,.10,.008)),(.65,(1.5,.42,.04)),(1.,(2.3,1.05,.20)),(1.6,(3.2,2.1,.8)),(3,(4,3.3,2.)) ],gas=[(0,(0,0,0)),(.12,(.010,.035,.085)),(.35,(.05,.20,.50)),(.65,(.16,.55,1.15)),(1.,(.45,1.15,1.9)),(1.6,(1.3,2.1,2.7)),(3,(2.4,3,3.4))])
FQ={}
def fire(x,DIR,i,I):   # flames / gas of fire.py and its sparks
    if DIR not in FQ: FQ[DIR]=(np.load(f'{DIR}/fire.npy',mmap_mode='r'),np.load(f'{DIR}/sparks.npy')) if os.path.exists(f'{DIR}/fire.npy') else 0
    if isinstance(FQ[DIR],int): return x
    h=cv2.GaussianBlur(cv2.resize(np.array(FQ[DIR][0][i]).astype(np.float32)/85,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),1.6);h=np.maximum(h,0)*I.get('fire_a',1.)
    for m in I.get('fmask',[]): X,Y=proj(m);h=h*(1-m[4]/(1+np.exp((np.hypot(xx-X,yy-Y)-m[3]*H/FH)/9)))
    P=PAL[I.get('pal','fire')];c=np.stack([np.interp(h,[p[0] for p in P],[p[1][k] for p in P]) for k in range(3)],-1).astype(np.float32);k=np.clip(h*I.get('fire_o',.95),0,.9)[...,None];x=x*(1-k)+c
    s=np.zeros((H//2,W//2,3),np.float32);col=np.float32(I.get('spark_c',(3.2,1.1,.18)))
    for X,Y,b in FQ[DIR][1][i]:
        if b>0 and 1<X<W-3 and 1<Y<H-3: cv2.circle(s,(int(X*4),int(Y*4)),int(4+9*b),(col*min(b*1.6,1)).tolist(),-1,cv2.LINE_AA,3)
    s=cv2.resize(s,(W,H),interpolation=cv2.INTER_LINEAR);return x+s+cv2.GaussianBlur(s,(0,0),7)*.8
def comp(DIR,i):
    a=np.nan_to_num(rd(f'{DIR}/{i:04d}.exr'));I=np.load(f'{DIR}/{i:04d}.npy',allow_pickle=True).item()
    if a.shape[1]!=W: a=np.maximum(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),0)
    x=a[...,:3];al=np.clip(a[...,3:],0,1);w=np.float32(I.get('warm',(0,0,0)));bg=PL*(1-SIDE)*I.get('left',1.)+PR*SIDE*(1+w)*I.get('right',1.)
    for g in I.get('back',[]):                    # glow behind the characters: (x,y,z,radius,(r,g,b),side)
        X,Y=proj(g);d=halo(X,Y,g[3]*H/FH);s=1 if len(g)<6 or g[5]==0 else (1-SIDE[...,0] if g[5]==26 else SIDE[...,0]);bg=bg+((np.exp(-d*d*1.1)*.7+np.exp(-d*1.1)*.3)*s*FADE)[...,None]*np.float32(g[4])
    x=x+bg*(1-al)
    if DIR not in SMK: SMK[DIR]=np.load(f'{DIR}/smoke.npy',mmap_mode='r') if os.path.exists(f'{DIR}/smoke.npy') else 0
    if I.get('smoke_on',1) and not isinstance(SMK[DIR],int):
        s=cv2.resize(np.array(SMK[DIR][i]).astype(np.float32)/100,(W,H),interpolation=cv2.INTER_CUBIC)
        if s.max()>.01: s=np.clip(cv2.GaussianBlur(s,(0,0),2),0,3);sh=np.clip(1+(cv2.GaussianBlur(s,(0,0),14)-np.roll(cv2.GaussianBlur(s,(0,0),14),18,1))*-1.4,.55,1.6);k=(1-np.exp(-s*1.1))*(1-SIDE[...,0])*I.get('smoke_a',.72);x=x*(1-k[...,None])+k[...,None]*(np.float32(I.get('smoke_c',(.20,.205,.215)))*sh[...,None])
    x=fire(x,DIR,i,I)
    f2=f'{DIR}/smoke2.npy'                        # launch smoke: white, lit by the engine, rolls over both sides
    if DIR+'2' not in SMK: SMK[DIR+'2']=np.load(f2,mmap_mode='r') if os.path.exists(f2) else 0
    if I.get('smoke2') and not isinstance(SMK[DIR+'2'],int):
        s=cv2.resize(np.array(SMK[DIR+'2'][i]).astype(np.float32)/100,(W,H),interpolation=cv2.INTER_CUBIC);s=np.clip(cv2.GaussianBlur(s,(0,0),2),0,3)
        if 'gold' in I: x=x*(1-.35*(1-np.exp(-s*1.5)))[...,None]+(1.5*(1-np.exp(-s*1.3))+.35*cv2.GaussianBlur(s,(0,0),30))[...,None]*np.float32(I['gold'])
    if I.get('smoke2') and 'jet' in I and not isinstance(SMK[DIR+'2'],int):
        b1=cv2.GaussianBlur(s,(0,0),9);J=I['jet'];X,Y=proj((J[0],0,J[1]));sg=np.where(xx>X,1,-1)
        sh=np.clip(1-(np.gradient(b1,axis=1)*sg*9-np.gradient(b1,axis=0)*5),.45,1.7);dd=halo(X,min(Y,H*.735),H/FH);lit=J[3]*fl_(dd);k=(1-np.exp(-s*1.25))*.93;amb=.05+.33*SIDE[...,0]*I.get('right',1.)/.5
        col=(amb[...,None]*np.float32([.96,.98,1.02])+(lit*1.25)[...,None]*np.float32([1,.66,.36]))*sh[...,None];x=x*(1-k[...,None])+k[...,None]*col
    for g in I.get('front',[]):                   # glow over everything (x,y,z,radius,(r,g,b))
        X,Y=proj(g);d=halo(X,Y,g[3]*H/FH);x=x+((np.exp(-d*d*2)*.6+np.exp(-d*1.6)*.4))[...,None]*np.float32(g[4])
    ln=I.get('line',1.);dx=np.abs(xx-W/2);x=x+((np.exp(-dx/7)*.55+np.exp(-dx/34)*.20+np.exp(-dx/120)*.045)*ln)[...,None]*np.float32([1,1,1])
    b=cv2.resize(np.minimum(np.maximum(x-1.05,0),6),(W//4,H//4),interpolation=cv2.INTER_AREA);b=sum(k*cv2.GaussianBlur(b,(0,0),r) for r,k in((2,.10),(7,.06),(22,.04),(60,.02)));x=x+cv2.resize(b,(W,H))+I.get('flash',0.)*np.float32([1,.95,.85])*(.25+.75*SIDE)
    m=np.maximum(x.max(-1,keepdims=True),1e-6);t=1-np.exp(-m*1.25);y=x/m*t;q=np.clip((m-2)/6,0,1)**.8*.8;y=y*(1-q)+t*q;pc=I.get('pc',0.);y=y*(1-pc)+pc*(1-np.exp(-np.maximum(x,0)*1.25));y=np.where(y<.0031308,y*12.92,1.055*np.maximum(y,1e-9)**(1/2.4)-.055);y=y+.16*(y-.45)*(1-np.abs(2*np.clip(y,0,1)-1));y=np.clip(y,0,1)*255
    y=y+(y-cv2.GaussianBlur(y.astype(np.float32),(0,0),1.2))*.35;return np.clip(y,0,255)[...,::-1].astype(np.float32)
if __name__=='__main__':
    import sys,glob
    fs=sys.argv[3:] or [os.path.basename(f)[:4] for f in sorted(glob.glob(sys.argv[1]+'/0*.exr'))];I=[cv2.resize(comp(sys.argv[1],int(f)),(405,720) if len(fs)>1 else (720,1280),interpolation=cv2.INTER_AREA) for f in fs];n=5
    rows=[np.hstack(I[k:k+n]+[np.zeros_like(I[0])]*(n-len(I[k:k+n]) if len(I)>n else 0)) for k in range(0,len(I),n)];cv2.imwrite(sys.argv[2],np.vstack(rows),[1,90])
