"""Long film 1, chapters 4-9, drawn from film second 168 (end of chapter 3) to the end. usage: ch49_render.py OUT.mp4 [first last] (film frames) | --stills t... | --list
Every shot is fn(t,a,b): a = its start, b = the next start. Phrase times: config/times_ch49.json, common for every language. Only numbers and drawings on screen."""
import sys,os,math,json,subprocess,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ch1_render import *
import ch1_render as c1, ch23_render as R2
from ch23_render import pnum,nmask,gnum,scr,zoom,sat,cells,filled,wr,desk,tipglow,aer,PX,PY,CE,GX,GY
Z=json.load(open(R+'/config/times_ch49.json')); S,T=Z['S'],Z['T']; FR=round(T*FPS); F0=4032
SC=(W/2,H/2,W)                                                             # "camera" for drawing in screen coordinates
def keep(d,n):
    while len(d)>n: d.pop(next(iter(d)))
def lerp(p,q,u): return tuple(x+(y-x)*u for x,y in zip(p,q))
def soft(u): return u*.7+.3*ss(0,1,u)
def K(n,p,q=None,off=.04,v=.2,rate=None,num_=None,fx=None):
    """generated clip with a slow camera; p,q = centre and width in parts of the frame; long shots play a little slower"""
    q=q or (p[0],p[1],p[2]-.06)
    def f(t,a,b):
        keep(c1._c,4); u=li(a,b+.3,t); r=rate or min(1,(2.95-off)/(b-a+.35)); g=vig(clip(n,off+(t-a)*r,lerp(p,q,soft(u))),v)
        if fx: g=fx(g,t,a,b)
        if num_: s,z,x,y,d=num_; g=gnum(g,s,z,W*x,H*y,ss(a+d,a+d+.3,t))
        return g
    return f
def P(n,p,q=None,v=.22,num_=None,fx=None):
    q=q or (p[0],p[1],p[2]*.9); w=lambda c:(c[0]*2752,c[1]*1536,c[2]*2752)
    def f(t,a,b):
        keep(c1._i,34); g=vig(view(n,fit(n,w(lerp(p,q,soft(li(a,b+.3,t)))))),v)
        if fx: g=fx(g,t,a,b)
        if num_: s,z,x,y,d=num_; g=gnum(g,s,z,W*x,H*y,ss(a+d,a+d+.3,t))
        return g
    return f
