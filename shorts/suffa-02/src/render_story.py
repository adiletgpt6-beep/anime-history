"""Suffa 02, version 2: one family story. A boy forgets everything he reread; his grandfather closes the book and says "now tell me".
Clips (Wan 3.0 480p) in gen/story: n1 night->morning, n2 book closed, n3 three tries, n6 empty room, n7 grown-up Aibek and his son; stills k3b.png, k5.png.
Reused from version 1: gen/e.mp4 Medina circle, gen/f.mp4 nur. usage: render_story.py OUT.mp4 [first last] | --stills t..."""
import sys,os,math,json,subprocess,importlib.util,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..')
sp=importlib.util.spec_from_file_location('s02base',HERE+'/render.py'); S=importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
from render_nur import W,H,FPS,ss,win,zoom,text,CREAM,ORG
clip=S.clip; dots=S.dots; FR=1452; T_END=FR/FPS
WD=json.load(open(ROOT+'/config/words_story.json'))['words']
def w(x,n=0,end=False): return [q for q in WD if q[0].strip('.,?!—…«»').lower()==x.lower()][n][2 if end else 1]
C2,C3,C4,C5,C6,C7,C8=w('Чоң',0)-.05,w('Биринчисинде')-.02,w('Мединада')-.02,w('Пайгамбарыбыз')-.03,w('Муну')-.03,w('Жылдар')-.1,w('Бирок')-.08
def T(f,ls,size,cols,x,y,a,b,t): return text(f,ls,size,cols,x,y,win(t,a,b,.3) if a>=0 else 1-ss(b-.25,b,t))
def push(im,cx,cy,z): f,_=zoom(np.clip(im,0,255).astype(np.uint8),cx,cy,z); return f.astype(np.float32)
_i={}
def still(n):
    if n not in _i: im=cv2.imread(f'{ROOT}/gen/story/{n}.png'); hh=int(im.shape[1]*16/9); y=(im.shape[0]-hh)//2; _i[n]=cv2.resize(im[y:y+hh],(W,H),interpolation=cv2.INTER_AREA)
    return _i[n]
R=np.random.default_rng(31).random((400,5))
def swirl(t,n,cx,cy,s,op):
    """fireflies = what the boy remembers"""
    P=[]
    for a,b,c,d,e in R[:int(n)]:
        th=6.283*(a+t*(.05+.07*b)); r=(150+430*c)*s; P.append((cx+math.cos(th)*r*.85+22*math.sin(t*1.3+e*9),cy+math.sin(th)*r*.9-40*math.sin(t*.7+d*9),1.6+2.8*d,op*(.5+.5*math.sin(t*(1.5+2*e)+a*20))))
    return dots(P) if P else 0
def q1(t): return clip('story/n1',t*.94)
def q2(t): return clip('story/n2',t-C2+.25)
def s1(t): return T(push(q1(t),540,960,1+.03*ss(0,C2,t)),['Эмне үчүн','унутабыз?'],124,[CREAM,ORG],540,150,-1,2.35,t)
SAY=['«Эми мага','айтып берчи,','балам»']
def s2(t): return T(q2(t).astype(np.float32),SAY,88,[CREAM,ORG,CREAM],540,95,w('Эми',0)-.05,C3+.05,t)
def s3(t):
    a,b,c=C3,w('Экинчисинде'),w('Үчүнчүсүндө'); f=clip('story/n3',min(8.95,t-C3+.05)).astype(np.float32)
    n=14*ss(a+.3,a+1.2,t)*(1-ss(a+1.7,b-.1,t))+60*ss(b+.5,b+1.5,t)*(1-.5*ss(b+2.0,c-.1,t))+300*ss(c+.4,c+1.7,t); f=f+swirl(t,n,560,1000,1.0,.85)
    f=T(f,['1-жолу'],120,[CREAM],540,140,a+.05,b-.05,t); f=T(f,['2-жолу'],120,[CREAM],540,140,b,c-.05,t); return T(f,['3-жолу!'],140,[ORG],540,130,c,C4+.05,t)
LX,LY=218,1500
def s4(t):
    """the lamp on the table becomes the oil lamp in Medina"""
    u=t-C4; k=ss(.55,1.25,u); f=0
    if k<1: z=1+4.2*ss(-.35,1.25,u)**1.6; f=f+push(still('k3b'),LX+(540-LX)*(1-ss(-.35,.7,u)),LY+(960-LY)*(1-ss(-.35,.7,u)),z)*(1-k)
    if k>0: z=1+1.9*(1-ss(.55,2.4,u)); m=ss(.9,2.4,u); f=f+push(clip('e',max(0,u-.45)),410+130*m,1500-540*m,z)*k
    f=f+np.array([60,120,170],np.float32)*.55*math.sin(math.pi*k)
    return T(f,['Медина','VII кылым'],116,[ORG,CREAM],540,190,w('Куранды')+.5,w('айтып',2,True)-.1,t)
