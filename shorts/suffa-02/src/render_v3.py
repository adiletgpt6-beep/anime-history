"""Suffa 02, universal version. Same picture and scene times for every language; captions are a separate layer.
usage: render_v3.py LANG OUT.mp4 [first last]  |  render_v3.py LANG --stills t...      LANG = kg, ru ... or clean (no text; needs words_v3_kg.json)
Media in gen/v3: n1 n2 n3 e f n6 n7 .mp4 (Wan 3.0 480p), k3b.png k5.png (ids in config/costs.json). New language: TXT + CUE below and SEC in build_voice.py."""
import sys,os,json,math,subprocess,importlib.util,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..'); L=sys.argv[1]; CLEAN=L=='clean'; LG='kg' if CLEAN else L
sp=importlib.util.spec_from_file_location('s02base',HERE+'/render.py'); S=importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
from render_nur import W,H,FPS,ss,win,zoom,text,CREAM,ORG
S.N.G=ROOT+'/gen/v3'; clip=S.clip; dots=S.dots
D=json.load(open(f'{ROOT}/config/words_v3_{LG}.json')); WD=D['words']; T_END=D['end']; FR=round(T_END*FPS)
_,C2,C3,C4,C5,C6,C7,C8=[c-.04 for c in D['cut']]
def w(x,n=0,end=False): return [q for q in WD if q[0].strip('.,?!—…«»“”').lower()==x.lower()][n][2 if end else 1]
# captions: hook, grandfather's line, tries, Medina, three times, source, study, a week later, jar labels, years, final call
TXT={'kg':dict(hook=['Эмне үчүн','унутабыз?'],say=['«Эми мага','айтып берчи,','балам»'],n=['1-жолу','2-жолу','3-жолу!'],med=['Медина','VII кылым'],three=['3 жолу','кайталачу'],src='Сахих аль-Бухари • 95',study=['2006-жылкы','изилдөө'],week='Бир жумадан кийин',jar=['Кайра окуу','Эстеп айтуу'],years='Жылдар өттү…',end=['Сиз да байкап','көрүңүз']),
 'ru':dict(hook=['Почему мы','забываем?'],say=['«А теперь','расскажи мне,','родной»'],n=['1-й раз','2-й раз','3-й раз!'],med=['Медина','VII век'],three=['Повторял','3 раза'],src='Сахих аль-Бухари • 95',study=['Исследование','2006 года'],week='Через неделю',jar=['Перечитали','Рассказали'],years='Прошли годы…',end=['Попробуйте','и вы']),
 'en':dict(hook=['Why do we','forget?'],say=['“Now tell it','to me,','my child”'],n=['1st time','2nd time','3rd time!'],med=['Medina','7th century'],three=['Repeated','3 times'],src='Sahih al-Bukhari • 95',study=['A 2006','study'],week='One week later',jar=['Reread','Retold'],years='Years went by…',end=['Try it','yourself'])}[LG]
if LG=='kg': Q=dict(say1=w('Эми',0),t2=w('Экинчисинде'),t3=w('Үчүнчүсүндө'),joy=w('баарын'),med=w('Куранды'),imp=w('маанилүү'),g=w('үч'),g2=w('түшүнүшсүн'),week=w('Бир',0),j1=(w('кайра-кайра',1)-.05,w('пайызын')+.15),j2=(w('эстеп')-.05,w('бир',1)+.12),yr=w('Жылдар'),yr2=w('жанында')+.9,say2=w('Эми',-1),end=w('балам',-1,True))
elif LG=='en': Q=dict(say1=w('Now'),t2=w('second')-.1,t3=w('third')-.2,joy=w('told'),med=w('Medina')-.35,imp=w('important'),g=w('three'),g2=w('people'),week=w('After'),j1=(w('rereading')-.05,w('percent',0,True)+.1),j2=(w('retold')-.05,w('sixty-one',0,True)+.05),yr=w('Years'),yr2=w('gone')+.4,say2=w('Now',-1),end=w('child',-1,True))
else: Q=dict(say1=w('А',1),t2=w('Во'),t3=w('третий')-.2,joy=w('рассказал'),med=w('Медине'),imp=w('важные'),g=w('повторял')+.15,g2=w('хорошо'),week=w('Через'),j1=(w('перечитывал')-.05,w('сорок',0,True)+.1),j2=(w('рассказывал')-.05,w('один',0,True)+.05),yr=w('Прошли'),yr2=w('нет')+.7,say2=w('А',-1),end=w('родной',-1,True))
def T(f,ls,size,cols,x,y,a,b,t): return f if CLEAN else text(f,ls,size,cols,x,y,win(t,a,b,.3) if a>=0 else 1-ss(b-.25,b,t))
def push(im,cx,cy,z): f,_=zoom(np.clip(im,0,255).astype(np.uint8),cx,cy,z); return f.astype(np.float32)
_i={}
def still(n):
    if n not in _i: im=cv2.imread(f'{ROOT}/gen/v3/{n}.png'); hh=int(im.shape[1]*16/9); y=(im.shape[0]-hh)//2; _i[n]=cv2.resize(im[y:y+hh],(W,H),interpolation=cv2.INTER_AREA)
    return _i[n]
