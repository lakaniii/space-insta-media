"""fin.py c NAME a N : comp frames a,a+3,.. -> png_NAME/ (run 3 at once) | s NAME i,j : stills | m NAME N : NAME_ja.mp4 and NAME_notext.mp4 (years only in ja)"""
import os as _o;BASE=_o.environ['KIT'].replace('\\','/')
import sys,subprocess,os,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);MODE,NAME=sys.argv[1:3];W,H,FPS=1080,1920,24;FR=BASE+'/fr_'+NAME;PN=BASE+'/png_'+NAME;FT=BASE+'/font.otf'
def year(tx,cx,y=124,s=208):   # JUN: the numbers very big, one on each half
    f=ImageFont.truetype(FT,s);im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);d.text((cx-d.textlength(tx,font=f)/2,y),tx,font=f,fill=255);return np.asarray(im).astype(np.float32)/255
K=np.maximum(year('2026',268),year('2027',812));SH=cv2.GaussianBlur(K,(0,0),26);SH=np.clip(SH*1.5,0,1)[...,None]*.40;K=K[...,None]
def tail():   # follow line, last 3 s, same text and place as tools/endline.py --over 1655
    f=ImageFont.truetype(FT,32);s='1日1つ、宇宙の神秘に触れる。フォローはその一歩です。';im=Image.new('L',(W,H),0);b=Image.new('L',(W,H),0);x=(W-ImageDraw.Draw(im).textlength(s,font=f))/2;ImageDraw.Draw(im).text((x,1655),s,font=f,fill=255);ImageDraw.Draw(b).text((x,1655),s,font=f,fill=255,stroke_width=6);g=cv2.GaussianBlur(np.asarray(b).astype(np.float32)/255,(0,0),7);return np.asarray(im).astype(np.float32)[...,None]/255,np.clip(g*1.3,0,1)[...,None]*.72
TK,TS=tail();NF=int(os.environ.get('NF','336'))
rg=np.random.default_rng(1);GR=[cv2.GaussianBlur(rg.normal(size=(H,W)).astype(np.float32),(0,0),.7)*1.3 for _ in range(7)]
def mk(i):
    from cp import comp
    return np.clip(comp(FR,i),0,255)
def text(a,i,tx=True):
    a=a.astype(np.float32)
    if tx: a=a*(1-SH);a=a*(1-K)+255*K
    if tx and i>=NF-72: a=a*(1-TS);a=a*(1-TK)+248*TK
    return np.clip(a+GR[i%7][...,None],0,255).astype(np.uint8)
if MODE=='c':
    os.makedirs(PN,exist_ok=True)
    for i in range(int(sys.argv[3]),int(sys.argv[4]),int(os.environ.get('STEP','3'))):
        p=f'{PN}/{i:04d}.png'
        if not os.path.exists(p): cv2.imwrite(p[:-4]+'_.png',mk(i).astype(np.uint8),[16,1]);os.rename(p[:-4]+'_.png',p)
elif MODE=='s': cv2.imwrite('v_s.jpg',np.hstack([cv2.resize(text(mk(int(i)),int(i)),(540,960),interpolation=cv2.INTER_AREA) for i in sys.argv[3].split(',')]),[1,92])
else:
    N=int(sys.argv[3]);P={}
    for k in('ja','notext'): P[k]=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',BASE+f'/snd/{NAME}.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','16','-maxrate','14M','-bufsize','20M','-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-t',f'{N/FPS:.4f}','-movflags','+faststart',f'{NAME}_{k}.mp4'],stdin=subprocess.PIPE)
    for i in range(N):
        a=cv2.imread(f'{PN}/{i:04d}.png')
        for k in P: P[k].stdin.write(text(a,i,k=='ja').tobytes())
    for p in P.values(): p.stdin.close();p.wait()