def s5(t):
    f=clip('f',t-C5+.15).astype(np.float32); ov=0; g=w('үч')
    for s in (g-.03,g+.47,g+.97):
        u=t-s
        if 0<u<1.9: r=70+820*u; ov=ov+(np.exp(-((S.ELL-r)/(16+26*u))**2)+.35*np.exp(-((S.ELL-r+70)/(60+40*u))**2))*S.GR*(1-u/1.9)**1.3
    if not np.isscalar(ov): f=f+cv2.resize(ov.astype(np.float32),(W,H))[...,None]*np.array([95,170,225],np.float32)*.95
    f=push(f,560,1050,1+.05*ss(C5,C6,t)); f=T(f,['3 жолу','кайталачу'],104,[ORG,CREAM],400,250,g-.04,w('түшүнүшсүн'),t); return T(f,['Сахих аль-Бухари • 95'],66,[CREAM],540,1452,w('маанилүү')-.1,C6-.02,t)
OCC=None
def s6(t):
    global OCC
    S.FL,S.HT=1520,704; base=still('k5').astype(np.float32); f=base*.95
    if OCC is None:
        m=np.zeros((H,W),np.uint8)
        for P in ([(75,765),(82,735),(95,700),(120,684),(150,689),(173,712),(184,740),(204,748),(204,770),(190,792),(190,860),(232,900),(246,968),(0,968),(14,910),(85,870),(80,812),(56,796),(56,765)],[(366,790),(378,764),(410,751),(450,751),(481,767),(493,800),(489,850),(462,888),(502,905),(526,968),(344,968),(354,920),(395,895),(378,850),(366,815)]): cv2.fillPoly(m,[(np.array(P)*2-[0,8]).astype(np.int32)],255,cv2.LINE_AA)
        OCC=cv2.GaussianBlur(m,(0,0),1.6).astype(np.float32)[...,None]/255
    J=[(98,460,.40,w('кайра-кайра',1)-.05,w('пайызын')+.15,3),(620,984,.61,w('эстеп')-.05,w('бир',1)+.12,4)]; P=[]
    for x0,x1,p,a,b,s in J:
        P+=S.jar(t,x0,x1,p,a,b,s); l=S.level(t,p,a,b)
        if l>0:
            m=np.zeros((H//4,W//4),np.float32); cv2.rectangle(m,(x0//4+2,int((S.FL-S.HT*l)/4)),(x1//4-2,(S.FL+14)//4),1,-1); m=cv2.GaussianBlur(m,(0,0),2.2)*.30+cv2.GaussianBlur(m,(0,0),22)*.34
            f=f+cv2.resize(m,(W,H))[...,None]*np.array([70,165,250],np.float32)*(1+.5*math.exp(-3*max(0,t-b))*(t>=b))
    f=f+dots(P); warm=.12*S.level(t,1,J[1][3],J[1][4]); f=f*(1-OCC)+base*OCC*(.95+warm*np.array([.4,.9,1.5],np.float32)); f=push(f,540,985,1+.055*ss(C6,C7,t))
    f=T(f,['2006-жылкы','изилдөө'],96,[CREAM]*2,540,190,C6+.12,w('Бир',0)-.02,t); f=T(f,['Бир жумадан кийин'],84,[CREAM],540,175,w('Бир',0),C7+.05,t)
    for (x0,x1,p,a,b,s),lb,col in zip(J,('Кайра окуу','Эстеп айтуу'),(CREAM,ORG)): cx=(x0+x1)/2-(12 if x0<500 else -6); al=win(t,a,C7+.05); f=text(f,[f'{round(S.level(t,p,a,b)*100)}%'],136,[col],cx,350,al); f=text(f,[lb],60,[col],cx,530,al)
    return f
def s7(t): return T(clip('story/n6',min(4.95,t-C7+.1)).astype(np.float32),['Жылдар өттү…'],100,[CREAM],540,190,w('Жылдар'),w('атасы',2)-.05,t)
def s8(t):
    f=clip('story/n7',t-C8-.45).astype(np.float32); f=f+swirl(t,90*ss(w('Эми',3),T_END,t),540,1050,1.1,.55)
    f=T(f,SAY,88,[CREAM,ORG,CREAM],540,95,w('Эми',3)-.05,w('балам',1,True)+.25,t); return T(f,['Сиз да байкап','көрүңүз'],108,[CREAM,ORG],540,140,w('балам',1,True)+.25,T_END-.03,t)
SC=[(s1,C2,.40,.10),(s2,C3,.22,.05),(s3,C4,.05,0),(s4,C5,.36,.5),(s5,C6,.40,.4),(s6,C7,.45,.1),(s7,C8,.50,.35),(s8,99,0,0)]
def frame(t):
    for i,(fn,e,h,bl) in enumerate(SC):
        if t<e+h:
            f=fn(t)
            if t>e-h: k=ss(e-h,e+h,t); f=f*(1-k)+SC[i+1][0](t)*k+np.array([70,125,170],np.float32)*bl*math.sin(math.pi*k)**2*.7
            break
    for c in (C5,C6): f=S.sweep(f,t,c)
    f=f*(1-ss(T_END-.22,T_END+.1,t)*.55); return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='--stills':
        for s in sys.argv[2:]: cv2.imwrite(f'{ROOT}/build/y_{float(s):05.2f}.jpg',frame(float(s)))
        sys.exit()
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,FR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[1]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
