"""Suffa 02 «Почему вы всё забываете». Knowledge = golden fireflies: they leave when you only reread, and return when you recall.
Clips (Wan 3.0 480p) in gen/: a night desk, b rereading, c recalling, e Medina circle, f nur + listeners, g before dawn, h sunrise; still gen/d.png (jars).
usage: render.py OUT.mp4 [first last] | --stills t..."""
import sys,os,math,json,subprocess,numpy as np,cv2,cairocffi as cairo
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..'); sys.path.insert(0,os.path.join(ROOT,'..','suffa-01','src'))
import render_nur as N
from render_nur import W,H,FPS,ss,win,zoom,keys,text,tipglow,CREAM,ORG,VIG,surf,c01
N.G=ROOT+'/gen'; clip=N.clip; FR=1234; T_END=FR/FPS
WD=json.load(open(ROOT+'/config/words.json'))['words']
def w(x,n=0,end=False): return [q for q in WD if q[0].strip('.,?!—…').lower()==x.lower()][n][2 if end else 1]
CB,CC,CD,CE,CF,CG,CH=w('2006-жылы')-.04,w('Экинчиси')-.02,w('Бир',2)-.04,w('Жетинчи')-.05,w('Пайгамбарыбыз')-.04,w('Бүгүн')-.03,w('Эң')-.22
GOLD=np.array([110,200,255],np.float32); rng=np.random.default_rng(5)
def T(f,ls,size,cols,x,y,a,b,t): return text(f,ls,size,cols,x,y,win(t,a,b) if a>=0 else 1-ss(b-.22,b,t))
def dots(P):
    """P: x,y,r,alpha -> additive glow layer"""
    ov=np.zeros((H//2,W//2),np.float32)
    for x,y,r,a in P:
        if a>.01 and -20<x<W+20 and -20<y<H+20: cv2.circle(ov,(int(x*8),int(y*8)),int(max(r,1)*8),float(a),-1,cv2.LINE_AA,4)
    ov=ov+cv2.GaussianBlur(ov,(0,0),4)*1.5+cv2.GaussianBlur(ov,(0,0),13)*2.2; return cv2.resize(ov,(W,H))[...,None]*GOLD
def full(n,t,k): im,_=zoom(clip(n,t),*keys(k,t)); return im.astype(np.float32)
# ---------- scenes (t = film time) ----------
def sa(t):
    f=full('a',t,[(0,540,960,1.0),(9.8,540,960,1.0)])*VIG
    f=T(f,['40% же 61%?'],116,[ORG],540,215,-1,2.75,t); return T(f,['Эмне үчүн?'],116,[CREAM],540,330,w('Эмне')-.04,CB+.1,t)
def sb(t):
    f=full('b',t-CB+.1,[(0,540,960,1.0),(9,540,960,1.0)]); f=T(f,['2006-жыл'],116,[CREAM],540,230,CB+.1,w('топторго')+.2,t)
    return T(f,['Кайра-кайра','окуу'],104,[ORG,CREAM],540,120,w('кайра-кайра',1)-.7,CC+.02,t)
def sc(t):
    f=clip('c',t-CC+.1).astype(np.float32); u3=[w('үч'),w('жолу',1)+.05,w('жатка')+.1]; P=[]
    for j,s in enumerate(u3):
        u=t-s
        if 0<u<1.3: P+=[(540+math.cos(a)*(150+330*u)*(1+.25*r),620+math.sin(a)*(150+300*u)*(1+.25*r)-60*u,2+2.5*q,(1-u/1.3)**1.4) for a,r,q in zip(np.linspace(0,6.28,70)+j,rng2[:70,0],rng2[:70,1])]
    pulse=sum(math.exp(-4*(t-s)) for s in u3 if t>=s); f*=1+.13*min(1,pulse); f+=dots(P) if P else 0
    f=T(f,['1 жолу окуу'],100,[CREAM],540,170,w('бир',1)-.05,w('анан')+.1,t); return T(f,['3 жолу эстөө'],112,[ORG],540,165,w('үч')-.06,CD+.05,t)
rng2=np.random.default_rng(9).random((900,4)); JD=None
FL,HT=1500,714                                   # jar floor y and full height in px; the scale starts at zero
def jar(t,x0,x1,pct,t0,t1,seed):
    n=int(5.2*100*pct); R=np.random.default_rng(seed).random((n,5)); R=R[np.argsort(R[:,1])]; P=[]
    for i,(a,h,q,p,z) in enumerate(R):
        ta=t0+(t1-t0)*(i/n)**.9; u=t-(ta-.55)
        if u<0: continue
        x=x0+26+(x1-x0-52)*a; y=FL-HT*pct*h; k=min(1,u/.55)
        if k<1: xs=(x0+x1)/2+(a-.5)*150; X,Y=xs+(x-xs)*k,640+(y-640)*k*k
        else: X,Y=x+5*math.sin(t*(1+z)+p*6.28),y+5*math.cos(t*(1.3+q)+p*9)
        P.append((X,min(Y,FL-3),1.7+2.4*q,(.55+.45*math.sin(t*(2+3*z)+p*6.28))*(.6+.4*k)))
    return P
def level(t,pct,t0,t1): return pct*min(1,max(0,(t-t0)/(t1-t0)))**.9
def sd(t):
    global JD
    if JD is None: im=cv2.imread(ROOT+'/gen/d.png'); hh=int(im.shape[1]*16/9); y=(im.shape[0]-hh)//2; JD=cv2.resize(im[y:y+hh],(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
    f=JD*.92; J=[(110,454,.40,w('биринчи')-.1,w('пайызы')+.12,3),(630,973,.61,w('экинчисинде')-.25,w('бир',3)+.12,4)]; P=[]
    for x0,x1,p,a,b,s in J:
        P+=jar(t,x0,x1,p,a,b,s); l=level(t,p,a,b); m=np.zeros((H//4,W//4),np.float32)
        if l>0:
            top=FL-HT*l; cv2.rectangle(m,(int(x0/4)+2,int(top/4)),(int(x1/4)-2,int((FL+16)/4)),1,-1); m=cv2.GaussianBlur(m,(0,0),2.2)*.30+cv2.GaussianBlur(m,(0,0),22)*.34; f=f+cv2.resize(m,(W,H))[...,None]*np.array([70,165,250],np.float32)*(1+.5*math.exp(-3*max(0,t-b))*(t>=b))
    f+=dots(P); f,_=zoom(np.clip(f,0,255).astype(np.uint8),*keys([(CD-.4,540,960,1.0),(w('Ал',0),540,985,1.03),(CE+.4,575,995,1.07)],t)); f=f.astype(np.float32)
    f=T(f,['Бир жумадан кийин'],82,[CREAM],540,170,CD+.12,CE+.05,t)
    for (x0,x1,p,a,b,s),lb,col in zip(J,('Кайра окуу','Эстөө'),(CREAM,ORG)):
        l=level(t,p,a,b); cx=(x0+x1)/2+(-14 if x0<500 else 4)
        if t>a: pop=1; f=text(f,[f'{round(l*100)}%'],132,[col],cx,372,win(t,a,CE+.05)); f=text(f,[lb],62,[col],cx,545,win(t,a,CE+.05))
    return f
def se(t):
    f=full('e',t-CE+.1,[(0,540,960,1.0),(9,540,960,1.0)]); return T(f,['Медина','VII кылым'],112,[ORG,CREAM],540,215,CE+.15,w('Куранды')+.55,t)
BX,BY=888,1264
yy,xx=np.mgrid[0:H//2,0:W//2].astype(np.float32); ELL=np.hypot(xx*2-BX,(yy*2-BY)/.30); GR=np.clip((yy*2-1130)/120,0,1)
def sf(t):
    f=clip('f',t-CF+.15).astype(np.float32); ov=0
    for s in (w('үч',1)-.03,w('жолу',2)+.22,w('кайталачу')+.42):
        u=t-s
        if 0<u<1.9: r=70+820*u; ov=ov+(np.exp(-((ELL-r)/(16+26*u))**2)+.35*np.exp(-((ELL-r+70)/(60+40*u))**2))*GR*(1-u/1.9)**1.3
    if not np.isscalar(ov): f=f+cv2.resize(ov.astype(np.float32),(W,H))[...,None]*np.array([95,170,225],np.float32)*.95
    f,_=zoom(np.clip(f,0,255).astype(np.uint8),560,1050,1+.05*ss(CF,CG,t)); f=f.astype(np.float32)
    f=T(f,['3 жолу','кайталачу'],104,[ORG,CREAM],400,250,w('үч',1)-.04,w('жакшы')+.1,t); return T(f,['Сахих аль-Бухари • 95'],66,[CREAM],540,1452,w('маанилүү')-.1,CG-.02,t)
# conditional forgetting curve: drops, jumps back at every recall, then falls slower
def curve(q):
    rec=[0,.24,.50,.77]; k=[5.2,3.0,1.7,1.0]; i=max(j for j in range(4) if q>=rec[j]); return .30+.70*math.exp(-k[i]*(q-rec[i])*1.6)
def sg(t):
    f=clip('g',t-CG+.1).astype(np.float32); a0,a1=w('Анан',1),w('бериңиз')+.25; al=win(t,a0-.1,w('Кыйынбы')+.02,.25)
    if al>0:
        X=lambda q:120+800*q; Y=lambda v:500-330*v; q1=min(1,max(0,(t-a0)/(a1-a0))); b,s=surf(); c=cairo.Context(s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgba(.75,.83,.88,.55); c.set_line_width(4); c.move_to(X(0),Y(1.06)); c.line_to(X(0),Y(0)); c.line_to(X(1.03),Y(0)); c.stroke()
        c.set_dash([14,14]); c.set_line_width(5); [c.line_to(X(q),Y(.10+.90*math.exp(-5.2*q*1.6))) for q in np.linspace(0,max(.01,q1),80)]; c.stroke(); c.set_dash([])
        c.set_source_rgb(*c01(CREAM)); c.set_line_width(10); pts=[(X(q),Y(curve(q))) for q in np.linspace(0,max(.004,q1),320)]; [c.line_to(*p) for p in pts]; c.stroke(); s.flush()
        g=N.lit(f.copy(),b,.8,.3)
        for r in (.24,.50,.77):
            if q1>=r: u=(q1-r)*(a1-a0); g=tipglow(g,X(r),Y(1),24,1.0+1.6*math.exp(-3*u),(110,190,255))
        if q1<1: g=tipglow(g,*pts[-1],34,1.1)
        g=text(g,['Шарттуу схема'],44,[CREAM],760,520,.8); f=f*(1-al)+g*al
    f=T(f,['Бүгүн байкап','көрүңүзчү'],100,[CREAM]*2,540,175,CG+.05,w('Бир',4)+1.35,t); f=T(f,['Китепти','жабыңыз'],110,[CREAM,ORG],540,175,w('Китепти')-.04,a0-.02,t)
    return T(f,['Кыйынбы?'],128,[CREAM],540,235,w('Кыйынбы')-.04,CH+.12,t)
def sh(t):
    u=t-CH; f=clip('h',min(4.95,u*1.15+.35)).astype(np.float32); P=[]
    for i,(a,b,c,d) in enumerate(rng2[:240]):
        v=(t*(.16+.22*b)+a)%1; th=6.28*(c+v*1.2); r=(1-v)*900+120; P.append((700+math.cos(th)*r*.8,1180+math.sin(th)*r*.75,1.4+2.6*d,.75*math.sin(math.pi*v)*ss(.1,1.0,u)))
    f+=dots(P)*.8; f,_=zoom(np.clip(f,0,255).astype(np.uint8),600,1050,1+.06*ss(CH,T_END,t)); f=f.astype(np.float32)
    f=T(f,['Эң сонун!'],140,[ORG],540,230,w('Эң')-.05,w('Демек')+.2,t); return T(f,['Эс тутумуңуз','иштеп жатат'],108,[CREAM,ORG],540,185,w('эс')-.12,T_END-.05,t)
SC=[(sa,CB,.28,.35),(sb,CC,.26,.5),(sc,CD,.26,.45),(sd,CE,.32,.8),(se,CF,.34,.55),(sf,CG,.32,.4),(sg,CH,.20,1.3),(sh,99,0,0)]
SW=np.random.default_rng(77).random((190,5))
def sweep(f,t,cut):
    """a gust of fireflies carries the eye across the cut"""
    u=(t-cut+.62)/1.24
    if not 0<u<1: return f
    P=[]
    for a,b,c,d,e in SW:
        v=u*1.9-a*.9
        if 0<v<1: P.append((-120+1330*v+60*math.sin(v*7+e*6),H*(.12+.8*b)-260*v*(c-.2)+50*math.sin(v*5+d*6),1.8+3.2*d,math.sin(math.pi*v)*.95))
    return f+dots(P)*.9 if P else f
def frame(t):
    for i,(fn,e,h,bl) in enumerate(SC):
        if t<e+h:
            f=fn(t)
            if t>e-h: k=ss(e-h,e+h,t); f=f*(1-k)+SC[i+1][0](t)*k+np.array([70,125,170],np.float32)*bl*math.sin(math.pi*k)**2*.7
            break
    for c in (CB,CC,CD,CE,CF,CG,CH): f=sweep(f,t,c)
    return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='--stills':
        for s in sys.argv[2:]: cv2.imwrite(f'{ROOT}/build/n_{float(s):05.2f}.jpg',frame(float(s)))
        sys.exit()
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,FR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[1]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