R=np.random.default_rng(31).random((400,5))
def swirl(t,n,cx,cy,s,op):
    """fireflies = what the boy remembers"""
    P=[]
    for a,b,c,d,e in R[:int(n)]:
        th=6.283*(a+t*(.05+.07*b)); r=(150+430*c)*s; P.append((cx+math.cos(th)*r*.85+22*math.sin(t*1.3+e*9),cy+math.sin(th)*r*.9-40*math.sin(t*.7+d*9),1.6+2.8*d,op*(.5+.5*math.sin(t*(1.5+2*e)+a*20))))
    return dots(P) if P else 0
def s1(t): return T(push(clip('n1',t),540,960,1+.03*ss(0,C2,t)),TXT['hook'],124,[CREAM,ORG],560,150,-1,2.5,t)
def s2(t): return T(push(clip('n2',t-C2+.25),540,960,1+.04*ss(C2,C3,t)),TXT['say'],88,[CREAM,ORG,CREAM],560,95,Q['say1']-.05,C3+.05,t)
def s3(t):
    a,b,c=C3,Q['t2'],Q['t3']; f=clip('n3',min(7.98,(t-C3+.05)*1.02)).astype(np.float32); j=Q['joy']
    n=14*ss(a+.3,a+1.2,t)*(1-ss(a+1.7,b-.1,t))+50*ss(b+.5,b+1.5,t)*(1-.5*ss(b+2.0,c-.1,t))+230*ss(j-.2,j+1.1,t); f=f+swirl(t,n,540,980,1.05,.7)
    f=T(f,[TXT['n'][0]],120,[CREAM],540,140,a+.05,b-.05,t); f=T(f,[TXT['n'][1]],120,[CREAM],540,140,b,c-.05,t); return T(f,[TXT['n'][2]],140,[ORG],540,130,c,C4+.05,t)
LX,LY=215,1835                                   # the table lamp becomes a lamp in Medina
def s4(t):
    u=t-C4; k=ss(.45,1.15,u); f=0
    if k<1: z=1+4.0*ss(-.35,1.15,u)**1.6; g=ss(-.35,.7,u); f=f+push(still('k3b'),540+(LX-540)*g,960+(LY-960)*g,z)*(1-k)
    if k>0: z=1+1.9*(1-ss(.45,2.3,u)); m=ss(.8,2.3,u); f=f+push(clip('e',max(0,u-.35)),371+169*m,1535-575*m,z)*k
    f=f+np.array([60,120,170],np.float32)*.55*math.sin(math.pi*k); return T(f,TXT['med'],116,[ORG,CREAM],540,190,max(Q['med']+.45,C4+1.7),C5-.55,t)
def s5(t):
    f=clip('f',t-C5+.15).astype(np.float32); ov=0; g=Q['g']
    for s in (g-.03,g+.47,g+.97):
        u=t-s
        if 0<u<1.9: r=70+820*u; ov=ov+(np.exp(-((S.ELL-r)/(16+26*u))**2)+.35*np.exp(-((S.ELL-r+70)/(60+40*u))**2))*S.GR*(1-u/1.9)**1.3
    if not np.isscalar(ov): f=f+cv2.resize(ov.astype(np.float32),(W,H))[...,None]*np.array([95,170,225],np.float32)*.95
    f=push(f,560,1050,1+.05*ss(C5,C6,t)); f=T(f,TXT['three'],104,[ORG if x[0]=='3' else CREAM for x in TXT['three']],400,250,g-.04,max(Q['g2'],g+1.9),t); return T(f,[TXT['src']],66,[CREAM],540,1500,Q['imp']-.1,C6-.02,t)
