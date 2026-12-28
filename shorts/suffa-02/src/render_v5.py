"""Suffa 02 v5 "a little, but every day": one picture for all languages, numbers and timers only, no words on screen.
usage: render_v5.py OUT.mp4 [first last]  |  render_v5.py --stills t...      cues: config/cues_v5.json
Media gen/v3: n1 n2 n3 f n6 n7 .mp4, k5.png;  gen/v5: d1 d2 .mp4 (ids in config/costs.json)"""
import sys,os,json,math,subprocess,importlib.util,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..'); os.makedirs(HERE+'/../../suffa-01/build',exist_ok=True); os.makedirs(ROOT+'/build',exist_ok=True)
sp=importlib.util.spec_from_file_location('s02base',HERE+'/render.py'); S=importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
from render_nur import W,H,FPS,ss,win,zoom,text,CREAM,ORG
S.N.G=ROOT+'/gen/v3'; clip=S.clip; dots=S.dots
Q=json.load(open(ROOT+'/config/cues_v5.json')); T_END=Q['end']; FR=round(T_END*FPS); _,C2,C3,C4,C5,C6,C7,C8,C9=[c-.04 for c in Q['cut']]
def push(im,cx,cy,z): f,_=zoom(np.clip(im,0,255).astype(np.uint8),cx,cy,z); return f.astype(np.float32)
def still(n,_i={}):
    if n not in _i: im=cv2.imread(f'{ROOT}/gen/v3/{n}.png'); hh=int(im.shape[1]*16/9); y=(im.shape[0]-hh)//2; _i[n]=cv2.resize(im[y:y+hh],(W,H),interpolation=cv2.INTER_AREA)
    return _i[n]
R=np.random.default_rng(31).random((400,5))
def swirl(t,n,cx,cy,s,op):
    """fireflies = what the boy remembers"""
    P=[]
    for a,b,c,d,e in R[:int(n)]:
        th=6.283*(a+t*(.05+.07*b)); r=(150+430*c)*s; P.append((cx+math.cos(th)*r*.85+22*math.sin(t*1.3+e*9),cy+math.sin(th)*r*.9-40*math.sin(t*.7+d*9),1.6+2.8*d,op*(.5+.5*math.sin(t*(1.5+2*e)+a*20))))
    return dots(P) if P else 0
