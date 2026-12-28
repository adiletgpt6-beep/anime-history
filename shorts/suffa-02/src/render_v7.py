"""Suffa 02 v7: v6 with every picture matched to the words said at that second (review by Maral). Same voice, same scene times.
usage: render_v7.py OUT.mp4 [first last]  |  render_v7.py --stills t...
Extra media in gen/v6: k1 k2 k3 k6 .mp4, k2 k3 p1 p2 p3 .png (ids in config/costs.json, v7_match)"""
import sys,math,subprocess,numpy as np,cv2
import render_v6 as V
from render_v6 import W,H,FPS,ss,win,text,CREAM,ORG,Q,T_END,FR,ROOT,C2,C3,C5,C6,C7,C8,XS,CW,GX,hexb,slow,push,clip,dots,halo,shade,days,run,board,S
V.DOTY=1590; CA=Q['one']-.12; CB=Q['others']-.12; CD=Q['fewer']-.04; CE=Q['little']-.04; CF=Q['once']-.04
def img(n,x0,y0,w,h,W2,H2,_i={}):
    k=(n,x0,y0,w,h,W2,H2)
    if k not in _i: a=cv2.imread(f'{ROOT}/gen/v6/{n}.png'); _i[k]=cv2.resize(a[y0:y0+h,x0:x0+w],(W2,H2),interpolation=cv2.INTER_AREA).astype(np.float32)
    return _i[k]
def rmask(w,h,r,_m={}):
    if (w,h,r) not in _m:
        m=np.zeros((h*2,w*2),np.uint8); q=r*2; cv2.rectangle(m,(q,0),(w*2-q,h*2),255,-1); cv2.rectangle(m,(0,q),(w*2,h*2-q),255,-1); [cv2.circle(m,(x,y),q,255,-1) for x in (q,w*2-q) for y in (q,h*2-q)]; _m[w,h,r]=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
    return _m[w,h,r]
def put(f,p,x,y,al=1,r=0):
    """panel p on frame f with rounded corners, clipped to the frame"""
    h,w=p.shape[:2]; m=(rmask(w,h,r) if r else np.ones((h,w,1),np.float32))*al; a,b,c,d=max(0,y),min(H,y+h),max(0,x),min(W,x+w)
    if b>a and d>c: s=np.s_[a-y:b-y,c-x:d-x]; f[a:b,c:d]=f[a:b,c:d]*(1-m[s])+p[s]*m[s]
    return f
def sign(f,kind,x,y,size,col,al):
    """= / not equal / alike, drawn by hand (the font has no such signs)"""
    if al<=.004: return f
    m=np.zeros((H,W),np.uint8); w=size*.5; th=max(6,int(size*.15)); g=size*.17
    for d in (-g,g):
        if kind=='~': u=np.linspace(-1,1,40); P=np.stack([x+u*w,y+d-np.sin(u*math.pi)*size*.10],1)
        else: P=np.array([[x-w,y+d],[x+w,y+d]])
        cv2.polylines(m,[np.round(P*8).astype(np.int32)],False,255,th,cv2.LINE_AA,3)
    if kind=='/': cv2.line(m,(int(x-w*.55),int(y+size*.52)),(int(x+w*.55),int(y-size*.52)),255,th,cv2.LINE_AA)
    m=m.astype(np.float32)/255; sh=np.clip(cv2.GaussianBlur(m,(0,0),12)*1.3,0,1)[...,None]*.6*al; c=int(col[1:],16); f=f*(1-sh)+hexb(38,26,14)*sh; m=m[...,None]*al; return f*(1-m)+hexb(c&255,c>>8&255,c>>16)*m
# 1: the big glass lights up on "half an hour", the three small ones one after another on "ten minutes, three days"
GL=(665,842,1003); X=np.arange(W,dtype=np.float32)
def s1(t):
    f=slow('a',t*.50,4.95); a0=Q['small'][0]; D=[a0,a0+.5,a0+1.0]; both=ss(Q['same']-.35,Q['same'],t); res=ss(Q['no']-.45,Q['no'],t)
    big=1-.68*ss(a0-.15,a0+.25,t)*(1-both); y=np.arange(0,H,4,dtype=np.float32)[:,None]; x4=X[None,::4]; m=.30+(big-.30)*np.exp(-(((x4-250)/330)**2+((y-1080)/640)**2)**2)
    for x,d in zip(GL,D): m=np.maximum(m,.30+.75*ss(d,d+.3,t)*np.exp(-((x4-x)/88)**2-((y-1400)/250)**2))
    m=m*(1-both)+both; f=f*cv2.resize(m.astype(np.float32),(W,H))[...,None]
    L=[(x,1390,90,.30*max(0,1-abs(t-d-.2)/.35),(60,150,235)) for x,d in zip(GL,D) if abs(t-d-.2)<.35]
    if L: f=halo(f,L)
    f=push(f,540,1130,1+.03*ss(0,C2,t)); e=C2+.1; n=sum(t>=d for d in D)
    f=text(f,['30:00'],128,[CREAM],270,150,win(t,.25,e,.3)); f=text(f,[f'{max(1,n)} × 10:00'],100,[ORG],790,168,win(t,D[0],e,.25))
    f=sign(f,'=',540,400,130,CREAM,win(t,Q['same']-.05,Q['no']-.05,.2)); return sign(f,'/',540,400,160,ORG,win(t,Q['no'],e,.18))