G1=[(150,400),(152,370),(165,320),(185,285),(215,262),(235,268),(250,258),(290,262),(322,258),(340,275),(382,300),(378,318),(395,345),(392,375),(388,420),(386,480),(375,520),(370,560),(420,600),(550,800),(0,800),(60,620),(145,590),(205,545),(200,495),(165,480),(150,440)]
G2=[(815,370),(840,380),(880,372),(905,388),(930,388),(950,428),(985,450),(997,525),(975,590),(915,650),(930,670),(1000,700),(1045,800),(700,800),(740,715),(820,665),(780,620),(762,540),(738,490),(750,455),(745,425),(790,405),(830,395)]
OCC=None
def s6(t):
    global OCC
    S.FL,S.HT=1412,590; base=still('k5').astype(np.float32); f=base*.95
    if OCC is None:
        m=np.zeros((H,W),np.uint8)
        for P in (G1,G2): cv2.fillPoly(m,[np.array(P,np.int32)+[0,1120]],255,cv2.LINE_AA)
        OCC=cv2.GaussianBlur(m,(0,0),1.6).astype(np.float32)[...,None]/255
    J=[(108,460,.40,*Q['j1'],3),(628,980,.61,*Q['j2'],4)]; P=[]
    for x0,x1,p,a,b,s in J:
        P+=S.jar(t,x0,x1,p,a,b,s); l=S.level(t,p,a,b)
        if l>0:
            m=np.zeros((H//4,W//4),np.float32); cv2.rectangle(m,(x0//4+2,int((S.FL-S.HT*l)/4)),(x1//4-2,(S.FL+12)//4),1,-1); m=cv2.GaussianBlur(m,(0,0),2.2)*.30+cv2.GaussianBlur(m,(0,0),22)*.34
            f=f+cv2.resize(m,(W,H))[...,None]*np.array([40,150,255],np.float32)*(1+.5*math.exp(-3*max(0,t-b))*(t>=b))
    f=f+dots(P); warm=.12*S.level(t,1,J[1][3],J[1][4]); f=f*(1-OCC)+base*OCC*(.95+warm*np.array([.4,.9,1.5],np.float32)); f=push(f,540,985,1+.04*ss(C6,C7,t))
    f=T(f,TXT['study'],96,[CREAM]*2,540,190,C6+.12,Q['week']-.02,t); f=T(f,[TXT['week']],84,[CREAM],540,190,Q['week'],C7+.05,t)
    for (x0,x1,p,a,b,s),lb,col in zip(J,TXT['jar'],(CREAM,ORG)): cx=(x0+x1)/2+(6 if x0<500 else -6); f=T(f,[f'{round(S.level(t,p,a,b)*100)}%'],136,[col],cx,355,a,C7+.05,t); f=T(f,[lb],60,[col],cx,530,a,C7+.05,t)
    return f
def s7(t): return T(push(clip('n6',min(5.0,t-C7+.1)),700,1000,1+.07*ss(C7,C8,t)),[TXT['years']],100,[CREAM],560,190,Q['yr'],Q['yr2'],t)
def s8(t):
    f=push(clip('n7',max(0,t-C8+.1)*1.1),540,1000,1+.05*ss(C8,T_END,t)); f=f+swirl(t,80*ss(Q['say2'],T_END,t),540,1050,1.1,.5)
    f=T(f,TXT['say'],88,[CREAM,ORG,CREAM],560,95,Q['say2']-.05,Q['end']+.2,t); return T(f,TXT['end'],108,[CREAM,ORG],560,140,Q['end']+.2,T_END+.3,t)
SC=[(s1,C2,.35,.25),(s2,C3,.22,.05),(s3,C4,.05,0),(s4,C5,.36,.5),(s5,C6,.40,.4),(s6,C7,.40,.1),(s7,C8,.45,.2),(s8,99,0,0)]
def frame(t):
    for i,(fn,e,h,bl) in enumerate(SC):
        if t<e+h:
            f=fn(t)
            if t>e-h: k=ss(e-h,e+h,t); f=f*(1-k)+SC[i+1][0](t)*k+np.array([70,125,170],np.float32)*bl*math.sin(math.pi*k)**2*.7
            break
    for c in (C5,C6): f=S.sweep(f,t,c)
    f=f*(1-ss(T_END-.25,T_END+.1,t)*.5); return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[2]=='--stills':
        os.makedirs(ROOT+'/build',exist_ok=True)
        for s in sys.argv[3:]: cv2.imwrite(f'{ROOT}/build/y{L}_{float(s):05.2f}.jpg',frame(float(s)))
        sys.exit()
    a,b=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,FR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[2]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