hexb=lambda c:np.array(c,np.float32)
def days(f,cur,al,t0,t):
    """three day marks; finished days stay lit, the current one is orange"""
    if al<=.004: return f
    lay=np.zeros((H,W),np.float32); y=250
    for i in range(3):
        x=540+(i-1)*200; on=i<cur; now=i==cur-1; r=68+(8*math.sin(min(1,max(0,(t-t0)/.45))*math.pi) if now else 0)
        m=np.zeros((H//2,W//2),np.uint8); cv2.circle(m,(x*4,y*4),int(r*4),255,-1 if on else 4,cv2.LINE_AA,3); m=cv2.resize(m,(W,H)).astype(np.float32)/255
        sh=np.clip(cv2.GaussianBlur(m,(0,0),14),0,1)*.45*al; f=f*(1-sh[...,None])+hexb([38,26,14])*sh[...,None]
        col=hexb([60,130,232]) if now else hexb([205,232,245]); f=f*(1-(m*al*(.96 if on else .75))[...,None])+col*(m*al*(.96 if on else .75))[...,None]
        f=text(f,[str(i+1)],84,[(28,30,46) if False else CREAM if now else ORG],x,y-62,al) if on else text(f,[str(i+1)],84,[CREAM],x,y-62,al*.75)
    return f
def timer(f,t,a,b,x,y,size,al,total=10):
    """a clock that runs down from total:00 while the narrator names the minutes"""
    s=total*60*(1-ss(a,b,t)); s=int(round(s)); return text(f,[f'{s//60}:{s%60:02d}'],size,[CREAM],x,y,al)
def s1(t):
    f=push(clip('n1',t),540,960,1+.03*ss(0,C2,t)); return text(f,['?'],330,[ORG],640,60,(1-ss(2.2,2.7,t)))
def s2(t): return push(clip('n2',t-C2+.25),540,960,1+.04*ss(C2,C3,t))
def s3(t):
    f=push(clip('d1',t-C3+.2),560,1050,1+.05*ss(C3,C4,t)); f=f+swirl(t,16*ss(C3+.8,C3+2,t)*(1-ss(Q['stum']-.1,Q['stum']+.6,t)),760,1000,.8,.75)
    al=win(t,C3+.1,C4-.05,.3); f=days(f,1,al,C3+.1,t); return timer(f,t,Q['m1'][0],Q['m1'][1],540,360,96,al)
def s4(t):
    f=push(clip('d2',t-C4+.15),600,1050,1+.05*ss(C4,C5,t)); f=f+swirl(t,70*ss(Q['half']-.4,Q['half']+.7,t),700,1050,.95,.75)
    al=win(t,C4+.05,C5-.05,.3); f=days(f,2,al,C4+.05,t); return timer(f,t,Q['m2'][0],Q['m2'][1],540,360,96,al)
def s5(t):
    j=Q['joy']; u=t-C5; v=2.3+(5.1-2.3)*u/(j-C5) if t<j else 5.1+(t-j)*1.0; f=clip('n3',min(8.0,max(2.0,v))).astype(np.float32); f=push(f,540,1000,1+.05*ss(j,C6,t))
    f=f+swirl(t,40+240*ss(j-.1,j+1.2,t),540,980,1.05,.7); return days(f,3,win(t,C5+.05,C6-.1,.3),C5+.05,t)
def s6(t):
    f=clip('f',(t-C6+.4)%8.0).astype(np.float32); ov=0; g=Q['const']
    for k in range(6):                             # calm, even ripples of light: little, but constant
        u=t-(g+k*.95)
        if 0<u<2.4: r=70+520*u; ov=ov+(np.exp(-((S.ELL-r)/(16+22*u))**2)+.3*np.exp(-((S.ELL-r+70)/(60+40*u))**2))*S.GR*(1-u/2.4)**1.3*min(1,u/.2)
    if not np.isscalar(ov): f=f+cv2.resize(ov.astype(np.float32),(W,H))[...,None]*np.array([95,170,225],np.float32)*.8
    return push(f,560,1050,1+.06*ss(C6,C7,t))
G1=[(150,400),(152,370),(165,320),(185,285),(215,262),(235,268),(250,258),(290,262),(322,258),(340,275),(382,300),(378,318),(395,345),(392,375),(388,420),(386,480),(375,520),(370,560),(420,600),(550,800),(0,800),(60,620),(145,590),(205,545),(200,495),(165,480),(150,440)]
G2=[(815,370),(840,380),(880,372),(905,388),(930,388),(950,428),(985,450),(997,525),(975,590),(915,650),(930,670),(1000,700),(1045,800),(700,800),(740,715),(820,665),(780,620),(762,540),(738,490),(750,455),(745,425),(790,405),(830,395)]
OCC=None
def s7(t):
    global OCC
    S.FL,S.HT=1412,590; base=still('k5').astype(np.float32); f=base*.95
    if OCC is None:
        m=np.zeros((H,W),np.uint8)
        for P in (G1,G2): cv2.fillPoly(m,[np.array(P,np.int32)+[0,1120]],255,cv2.LINE_AA)
        OCC=cv2.GaussianBlur(m,(0,0),1.6).astype(np.float32)[...,None]/255
    J=[(108,460,11/20,*Q['j1'],3),(628,980,15/20,*Q['j2'],4)]; P=[]
    for x0,x1,p,a,b,s in J:
        P+=S.jar(t,x0,x1,p,a,b,s); l=S.level(t,p,a,b)
        if l>0:
            m=np.zeros((H//4,W//4),np.float32); cv2.rectangle(m,(x0//4+2,int((S.FL-S.HT*l)/4)),(x1//4-2,(S.FL+12)//4),1,-1); m=cv2.GaussianBlur(m,(0,0),2.2)*.30+cv2.GaussianBlur(m,(0,0),22)*.34
            f=f+cv2.resize(m,(W,H))[...,None]*np.array([40,150,255],np.float32)*(1+.5*math.exp(-3*max(0,t-b))*(t>=b))
    f=f+dots(P); warm=.12*S.level(t,1,J[1][3],J[1][4]); f=f*(1-OCC)+base*OCC*(.95+warm*np.array([.4,.9,1.5],np.float32)); f=push(f,540,985,1+.04*ss(C7,C8,t))
    for (x0,x1,p,a,b,s),lab,la,col in zip(J,('30:00','3 × 10:00'),(Q['l1'],Q['l2']),(CREAM,ORG)):
        cx=(x0+x1)/2+(6 if x0<500 else -6); f=text(f,[lab],68,[CREAM],cx,225,win(t,la,C8+.05,.3)); f=text(f,[f'{round(S.level(t,p,a,b)*20)}'],190,[col],cx,325,win(t,a,C8+.05,.3)); f=text(f,['/ 20'],64,[CREAM],cx,570,win(t,a,C8+.05,.3))
    return f
def s8(t): return push(clip('n6',min(5.0,t-C8+.1)),700,1000,1+.07*ss(C8,C9,t))
def s9(t):
    f=push(clip('n7',max(0,t-C9+.1)*1.1),540,1000,1+.05*ss(C9,T_END,t)); return f+swirl(t,80*ss(Q['say2'],T_END,t),540,1050,1.1,.5)
SC=[(s1,C2,.35,.25),(s2,C3,.35,.2),(s3,C4,.30,.3),(s4,C5,.30,.3),(s5,C6,.40,.5),(s6,C7,.40,.4),(s7,C8,.40,.1),(s8,C9,.45,.2),(s9,999,0,0)]
def frame(t):
    for i,(fn,e,h,bl) in enumerate(SC):
        if t<e+h:
            f=fn(t)
            if t>e-h: k=ss(e-h,e+h,t); f=f*(1-k)+SC[i+1][0](t)*k+np.array([70,125,170],np.float32)*bl*math.sin(math.pi*k)**2*.7
            break
    for c in (C6,C7): f=S.sweep(f,t,c)
    f=f*(1-ss(T_END-.6,T_END,t)*.85); return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='--stills':
        for s in sys.argv[2:]: cv2.imwrite(f'{ROOT}/build/y5_{float(s):05.2f}.jpg',frame(float(s)))
        sys.exit()
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,FR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[1]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