# 2: a class gets twenty words, then one group and the other group
def s2(t): f=push(slow('k1',(t-C2)*1.1,3.95,False),560,1150,1+.05*ss(C2,CA,t)); al=win(t,Q['w20']-.05,CA+.1,.25); return text(shade(f,330,230,.42*al),['20'],270,[CREAM],540,190,al)
def s2a(t): f=push(slow('k2',t-CA+.05,2.95,False),540,1300,1+.04*ss(CA,CB,t)); return text(f,[run(30,Q['r1'][0],Q['r1'][1],t)],190,[CREAM],540,330,win(t,CA+.12,CB+.1,.25))
LOOK=[(hexb(1,1,1),hexb(0,0,0),540,1300,1.0),(hexb(.98,.84,.74),hexb(10,4,0),300,1450,1.22),(hexb(.62,.82,1.04),hexb(0,8,26),800,1450,1.22)]     # morning, grey day, sunset
def s2b(t):
    D=Q['d3']; D=[D[0]-.35,D[1],D[2]-.05]; f0=slow('k3',(t-CB)*1.05+.05,2.95,False); f=None
    for i,(mul,add,cx,cy,z) in enumerate(LOOK):
        a=1 if i==0 else ss(D[i]-.09,D[i]+.09,t)
        if a>0 and not (i<2 and t>D[i+1]+.1): g=push(f0*mul+add,cx,cy,z+.02*(t-CB)); f=g if f is None else f*(1-a)+g*a
    al=win(t,CB+.08,C3+.05,.2); f=shade(f,300,270,.40*al); k=max(1,sum(t>=x for x in D)); f=days(f,(340,540,740),215,66,k,al,t,D)
    return text(f,[run(10,D[k-1]+.03,D[k-1]+.55,t)],150,[CREAM],540,330,al)
def ss_(x): u=np.clip((x-430)/220,0,1); return u*u*(3-2*u)
# 3-4: the same two groups stand above their cards; the group being named stays bright
def s34(t):
    f=V.s34(t); a=ss(C3+.1,C3+.5,t); z=1+.03*ss(C3,C5,t); f1=win(t,Q['first']-.1,Q['second']-.05,.25); f2=win(t,Q['second']-.1,C5-.1,.25)
    w=4*CW+3*GX; T=(img('k2',90,1600,1360,654,w,200),img('k3',0,1590,1536,738,w,200))
    for s,x0 in enumerate(XS): f=put(f,T[s],int(540+(x0-540)*z),int(1000+(150-1000)*z),a,22)
    f=sign(f,'=',540,640,84,CREAM,win(t,Q['tie']-.05,Q['four'][0],.2)); d=np.ones(W,np.float32); r=ss_(X); d=1-.62*f1*r-.62*f2*(1-r); return f*d[None,:,None]
# 5: one word on the path: it fades while we forget and lights up again when we recall it
_K=[]
def word(f,l,x,y,s,al):
    if not _K:
        b=np.zeros((236,184),np.float32); V.board(); ic=V.icons()[1]; _K.append(ic)
    w,h=int(184*s),int(236*s); ink=cv2.resize(_K[0],(w,h))[...,None]; x0,y0=int(x-w/2),int(y-h/2); m=rmask(w,h,int(26*s)); R=f[y0:y0+h,x0:x0+w]; dark=R*.55+hexb(74,52,34)*.45; c=dark*(1-l)+hexb(200,228,245)*l; k=ink*(.95*l+.35*(1-l)); c=c*(1-k)+(hexb(38,46,62)*l+hexb(175,155,130)*(1-l))*k
    f[y0:y0+h,x0:x0+w]=R*(1-m*al)+c*m*al; e=m-cv2.erode(np.pad(m[...,0],3),np.ones((3,3)),iterations=2)[3:-3,3:-3][...,None]; q=np.clip(e,0,1)*al*.6*(1-l); f[y0:y0+h,x0:x0+w]=f[y0:y0+h,x0:x0+w]*(1-q)+hexb(195,170,140)*q; return f
def s5(t):
    F0,F1=Q['forget']; (a1,b1),(a2,b2)=Q['walk']; hit=ss(b1-.15,b1+.2,t); hit2=ss(b2-.45,b2-.1,t); l=1-.97*ss(F0,F1-.4,t); l=max(l,.80*hit,hit2); al=ss(C5+.05,C5+.5,t); x,y=560,470+6*math.sin(t*1.3)
    V.CARD=lambda f:word(halo(f,[(x,y,230,(.10+.30*l+.35*hit2)*al*l,(55,145,235))]) if l>.05 else f,l,x,y,1.12+.10*hit2,al); return V.s5(t)
