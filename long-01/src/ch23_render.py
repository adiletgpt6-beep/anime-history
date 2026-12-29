"""Long film 1, chapters 2-3, drawn from film second 40 (end of chapter 1) to the end. usage: ch23_render.py OUT.mp4 [first last] (film frames) | --stills t...
Phrase times come from ch23_times.S, so every language uses the same picture. Only numbers and drawings on screen."""
import sys,os,math,subprocess,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ch1_render import *
import ch1_render as c1
from ch23_times import S,T
FR=round(T*FPS); F0=960
def sat(f,k):
    g=f.mean(2,keepdims=True); return g+(f-g)*k
def scr(p,cam): M=mat(cam); return np.array(p,np.float32)@M[:,:2].T+M[:,2]
def zoom(f,z,dx=0,dy=0): return cv2.warpAffine(f,np.float32([[z,0,W/2*(1-z)+dx],[0,z,H/2*(1-z)+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def pan(n,a,b,t0,t1,t,v=.22):
    u=li(t0,t1,t); u=u*.75+.25*ss(0,1,u); return vig(view(n,fit(n,tuple(x+(y-x)*u for x,y in zip(a,b)))),v)
def mov(n,t0,t1,t,a=(.5,.5,.95),b=None,off=.05,rate=1,v=.2):
    b=b or (a[0],a[1],a[2]-.04); u=li(t0,t1,t); return vig(clip(n,off+(t-t0)*rate,tuple(x+(y-x)*u for x,y in zip(a,b))),v)
# numbers written on the sheet with a pencil / shining in the air
_n={}
def nmask(s,size):
    if (s,size) not in _n:
        fo=ImageFont.truetype(R+'/../shorts/suffa-01/fonts/NotoSans-Bold.ttf',size); w=int(fo.getlength(s))+40; m=Image.new('L',(w,int(size*1.4)),0); ImageDraw.Draw(m).text((20,0),s,font=fo,fill=255); a=np.asarray(m,np.float32)/255; ys=np.where(a.max(1)>.5)[0]; _n[s,size]=a[max(0,ys[0]-10):ys[-1]+10]
    return _n[s,size]
def pnum(f,cam,s,size,x,y,k=1,al=1,col=(46,44,50),anchor=.5):
    """a number on the paper (picture coordinates), k = how much is already written"""
    if k<=0 or al<=0: return f
    q=nmask(s,size); h,w=q.shape; M=mat(cam); z=M[0,0]; m=cv2.warpAffine(q,np.float32([[z,0,(x-w*anchor)*z+M[0,2]],[0,z,(y-h/2)*z+M[1,2]]]),(W,H),flags=cv2.INTER_AREA if z<1 else cv2.INTER_LINEAR)
    if k<1: e=((x-w*anchor)+w*k*1.04)*z+M[0,2]; m=m*np.clip((e-xx)/18,0,1)
    m=np.clip(m*(.86+.16*grain(cam)),0,1)[...,None]*al; return f*(1-m*.9)+C(*col)*m*.9
def gnum(f,s,size,x,y,al): return num(f,s,size,x,y,al)
# ================= chapter 2: the drawing =================
MD=(1376,768,2690)
def town(t): return pan('town',(1376,768,2720),(1330,740,1950),42.9,47.6,t,.25)
def heat(t):
    a,b=S['heat']-.1,S['shade']; cam=fit('heat',(1376+20*li(a,b,t),700,2600-170*li(a,b,t))); f=view('heat',cam); ph=t*9; mx=(xx+3.2*np.sin(yy/23+ph)*np.clip((yy-H*.25)/H,0,1)*2).astype(np.float32); f=cv2.remap(f,mx,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); q=scr((1600,310),cam); return vig(spot(f,q[0],q[1],420+40*math.sin(t*5),.34,(170,225,255)),.2)
def shade(t): return pan('shade',(1376,620,2350),(1376,860,2350),S['shade']-.1,S['sit'],t,.25)*(1+.02*math.sin(t*3))
def sit(t): return mov('sit',S['sit']-.1,S['topic']-.2,t,(.5,.55,.95),(.5,.6,.86))
def topic(t): return mov('silent',S['topic']-.2,S['howlong']-.15,t,(.45,.5,.95),(.42,.46,.80),rate=.93)
def howlong(t): return pan('hands',(1376,768,2650),(1330,800,2150),S['howlong']-.15,S['manage'],t)
def manage(t): return mov('seed',S['manage']-.1,S['lose'],t,(.5,.5,.95),(.5,.56,.86),off=.1)
def lose(t): return mov('lose',S['lose']-.1,S['speech'],t,(.5,.45,.93),(.5,.45,.88),rate=1.25)
def speech(t): return pan('med',(1376,760,2720),(1400,820,2250),S['speech']-.35,S['draw']+.4,t)
NX,NY=871,1112
def draw(t):
    """the light touches the sand and a line begins; nothing but light is shown"""
    a,b=S['draw']-.15,S['square']+.2; u=ss(a,b,t); cam=fit('nur',(1376-190*u,768+330*u,2700-1250*u)); f=view('nur',cam); k=ss(S['draw']+.65,S['square']+.1,t)
    if k>0: p=part(wob((NX+10,NY+4),(NX+640,NY+46),n=30,a=2,seed=31),k)[0]; f=sand(f,[p],cam,.85); f=glow(f,[p],cam,10,.8); q=scr(p[-1],cam); f=spot(f,q[0],q[1],80,.6,(120,205,255))
    return vig(f,.2)
def tipglow(f,p,cam,r=95,a=.55): q=scr(p,cam); return spot(f,q[0],q[1],r,a,(120,205,255))
def sqk(t):
    a=S['square']-.05; b=S['even']+.45; d=(b-a)/4; return [ss(a+i*d,a+(i+1)*d,t) for i in range(4)]
def sqsegs(t):
    k=sqk(t); g=[part(SQ[i],k[i])[0] for i in range(4) if k[i]>0]; return g,(g[-1][-1] if g else SQ[0][0])
def square(t):
    g,tip=sqsegs(t); q=np.mean([sqsegs(t+d)[1] for d in np.linspace(-.45,.45,9)],0); cam=fit('sand',(q[0]*.75+CX*.25,q[1]*.75+CY*.25,1120)); f=sand(view('sand',cam),g,cam); return vig(tipglow(f,tip,cam,120),.22)
def even(t):
    a=S['even']; g,tip=sqsegs(t); cam=fit('sand',(1230,CY,1900-190*li(a-.1,a+2.5,t))); f=sand(shade_(view('sand',cam),t),g,cam)
    if t<a+.5: f=tipglow(f,tip,cam)
    for i in range(4): u=t-(a+.75+i*.24); f=glow(f,[SQ[i]],cam,13,ss(0,.14,u)*(1-.6*ss(.5,1.1,u)))
    return vig(f,.22)
def shade_(f,t): return c1.shade(f,t)
EDGE=(CX+A-0)
def lk(t):
    """how far the line has gone: middle -> edge -> stop -> out"""
    a=S['line']; L=2752-CX; e=A/L; m=.72*e
    return m*ss(a+.35,S['edge']-.05,t)+(e-m)*ss(S['edge']+.1,S['edge']+1.02,t)+(.30*(1-e))*ss(S['nostop']+.12,S['out']+.1,t)+(.70*(1-e))*ss(S['out']-.1,S['out']+1.9,t)
def line(t):
    a=S['line']; p,tip=part(LN,lk(t)); cam=fit('sand',(1210+40*li(a,a+2.7,t),CY,1500-260*li(a,a+2.7,t))); f=sand(view('sand',cam),[*SQ]+([p] if lk(t)>0 else []),cam); f=glow(f,[p],cam,8,.35) if lk(t)>0 else f; return vig(tipglow(f,tip,cam,100,.55*ss(a+.1,a+.4,t)),.22)
def edge(t):
    a=S['edge']; k=lk(t); p,tip=part(LN,k); cam=fit('sand',(EDGE-70+150*ss(S['nostop'],S['out']+.2,t),CY-4,640+40*li(a,S['out'],t))); f=sand(view('sand',cam),[*SQ,p],cam); hit=t-(a+1.0); f=glow(f,[SQ[1]],cam,12,.8*ss(0,.1,hit)*(1-ss(.15,.75,hit))); f=glow(f,[p],cam,8,.35); return vig(tipglow(f,tip,cam,130),.25)
def out(t):
    a=S['out']; p,tip=part(LN,lk(t)); u=ss(a-.1,a+2.0,t); cam=fit('sand',(1500+560*u,CY+10,1250+350*u)); f=sand(view('sand',cam),[*SQ,p],cam); f=glow(f,[p],cam,9,.45); return vig(tipglow(f,tip,cam,150,.7),.22)
ORD=((0,'one'),(1,'two'),(2,'three'),(3,None))
def ticks(t):
    a=S['ticks']; u=li(a,S['all'],t); cam=fit('sand',(CX+150,CY,980-140*u)); f=sand(view('sand',cam),[*SQ,LN],cam)
    for i,k in ORD:
        at=S[k]+.12 if k else S['three']+.55; s=-1 if i in (0,2) else 1; h=ss(a+1.35+i*.16,a+2.1+i*.16,t); d=1-ss(at-.24,at,t); P=TK[i]+np.array([0,s*(46+5*math.sin(t*3+i))*d],np.float32)
        if d>0: f=glow(f,[P],cam,10,.55*h)
        else: f=sand(f,[P],cam); v=t-at; f=glow(f,[P],cam,13,1-.8*ss(0,.7,v)); f=tipglow(f,P[-1],cam,90,.5*(1-ss(0,.45,v)))
    return vig(f,.24)
def full(t):
    a=S['all']; cam=fit('sand',(1420-60*(1-ss(a-.2,a+.9,t)),775,2300-700*(1-ss(a-.2,a+.9,t)))); return vig(sand(shade_(view('sand',cam),t),[*SQ,LN,*TK],cam),.2)
def done(t): return pan('watch3',(1376,820,2650),(1376,800,2250),S['done']-.1,S['pause'],t,.2)
def pausebars(f,t,a):
    al=ss(a,a+.25,t)
    if al<=0: return f
    x,y,r=1610,250,92; m=np.zeros((H,W),np.uint8); cv2.circle(m,(x,y),r,255,10,cv2.LINE_AA); [cv2.rectangle(m,(x+d-11,y-36),(x+d+11,y+36),255,-1,cv2.LINE_AA) for d in (-24,24)]; m=m.astype(np.float32)/255*al; sh=np.clip(cv2.GaussianBlur(m,(0,0),12)*1.3,0,1)[...,None]*.5; f=f*(1-sh)+C(38,26,14)*sh; return f*(1-m[...,None])+C(214,243,255)*m[...,None]
def pause(t):
    a=S['pause']; cam=fit('sand',(1450,775,2260-330*li(a-.1,S['inner'],t))); f=vig(sand(shade_(view('sand',cam),t),[*SQ,LN,*TK],cam),.24); return pausebars(f,t,a+.35)
def look(t): return mov('man',S['pause']+2.0,S['pause']+3.55,t,(.56,.47,.92),(.57,.46,.84),off=.3)
# ================= chapter 3: line and square =================
def inner(t):
    a=S['inner']; cam=fit('sand',(1450-220*ss(a-.3,a+1.9,t),775,1930-760*ss(a-.3,a+1.9,t))); f=vig(sand(view('sand',cam),[*SQ,LN,*TK],cam),.28)*(1-.42*ss(a-.3,a+.3,t)); k=ss(a+.45,a+1.45,t); return glow(f,[part(INS,k)[0]],cam,16,.95*ss(a+.4,a+.6,t)) if k>0 else f
def aer(t,cam,sides=(),al=.9,ln=0,man_=0,lnal=1,dim=1):
    f=view('aer',cam)*dim; segs=[AS[i] for i in range(4)] if al>0 else []
    if al>0: f=sand(f,segs,cam,al)
    if ln>0: p=part(AL,ln)[0]; f=sand(f,[p],cam,.9); f=glow(f,[p],cam,10,.7*lnal)
    for i,v in sides: f=glow(f,[AS[i]],cam,16,v)
    if man_: q=scr((1376,752),cam); f=spot(f,q[0],q[1],170,.3*man_,(120,205,255))
    return vig(f,.30)
from ch1_render import AS,AL,AX,AY
def human(t): a=S['human']; u=li(a-.15,a+1.2,t); return aer(t,fit('aer',(1420,770,900-70*u)),al=0,ln=.17*ss(a-.1,a+.9,t),man_=1)
def you(t): return pan('pov',(1376,768,2650),(1376,790,2200),S['you']-.15,S['term'],t,.3)
def term(t):
    a=S['term']; f=pan('within',(1376,800,2650),(1376,830,2150),a-.2,S['hadith'],t,.3); return f*(1+.10*ss(a+.9,a+1.3,t))
def hadith(t): return pan('med',(1330,860,1900),(1400,850,2350),S['hadith']-.2,S['hadith']+2.0,t)
def around(t):
    a=S['hadith']+1.95; u=ss(a-.1,a+2.8,t); return aer(t,fit('aer',(1262+80*u,776,1250+520*u)),[(i,ss(0,.2,t-(a+.35+j*.42))*(1-.45*ss(.5,1.3,t-(a+.35+j*.42)))) for j,i in enumerate((0,1,2,3))],al=.9*ss(a-.1,a+.5,t),man_=1,dim=1-.2*ss(a,a+.5,t))
def form(t):
    a=S['form']; cam=fit('sand',(1220,CY,1500-170*li(a-.2,a+2,t))); f=vig(sand(view('sand',cam),[*SQ,LN,*TK],cam),.3)*.66; P=np.vstack(SQ); k=li(a+.2,a+1.7,t); n=len(P); i=int(k*(n-1)); j=max(0,i-22); f=glow(f,SQ,cam,10,.35*ss(a,a+.4,t)); return tipglow(glow(f,[P[j:i+1]],cam,16,.95),P[i],cam,110,.6) if i>j else f
def roadn(t):
    a=S['road']; f=c1.road(10.75+.25*li(a,a+1.7,t)); u=ss(a+.3,a+1.4,t); return zoom(sat(f,1-.85*u)*(1-.38*u),1+.05*li(a-.1,a+2,t))
def frame_(t):
    a=S['frame']; cam=fit('aer',(1300,776,1680-90*li(a-.1,a+1.2,t))); f=view('aer',cam); O=((0,-1),(1,0),(0,1),(-1,0)); v=t-(a+.42); d=(1-ss(-.42,0,v))*900; seg=[AS[i]+np.array(O[i],np.float32)*d for i in range(4)]; f=sand(f,seg,cam,.9); f=glow(f,seg,cam,15,.55+.45*(1-ss(0,.5,v))); s=math.exp(-max(v,0)*9)*(v>0)*9; f=zoom(f,1.012,s*math.sin(v*70),s*math.cos(v*55)); return vig(f,.32)
def sides(t):
    a=S['sides']; b=fit('aer',(1300,776,1590)); u=li(a-.1,S['old'],t); cam=fit('aer',(1300,776,1590-120*u)); at=((1,.30),(3,1.16),(2,1.96),(0,2.72)); return aer(t,cam,[(i,ss(0,.12,t-a-o)*(1-.62*ss(.45,.9,t-a-o))) for i,o in at],man_=1,dim=.86-.14*ss(a-.1,a+.3,t))
def old(t): return mov('oldfar',S['old']-.2,S['near']-.2,t,(.5,.5,.95),(.60,.46,.74),rate=.82)
def near(t):
    a=S['near']; b=S['count']-.25; cam=fit('sand',(1230,CY,1500-200*li(a-.2,b,t))); f=vig(sand(view('sand',cam),[*SQ,LN],cam),.3)*.62; k=ss(a+.55,a+3.0,t); X=CX+6+(A-26)*k; f=glow(f,SQ,cam,10,.55); f=glow(f,[INS],cam,9,.45); n=9
    for i in range(n+1):
        x=CX+6+(A-26)*i/n; v=ss(0,.10,k-i/n+.02)
        if v<=0: continue
        for y in (CY-A+8,CY+A-8): f=glow(f,[np.array([(x,CY),(x,CY+(y-CY)*v)],np.float32)],cam,3.2,.42,blur=6)
    f=glow(f,[np.array([(X,CY-A+8),(X,CY+A-8)],np.float32)],cam,6,.9,col=(50,90,255),core=(170,200,255)); f=glow(f,[np.array([(X,CY),(CX+A,CY)],np.float32)],cam,6,.9,col=(50,90,255),core=(170,200,255)); return tipglow(f,(X,CY),cam,80,.8)
# ---- counting on the sheet ----
PX,PY=1383,782
def desk(cam): return view('desk',cam)
def count(t):
    a=S['count']; u=ss(a-.25,a+.55,t); cam=fit('desk',(PX,PY,2500-250*li(a-.25,a+1.3,t))); return vig(put_hand(desk(cam),cam,(1040+520*(1-u),640+420*(1-u)),lift=1.2-.7*u),.4)
def wr(k,x0,x1,y): return (x0+(x1-x0)*k,y+34*math.sin(k*38))
def eighty(t):
    a=S['eighty']; cam=fit('desk',(PX-60,PY,2250-330*li(a-.1,a+1.6,t))); k=li(a+.32,a+1.0,t); f=pnum(desk(cam),cam,'80',400,PX-90,PY-20,k); w=nmask('80',400).shape[1]; l=max(1-ss(a,a+.32,t),ss(a+1.0,a+1.4,t)); return vig(put_hand(f,cam,wr(k,PX-90-w/2,PX-90+w/2,PY),lift=1.1*l),.4)
def good(t): return mov('grand',S['good']-.15,S['weeks'],t,(.5,.5,.95),(.52,.46,.84),rate=1.1)
def weeks(t):
    a=S['weeks']; b=S['times']; f=pan('seasons',(1376,700,2700),(1376,640,2400),a-.1,b,t,.2); x=W*li(a+.1,a+1.6,t); f=f*(.72+.34*np.exp(-((xx-x)/520)**2)[...,None]*(1-ss(a+1.5,a+1.9,t))+.28*ss(a+1.4,a+1.8,t)); return gnum(f,'52',300,W*.17,H*.60,ss(a+.28,a+.6,t))
def mult(t):
    a,b=S['times'],S['result']; cam=fit('desk',(PX,PY,2120-240*li(a-.1,S['only'],t))); f=desk(cam); y=PY-170
    f=pnum(f,cam,'80',300,PX-400,y,1); kx=li(a+.05,a+.35,t); f=pnum(f,cam,'×',300,PX,y,kx); k5=li(a+.42,a+.85,t); f=pnum(f,cam,'52',300,PX+400,y,k5); ke=li(b+.25,b+.6,t); f=pnum(f,cam,'=',300,PX-460,PY+230,ke); kr=li(b+.75,b+1.75,t); f=pnum(f,cam,'4160',360,PX+130,PY+230,kr); w=nmask('4160',360).shape[1]
    tip=wr(kx,PX-70,PX+70,y) if t<a+.4 else wr(k5,PX+230,PX+580,y) if t<b else wr(ke,PX-560,PX-360,PY+230) if t<b+.65 else wr(kr,PX+130-w/2,PX+130+w/2,PY+230); l=.75*ss(b-.1,b+.05,t)*(1-ss(b+.1,b+.25,t))+1.2*ss(b+1.8,b+2.2,t); return vig(put_hand(f,cam,tip,lift=l),.4)
def only(t):
    a=S['only']; u=ss(a-.2,a+2.0,t); cam=fit('desk',(PX,PY,1300+1240*u)); f=pnum(desk(cam),cam,'4000',230,PX,PY,1); q=1-.55*np.clip(RAD*1.1-.25,0,1)[...,None]; return vig(f*q,.5)
CE=17; GX,GY=PX-40*CE,PY-26*CE                                          # 80 years across, 52 weeks down
def cells(f,cam,cols,rows,al=1,first=0):
    x1,y1=GX+cols*CE,GY+rows*CE; seg=[]
    for i in range(int(math.ceil(cols))+1): x=min(GX+i*CE,x1); seg.append([(x,GY),(x,y1)])
    for j in range(int(math.ceil(rows))+1): y=min(GY+j*CE,y1); seg.append([(GX,y),(x1,y)])
    m=stroke(seg,cam,1.6 if cam[2]<1400 else 2.2)*al; m=(m*(.85+.15*grain(cam)))[...,None]; return f*(1-m*.66)+C(70,66,74)*m*.66
def filled(f,cam,n,al=1,col=(58,54,60)):
    """n weeks already lived: year by year from the left"""
    if n<=0: return f
    m=np.zeros((H,W),np.uint8); M=mat(cam); z=M[0,0]; c=int(n//52); r=int(n-c*52); d=max(.8,1.4*z)/z
    for i in range(c+1):
        for j in range(52 if i<c else r):
            p=np.array([(GX+i*CE+d,GY+j*CE+d),(GX+(i+1)*CE-d,GY+(j+1)*CE-d)])*z+M[:,2]; cv2.rectangle(m,tuple(int(v*8) for v in p[0]),tuple(int(v*8) for v in p[1]),255,-1,cv2.LINE_AA,3)
    h=.78+.22*np.sin((xx+yy)*.55); m=np.clip(m.astype(np.float32)/255*h*(.9+.12*grain(cam)),0,1)[...,None]*al; return f*(1-m*.82)+C(*col)*m*.82
def pen(f,segs,cam): m=(stroke(segs,cam,2.4)*(.86+.14*grain(cam)))[...,None]; return f*(1-m*.85)+C(52,50,56)*m*.85
def cell(t):
    a=S['cell']; u=ss(a+1.15,S['sheet']+.2,t); cam=fit('desk',(GX+120+(PX-GX-120)*u,GY+70+(PY-GY-70)*u,600+1410*u)); f=desk(cam); c=[(GX,GY),(GX+CE,GY),(GX+CE,GY+CE),(GX,GY+CE),(GX,GY)]; P=np.vstack([wob(c[i],c[i+1],n=8,a=.3,seed=41+i) for i in range(4)]); k=li(a+.15,a+1.25,t); g=ss(a+1.35,S['sheet']+1.0,t); cols,rows=1+79*g**1.6,1+51*g**1.6; f=cells(f,cam,cols,rows) if g>0 else pen(f,[part(P,k)[0]],cam) if k>0 else f
    tip=part(P,k)[1] if k>0 else P[0]; return vig(put_hand(f,cam,(tip[0]+500*g,tip[1]+380*g),lift=.6*(1-ss(a-.1,a+.15,t))+2.2*ss(a+1.25,a+1.8,t),sc=.46,al=1-ss(a+1.7,a+2.2,t)),.36)
def sheet(t):
    a=S['sheet']; cam=fit('desk',(PX,PY,1950+560*ss(a-.2,a+2.4,t))); g=ss(S['cell']+1.35,a+1.0,t); f=cells(desk(cam),cam,1+79*g**1.6,1+51*g**1.6); E_=[np.array(q,np.float32) for q in (((GX,GY),(GX+80*CE,GY)),((GX+80*CE,GY),(GX+80*CE,GY+52*CE)),((GX+80*CE,GY+52*CE),(GX,GY+52*CE)),((GX,GY+52*CE),(GX,GY)))]; return vig(glow(f,E_,cam,7,.7*ss(a+1.1,a+1.5,t)*(1-.5*ss(a+1.9,a+2.6,t))),.36)
def thirty(t): return gnum(mov('man',S['thirty']-.25,S['thirty']+1.5,t,(.60,.46,.86),(.61,.45,.78),off=1.2),'30',300,W*.20,H*.40,ss(S['thirty']+.1,S['thirty']+.4,t))
def lived(t):
    a=S['thirty']+1.4; k=ss(a+.05,a+2.0,t); n=1560*k; cam=fit('desk',(PX-170*(1-k),PY,2050+150*li(a,a+2.6,t))); f=filled(cells(desk(cam),cam,80,52),cam,n); x=GX+(n/52)*CE; f=put_hand(f,cam,(x,GY+52*CE*(.5+.46*math.sin(t*21))),lift=1.6*ss(a+2.0,a+2.5,t)); f=vig(f,.36); q=scr((GX+15*CE,GY+26*CE),cam); return gnum(f,str(int(1500*k)//10*10) if k<1 else '1500',185,q[0],q[1],ss(a+1.35,a+1.7,t))
def noerase(t): a=S['noerase']; return mov('eraser',a-.1,S['scary']-.25,t,(.46,.5,.95),(.44,.55,.80),rate=.95)
def scary(t): a=S['scary']; cam=fit('man',(1800,470,900-130*li(a-.25,a+1.1,t))); return vig(view('man',cam),.5,.15)*.9
def wait(t): return mov('dawn',S['wait']-.15,S['notfear']-.1,t,(.56,.45,.92),(.57,.44,.84),off=.5)
def notfear(t):
    a=S['notfear']; u=ss(a+.75,a+1.75,t); cam=fit('desk',(1240,CY,1500+120*li(a-.1,a+2,t))); f=desk(cam)*(.62+.42*u); f=paper(f,[*SQ,LN],cam,red=(SQ,(1-u)*.95)); f=glow(f,SQ,cam,10,.75*u); return vig(f,.6-.3*u,.45*(1-u))
def size(t):
    a=S['size']; cam=fit('desk',(PX,PY,1500+1130*ss(a-.1,a+2.0,t))); f=filled(cells(desk(cam)*1.05,cam,80,52),cam,1560); u=ss(a+.7,a+1.7,t); q=np.array([[GX+30*CE,GY],[GX+80*CE,GY],[GX+80*CE,GY+52*CE],[GX+30*CE,GY+52*CE]],np.float32); q=q@mat(cam)[:,:2].T+mat(cam)[:,2]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(q).astype(np.int32)],255); m=cv2.GaussianBlur(m,(0,0),7).astype(np.float32)[...,None]/255*u; f=f*(1+.10*m)+C(20,58,74)*m*.55
    B=[np.array(v,np.float32) for v in (((508,166),(2262,166)),((2262,166),(2262,1398)),((2262,1398),(508,1398)),((508,1398),(508,166)))]; k=li(a+1.45,a+2.35,t); f=glow(f,[part(np.vstack([np.linspace(b[0],b[1],20) for b in B]).astype(np.float32),k)[0]],cam,9,.9) if k>0 else f; return vig(f,.28)
def arch(t): return mov('arch1',S['arch']-.35,S['begin']-.1,t,(.5,.5,.93),(.44,.48,.76),rate=.88)
def begin(t): return mov('arch2',S['begin']-.1,S['fog']-.25,t,(.5,.5,.95),(.52,.54,.80))
def fog(t): a=S['fog']; f=mov('fog',a-.25,S['appear']-.2,t,(.46,.5,.95),(.44,.5,.82),v=.1); return f
PL=[(804,202),(1952,202),(1952,1328),(804,1328),(804,202)]
def plot(t,h=False):
    a=S['appear']; b=S['metre']; u=li(a-.2,T,t); cam=fit('plot',(1400,768,2500-420*u)); f=view('plot',cam); k=li(a+.45,a+1.35,t); P=np.vstack([np.linspace(PL[i],PL[i+1],24) for i in range(4)]).astype(np.float32)
    if t>b-.1:
        g=view('house',cam); n=9; m=np.zeros((n,n),np.float32); r=np.random.default_rng(3).random((n,n))*.35
        for i in range(n):
            for j in range(n): m[i,j]=ss(0,.16,(t-b)/1.75-((n-1-i)+j)/(2*n)*.72-r[i,j]*.5+.02)
        M=mat(cam); z=M[0,0]; c=np.float32([[1172/n*z,0,792*z+M[0,2]+586/n*z],[0,1150/n*z,190*z+M[1,2]+575/n*z]]); q=cv2.warpAffine(m,c,(W,H),flags=cv2.INTER_NEAREST); q=cv2.GaussianBlur(q,(0,0),3)[...,None]; q=np.maximum(q,ss(b+1.75,b+2.2,t)); e=np.abs(q-.5)<.45; f=f*(1-q)+g*q+C(60,120,150)*(q*(1-q)*4)*.35
    if k>0: f=glow(f,[part(P,k)[0]],cam,10,.95*(1-.55*ss(b,b+1.2,t)))
    fogm=1-ss(a-.2,a+.75,t)
    if fogm>0: fa=np.clip(fogm*1.25-.25*np.clip(RAD,0,1)[...,None],0,1); f=f*(1-fa)+C(226,222,214)*fa
    return vig(f,.2)
# start time, shot, length of the dissolve into it
SH=[(aerial,0,0),(town,42.9,1.1),(heat,S['heat']-.1,.18),(shade,S['shade']-.1,.35),(sit,S['sit']-.1,.3),(topic,S['topic']-.2,.4),(howlong,S['howlong']-.15,.35),(manage,S['manage']-.1,.2),(lose,S['lose']-.1,.2),(speech,S['speech']-.35,.55),(draw,S['draw']-.15,.4),
(square,S['square']-.15,.4),(even,S['even']-.1,.25),(line,S['line']-.15,.25),(edge,S['edge']-.08,.2),(out,S['out']-.12,.25),(ticks,S['ticks']-.15,.3),(full,S['all']-.1,.2),(done,S['done']-.1,.2),(pause,S['pause']-.12,.3),(look,S['pause']+1.95,.3),(pause,S['pause']+3.65,.3),
(inner,S['inner']-.35,.6),(human,S['human']-.15,.35),(you,S['you']-.15,.25),(term,S['term']-.2,.4),(hadith,S['hadith']-.25,.45),(around,S['hadith']+1.9,.35),(form,S['form']-.2,.4),(roadn,S['road']-.1,.25),(frame_,S['frame']-.1,.15),(sides,S['sides']-.1,.2),(old,S['old']-.25,.4),(near,S['near']-.2,.35),
(count,S['count']-.3,.5),(eighty,S['eighty']-.1,.25),(good,S['good']-.15,.3),(weeks,S['weeks']-.12,.3),(mult,S['times']-.1,.25),(only,S['only']-.2,.3),(cell,S['cell']-.1,.3),(sheet,S['sheet']-.1,0),(thirty,S['thirty']-.25,.35),(lived,S['thirty']+1.35,.25),(noerase,S['noerase']-.1,.25),(scary,S['scary']-.25,.3),(wait,S['wait']-.15,.35),(notfear,S['notfear']-.12,.3),(size,S['size']-.1,.3),
(arch,S['arch']-.35,.55),(begin,S['begin']-.12,.3),(fog,S['fog']-.25,.4),(plot,S['appear']-.2,.4)]
def through(f0,f1,u):
    """the light is never laid over a person: the old picture goes out into plain warm light, then the new one comes"""
    c=np.zeros_like(f1)+C(198,220,234); return f0*(1-ss(0,.5,u))+c*ss(0,.5,u) if u<.5 else c*(1-ss(.5,1,u))+f1*ss(.5,1,u)
def frame(t):
    i=[k for k,(fn,a,x) in enumerate(SH) if t>=a-1e-6][-1]; fn,a,x=SH[i]; f=fn(t)
    if fn is aerial: f=zoom(f,1+.03*ss(41.2,44.2,t))
    if x and t<a+x:
        g=SH[i-1][0](t); g=zoom(g,1+.03*ss(41.2,44.2,t)) if SH[i-1][0] is aerial else g; f=through(g,f,li(a,a+x,t)) if fn in (speech,hadith,around) else g*(1-ss(a,a+x,t))+f*ss(a,a+x,t)
    return np.clip(f*(1-ss(T-.9,T-.05,t)),0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='--stills':
        for s in sys.argv[2:]: cv2.imwrite(f'{R}/build/c2_{float(s):06.2f}.jpg',frame(float(s)),[1,90])
        sys.exit()
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (F0,FR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[1]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