# ---- little pencil drawings (unit size, y down) ----
def arc(x,y,rx,ry,a,b,n=26): t=np.linspace(math.radians(a),math.radians(b),n); return np.stack([x+rx*np.cos(t),y+ry*np.sin(t)],1)
def pl(*p): return np.array(p,np.float32)
TT=np.linspace(-math.pi/2,1.5*math.pi,60)
HEART=np.array([(.052*16*math.sin(t)**3,-.052*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in np.linspace(math.pi,3*math.pi,40)],np.float32)
IC=dict(phone=[pl((-.45,-.85),(.45,-.85),(.45,.85),(-.45,.85),(-.45,-.85)),pl((-.45,.55),(.45,.55)),arc(0,.7,.07,.07,0,360,12),arc(.45,-.6,.45,.45,-60,60,12),arc(.45,-.6,.75,.75,-55,55,12)],
home=[pl((-.95,-.05),(0,-.95),(.95,-.05)),pl((-.7,-.25),(-.7,.85),(.7,.85),(.7,-.25)),HEART*.42+pl((0,.28))],
book=[pl((0,-.45),(0,.7)),np.vstack([pl((0,-.45)),arc(-.5,-.35,.5,.18,0,-180),pl((-1,-.35),(-1,.65)),arc(-.5,.65,.5,.15,-180,0),pl((0,.7))]),np.vstack([pl((0,-.45)),arc(.5,-.35,.5,.18,-180,0),pl((1,-.35),(1,.65)),arc(.5,.65,.5,.15,0,-180),pl((0,.7))])],
two=[arc(-.48,-.45,.27,.3,0,360),arc(.48,-.45,.27,.3,0,360),arc(-.48,.75,.45,.75,180,360),arc(.48,.75,.45,.75,180,360),pl((-.18,.45),(.18,.45))],
sun=[arc(0,0,.42,.42,0,360)]+[pl((.6*math.cos(k*math.pi/4),.6*math.sin(k*math.pi/4)),(.95*math.cos(k*math.pi/4),.95*math.sin(k*math.pi/4))) for k in range(8)],
apple=[np.stack([.80*np.cos(TT),.16+.72*np.sin(TT)+.26*np.exp(-((TT+math.pi/2)/.42)**2)+.10*np.exp(-((TT-math.pi/2)/.35)**2)*-1],1),pl((0,-.30),(.03,-.55),(.12,-.88)),np.vstack([arc(.36,-.66,.30,.15,180,360),arc(.36,-.66,.30,.15,0,180)])],
tree=[pl((-.13,.95),(-.10,.22)),pl((.15,.95),(.11,.22)),np.stack([(.60+.09*np.cos(7*TT))*np.cos(TT+math.pi),-.32+(.54+.08*np.cos(7*TT))*np.sin(TT+math.pi)],1),pl((-.6,.95),(.65,.95))],
feather=[pl((-.80,.95),(-.45,.45),(.05,-.15),(.62,-.92)),np.vstack([pl((-.45,.45)),arc(-.02,-.22,.62,.42,155,292),pl((.62,-.92))]),np.vstack([pl((-.45,.45)),arc(.26,-.02,.52,.42,128,-28),pl((.62,-.92))])]+[pl((-.28+.20*k,.24-.24*k),(-.55+.20*k,.10-.25*k)) for k in range(4)]+[pl((-.22+.20*k,.18-.24*k),(.16+.19*k,.20-.24*k)) for k in range(3)],
moon=[arc(0,0,.75,.75,60,300),arc(.35,0,.62,.62,75,285)],
bubble=[np.vstack([arc(0,-.1,1,.7,125,455,50),pl((-.75,1.0),(-.57,.47))])],
sorry=[np.vstack([arc(0,-.1,1,.7,125,455,50),pl((-.75,1.0),(-.57,.47))]),HEART*.52+pl((0,-.10))],
into=[pl((-.55,-.55),(.55,-.55),(.55,.55),(-.55,.55),(-.55,-.55)),pl((1.15,0),(.05,0)),pl((.35,-.22),(.05,0),(.35,.22))])
def ic(n,x,y,s,seed=0): r=np.random.default_rng(seed+len(n)); return [np.array(q,np.float32)*s*(1+.02*r.normal())+pl((x,y)) for q in IC[n]]
def dens(q,step=6.):
    q=np.asarray(q,np.float32); o=[q[:1]]
    for a,b in zip(q,q[1:]): n=max(1,int(np.hypot(*(b-a))/step)); o.append(a+(b-a)*np.linspace(0,1,n+1)[1:,None])
    return np.vstack(o).astype(np.float32)
def partm(L,k):
    L=[dens(q) for q in L]; n=np.array([np.hypot(*np.diff(q,axis=0).T).sum()+1e-3 for q in L]); x=min(1,max(0,k))*n.sum(); o=[]; tip=L[0][0]
    for q,m in zip(L,n):
        if x<=0: break
        r=part(q,min(1,x/m)); o.append(r[0]); tip=r[1]; x-=m
    return o,tip
def pw(f,segs,cam,w=7,al=1,col=(52,50,56)):
    if al<=0 or not segs: return f
    m=np.clip(stroke(segs,cam,w)*(.86+.15*grain(cam)),0,1)[...,None]*al; return f*(1-m*.88)+C(*col)*m*.88
def scrib(x,y,L,h=16,seed=0):
    r=np.random.default_rng(seed); u=np.linspace(0,1,int(L/4)); return np.stack([x+L*u,y+h*np.sin(u*L/9+2*np.sin(u*L/31+seed))*(.55+.45*np.sin(u*L/57+seed*2))],1).astype(np.float32)
def sandw(f,segs,cam,wd=24,al=1):
    if not segs or al<=0: return f
    s=W/cam[2]; m=cv2.GaussianBlur(stroke(segs,cam,wd),(0,0),max(.8,wd*.09*s)); o=max(1,int(round(wd*.29*s))); sh=np.roll(m,(-o,-o),(0,1)); hi=np.roll(m,(o,o),(0,1)); d=(np.clip(m*.55+(sh-hi)*.55,0,1)*al*(1+.10*grain(cam)))[...,None]; l=np.clip((hi-m)*.9,0,1)*al; f=f*(1-d*.52)+C(48,74,112)*d*.52; return f+(255-f)*(l*.55)[...,None]
RED=dict(col=(40,60,255),core=(150,170,255))
def night(f,k=1): g=f.mean(2,keepdims=True)*.35+f*.65; return f*(1-k)+g*C(.56,.36,.25)*k*(1-VG*.5)
def splan(t,cam,segs=None,v=.24,dim=1): return vig(sand(c1.shade(view('sand',cam),t),segs if segs is not None else [*SQ,LN,*TK],cam),v)*dim
LNP=wob((CX,CY),(2190,CY-5),n=50,a=2.4,seed=61); OUTP=wob((CX+A,CY-2),(2190,CY-5),n=40,seed=62)
MT=[wob((CX+x,CY+s*(130+20*(i%3))),(CX+x+(-1)**i*9,CY+s*18),n=8,a=1.2,seed=70+i) for i,(x,s) in enumerate(((30,-1),(75,1),(112,-1),(150,1),(190,-1),(232,1),(268,-1),(400,1),(455,-1),(520,1),(600,-1),(690,1)))]
# grid of many people's drawings
def mini(i,x,y,z,out=2.1,nt=None):
    r=np.random.default_rng(100+i); a=A*z; q=pl((x-a,y-a),(x+a,y-a),(x+a,y+a),(x-a,y+a),(x-a,y-a)); l=pl((x,y),(x+a*out,y)); k=[]
    for j in range(nt if nt is not None else int(r.integers(1,5))): u=r.uniform(.12,.85)*a; s=(-1)**j; k.append(pl((x+u,y+s*a*.5),(x+u+r.uniform(-8,8)*z,y+s*a*.07)))
    return dens(q),dens(l),k
def layout(nx,ny,z): return [(2752*(i%nx+.40)/nx,1536*(i//nx+.5)/ny,z) for i in range(nx*ny)]
def many(t,cam,L,fn,wd=14,base=1,tint=None):
    f=view('sand',cam)*base; q=[]; gl=[]; rd=[]
    for i,(x,y,z) in enumerate(L):
        s,g,r=fn(i,x,y,z); q+=s; gl+=g; rd+=r
    f=sandw(f,q,cam,wd)
    if tint: f=tint(f)
    by={}
    for seg,al in gl: by.setdefault(round(float(al),1),[]).append(seg)
    for al,seg in by.items(): f=glow(f,seg,cam,wd*.7,al,blur=8)
    by={}
    for seg,al in rd: by.setdefault(round(float(al),1),[]).append(seg)
    for al,seg in by.items(): f=glow(f,seg,cam,wd*.7,al,blur=8,**RED)
    return vig(f,.25)
# ================= chapter 4: the little strokes =================
def a1(t,a,b):
    s=S['a1']; cam=fit('sand',(1430-120*ss(a,b,t),775,2150-620*ss(a,b,t))); f=splan(t,cam)*(1-.34*ss(s,s+.7,t))
    for i in range(4): u=t-(s+.75+i*.28); f=glow(f,[TK[(0,1,2,3)[i]]],cam,15,ss(0,.12,u)*(1-.35*ss(.4,.9,u)))
    return f
def a8(t,a,b):
    s=S['a8']; cam=fit('sand',(CX+110,CY,1050-90*li(a,b,t))); f=splan(t,cam,[*SQ,LN,TK[0]],.28)*.86
    def hit(f,t0,p0,p1,land):
        u=li(t0,t0+.42,t)
        if 0<u<1 or (u==1 and t<t0+.75 and not land):
            q0,q1=np.array(p0,np.float32),np.array(p1,np.float32); e=q0+(q1-q0)*u; d=(q1-q0)/np.hypot(*(q1-q0)); f=glow(f,[pl(e-d*150,e)],cam,12,.95*(1-ss(t0+.42,t0+.75,t)),**(RED if land else {})); 
        return f
    f=hit(f,s+1.75,(CX-330,CY-420),(CX-150,CY+470),False); f=hit(f,s+3.02,(CX+300,CY-440),tuple(TK[2][-1]),True); v=t-(s+3.42)
    if v>0: f=sand(f,[TK[2]],cam); f=glow(f,[TK[2]],cam,14,1-.75*ss(0,.9,v),**RED); f=tipglow(f,TK[2][-1],cam,150,.9*math.exp(-v*4)); f=zoom(f,1.01,10*math.exp(-v*8)*math.sin(v*60),7*math.exp(-v*8)*math.cos(v*50))
    return f
def a9(t,a,b):
    s=S['a9']; cam=fit('desk',(PX,PY,2560-520*li(a,b,t))); f=desk(cam); k=li(s+1.25,s+1.6,t); T0=wob((PX+60,PY-150),(PX+48,PY+95),n=10,a=2,seed=80); p,tip=part(T0,k); f=pw(f,[p] if k>0 else [],cam,12); return vig(put_hand(f,cam,tip if k>0 else T0[0],lift=1.6*(1-ss(s+.75,s+1.22,t))+1.4*ss(s+1.7,s+2.1,t)),.4)
def a10(t,a,b):
    s=S['a10']; cam=fit('sand',(1376,768,1250+1450*ss(a-.1,s+1.7,t))); L=layout(5,4,.42)
    def fn(i,x,y,z): q,l,k=mini(i,x,y,z); g=ss(0,.2,t-(s+.75+.045*((i*7)%20))); return [q,l,*k],[(v,g*(1-.4*ss(.4,1,t-s-1.4))) for v in k] if g>0 else [],[]
    return many(t,cam,L,fn)
def two_sides(n,p,q,at,v=.2):
    def f(t,a,b): keep(c1._c,4); u=ss(at-.42,at+.25,t); return vig(clip(n,.05+(t-a)*min(1,2.8/(b-a+.35)),lerp(p,q,u)),v)
    return f
def a14(t,a,b):
    s=S['a14']; cam=fit('desk',(PX,PY,1900-170*li(a,b,t))); w=170; x0=PX-3.5*w; y=PY; f=desk(cam); q=[pl((x0,y-w/2),(x0+7*w,y-w/2)),pl((x0,y+w/2),(x0+7*w,y+w/2))]+[pl((x0+i*w,y-w/2),(x0+i*w,y+w/2)) for i in range(8)]; f=pw(f,q,cam,6); f=pw(f,[pl((x0-60,y),(x0+7*w+60,y))],cam,9)
    for j,c in enumerate((1,3,4)):
        u=t-(s+.10+j*.24); X=x0+(c+.5)*w
        if u>0: d=170*(1-ss(0,.12,u)); f=pw(f,[pl((X-10,y-70-d),(X+8,y+70-d))],cam,17,1,(40,46,190)); f=tipglow(f,(X,y),cam,120,.5*math.exp(-u*5))
    return vig(f,.4)
def a17(t,a,b):
    s=S['a17']; cam=fit('sand',(1380-60*li(a,b,t),775,2050-420*li(a,b,t))); f=splan(t,cam)*(1-.25*ss(a,a+.6,t)); return glow(f,[*SQ,INS,*TK],cam,12,.75*ss(s+.35,s+1.1,t))
def a18(t,a,b):
    s=S['a18']; cam=fit('sand',(1700,CY,1500+500*li(a,b,t))); f=splan(t,cam,dim=.78); k=li(s+.1,s+1.1,t); p,tip=part(LN,k); return tipglow(glow(f,[p],cam,13,.9),tip,cam,110,.6) if k>0 else f
def a19(t,a,b):
    s=S['a19']; cam=fit('sand',(1376,768,2720-260*li(a,b,t))); L=layout(7,5,.30)
    def fn(i,x,y,z): q,l,k=mini(i,x,y,z); g=ss(0,.25,t-(s-.1+.02*((i*11)%35))); return [q,l,*k],[(l,g*.9)] if g>0 else [],[]
    return many(t,cam,L,fn,11,.82)
def a20(t,a,b): cam=fit('sand',(CX+190,CY-20,1500-520*ss(a,b+.2,t))); return splan(t,cam,dim=.9)
def a21(t,a,b):
    s=S['a21']; cam=fit('sand',(CX+150+40*li(a,b,t),CY,960-60*li(a,b,t))); f=splan(t,cam,dim=.84)
    for i in range(4): u=t-(s+.55+i*.16); f=glow(f,[TK[i]],cam,14,ss(0,.1,u)*(1-.8*ss(.5,1.2,u)),**RED); f=tipglow(f,TK[i][-1],cam,80,.7*ss(0,.08,u)*math.exp(-max(u,0)*3.5))
    k=li(s+1.95,s+3.5,t)
    if k>0: p,tip=part(LN,k*.42); f=tipglow(glow(f,[p],cam,14,.95),tip,cam,130,.85)
    return f
def a23(t,a,b):
    s=S['a23']; k=ss(s-.1,s+3.3,t); p,tip=part(LN,k); cam=fit('sand',(CX+120+(1950-CX)*ss(s,s+3.4,t),CY,1000+620*ss(s+.6,s+3.4,t))); f=splan(t,cam,dim=.86); return tipglow(glow(f,[p],cam,13,.85),tip,cam,150,.85)
def closing(f,t,a,b): u=ss(a,b,t); return f*np.clip(1-np.clip((RAD-(.95-.55*u))/.35,0,1)*(.35+.65*u),0,1)[...,None]
def a28(t,a,b):
    s=S['a28']; u=ss(a,b+.2,t); T0=wob((700,CY-150),(692,CY-16),n=8,seed=90); LL=wob((-200,CY),(3000,CY-3),n=80,a=2.6,seed=91); cam=fit('sand',(780+1120*u,CY,1000+950*u)); f=splan(t,cam,[LL,T0],.26)*.95; f=glow(f,[T0],cam,13,.9*(1-ss(s+.6,s+2.4,t)),**RED); x=760+1500*ss(s-.2,s+2.9,t); f=glow(f,[pl((x-420,CY-1),(x,CY-1))],cam,10,.7); return tipglow(f,(x,CY-1),cam,130,.8)
def a30(t,a,b):
    cam=fit('desk',(1420,PY,2150-260*li(a,b,t))); f=paper(desk(cam),[*SQ,LNP,*TK],cam); return vig(put_hand(f,cam,(1760+20*math.sin(t*1.3),930+14*math.sin(t*1.9)),lift=1.5),.4)
def a31(t,a,b):
    s=S['a31']; cam=fit('sand',(CX+330,CY,1650-200*li(a,b,t))); n=[i for i in range(12) if t>s-.1+i*.085]; f=splan(t,cam,[*SQ,LN],.26)*(1-.2*ss(s+1,s+1.4,t)); f=sand(f,[MT[i] for i in n],cam)
    for i in n: u=t-(s-.1+i*.085); f=glow(f,[MT[i]],cam,12,.9*(1-ss(.15,.8,u)),**RED)
    k=ss(s+1.2,s+1.9,t); return glow(f,[part(LN,k)[0]],cam,15,.95) if k>0 else f
def a32(t,a,b):
    s=S['a32']; u=ss(s+1.7,s+2.8,t); cam=fit('sand',(CX+330+60*u,CY-70*(1-u),900+420*u)); f=splan(t,cam,[*SQ,LN,*MT],.3)*.62; f=glow(f,MT,cam,13,.9*(1-u*.92)*(1+.1*math.sin(t*7)),**RED); return glow(f,[LN],cam,15,.95*u) if u>0 else f
def a33(t,a,b):
    s=S['a33']; k=.16+.84*ss(s-.1,b-.1,t); x=CX+(2752-CX)*k; cam=fit('sand',(min(x-60,2250),CY,1250-250*ss(a,b,t))); p,tip=part(LN,k); f=splan(t,cam,[*SQ,LN,*MT],.28)*.8; return tipglow(glow(f,[p],cam,14,.9),tip,cam,170,.95)
# ================= chapter 5: the line beyond the edge =================
def b1(t,a,b): return c1.edge(18.15+1.3*li(a,b,t))
def b2(t,a,b): cam=fit('desk',(1560+60*li(a,b,t),CY-6,760+1500*ss(a,b,t))); f=vig(desk(cam)*.72,.6,.4); return paper(f,[*SQ,LNP],cam,red=([OUTP],1))
OX=((1660,560,'book'),(1830,975,'two'),(1995,560,'home'),(2130,975,'sun'))
def b4(t,a,b):
    s=S['b4']; cam=fit('desk',(1700+90*li(a,b,t),PY,1550-60*li(a,b,t))); f=paper(desk(cam)*(.86+.14*ss(a,a+.6,t)),[*SQ,LNP],cam); f=glow(f,[OUTP],cam,9,.8); tip=(1600,560); l=1
    for i,(x,y,n) in enumerate(OX):
        k=li(s+.05+i*.52,s+.50+i*.52,t)
        if k>0: q,tip=partm(ic(n,x,y,74,i),k); f=pw(f,q,cam,7); l=.0 if k<1 else .8
    return vig(put_hand(f,cam,tip,lift=l*(1 if t<s+2.1 else 2)),.36)
def b8(t,a,b):
    s=S['b8']; e=S['b9']; u=ss(a,b,t); cam=fit('desk',(1950+150*u,PY,1500-120*u)); f=cells(desk(cam)*(.95-.25*ss(e-.2,e+.6,t)),cam,80,52); f=glow(f,[pl((2262,170),(2262,1395))],cam,8,.9*ss(s+.9,s+1.5,t)); pos=((2420,490,'book'),(2620,620,'two'),(2410,1090,'home'),(2625,1070,'sun'))
    for i,(x,y,n) in enumerate(pos): g=ss(s+.2+i*.2,s+.7+i*.2,t); f=glow(f,ic(n,x,y+8*math.sin(t*1.6+i),86,i),cam,7,.95*g,blur=9)
    return vig(f,.42)
def b10(t,a,b):
    s=S['b10']; cam=fit('sand',(1900-120*li(a,b,t),CY,1450)); f=splan(t,cam,[*SQ,LN,*TK],.26)*.9; f=glow(f,[OUT],cam,13,.45+.5*ss(s+1.0,s+1.6,t)); x=W*(-.25+1.5*li(s-.2,s+2.0,t)); m=np.exp(-((xx+yy*.35-x-250)/330)**2)[...,None]*.42; return f*(1-m)+C(196,214,232)*m   # wind goes over it, the line stays
def b12(t,a,b):
    s=S['b12']; cam=fit('sand',(1240+560*ss(s-.2,s+1.9,t),CY,1500+120*li(a,b,t))); f=splan(t,cam,dim=.84); f=glow(f,[SQ[1]],cam,14,.95*ss(s+.1,s+.5,t)*(1-.5*ss(s+1.3,s+1.8,t))); k=ss(s+.95,s+1.9,t); return tipglow(glow(f,[part(OUT,k)[0]],cam,14,.95),part(OUT,k)[1],cam,130,.7) if k>0 else f
def b15(t,a,b): return c1.aerial(40.0+2.8*li(a,b,t))
def b17(t,a,b):
    s=S['b17']; cam=fit('desk',(1560,PY,1900-140*li(a,b,t))); f=paper(desk(cam),[*SQ,LNP],cam)
    for i,(x,y,n) in enumerate(OX):
        if n!='home': f=pw(f,ic(n,x,y,74,i),cam,7,1-.45*ss(s+1.2,s+1.7,t))
    x,y,_=OX[2]; f=pw(f,ic('home',x,y,74,2),cam,7); g=ss(s+.7,s+1.1,t); f=glow(f,ic('home',x,y,74,2),cam,9,.8*g*(1+.15*math.sin(t*6))); u=ss(s+1.75,s+2.9,t)
    if u>0: X=x+(1335-x)*u; Y=y-120*math.sin(math.pi*u); f=glow(f,ic('home',X,Y,74,2),cam,6,.75*(1-.25*u)); f=glow(f,SQ,cam,9,.6*u)
    return vig(f,.36)
FARS,NEAR=(1830,664),(690,1050)
_st={}
def stmask(kind):
    if kind not in _st: Y,X=np.mgrid[0:1536,0:2752].astype(np.float32); (x,y),(rx,ry)=((FARS,(150,62)) if kind=='far' else ((620,1090),(760,380))); d=((X-x)/rx)**2+((Y-y)/ry)**2; _st[kind]=np.clip((1.05-d)/.35,0,1)
    return _st[kind]
def stones(t,cam,n=1,f_=1):
    b=img('stones0')
    if b.shape!=img('stones').shape: b=c1._i['stones0']=cv2.resize(b,img('stones').shape[1::-1],interpolation=cv2.INTER_AREA)
    f=view('stones0',cam)
    if n<1 or f_<1 or True:
        g=view('stones',cam); m=np.maximum(cv2.warpAffine(stmask('near'),mat(cam),(W,H))*n,cv2.warpAffine(stmask('far'),mat(cam),(W,H))*f_)[...,None]; return f*(1-m)+g*m
SP=np.float32([(135,262),(170,200),(225,145),(320,108),(440,86),(550,102),(650,140),(715,180),(740,230),(760,280),(745,325),(705,362),(590,378),(470,396),(330,385),(230,375),(180,355),(150,310)])*1.1111+np.float32((200,760)); SPC=(700.,1028.)
def rock(f,x,y,z,ang):
    """the drawn stone itself, cut out and turned, flies through the air"""
    if 'rock' not in _st: m=np.zeros((1536,2752),np.uint8); cv2.fillPoly(m,[np.round(SP).astype(np.int32)],255,cv2.LINE_AA); _st['rock']=m
    c,n=math.cos(ang)*z,math.sin(ang)*z; M=np.float32([[c,-n,x-c*SPC[0]+n*SPC[1]],[n,c,y-n*SPC[0]-c*SPC[1]]]); g=cv2.warpAffine(img('stones'),M,(W,H),flags=cv2.INTER_AREA if z<.7 else cv2.INTER_LINEAR).astype(np.float32); m=cv2.warpAffine(_st['rock'],M,(W,H),flags=cv2.INTER_AREA if z<.7 else cv2.INTER_LINEAR)[...,None]/255.; return f*(1-m)+g*m
def b19(t,a,b):
    s=S['b20']; tn,tf=s+.25,s+1.18; cam=fit('stones',(1376,800,2660-160*li(a,b,t))); z=W/cam[2]; f=stones(t,cam,0,0)
    for t0,(x,y),k in ((tn,NEAR,1),(tf,FARS,.12)):
        v=t-t0
        if v>0:
            for d in (-1,1): q=scr((x+d*(330+300*v)*k,y+(150 if k==1 else 10)),cam); f=spot(f,q[0],q[1],(70+330*v)*max(k,.25),.55*math.exp(-v*4),(150,180,225))
    g=stones(t,cam); m=np.maximum(cv2.warpAffine(stmask('near'),mat(cam),(W,H))*(t>=tn),cv2.warpAffine(stmask('far'),mat(cam),(W,H))*(t>=tf))[...,None]; f=f*(1-m)+g*m
    for t0,(x,y),z0,z1 in ((tn,(SPC[0],SPC[1]),.75,1.),(tf,(FARS[0],FARS[1]-6),.34,.075)):
        u=li(t0-.62,t0,t)
        if 0<u<1: q=scr((-420+(x+420)*u,980+(y-980)*u-700*math.sin(math.pi*u)),cam); f=rock(f,q[0],q[1],(z0+(z1-z0)*u)*z,(1-u)*-5.2)
    v=t-tn; return vig(zoom(f,1.008,9*math.exp(-max(v,0)*9)*math.sin(v*65)*(v>0),7*math.exp(-max(v,0)*9)*math.cos(v*55)*(v>0)),.25)
def b21(t,a,b): u=ss(a,b,t); cam=fit('stones',(1376+440*u,768-70*u,2600-1650*u)); f=stones(t,cam); q=scr(FARS,cam); return vig(spot(f,q[0],q[1]-8,70+150*u,.95*ss(a+.5,a+1.1,t),(90,195,255)),.3)
def b22(t,a,b): u=ss(a,b,t); cam=fit('stones',(1100-330*u,960+30*u,2000-650*u)); f=stones(t,cam)*(1-.38*ss(a+.4,a+1.3,t)); q=scr(NEAR,cam); return vig(spot(f,q[0],q[1],330,.42*ss(a+.7,a+1.4,t),(30,30,235)),.45)
# ================= chapter 6: science =================
DW=30; DX=PX-27.5*DW
def dayrow(f,cam,n,red=34,edge=None,al=1):
    y=PY+60; x1=DX+55*DW; q=[pl((DX,y-DW),(x1,y-DW)),pl((DX,y+DW),(x1,y+DW))]+[pl((DX+i*DW,y-DW),(DX+i*DW,y+DW)) for i in range(56)]; f=pw(f,q,cam,3.2,.8)
    M=mat(cam); z=M[0,0]
    for lo,hi,c in ((0,min(n,red),(58,54,60)),(red,n,(44,44,205))):
        if hi<=lo: continue
        m=np.zeros((H,W),np.uint8)
        for i in range(int(lo),int(math.ceil(hi))): p=np.array([(DX+i*DW+3,y-DW+4),(DX+min(i+1,hi)*DW-2,y+DW-4)])*z+M[:,2]; cv2.rectangle(m,tuple(int(v*8) for v in p[0]),tuple(int(v*8) for v in p[1]),255,-1,cv2.LINE_AA,3)
        m=(np.clip(m.astype(np.float32)/255*(.80+.2*np.sin((xx+yy)*.5)),0,1)*al)[...,None]; f=f*(1-m*.86)+C(*c)*m*.86
    return f
def dx(n): return DX+n*DW
def mark(f,cam,n,s,k,col=(46,44,50),up=True):
    y=PY+60+(-DW if up else DW); d=-1 if up else 1; f=pw(f,[pl((dx(n),y),(dx(n),y+d*95*min(1,k*2)))] if k>0 else [],cam,7,1,col); return pnum(f,cam,s,170,dx(n),y+d*180,k,1,col)
def c7(t,a,b):
    s=S['c7']; k=ss(s+.1,s+1.25,t); cam=fit('desk',(PX-200+200*li(a,b+.3,t),PY,1860)); f=dayrow(desk(cam),cam,34*k); f=mark(f,cam,34,'34',li(s+1.0,s+1.5,t)); x=dx(34*k); return vig(put_hand(f,cam,(x,PY+60+26*math.sin(t*24)),lift=1.6*ss(s+1.5,s+2.0,t)+.0),.38)
def c8(t,a,b):
    s=S['c8']; k=ss(s-.05,s+.95,t); cam=fit('desk',(PX+60*ss(a,b,t),PY,1860+40*ss(a,b,t))); f=dayrow(desk(cam),cam,34+21*k); f=mark(f,cam,34,'34',1); f=mark(f,cam,55,'55',li(s+.6,s+1.05,t),(44,44,205)); return vig(f,.38)
def c12(t,a,b):
    s=S['c12']; cam=fit('desk',(PX+60,PY,1900-140*li(a,b,t))); k=ss(s+.75,s+1.7,t); f=dayrow(desk(cam),cam,34+0*k); f=mark(f,cam,34,'34',1); y=PY+60+DW+26
    if k>0: x=dx(34)+15*DW*k; f=pw(f,[pl((dx(34),y),(x,y))],cam,8)
    f=mark(f,cam,49,'49',li(s+1.45,s+1.9,t),up=False); return vig(put_hand(f,cam,(dx(34)+15*DW*k,y),lift=1.2*(1-ss(s+.3,s+.75,t))+1.4*ss(s+1.95,s+2.4,t)),.38)
def c14(t,a,b):
    s=S['c14']; k=ss(s+.2,s+1.7,t); cam=fit('desk',(PX+60+330*ss(a,b,t),PY+10,1850-560*ss(a,b,t))); f=dayrow(desk(cam),cam,34+21*k); f=mark(f,cam,34,'34',1); f=mark(f,cam,49,'49',1,up=False); f=mark(f,cam,55,'55',li(s+1.5,s+1.95,t),(44,44,205)); y=PY+60; g=ss(s+1.8,s+2.3,t)*(.7+.3*math.sin(t*5)); f=glow(f,[pl((dx(49),y-DW),(dx(55),y-DW),(dx(55),y+DW),(dx(49),y+DW),(dx(49),y-DW))],cam,8,.9*g,**RED) if g>0 else f; return vig(f,.38)
def c18(t,a,b):
    s=S['c18']; k=ss(s-.05,s+1.7,t); p,tip=part(LNP,k); cam=fit('desk',(1330+210*k,PY,1650)); f=paper(desk(cam),[*SQ,p],cam); o=p[p[:,0]>CX+A]; f=glow(f,[o],cam,9,.8,**RED) if len(o)>1 else f; return vig(put_hand(f,cam,tip,lift=1.4*ss(s+1.75,s+2.3,t)),.38)
def c19(t,a,b):
    s=S['c19']; cam=fit('sand',(1376,768,1500+1220*ss(a,S['c20']+1.2,t))); L=layout(6,5,.30)
    def fn(i,x,y,z):
        c=abs(x-1376)/1376+abs(y-768)/768; u=ss(0,.45,t-(s+.05+c*.95)); q,l,k=mini(i,x,y,z,.95+1.35*u); o=[(pl((x+A*z,y),(x+A*z*(.95+1.35*u),y)),.95)] if u>.08 else []; return [q,l,*k],[],o
    return many(t,cam,L,fn,11,.86)
def c24(t,a,b):
    s=S['c24']; cam=fit('desk',(1400,PY,1950-150*li(a,b,t))); u=ss(s+1.55,s+2.7,t); f=paper(desk(cam),[*SQ,LNP],cam); return vig(paper(f,TK,cam,1-u),.36)
def fade_white(f,t,a,b): u=ss(b-.62,b-.02,t); g=sat(f,1-.9*ss(a+.25,b-.3,t)); return g*(1-u)+C(226,232,238)*u
def c26(t,a,b):
    s=S['c26']; k=ss(s+.45,s+1.45,t); p,tip=part(LNP,k); cam=fit('desk',(1420,PY,1900-300*li(a,b,t))); f=paper(desk(cam),[*SQ]+([p] if k>0 else []),cam)
    for i in range(8):
        u=t-(s+2.75+i*.13); v=[0,1,3,4,5,7,9,10][i]
        if u>0: d=(1-ss(0,.14,u))*160*(1 if MT[v][0][1]<CY else -1); f=paper(f,[MT[v]-pl((0,d))],cam,red=([MT[v]-pl((0,d))],1-ss(.2,.9,u)))
    return vig(put_hand(f,cam,tip,lift=1.0*(1-ss(s-.1,s+.4,t))+2.6*ss(s+1.5,s+2.3,t),al=1-ss(s+2.1,s+2.6,t)),.36)
def c27(t,a,b):
    s=S['c27']; u=ss(s-.2,s+.5,t); l=splan(t,fit('sand',(1330,775,2300)),v=.1); r=view('lab',fit('lab',(1010-30*li(a,b,t),850,1500))); x=int(W*(1-.5*u)); f=l.copy(); f[:,:]=np.roll(l,-int(W*.17*u),1); f[:,x:]=r[:,int(W*.30):int(W*.30)+W-x] if W-x>0 else f[:,x:]; f[:,max(0,x-5):x+5]=20; return vig(f,.3)
def c30(t,a,b):
    s=S['c30']; k=ss(s+.2,s+2.0,t); n=29*k; cam=fit('desk',(1700+280*ss(a,b,t),PY,1950-150*ss(a,b,t))); f=cells(desk(cam),cam,80,52); x0=GX+80*CE; x1=x0+n*CE
    if n>.1: q=[pl((min(x0+i*CE,x1),GY),(min(x0+i*CE,x1),GY+52*CE)) for i in range(1,int(n)+2)]+[pl((x0,GY+j*CE),(x1,GY+j*CE)) for j in range(53)]; f=pw(f,q,cam,3,.95,(40,44,215))
    return vig(put_hand(f,cam,(x1,GY+52*CE*(.5+.42*math.sin(t*17))),lift=1.3*ss(s+2.05,s+2.6,t)),.36)
# ================= chapter 7: why he drew =================
def d2(t,a,b): return R2.draw(62.38+2.25*li(a,S['d2']+2.1,t))
def d4(t,a,b):
    s=S['d4']; cam=fit('desk',(PX-120,PY-60,1750-100*li(a,b,t))); f=desk(cam); tip=(900,560); l=1
    for i in range(3):
        k=li(s+.05+i*.62,s+.58+i*.62,t)
        if k>0: q=scrib(900,540+i*190,760-90*(i%2),26,i+3); p,tip=part(q,k); f=pw(f,[p],cam,7)
    return vig(put_hand(f,cam,tip,lift=.6 if t<s+.05 else 0),.38)
def d5(t,a,b):
    s=S['d5']; cam=fit('desk',(PX,PY,1450-120*li(a,b,t))); k=li(s+.0,s+1.75,t); q,tip=partm(ic('apple',PX-40,PY+10,270,1),k); f=pw(desk(cam),q,cam,11) if k>0 else desk(cam)
    if k>=.98: f=glow(f,ic('apple',PX-40,PY+10,270,1),cam,10,.5*ss(s+1.75,s+2.1,t))
    return vig(put_hand(f,cam,tip if k>0 else (PX-40,PY-80),lift=(.5 if k<=0 else 0)+1.6*ss(s+1.75,s+2.2,t)),.38)
def d7(t,a,b):
    s=S['d7']; f=K('recall',(.5,.5,.955),(.5,.5,.93))(t,a,b)
    for i in range(3): q=scrib(1050,250+i*250,560,20,i+9); f=glow(f,[q],SC,5,.42*(1-ss(s+.1,s+1.0,t)),col=(90,80,70),core=(170,170,175),blur=5)
    for i,(n,x,y,z) in enumerate((('apple',1080,300,120),('home',1420,230,120),('tree',1230,640,140),('sun',1650,560,125),('two',1480,860,110))): g=ss(s+.55+i*.24,s+1.0+i*.24,t); f=glow(f,ic(n,x,y+10*math.sin(t*1.5+i),z,i),SC,8,.95*g,blur=12) if g>0 else f
    return f
def d8(t,a,b):
    cam=fit('desk',(PX-120,PY-40,1250-100*li(a,b,t))); k=li(a+.1,b,t); q,tip=partm(ic('tree',PX-160,PY-20,280,2),k); return vig(put_hand(pw(desk(cam),q,cam,11),cam,tip),.38)
def d9(t,a,b):
    s=S['d9']; f=np.full((H,W,3),18,np.float32); u=li(a,b,t)
    for i,(n,c,o) in enumerate((('pen',(1500,800,2100),.0),('eye',(1690,640,1560),.66),('recall',(560,768,2400),1.26))):
        g=ss(s+o-.1,s+o+.22,t)
        if g<=0: continue
        v=view(n,fit(n,(c[0],c[1],c[2]-80*u))); d=int((1-g)*140); x=i*W//3; p=v[:,W//3:W//3+W//3]*(1.0-.0*g); q=np.roll(p,d,0); f[:,x:x+W//3]=f[:,x:x+W//3]*(1-g)+q*g
        if i<2: f[:,x+W//3-6:x+W//3+6]=14
        if i==2: f=glow(f,ic('tree',x+470,330,95,2),SC,7,.95*ss(s+1.5,s+1.9,t))
    return vig(f,.25)
def d11(t,a,b):
    s=S['d11']; k=ss(s+.35,s+1.9,t); p,tip=part(LNP,k); cam=fit('desk',(1300+300*k,PY,1250)); f=paper(desk(cam),[*SQ]+([p] if k>0 else []),cam); f=glow(f,[p],cam,8,.5) if k>0 else f; return vig(put_hand(f,cam,tip,lift=.7*(1-ss(a,s+.35,t))),.38)
def d14(t,a,b):
    s=S['d14']; cam=fit('desk',(PX,PY,2250-230*li(a,b,t))); f=desk(cam); e=S['d15']
    for i in range(9): g=1-ss(e-1.1+((i*5)%9)*.13,e-.3+((i*5)%9)*.13,t); f=pw(f,[scrib(760+20*(i%2),300+i*120,1180-160*((i*3)%4),20,i+20)],cam,6,.9*g+.05)
    return vig(f,.42)
def d17(t,a,b): s=S['d17']; cam=fit('sand',(1420,775,2350-160*li(a,b,t))); f=splan(t,cam,[]); g=ss(s+.9,s+1.02,t); f=f*(1-g)+splan(t,cam)*g; return f+(255-f)*.55*math.exp(-max(0,t-s-.95)*5)*(t>s+.95)
def d18(t,a,b):
    s=S['d18']; e=S['d19']; k=.0+3.0*li(s+.7,s+3.0,t)+.72*ss(s+3.0,e+.3,t)+.28*ss(e+1.35,e+1.75,t); g=[part(SQ[i],min(1,max(0,k-i)))[0] for i in range(4) if k>i]; tip=g[-1][-1] if g else SQ[0][0]; cam=fit('sand',(1230,CY,1900-560*ss(s,e+1.2,t))); f=splan(t,cam,g); return tipglow(f,tip,cam,120+20*math.sin(t*9)*(t>e),.7)
def d21(t,a,b):
    s=S['d21']; cam=fit('sand',(1400-90*li(a,b,t),CY,2150-560*li(a,b,t))); st=[(SQ,.1,.0)]+[([INS],1.1,.6),([OUT],2.2,.7)]+[([TK[i]],3.25+i*.42,.22) for i in range(4)]; f=splan(t,cam,[],dim=.9)
    for g,o,d in st:
        k=1 if d==0 else ss(s+o,s+o+d,t)
        if t<s+o: continue
        q=[part(x,k)[0] for x in g]; f=sand(f,q,cam); u=t-(s+o+d); f=glow(f,q,cam,13,1-.8*ss(0,.8,u)); f=tipglow(f,q[-1][-1],cam,110,.7*(1-ss(0,.5,u)))
    return f
GQ=[pl((760,340),(1360,336)),pl((1360,336),(1364,936)),pl((1364,936),(757,940)),pl((757,940),(760,340))]; GL=wob((1060,638),(2480,630),n=40,a=5,seed=95)
def glassy(t,a,b):
    s=S['d22']; e=S['d23']; u=li(a,b,t); cam=fit('glass',(1420,745,2660-330*soft(u))); f=view('glass',cam)*(1+.10*u); fog=.16; f=f*(1-fog)+C(236,226,214)*fog; k=li(e-.55,e+.55,t); q,_=partm(GQ,k); k2=li(e+.6,e+1.3,t); q=q+([part(GL,k2)[0]] if k2>0 else [])
    if k>0:
        m=cv2.GaussianBlur(stroke(q,cam,26),(0,0),2.2)[...,None]; clear=view('glass',cam)*.72; f=f*(1-m*.9)+clear*m*.9; rim=np.clip(cv2.GaussianBlur(stroke(q,cam,36),(0,0),3)[...,None]-m,0,1); f=f+(255-f)*rim*.55; f=glow(f,q,cam,6,.35+.45*ss(S['d24']+.8,S['d24']+1.6,t))
    return vig(f,.24)
def d26(t,a,b):
    s=S['d26']; cam=fit('sand',(1420,775,1750+700*soft(li(a,b,t)))); f=night(splan(t,cam),1); return glow(f,[*SQ,LN,*TK],cam,8,.20+.45*ss(s+1.4,s+3.2,t))
# ================= chapter 8: your sheet =================
def e3(t,a,b): return c1.square_w(2.50+2.5*li(S['e3']-.05,S['e3']+2.25,t)) if t<S['e3']+1.05 else sqc(t)
def sqc(t):
    u=2.50+2.5*li(S['e3']-.05,S['e3']+2.25,t); s,tip,l=c1.draw_sq(u); cam=fit('desk',(tip[0]*.5+CX*.5+60,tip[1]*.5+CY*.5,1450)); return vig(put_hand(paper(desk(cam),s,cam),cam,tip,l+.8*ss(4.9,5.0,u)),.4)
INP=wob((CX,CY),(CX+215,CY-2),n=16,a=1.6,seed=97)
def e4(t,a,b):
    s=S['e4']; e=S['e5']; k=ss(s+.55,s+1.55,t); p,tip=part(INP,k); cam=fit('desk',(CX+110,CY,1500-460*soft(li(a,b,t)))); f=paper(desk(cam),[*SQ]+([p] if k>0 else []),cam); g=ss(e+.1,e+.6,t); f=tipglow(f,INP[-1],cam,90+16*math.sin(t*3.4),.8*g) if g>0 else f; f=glow(f,SQ,cam,9,.55*ss(e+1.6,e+2.2,t)); return vig(put_hand(f,cam,tip,lift=.7*(1-ss(a,s+.5,t))+2.4*ss(s+1.6,s+2.2,t),al=1-ss(e-.1,e+.4,t)),.38)
ST=wob((CX+118,CY-175),(CX+108,CY-20),n=10,a=1.4,seed=98); SG=scrib(CX+140,CY-150,135,11,31)
def yours(cam,icons=(),al=1,sg=1,ln=1):
    f=paper(desk(cam),[*SQ,INP]+([ST] if sg else [])+([OUTP] if ln else []),cam); f=pw(f,[SG],cam,4.5,.9*sg)
    for n,x,y,k in icons: f=pw(f,partm(ic(n,x,y,80,4),k)[0],cam,7,al) if k>0 else f
    return f
def e6(t,a,b):
    s=S['e6']; k=ss(s+1.15,s+1.6,t); p,tip=part(ST,k); cam=fit('desk',(CX+120,CY-20,1300-160*li(a,b,t))); f=paper(desk(cam),[*SQ,INP]+([p] if k>0 else []),cam); return vig(put_hand(f,cam,tip,lift=1.1*(1-ss(s+.5,s+1.1,t))+1.1*ss(s+1.7,s+2.2,t)),.38)
def e8(t,a,b):
    s=S['e8']; k=li(s+.1,s+1.35,t); p,tip=part(SG,k); cam=fit('desk',(CX+170,CY-70,900-60*li(a,b,t))); f=paper(desk(cam),[*SQ,INP,ST],cam); f=pw(f,[p],cam,4.5) if k>0 else f; return vig(put_hand(f,cam,tip,lift=.5*(1-ss(a,s+.1,t))+1.2*ss(s+1.4,s+1.8,t),sc=.6),.38)
TH=(('phone',1680,560),('home',1900,560),('two',2115,565))
def e9(t,a,b):
    s=S['e9']; e=S['e10']; cam=fit('desk',(CX+170+520*ss(s-.1,s+1.3,t),CY-60,1150+420*ss(s-.1,s+1.3,t))); k=[li(e+.35+i*1.15,e+1.25+i*1.15,t) for i in range(3)]; f=yours(cam,[(n,x,y,k[i]) for i,(n,x,y) in enumerate(TH)],ln=0); u=ss(s+.2,s+1.3,t); f=paper(f,[part(OUTP,u)[0]],cam) if u>0 else f; j=max([i for i in range(3) if k[i]>0],default=None); tip=partm(ic(*TH[j],80,4),k[j])[1] if j is not None else (1680,480); busy=j is not None and k[j]<1; return vig(put_hand(f,cam,tip,lift=0 if busy else 1.0,al=ss(e-.4,e,t)),.37)
def ring(f,cam,x,y,al,r=125): return glow(f,[arc(x,y,r,r,0,360,50).astype(np.float32)],cam,8,al)
def e11(t,a,b):
    s=S['e11']; e=S['e12']; cam=fit('desk',(1800+100*ss(e-.2,e+.6,t),CY-120,1350-480*ss(e-.2,e+.8,t))); f=yours(cam,[(n,x,y,1) for n,x,y in TH]); j=0 if t<s+.35 else 2 if t<s+.75 else 1; f=ring(f,cam,TH[j][1],TH[j][2],.9*ss(s-.1,s+.1,t)); g=ss(e,e+.4,t); f=f*(1-.0*g); return vig(f,.37+.2*g)
HIN=(CX+20,CY+165)
def e14(t,a,b):
    s=S['e14']; u=ss(s+.35,s+1.5,t); cam=fit('desk',(1900-560*ss(s+.2,s+1.6,t),CY-40,1250+250*math.sin(math.pi*li(a,b,t)))); f=yours(cam,[(n,x,y,1) for n,x,y in TH]); x=1900+(HIN[0]-1900)*u; y=560+(HIN[1]-560)*u-170*math.sin(math.pi*u); f=glow(f,ic('home',x,y,80-14*u,4),cam,8,.95*ss(a,a+.4,t)); return vig(tipglow(f,(x,y),cam,130,.35),.37)
STR=[wob((1800,650),(2000,470),n=12,a=4,seed=99),wob((1805,480),(1998,645),n=12,a=4,seed=100)]
def e15(t,a,b):
    s=S['e15']; k1=li(s+.15,s+.85,t); k2=li(s+1.75,s+3.1,t); v=ss(s+.95,s+1.7,t); cam=fit('desk',(1880-640*v,CY-130+200*v,1050)); f=yours(cam,[(n,x,y,1) for n,x,y in TH]); q,tip=partm(STR,k1); f=pw(f,q if k1>0 else [],cam,11,1,(40,44,190)); h=ic('home',*HIN,66,4); q2,tip2=partm(h,k2); f=pw(f,q2 if k2>0 else [],cam,7); T1=np.array(tip,np.float32); T2=np.array(h[0][0]); tp=T1 if v<=0 else (T1*(1-v)+T2*v if k2<=0 else tip2); return vig(put_hand(f,cam,tp,lift=(.6 if k1<=0 else 0)+1.1*math.sin(math.pi*v)+1.1*ss(s+3.15,s+3.5,t)),.37)
def e16(t,a,b):
    s=S['e16']; e=S['e18']; z=ss(e-.2,e+.8,t); cam=fit('desk',(CX+40,CY+150,1000-330*z)); f=yours(cam,[(n,x,y,1) for n,x,y in TH]); f=pw(f,STR,cam,11,1,(40,44,190)); f=pw(f,ic('home',*HIN,66,4),cam,7); k=li(s+.65,s+1.7,t); x=HIN[0]+175; f=pnum(f,cam,'12.03',74,x,HIN[1]+18,k,1,(40,44,190)); w=nmask('12.03',74).shape[1]; f=tipglow(f,(x,HIN[1]+18),cam,170,.42*z) if z>0 else f; return vig(put_hand(f,cam,wr(k,x-w/2,x+w/2,HIN[1]+18),lift=.8*(1-ss(s+.2,s+.6,t))+1.6*ss(s+1.75,s+2.2,t),al=1-ss(e-.3,e,t),sc=.6),.38)
def years(t,a,b):
    s=S['f3']; n=4; u=li(s-.1,s+2.0,t)*n; i=min(int(u),n-1); r=u-i; cam=fit('seasons',(620+1500*soft(min(1,r)),640,1500)); f=vig(view('seasons',cam),.2); return gnum(f,str(i+1),330,W*.5,H*.30,.95)
def f6(t,a,b):
    s=S['f6']; u=ss(s+1.2,s+2.7,t); cam=fit('desk',(1330+330*u,CY-60,1500)); f=paper(desk(cam),[*SQ,LNP],cam); x=CX+(1900-CX)*u; y=CY-160+(560-CY+160)*u-160*math.sin(math.pi*u)+8*math.sin(t*2); f=pw(f,ic('sorry',x,y,100,4),cam,7); f=glow(f,ic('sorry',x,y,100,4),cam,8,.6); return vig(tipglow(f,(x,y),cam,150,.3),.37)
# ================= chapter 9: finale =================
def g1b(t,a,b):
    s=S['g1']+2.7; cam=fit('sand',(1450,775,1900+350*li(a,b,t))); g=[]
    for q,o,d in ((SQ,0,.7),([LN],.6,.7),(TK,1.15,.35)):
        k=ss(s+o,s+o+d,t); g+=[part(x,k)[0] for x in q] if k>0 else []
    f=splan(t,cam,g); return glow(f,g,cam,10,.6*(1-ss(s+1.6,s+2.4,t))) if g else f
def g3(t,a,b):
    s=S['g3']; cam=fit('sand',(1376,768,2100+600*soft(li(a,b,t)))); L=layout(6,5,.30)
    def fn(i,x,y,z): q,l,k=mini(i,x,y,z); g=1-ss(0,.35,t-(s-.1+.06*((i*13)%30))); return [q,l,*k],[(q,.85*g)] if g>.03 else [],[]
    return many(t,cam,L,fn,11,1,lambda f:night(f,1))
def g4(t,a,b):
    s=S['g4']; u=ss(s+.1,s+1.15,t); cam=fit('desk',(1420,775,2350-250*li(a,b,t))); cs=fit('sand',cam); p=vig(paper(desk(cam),[*SQ,LNP,*TK],cam),.38)
    if u>=1: return p
    q=glow(night(splan(t,cs),1),[*SQ,LN,*TK],cs,8,.45); g=grain((1376,768,1500))*.5+.5; d=np.hypot((xx-W*.42)/W,(yy-H*.5)/H); m=np.clip((u*1.9-d*1.2-.10-g*.10)/.16,0,1)[...,None]; return q*(1-m)+p*m
def g5(t,a,b):
    s=S['g6']; cam=fit('desk',(1330,PY,1900-420*li(a,b,t))); f=paper(desk(cam)*(1+.06*ss(a,b,t)),[*SQ,LNP,*TK],cam); return vig(put_hand(glow(f,SQ,cam,9,.5*ss(s-.2,s+.5,t)),cam,(1560,980),lift=1.8-.5*ss(s,s+.6,t),al=ss(s-.3,s+.3,t)),.36)
def g7(t,a,b):
    s=S['g7']; cam=fit('desk',(PX+120*ss(s+1.6,s+3,t),PY,2560-560*ss(a,b,t))); f=filled(cells(desk(cam)*1.05,cam,80,52),cam,1560); u=ss(s+.9,s+2.0,t); q=(np.array([[GX+30*CE,GY],[GX+80*CE,GY],[GX+80*CE,GY+52*CE],[GX+30*CE,GY+52*CE]],np.float32)@mat(cam)[:,:2].T+mat(cam)[:,2]); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(q).astype(np.int32)],255); m=cv2.GaussianBlur(m,(0,0),7).astype(np.float32)[...,None]/255*u; f=f*(1+.10*m)+C(20,58,74)*m*.55; return vig(put_hand(f,cam,(GX+30.5*CE+30+14*math.sin(t*2),GY+27*CE),lift=2.2-1.6*ss(s+1.6,s+2.7,t),al=ss(s+1.2,s+1.8,t)),.34)
def bub(f,x,y,z,k,al=1):
    if k<=0: return f
    k=min(1.08,k); q=ic('bubble',x,y,z*k,1); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(q[0]).astype(np.int32)],255,cv2.LINE_AA); s=cv2.GaussianBlur(m,(0,0),22).astype(np.float32)[...,None]/255*.45*al; f=f*(1-s)+C(20,20,30)*s; m=m.astype(np.float32)[...,None]/255*al; f=f*(1-m)+C(238,246,250)*m; j=ic('into',x-6*k,y-.1*z*k,z*.42*k,2); r=stroke(j,SC,max(3,z*.06))[...,None]*al; return f*(1-r)+C(60,120,235)*r
def g11(f,t,a,b): s=S['g11']; u=t-(s-.05); return bub(f,W*.24,H*.40,255,ss(0,.22,u)*(1+.08*math.sin(min(u,.5)*12)*(u<.5)))
def g13(t,a,b):
    s=S['g12']; e=S['g13']; f=view('typing',fit('typing',(1376,768,2600)))*.42; f=cv2.GaussianBlur(f,(0,0),14); r=np.random.default_rng(5)
    for i in range(16): x,y,z=r.uniform(.06,.94)*W,r.uniform(.12,.95)*H,r.uniform(48,92); f=bub(f,x,y-34*(t-a),z,ss(0,.25,t-(s+.2+i*.10)),.5)
    return vig(bub(f,W*.5,H*.47,300+40*ss(e,e+.8,t),ss(-.05,.25,t-(e-.15))),.3)
def g14(t,a,b):
    s=S['g14']; cam=fit('sand',(1376,768,1700+1020*soft(li(a,b,t)))); L=layout(8,6,.235)
    def fn(i,x,y,z):
        u=ss(0,.45,t-(s+1.05+.055*((i*17)%48))); h=2.0-1.12*u; q,l,k=mini(i,x,y,z,h); o=[(pl((x+A*z,y),(x+A*z*h,y)),.95)] if h>1.03 else []; return [q,l,*k],[(q,.95*u),(l,.9*u)] if u>0 else [],o
    return many(t,cam,L,fn,9,.86-.16*ss(a,b,t))
def plot3(t,a,b): return R2.plot(t)
s_=lambda k,d=0: S[k]+d
SH=[(plot3,0,0),(a1,168.85,1.15),(K('storm',(.5,.5,.94),(.5,.55,.70)),s_('a2',-.15),.35),(K('ill',(.55,.5,.93),(.64,.46,.72)),s_('a3',-.12),.25),(K('quarrel',(.5,.5,.93),(.5,.48,.80)),s_('a4',-.12),.25),(K('job',(.5,.5,.94),(.5,.45,.76)),s_('a5',-.12),.25),(K('night',(.5,.5,.94),(.60,.55,.74)),s_('a6',-.12),.25),
(P('nur',(.55,.5,.97),(.62,.55,.72)),s_('a7',-.3),.5),(a8,s_('a8',-.15),.4),(a9,s_('a9',-.2),.45),(a10,s_('a10',-.12),.35),(two_sides('richpoor',(.27,.48,.52),(.77,.5,.52),S['a11']+.93),s_('a11',-.12),.3),(two_sides('childold',(.20,.57,.42),(.80,.47,.46),S['a12']+.86),s_('a12',-.12),.3),
(K('car',(.52,.55,.92),(.62,.60,.72)),s_('a13',-.2),.4),(K('son',(.5,.5,.93),(.42,.56,.76)),s_('a13',2.80),.2),(K('order',(.55,.5,.9),(.64,.42,.66)),s_('a13',3.72),.2),(a14,s_('a14',-.12),.3),(K('why',(.5,.5,.94),(.56,.46,.78)),s_('a15',-.12),.35),(K('why',(.64,.36,.50),(.64,.34,.40),off=1.4),s_('a16',-.08),.25),
(a17,s_('a17',-.25),.5),(a18,s_('a18',-.12),.3),(a19,s_('a19',-.12),.25),(a20,s_('a20',-.2),.4),(a21,s_('a21',-.1),.25),(a23,s_('a22',-.2),.35),(K('bridge',(.40,.5,.80),(.52,.56,.76)),s_('a24',-.25),.5),(P('bridge',(.62,.42,.66),(.70,.38,.56)),s_('a25',-.15),.4),
(K('hard',(.5,.5,.94),(.62,.56,.76)),s_('a26',-.3),.55),(K('hard',(.66,.58,.56),(.68,.58,.42),off=.8,fx=closing),s_('a27',-.15),.35),(a28,s_('a28',-.2),.45),(K('forward',(.5,.5,.94),(.51,.42,.80)),s_('a29',-.2),.45),(a30,s_('a30',-.25),.45),(a31,s_('a31',-.12),.35),(a32,s_('a32',-.15),.35),(a33,s_('a33',-.1),.25),
(b1,s_('b1',-.35),.6),(b2,s_('b2',-.12),.3),(K('hope',(.5,.5,.95),(.50,.56,.80)),s_('b3',-.25),.5),(b4,s_('b4',-.2),.4),(P('lang',(.52,.5,.96),(.46,.55,.72)),s_('b5',-.15),.35),(K('brother',(.5,.5,.93),(.48,.38,.70)),s_('b6',-.12),.3),(K('mother',(.5,.5,.94),(.62,.44,.72)),s_('b6',1.33),.3),(K('live',(.5,.5,.93),(.44,.46,.72)),s_('b7',-.12),.3),
(b8,s_('b8',-.25),.5),(b10,s_('b10',-.25),.5),(K('stars',(.5,.5,.95),(.52,.42,.80)),s_('b11',-.2),.45),(b12,s_('b12',-.2),.45),(K('builder',(.5,.5,.95),(.54,.52,.78)),s_('b13',-.25),.45),(K('oldtree',(.5,.5,.95),(.52,.54,.78)),s_('b14',-.18),.4),(b15,s_('b15',-.2),.45),(P('man',(.62,.45,.60),(.64,.38,.46),.4),s_('b16',-.25),.45),(b17,s_('b17',-.15),.4),
(P('nur',(.45,.5,.97),(.36,.52,.80)),s_('b18',-.3),.5),(b19,s_('b19',-.15),.45),(b21,s_('b21',-.15),.3),(b22,s_('b22',-.15),.35),(K('walk',(.5,.36,.62),(.5,.32,.50)),s_('b23',-.25),.45),(K('walk',(.5,.72,.50),(.5,.80,.36),off=.5),s_('b24',-.1),.25),(K('stumble',(.5,.5,.92),(.55,.56,.80),rate=1.0),s_('b25',-.1),.12),
(K('cliff',(.5,.5,.95),(.46,.56,.76)),s_('c1',-.45),.8),(K('psych',(.5,.5,.95),(.5,.5,.88),num_=('1994',170,.27,.13,.75)),s_('c2',-.2),.4),(K('psych',(.62,.55,.66),(.60,.60,.58),off=1.2),s_('c3',-.12),.3),(K('students',(.5,.5,.95),(.5,.60,.72)),s_('c3',1.75),.35),(P('students',(.30,.66,.60),(.62,.68,.60),num_=('37',300,.80,.26,.25)),s_('c4',-.12),.35),(K('ask',(.5,.5,.95),(.52,.45,.82)),s_('c5',-.2),.4),(P('ask',(.72,.40,.52),(.72,.38,.42)),s_('c6',-.12),.3),
(c7,s_('c7',-.12),.35),(c8,s_('c8',-.12),.25),(P('lab',(.40,.60,.62),(.38,.62,.40)),s_('c9',-.25),.45),(P('ask',(.32,.42,.56),(.32,.44,.46)),s_('c10',-.12),.35),(K('bad',(.5,.5,.95),(.42,.46,.74)),s_('c11',-.15),.3),(c12,s_('c12',-.15),.35),(K('latenight',(.44,.5,.84),(.46,.46,.70)),s_('c13',-.25),.4),(c14,s_('c14',-.15),.35),
(K('calendar',(.5,.5,.95),(.46,.46,.80)),s_('c15',-.25),.45),(K('late',(.5,.5,.95),(.56,.48,.84)),s_('c16',-.15),.3),(K('late2',(.5,.5,.95),(.44,.46,.80)),s_('c17',-.12),.3),(c18,s_('c18',-.2),.4),(c19,s_('c19',-.12),.35),(K('repair',(.5,.5,.95),(.42,.48,.78)),s_('c21',-.25),.45),(P('book',(.5,.5,.97),(.48,.55,.80)),s_('c22',-.15),.35),(P('book',(.50,.68,.62),(.51,.74,.40),num_=('20',260,.78,.30,2.0)),s_('c23',-.12),.35),
(c24,s_('c24',-.2),.45),(K('ill',(.62,.46,.80),fx=fade_white),s_('c25',-.12),.3),(K('car',(.62,.56,.78),fx=fade_white),s_('c25',1.42),.25),(K('night',(.60,.52,.80),fx=fade_white),s_('c25',2.78),.25),(c26,s_('c26',-.15),.35),(c27,s_('c27',-.25),.45),(P('within',(.5,.55,.95),(.5,.58,.78)),s_('c28',-.2),.4),(P('students',(.72,.66,.62),(.66,.68,.54)),s_('c28',1.98),.3),(P('lab',(.37,.62,.46),(.36,.62,.36)),s_('c29',-.2),.4),(c30,s_('c30',-.15),.35),
(K('man',(.56,.47,.93),(.58,.45,.80),off=.2),s_('d1',-.4),.7),(d2,s_('d2',-.2),.45),(K('uni',(.5,.5,.95),(.52,.52,.80),num_=('2016',210,.24,.24,.55)),s_('d3',-.2),.4),(P('uni',(.68,.66,.62),(.70,.68,.46)),s_('d3',3.55),.35),(d4,s_('d4',-.15),.35),(d5,s_('d5',-.15),.3),(K('memory',(.5,.5,.95),(.36,.46,.76)),s_('d6',-.2),.4),(d7,s_('d7',-.15),.4),(d8,s_('d8',-.2),.4),(d9,s_('d9',-.1),.2),
(K('ear',(.5,.5,.95),(.46,.42,.74)),s_('d10',-.2),.35),(d11,s_('d11',-.15),.35),(P('pov',(.5,.5,.96),(.5,.52,.80),.3),s_('d12',-.2),.4),(P('night',(.80,.25,.46),(.86,.17,.28)),s_('d13',-.12),.35),(d14,s_('d14',-.2),.4),(K('pen',(.5,.5,.93),(.5,.5,.86)),s_('d16',-.2),.4),(d17,s_('d17',-.15),.4),(d18,s_('d18',-.2),.4),(K('sit',(.5,.56,.86),(.5,.6,.72)),s_('d20',-.25),.45),(d21,s_('d21',-.2),.45),(glassy,s_('d22',-.25),.6),
(P('medempty',(.5,.52,.97),(.5,.55,.84)),s_('d25',-.3),.6),(d26,s_('d26',-.2),.6),(K('dawn',(.56,.45,.93),(.57,.44,.80),off=.1),s_('e1',-.9),1.0),(K('pen',(.5,.5,.93),(.5,.5,.88),rate=1.05),s_('e2',-.2),.45),(e3,s_('e3',-.2),.35),(e4,s_('e4',-.2),.35),(e6,s_('e6',-.2),.4),(K('storm',(.5,.5,.90),(.5,.62,.62)),s_('e7',-.12),.35),(e8,s_('e8',-.15),.35),(e9,s_('e9',-.15),.4),(e11,s_('e11',-.2),.4),
(P('chair',(.5,.5,.97),(.62,.55,.66)),s_('e13',-.2),.5),(e14,s_('e14',-.25),.45),(e15,s_('e15',-.12),.35),(e16,s_('e16',-.2),.35),(K('fog',(.46,.5,.92),(.45,.5,.84),v=.1),s_('e17',-.12),.3),(e16,s_('e18',-.12),.3),
(K('call',(.5,.5,.95),(.52,.46,.76)),s_('f1',-.25),.45),(P('call',(.50,.52,.46),(.50,.56,.34),num_=('4',330,.17,.34,.75)),s_('f2',-.12),.3),(years,s_('f3',-.12),.3),(K('sorry',(.5,.5,.95),(.50,.42,.70)),s_('f4',-.25),.45),(K('feather',(.5,.5,.95),(.52,.40,.76)),s_('f5',-.2),.4),(f6,s_('f6',-.15),.4),(K('mirror',(.5,.5,.95),(.40,.44,.74)),s_('f7',-.2),.45),(K('sleep',(.42,.5,.80),(.56,.5,.78)),s_('f8',-.2),.4),(K('doctor',(.5,.5,.95),(.42,.46,.78)),s_('f9',-.18),.4),(K('walkkid',(.5,.5,.95),(.46,.54,.76)),s_('f10',-.18),.4),(K('teen',(.5,.5,.95),(.46,.46,.62)),s_('f11',-.2),.5),
(P('med',(.5,.5,.97),(.5,.54,.76)),s_('g1',-.6),1.0),(g1b,s_('g1',2.6),.45),(K('medempty',(.5,.5,.95),(.5,.54,.84)),s_('g2',-.25),.55),(g3,s_('g3',-.2),.45),(g4,s_('g4',-.2),.35),(g5,s_('g5',-.2),.35),(g7,s_('g7',-.2),.4),(K('calling',(.5,.5,.95),(.60,.42,.74)),s_('g8',-.25),.45),(K('calling',(.66,.40,.52),(.66,.36,.44),off=1.2),s_('g9',-.12),.3),(K('typing',(.5,.5,.95),(.50,.48,.80)),s_('g10',-.2),.4),(K('typing',(.52,.48,.80),(.52,.48,.78),off=1.6,fx=g11),s_('g11',-.12),.25),(g13,s_('g12',-.15),.35),(g14,s_('g14',-.2),.45),
(K('sunrise',(.5,.5,.95),(.5,.46,.76)),s_('g15',-.3),.6),(K('ship',(.5,.5,.93),(.52,.50,.76)),s_('g16',-.25),.6),(K('hole',(.5,.5,.93),(.58,.50,.78)),s_('g17',-.12),.2)]
ST_=[x[1] for x in SH]; assert ST_==sorted(ST_),[ST_[i] for i in range(1,len(ST_)) if ST_[i]<ST_[i-1]]
THR={i for i,x in enumerate(SH) if any(abs(x[1]-S[k]-d)<1e-6 for k,d in (('a7',-.3),('b18',-.3),('d2',-.2),('d3',-.2),('g1',-.6)))}; assert len(THR)==5
def shot(i,t): fn,a,_=SH[i]; b=SH[i+1][1] if i+1<len(SH) else T; return fn(t,a,b)
def frame(t):
    i=[k for k,x in enumerate(SH) if t>=x[1]-1e-6][-1]; f=shot(i,t); a,x=SH[i][1:]
    if x and t<a+x: u=ss(a,a+x,t); f=R2.through(shot(i-1,t),f,li(a,a+x,t)) if i in THR else shot(i-1,t)*(1-u)+f*u
    return np.clip(f*(1-ss(T-1.5,T-.15,t)),0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='--stills':
        for s in sys.argv[2:]: cv2.imwrite(f'{R}/build/c4_{float(s):06.2f}.jpg',frame(float(s)),[1,88])
        sys.exit()
    if sys.argv[1]=='--mid':
        a,b=float(sys.argv[2]),float(sys.argv[3])
        for i,(fn,s,x) in enumerate(SH):
            e=SH[i+1][1] if i+1<len(SH) else T; t=s+(e-s)*float(sys.argv[4])
            if a<=t<b: cv2.imwrite(f'{R}/build/c4_{t:06.2f}.jpg',cv2.resize(frame(t),(480,270),interpolation=cv2.INTER_AREA),[1,88])
        sys.exit()
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (F0,FR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[1]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