# 6: "even if they are few": drop after drop
def s6b(t): return push(slow('g',(t-CD+.1)*.55,4.95,False),545,1250,1.10)
# 7: he spoke of deeds (above), not of memory tests (below)... yet how alike
def s7(t):
    f=board()['bg'].copy(); k=ss(Q['tests']-.15,Q['tests']+.45,t); a=ss(C7-.3,C7+.2,t); d=slow('k6',(t-C7+.3)*.62,2.95); d=push(d,570,1330,1.04+.03*(t-C7))[806:1742]
    if k>0: b=V.s34(C5-.6); b=b[455:1520]; b=cv2.resize(b,(949,936),interpolation=cv2.INTER_AREA); p=cv2.resize(b[:,:3],(W,936)); p[:,65:1014]=b; f=put(f,p,0,int(984+980*(1-k)),1)
    f=put(f,d,0,int(492-492*k),a); L=ss(Q['alike']-.05,Q['alike']+.3,t); y=960
    if k>.9: q=(k-.9)*10; f[948:972]=f[948:972]*(1-q)+hexb(28,20,12)*q
    if L>0: f=halo(f,[(540,y,150,.35*L,(50,135,225))]); m=np.zeros((H,W),np.uint8); cv2.circle(m,(540,y),int(92*(.6+.4*L)),255,-1,cv2.LINE_AA); q=(m.astype(np.float32)/255*L)[...,None]; f=f*(1-q)+hexb(60,130,232)*q; f=sign(f,'~',540,y,96,CREAM,L)
    return f
def s7b(t): return push(slow('g',1.25+(t-CE+.3)*1.02,4.95,False),545,1250,1.10+.06*ss(CE,C8,t))
# 8: not half an hour today... ten minutes today, tomorrow, the day after
def s8(t):
    f=push(slow('b',(t-C8+.3)*.95,3.95,False),560,1080,1+.05*ss(C8,CF,t)); n=Q['no30'][0]; f=text(f,['30:00'],200,[CREAM],540,330,ss(n,n+.25,t)); k=ss(n+.55,n+.85,t)
    if k>0: m=np.zeros((H,W),np.uint8); cv2.line(m,(250,520),(int(250+580*k),int(520-130*k)),255,22,cv2.LINE_AA); q=(m.astype(np.float32)/255)[...,None]; f=f*(1-q)+hexb(60,120,235)*q
    return f
PH=624
def s8b(t):
    f=np.zeros((H,W,3),np.float32)+hexb(28,20,12); D=[Q['once']+.2]+Q['lamps'][1:]
    for i,n in enumerate(('p1','p2','p3')):
        p=img(n,0,0,2752,1536,1118,PH); u=max(0,t-D[i]); z=int(20+min(18,5*u)); p=p[:,z:z+W].copy(); o=ss(D[i]-.05,D[i]+.3,t); grey=p.mean(2,keepdims=True)*hexb(.24,.17,.11)+hexb(16,11,6); p=grey*(1-o)+p*(o+.35*o*max(0,1-u/.5)); y=i*(PH+24)
        if i==1 and o>0:                                                    # rain on the second day
            R=V.S.__dict__.setdefault('_rn',np.random.default_rng(4).random((60,3))); m=np.zeros((PH,W),np.uint8)
            for a,b,c in R: yy=int((b*600+t*(700+300*c))%620)-20; xx=int(15+a*520); cv2.line(m,(xx,yy),(xx-3,yy+int(26+20*c)),255,2,cv2.LINE_AA)
            m[:,555:]=0; m[330:]=0; p=p+m[...,None].astype(np.float32)*.28*o
        f[y:y+PH]=p
        if o>0: f=days_one(f,i,105,y+100,o); f=text(f,['10:00'],100,[CREAM],330,y+28,o)
    return f
def days_one(f,i,x,y,al):
    m=np.zeros((H//2,W//2),np.uint8); cv2.circle(m,(x*4,y*4),58*4,255,-1,cv2.LINE_AA,3); m=(cv2.resize(m,(W,H)).astype(np.float32)/255*al)[...,None]; f=f*(1-m)+hexb(60,130,232)*m; return text(f,[str(i+1)],72,[CREAM],x,y-53,al)
SC=[(s1,C2,.32,.2),(s2,CA,.28,.2),(s2a,CB,.25,.2),(s2b,C3,.32,.2),(s34,C5,.42,.2),(s5,C6,.42,.45),(V.s6,CD,.30,.3),(s6b,C7,.38,.1),(s7,CE,.35,.2),(s7b,C8,.38,.2),(s8,CF,.25,.15),(s8b,999,0,0)]
def frame(t):
    for i,(fn,e,h,bl) in enumerate(SC):
        if t<e+h:
            f=fn(t)
            if t>e-h: k=ss(e-h,e+h,t); f=f*(1-k)+SC[i+1][0](t)*k+hexb(70,125,170)*bl*math.sin(math.pi*k)**2*.7
            break
    for c in (C5,C6): f=S.sweep(f,t,c)
    f=f*(1-ss(T_END-.6,T_END,t)*.85); return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='--stills':
        for s in sys.argv[2:]: cv2.imwrite(f'{ROOT}/build/y7_{float(s):05.2f}.jpg',frame(float(s)))
        sys.exit()
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,FR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[1]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
