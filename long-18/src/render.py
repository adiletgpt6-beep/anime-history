"""Film 3, "why not every day". usage: GEN=dir [TAP=ru|en] render.py OUT.mp4 [first last] | --stills t... | --mid part [from to] | --list
Living pictures and the pencil come from long-04/src/render.py, the sand and glow from long-01/src. Phrase times: config/times.json, the same for every voice; the finger taps follow the counting words of each language (config/taps_LANG.json). Only numbers and drawings on screen."""
import sys,os,math,json,subprocess,importlib.util
HERE=os.path.dirname(os.path.abspath(__file__)); _p=importlib.util.spec_from_file_location('film2',HERE+'/../../long-04/src/render.py'); F4=importlib.util.module_from_spec(_p); _p.loader.exec_module(F4)
import numpy as np,cv2
from ch1_render import *
import ch1_render as c1
from ch23_render import pnum,scr,zoom,sat,through
from ch49_render import lerp,soft,partm,pw,arc,pl,dens,RED,HEART
K,P,wash,circ,arrow,person,sheet,cm,desk=F4.K,F4.P,F4.wash,F4.circ,F4.arrow,F4.person,F4.sheet,F4.cm,F4.desk; BLUE,INK,REDP=F4.BLUE,F4.INK,F4.REDP; GRN=(96,150,72)
ZZ=json.load(open(HERE+'/../config/times.json')); S,E_,T=ZZ['S'],ZZ['E'],ZZ['T']; FR=round(T*FPS); B=HERE+'/../build'; SC=(W/2,H/2,W); s_=lambda k,d=0:S[key(k)]+d
def key(k):
    """12 or '12a' -> s012, s012a; a phrase that is gone gives the next one"""
    m=str(k); n=int(m.rstrip('abc')); q='s%03d'%n+m[len(m.rstrip('abc')):]
    while q not in S: n+=1; q='s%03d'%n
    return q
TP=json.load(open(HERE+f'/../config/taps_{os.environ.get("TAP","ru")}.json'))
CODE=(4,1,3,2,4)
# ---- fingers on the table: index 1, middle 2, ring 3, little 4 ----
TIP={1:(.427,.189),2:(.503,.137),3:(.564,.185),4:(.620,.290)}
def taps(t): return [(c,x) for k in TP for c,x in zip(CODE*9,TP[k]) if -.05<=t-x<.6]
T5=[E_['s041b']+.10,E_['s044']+.10]      # the two times five seconds
def timer(f,t,t0,x,y,col,r=128):
    k=ss(t0-.3,t0,t)*(1-ss(t0+5.0,t0+5.25,t))
    if k<=0: return f
    u=min(5,max(0,t-t0)); d=np.clip(r+26-np.hypot(xx-x,yy-y),0,1)[...,None]*.80*k; f=f*(1-d)+C(38,28,22)*d; f=glow(f,[arc(x,y,r,r,0,360,90)],SC,5,.22*k,**col); e=1-u/5
    if e>.004: f=glow(f,[arc(x,y,r,r,-90,-90+360*e,90)],SC,15,.95*k,**col)
    n=max(0,math.ceil(5-u-1e-6)); return num(f,str(n),150,x,y-6,k)
AMB=dict(col=(40,150,255),core=(170,225,255)); COOL=dict(col=(255,170,70),core=(255,235,200))
def code(f,t):
    """4 1 3 2 4 in big numbers beside the hand"""
    k=ss(s_(39)-.35,s_(39)+.1,t)*(1-ss(s_(42)+.1,s_(42)+.7,t)) if t<s_(50) else ss(s_(58),s_(58)+.4,t)
    if k<=0: return f
    for i,c in enumerate(CODE):
        n=max([0]+[1-(t-x)/.42 for g in TP for j,x in enumerate(TP[g]) if j%5==i and 0<=t-x<.42]); x=1130+i*165; y=380; f=spot(f,x,y,105,.55*n*k,(70,170,255)) if n>0 else f; f=num(f,str(c),190,x,y,k*(.84+.16*n),(204,240,255) if n<=0 else (130,215,255))
        if i<4: d=np.clip(5-np.abs(yy-y-12),0,1)*np.clip(17-np.abs(xx-x-83),0,1); d=d[...,None]*.5*k; f=f*(1-d)+C(204,240,255)*d
    return timer(f,t,T5[0],1460,730,AMB)
def rest(f,t,a,b): return timer(f,t,T5[1],300,290,COOL)
def hands(t,a,b):
    """one long shot: names of the fingers, then the counting"""
    v=ss(s_(39)-.9,s_(39)+.3,t); cam=cm((.515+.105*v,.42,.88-.12*v),'hand4') if t<s_(50) else cm((.62,.42,.76),'hand4'); f=vig(view('hand4',cam),.26); st=ss(s_(42)-.02,s_(42)+.12,t)*(t<s_(50)); f=sat(f,1-.35*st)*(1-.18*st)
    now={}
    for c,x in taps(t): now[c]=max(now.get(c,0),1-abs(t-x-.02)/.34 if t>x else 1+(t-x)/.05); q=scr((TIP[c][0]*2752,(TIP[c][1]+.02)*1536),cam); u=li(x,x+.55,t); f=glow(f,[arc(q[0],q[1]+4,30+120*u,30+120*u,0,360,60)],SC,7*(1-u)+2,.9*(1-u))
    for c in (1,2,3,4):
        k=1 if t>s_(50) else ss(s_(34+c),s_(34+c)+.35,t); n=max(0,now.get(c,0)); q=scr((TIP[c][0]*2752,TIP[c][1]*1536),cam)
        if t<s_(39): n=max(n,.9*ss(s_(34+c),s_(34+c)+.3,t)*(1-ss(s_(34+c)+.9,s_(34+c)+1.3,t)))
        if k>0:
            x,y=q[0]+{1:10,2:0,3:-5,4:-24}[c],q[1]+84; r=44+10*n; d=np.clip(r-np.hypot(xx-x,yy-y),0,1)[...,None]*k*(.90 if n>0 else .84); f=spot(f,x,y,120,.6*n,(70,170,255)) if n>0 else f; f=f*(1-d)+(C(58,40,30)*(1-n)+C(40,170,255)*n)*d; f=num(f,str(c),64 if n<.25 else 78,x,y-3,k,(230,244,255) if n<.25 else (255,255,255))
    return code(f,t)
# ---- the brain repeats the code: four lights ----
ND={1:(.425,.335),2:(.485,.205),3:(.575,.185),4:(.640,.300)}
def mind(t0,step,digits=True,gap=.5):
    def fx(f,t,a,b,cam):
        per=5*step+gap; u=t-(a+t0)
        if u<0: return f
        j=int(u//per); u-=j*per; Q=[scr((ND[c][0]*2752,ND[c][1]*1536),cam) for c in CODE]; i=min(4,int(u/step)); v=u/step-i
        for h in range(i+1):
            al=max(0,1-(u-h*step)/(1.9*step+.25)); f=spot(f,Q[h][0],Q[h][1],78,.95*al,(90,190,255)); f=glow(f,[arc(Q[h][0],Q[h][1],13,13,0,360,20)],SC,9,al)
            if digits and al>.02: f=num(f,str(CODE[h]),84,Q[h][0],Q[h][1]-78,al)
            if h: f=glow(f,[np.linspace(Q[h-1],Q[h],20).astype(np.float32)],SC,4,.75*al)
        return f
    return fx
def BR(p,q,t0=.3,step=.34,digits=True,gap=.5,num_=None,f0=None):
    m=mind(t0,step,digits,gap)
    def f(t,a,b):
        F4.trim(); cam=cm(lerp(p,q,soft(li(a,b+.3,t))),'brain'); g=vig(view('brain',cam),.2); g=m(g,t,a,b,cam)
        if num_: s,z,x,y,d=num_; g=num(g,s,z,W*x,H*y,ss(a+d,a+d+.3,t))
        return g
    return f
# ---- drawings on the sheet ----
def box(x0,y0,x1,y1): return pl((x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0))
def fill(f,x0,y0,x1,y1,cam,al,col=BLUE): return wash(f,box(x0,y0,x1,y1),cam,al,col) if y1-y0>1 and x1-x0>1 and al>0 else f
DX=[1376+(i-3)*212 for i in range(7)]; Y0,Y1=430,1090
def days(f,cam,lev,k=1,col=BLUE,al=.8,w=78):
    """seven days, each a glass; lev = how full"""
    segs=[]
    for i,x in enumerate(DX):
        q=ss(i*.09,i*.09+.4,k*1.0) if k<1 else 1; h=(Y1-Y0-24)*lev[i]; f=fill(f,x-w+9,Y1-9-h,x+w-9,Y1-9,cam,al*q,col[i] if isinstance(col,list) else col); segs+=partm([pl((x-w,Y0),(x-w,Y1),(x+w,Y1),(x+w,Y0))],q)[0]
    return pw(f,segs,cam,9)
def one_day(t,a,b): cam=desk(1376,760,1960-90*li(a,b,t)); u=ss(a+.35,a+.95,t); return days(sheet(cam),cam,[0,0,0,.72*u,0,0,0],li(a,a+.9,t))
def little(d0=.1,st=.13,lv=.17,n_=None):
    def f(t,a,b): cam=desk(1376,850 if n_ else 760,(2080 if n_ else 1960)-90*li(a,b,t)); g=days(sheet(cam),cam,[lv*ss(a+d0+i*st,a+d0+i*st+.35,t) for i in range(7)],1,GRN); return pnum(g,cam,n_[0],230,1376,1270,ss(a+n_[1],a+n_[1]+.35,t)) if n_ else g
    return f
def can_or_not(t,a,b): cam=desk(1376,760,1940-90*li(a,b,t)); u=.5+.5*math.sin((t-a)*4.2); return days(sheet(cam),cam,[.86*ss(a+.05+i*.1,a+.4+i*.1,t) for i in range(7)],1,BLUE,.45+.35*u)
def spread(t,a,b):
    """one big block comes apart into days"""
    cam=desk(1376,760,2010-110*li(a,b,t)); u=ss(a+1.7,a+3.0,t); lk=.80; h=(Y1-Y0-24)*lk; f=days(sheet(cam),cam,[0]*7,ss(a,a+.7,t),BLUE); r=1-ss(a+3.4,a+3.9,t)
    for i,x in enumerate(DX):
        hh=h/7; y=(Y1-9-(i+1)*hh)*(1-u)+(Y1-9-hh)*u-150*math.sin(math.pi*ss(a+1.7+i*.05,a+2.8+i*.05,t)); xx=DX[6]*(1-u)+x*u; q=ss(a+.45,a+.9,t); f=fill(f,xx-69,y+3,xx+69,y+hh-3,cam,.85*q,GRN if u>.98 else BLUE)
    return f
def six(t,a,b):
    """the hour of Sunday is cut into six pieces"""
    cam=desk(1376,850,2080-80*li(a,b,t)); s=s_(160); u=lambda i:ss(s+.55+i*.13,s+1.15+i*.13,t); h=(Y1-Y0-24)*.84; hh=h/6; f=days(sheet(cam),cam,[0]*7,1); k=ss(a+.1,a+.6,t); no=ss(s_(159)+.35,s_(159)+.75,t)*(1-ss(s+.15,s+.5,t))
    for i in range(6):
        v=u(i); y=(Y1-9-(i+1)*hh)*(1-v)+(Y1-9-hh)*v-170*math.sin(math.pi*v); x=DX[6]*(1-v)+DX[i]*v; f=fill(f,x-69,y+3,x+69,y+hh-3 if t>s+.2 else y+hh,cam,.85*k,GRN if v>.98 else BLUE)
    if no>0: f=pw(f,partm([wob((DX[6]-120,Y0-20),(DX[6]+120,Y1+20),seed=1),wob((DX[6]+120,Y0-20),(DX[6]-120,Y1+20),seed=2)],no)[0],cam,20,no,REDP)
    return pnum(f,cam,'6',220,1376,1270,ss(s+1.4,s+1.8,t))
def four_days(t,a,b):
    cam=desk(1376,760,1900-100*li(a,b,t)); f=sheet(cam); seg=[]; X=[1376+(i-1.5)*330 for i in range(4)]
    for i,x in enumerate(X):
        f=pw(f,[box(x-130,620,x+130,900)],cam,10); q=ss(a+.15+i*.26,a+.42+i*.26,t); f=fill(f,x-120,630,x+120,890,cam,.35*q); f=pw(f,partm([pl((x-62,765),(x-14,818),(x+76,696))],q)[0],cam,15,1,GRN) if q>0 else f
    return pnum(f,cam,'4',240,1376,1130,ss(a+.9,a+1.25,t))
def cards(f,cam,x,y,n,k,col,s=1.):
    """twenty words, n of them filled"""
    for i in range(20):
        c,r=i%5,i//5; x0,y0=x+(c-2)*122*s,y+(r-1.5)*150*s; bx=box(x0-50*s,y0-62*s,x0+50*s,y0+62*s); f=wash(f,bx,cam,.85*ss(i/20,i/20+.12,k) if i<n else 0,col); f=pw(f,[bx],cam,7)
    return f
def words20(t,a,b): cam=desk(1450,760,1900-100*li(a,b,t)); k=li(a,a+1.0,t); return pnum(cards(sheet(cam),cam,1150,760,int(20*k),1.2,BLUE),cam,'20',300,1850,760,ss(a+.6,a+1.0,t))
def result(t,a,b):
    s1,s2=s_(73),s_(74); cam=desk(1376,760,2030-90*li(a,b,t)); f=sheet(cam); u=ss(s2-.1,s2+.35,t); f=cards(f,cam,1376-560*u if u<1 else 816,690,11,li(s1+.9,s1+2.2,t)*1.12,(70,84,214),.9); xl=1376-560*u; f=pnum(f,cam,'11',250,xl,1150,ss(s1+1.9,s1+2.3,t),1,REDP)
    if u>0: g=cards(f,cam,1936,690,15,li(s2+.4,s2+1.5,t)*1.12,GRN,.9); g=pnum(g,cam,'15',250,1936,1150,ss(s2+1.4,s2+1.8,t),1,GRN); f=f*(1-u)+g*u
    return f
def mini(f,cam,x,y,r,mins,col=BLUE,n=None,nk=1,al=.8):
    if mins>.2: f=wash(f,np.vstack([pl((x,y)),arc(x,y,r,r,-90,-90+mins*6,60)]),cam,al,col)
    tk=[pl((x+math.cos(i*math.pi/6)*r*.90,y+math.sin(i*math.pi/6)*r*.90),(x+math.cos(i*math.pi/6)*r*.98,y+math.sin(i*math.pi/6)*r*.98)) for i in range(12)]; g=math.radians(-90+mins*6); f=pw(f,[circ(x,y,r)]+tk,cam,9); f=pw(f,[pl((x,y),(x,y-r*.78)),pl((x,y),(x+math.cos(g)*r*.84,y+math.sin(g)*r*.84))],cam,10); return pnum(f,cam,n,200,x,y+r+140,nk) if n else f
def thirty(t,a,b): cam=desk(1376,810,1850-90*li(a,b,t)); return mini(sheet(cam),cam,1376,690,330,30*ss(a+.7,a+2.1,t),BLUE,'30',ss(a+1.4,a+1.8,t))
def three10(t,a,b):
    cam=desk(1376,790,1990-80*li(a,b,t)); f=sheet(cam)
    for i in range(3): q=ss(a+1.6+i*.45,a+2.05+i*.45,t); f=mini(f,cam,816+i*560,690,215,10*q,GRN,'10',ss(a+1.8+i*.45,a+2.1+i*.45,t))
    return f
def same_time(t,a,b):
    """the same half hour, whole and in three pieces"""
    cam=desk(1376,760,2060-60*li(a,b,t)); f=sheet(cam); f=mini(f,cam,760,760,250,30,BLUE)
    for i in range(3): f=mini(f,cam,1330+i*370,760,150,10,GRN)
    return f
def same_words(t,a,b): cam=desk(1376,760,2060-60*li(a,b,t)); k=li(a,a+.5,t)*1.2; return cards(cards(sheet(cam),cam,900,760,20,k,BLUE,.95),cam,1790,760,20,k,GRN,.95)
def rhythm(at,wd,gp,n,col=BLUE,y=760,h=230,x0=None,num_=None,gapfx=None,w=2000):
    """work, pause, work: blocks on a line; at = second of the first block"""
    tot=n*wd+(n-1)*gp; xs=x0 if x0 is not None else 1376-tot/2
    def f(t,a,b):
        cam=desk(1376,y+20,w-70*li(a,b,t)); g=pw(sheet(cam),[pl((xs-90,y+h/2+16),(xs+tot+90,y+h/2+16))],cam,7)
        for i in range(n):
            x=xs+i*(wd+gp); q=ss(a+at[i],a+at[i]+.45,t); g=fill(g,x,y-h/2,x+wd*q,y+h/2,cam,.85,col); g=pw(g,partm([box(x,y-h/2,x+wd,y+h/2)],q)[0],cam,9) if q>0 else g
            if gapfx and i<n-1: d=ss(a+gapfx,a+gapfx+.3,t)*(.65+.35*math.sin((t-a)*6)); g=pw(g,[pl((x+wd+gp*.14,y),(x+wd+gp*.86,y))]+arrow((x+wd+gp*.14,y),(x+wd+gp*.86,y),30),cam,13,d,REDP)
        for s,z,x,yy_,d,c in (num_ or []): g=pnum(g,cam,s,z,x,yy_,ss(a+d,a+d+.3,t),1,c)
        return g
    return f
def persons33(t,a,b):
    cam=desk(1450,760,2000-90*li(a,b,t)); f=sheet(cam); k=li(a+.05,a+1.0,t)*33; M=mat(cam); m=np.zeros((H,W),np.uint8); Q=[(640+(i%11)*108,520+(i//11)*230) for i in range(33)]
    for j,(x,y) in enumerate(Q):
        if j<k:
            for p in person(x,y,118): cv2.fillPoly(m,[np.round((p@M[:,:2].T+M[:,2])*8).astype(np.int32)],255,cv2.LINE_AA,3)
    m=(m.astype(np.float32)/255*(.86+.10*grain(cam)))[...,None]; f=f*(1-m*.88)+C(*BLUE)*m*.88; f=pw(f,[p for x,y in Q for p in person(x,y,118)],cam,5,.8); return pnum(f,cam,'33',310,2010,760,ss(a+.5,a+.9,t))
def code5(t,a,b):
    cam=desk(1376,760,1850-90*li(a,b,t)); f=sheet(cam)
    for i,c in enumerate(CODE): x=1376+(i-2)*270; q=ss(a+.05+i*.2,a+.35+i*.2,t); f=pw(f,[box(x-115,620,x+115,900)],cam,10); f=fill(f,x-106,629,x+106,891,cam,.45*q); f=pnum(f,cam,str(c),230,x,758,q)
    return f
def tally(t,a,b):
    cam=desk(1450,760,1950-100*li(a,b,t)); f=sheet(cam); s=[]
    for i in range(25):
        g,j=divmod(i,5); x=660+g*250; q=ss(a+1.5+i*.075,a+1.62+i*.075,t)
        if q>0: s+=partm([pl((x+j*42,600),(x+j*42-6,920)) if j<4 else pl((x-34,880),(x+160,640))],q)[0]
    return pnum(pw(f,s,cam,13),cam,'25',270,2070,760,ss(a+3.2,a+3.6,t))
def rise(t,a,b):
    cam=desk(1376,760,1950-100*li(a,b,t)); f=sheet(cam); f=pw(f,[pl((720,330),(720,1160),(2060,1160))],cam,10); r=np.random.default_rng(4); n=33
    for i in range(n):
        q=ss(a+.4+i*.07,a+.6+i*.07,t); u=i/(n-1); x=780+u*1200; y=1080-u*620+r.normal(0,58)
        if q>0: f=wash(f,circ(x,y,20*q),cam,.95,BLUE)
    o,_=partm([wob((760,1105),(2040,430),seed=3,a=3)],ss(a+2.6,a+3.6,t)); return pw(f,o,cam,12,1,GRN) if t>a+2.6 else f
def even(t,a,b):
    cam=desk(1376,760,1800-60*li(a,b,t)); f=sheet(cam)
    for i,(x,h,c) in enumerate(((1180,560,BLUE),(1572,585,GRN))): q=ss(a+.05,a+.6,t); f=fill(f,x-120,1080-h*q,x+120,1080,cam,.85,c); f=pw(f,[box(x-120,1080-h*q,x+120,1080)],cam,10)
    return pw(f,[pl((960,1086),(1790,1086))],cam,10)
def clover(f,cam,k=1):
    L=[]; 
    for i in range(4): g=math.radians(45+90*i); c,s=math.cos(g+math.pi/2),math.sin(g+math.pi/2); q=(HEART*230)@np.float32([[c,s],[-s,c]])+pl((1376+math.cos(g)*205,690+math.sin(g)*205)); L.append(q)
    for q in L: f=wash(f,q,cam,.8*ss(.5,1,k),GRN)
    return pw(f,partm(L+[np.stack([1376+np.linspace(0,120,20)**1.0+10*np.sin(np.linspace(0,3,20)),700+np.linspace(0,480,20)],1).astype(np.float32)],k)[0],cam,11)
def luck(t,a,b): cam=desk(1376,760,1700-110*li(a,b,t)); return clover(sheet(cam),cam,ss(a,a+1.2,t))
def notluck(t,a,b): cam=desk(1376,760,1590); f=clover(sheet(cam),cam); return pw(f,partm([wob((1000,360),(1760,1140),seed=1),wob((1750,350),(1010,1150),seed=2)],ss(a+.05,a+.35,t))[0],cam,30,1,REDP)
def many(n,s,d0=.1,d1=1.9,dn=1.0):
    def f(t,a,b):
        cam=desk(1400,760,2060-110*li(a,b,t)); g=sheet(cam); k=li(a+d0,a+d1,t)*n; M=mat(cam); m=np.zeros((H,W),np.uint8); e=np.zeros((H,W),np.uint8); c=22
        for i in range(n):
            if i<k: x,y=520+(i%c)*52,330+(i//c)*60; p=[np.round((box(x-19,y-24,x+19,y+24)@M[:,:2].T+M[:,2])*8).astype(np.int32)]; cv2.fillPoly(m,p,255,cv2.LINE_AA,3); cv2.polylines(e,p,True,255,2,cv2.LINE_AA,3)
        for q,cl,al in ((m,BLUE,.62),(e,INK,.8)): z=(q.astype(np.float32)/255*(.86+.1*grain(cam)))[...,None]*al; g=g*(1-z)+C(*cl)*z
        return pnum(g,cam,s,220,1965,560,ss(a+dn,a+dn+.45,t))
    return f
def clocks(n):
    def f(t,a,b):
        cam=desk(1376,760,(1700 if n==1 else 2040)-70*li(a,b,t)); g=sheet(cam)
        for i in range(n): x=1376+(i-(n-1)/2)*400; g=mini(g,cam,x,760,330 if n==1 else 178,60*ss(a+.05+i*.18,a+(.9 if n==1 else .45)+i*.18,t),BLUE if n>1 else GRN)
        return g
    return f
def hours(t,a,b):
    """thirty-five squares against fifty; the difference is fifteen"""
    s1,s2,s3=s_(87),s_(88),s_(89); cam=desk(1376,760,2090-90*li(a,b,t)); f=sheet(cam); d=ss(s3+.9,s3+1.5,t)
    for x0,n,t0,t1,col in ((820,35,a+.15,s1+3.6,GRN),(1530,50,s2+.1,s2+1.7,BLUE)):
        k=li(t0,t1,t)*n; sg=[]
        for i in range(n):
            if i<k: c,r=i%5,i//5; x,y=x0+c*76,1210-r*76; ex=n==50 and i>=35; f=fill(f,x-32,y-32,x+32,y+32,cam,.85,col) if not (ex and d>.5) else fill(f,x-32,y-32,x+32,y+32,cam,.55+.3*math.sin((t-s3)*5)**2,(66,72,214)); sg.append(box(x-32,y-32,x+32,y+32))
        f=pw(f,sg,cam,6)
    f=pnum(f,cam,'35',210,972,590,ss(s1+3.0,s1+3.4,t),1,GRN); f=pnum(f,cam,'50',210,1682,362,ss(s2+1.4,s2+1.8,t)); return pnum(f,cam,'15',250,2080,640,ss(s3+1.1,s3+1.5,t),1,REDP)
def less15(t,a,b):
    """two roads of study, one is shorter"""
    cam=desk(1376,760,2050-120*li(a,b,t)); f=sheet(cam); q=ss(a+.2,a+1.9,t); x0=640
    for y,L,c in ((600,1450,BLUE),(930,1015,GRN)): f=fill(f,x0,y-80,x0+L*min(1,q*1450/L),y+80,cam,.8,c); f=pw(f,[box(x0,y-80,x0+max(4,L*min(1,q*1450/L)),y+80)],cam,9)
    k=ss(a+2.0,a+2.5,t); f=pw(f,partm(arrow((x0+1030,930),(x0+1450,930),36),k)[0],cam,11,1,REDP) if k>0 else f; return pnum(f,cam,'15',250,x0+1240,1110,ss(a+2.2,a+2.6,t),1,REDP)
def calend(t,a,b):
    """fewer hours, but more days: hours above, the calendar under them"""
    s2,s3=s_('90b'),s_('90c'); cam=desk(1376,770,2050-80*li(a,b,t)); f=sheet(cam); hot=ss(s3+.5,s3+1.0,t); q=ss(a+.1,a+.8,t)
    for x,h,c,n,m,d in ((960,35,GRN,'35',35,1.9),(1700,50,BLUE,'50',13,.7)):
        y1=690; hh=h*8.4*q; f=fill(f,x-105,y1-hh,x+105,y1,cam,.85,c); f=pw(f,[box(x-105,y1-max(4,hh),x+105,y1)],cam,10); f=pnum(f,cam,n,190,x-250,y1-150,ss(a+.5,a+.9,t),1,c if n=='35' else INK); k=li(s2+.1,s2+.1+d,t)*m; sg=[]
        for i in range(35): cx,cy=x-176+(i%5)*88,800+(i//5)*70; f=fill(f,cx-36,cy-28,cx+36,cy+28,cam,.8*(1-.45*hot),c) if i<k else f; sg.append(box(cx-36,cy-28,cx+36,cy+28))
        f=pw(f,sg,cam,5,.8*ss(a+.5,a+1.1,t))
    if hot>0: f=pw(f,partm(arrow((1870,690-50*8.4),(1870,690-35*8.4),30),hot)[0],cam,14,1,REDP); f=pnum(f,cam,'15',170,2030,330,hot,1,REDP); f=pw(f,[pl((855,690-35*8.4),(1870,690-35*8.4))],cam,5,.6*hot,REDP)
    return f
def feel(t,a,b):
    """the feeling goes down, the result goes up"""
    cam=desk(1376,760,1900-90*li(a,b,t)); f=sheet(cam); k1=ss(a+.15,a+1.0,t); k2=ss(a+1.5,a+2.4,t); f=wash(f,HEART*270+pl((900,800)),cam,.75*k1,(84,92,222)); f=pw(f,partm([HEART*270+pl((900,800))],k1)[0],cam,11); f=pw(f,partm([pl((1230,480),(1230,1090)),pl((1170,1020),(1230,1100),(1290,1020))],k1)[0],cam,20,1,REDP)
    if k2>0:
        for i in range(4): h=110+i*120; f=fill(f,1500+i*110,1090-h*k2,1590+i*110,1090,cam,.85,GRN); f=pw(f,[box(1500+i*110,1090-h*k2,1590+i*110,1090)],cam,8)
        f=pw(f,partm([pl((2040,1090),(2040,480)),pl((1980,560),(2040,470),(2100,560))],k2)[0],cam,20,1,GRN)
    return f
def beads(t,a,b):
    """ten verses, a stop, and only then the next ten"""
    cam=desk(1376,760,2040-90*li(a,b,t)); f=sheet(cam); s=s_(147); X=[1376+(i-4.5)*140 for i in range(10)]
    f=pw(f,[pl((X[0]-60,560),(X[9]+60,560))],cam,7)
    for i,x in enumerate(X): q=ss(a+.7+i*.12,a+.95+i*.12,t); f=wash(f,circ(x,560,46),cam,.9*q,GRN); f=pw(f,[circ(x,560,46)],cam,9)
    f=pnum(f,cam,'10',230,1376,330,ss(a+1.7,a+2.1,t)); k=ss(s-.1,s+.4,t)
    if k>0: f=pw(f,[circ(x,1010,46)[j:j+4] for x in X for j in range(0,56,8)],cam,7,.6*k); f=pw(f,[pl((X[0]-60,1010),(X[9]+60,1010))],cam,5,.4*k); q=ss(s+.4,s+.9,t); f=pw(f,partm([wob((X[0]-90,790),(X[9]+90,790),seed=4)],q)[0],cam,22,1,REDP) if q>0 else f
    return f
def steps(t,a,b):
    cam=desk(1376,760,1950-110*li(a,b,t)); f=sheet(cam)
    for i in range(6): q=ss(a+.2+i*.32,a+.5+i*.32,t); x=760+i*210; f=fill(f,x,1120-(i+1)*110*q,x+205,1120,cam,.8*q,GRN if i%2 else BLUE); f=pw(f,[box(x,1120-(i+1)*110*q,x+205,1120)],cam,9,q)
    return f
def fivecards(t,a,b):
    cam=desk(1376,760,2000-100*li(a,b,t)); f=sheet(cam); o=(a+1.55,a+2.95,a+3.95)
    for i in range(5): q=ss(o[0]-.1+i*.13,o[0]+.2+i*.13,t); x=640+i*118; f=fill(f,x-46,680,x+46,840,cam,.85*q,GRN); f=pw(f,[box(x-46,680,x+46,840)],cam,8,q)
    q=ss(o[1]-.1,o[1]+.3,t); f=fill(f,1310,620,1560,900,cam,.6*q,BLUE); f=pw(f,[box(1310,620,1560,900)],cam,10,q); f=pw(f,partm([pl((1360,700),(1510,700)),pl((1360,760),(1510,760)),pl((1360,820),(1450,820))],q)[0],cam,9) if q>0 else f
    q=ss(o[2]-.1,o[2]+.7,t); N_=[]
    for i,(x,y) in enumerate(((1740,860),(1900,820),(2060,770))): N_+=[circ(x,y,40),pl((x+38,y),(x+38,y-190)),pl((x+38,y-190),(x+100,y-150))]
    return pw(f,partm(N_,q)[0],cam,13) if q>0 else f
def ticks(t,a,b):
    cam=desk(1376,760,1800-60*li(a,b,t)); f=sheet(cam)
    for i in range(5):
        x=1376+(i-2)*240; q=ss(a+.1+i*.2,a+.32+i*.2,t); f=pw(f,[box(x-92,640,x+92,880)],cam,10); f=fill(f,x-84,648,x+84,872,cam,.45*q*(i<4),GRN); f=pw(f,partm([pl((x-48,768),(x-10,812),(x+60,700))],q)[0],cam,15,1,GRN) if q>0 and i<4 else f
    return f
def dial(mins,d0=.1,d1=1.0,n=None,col=BLUE):
    def f(t,a,b): cam=desk(1376,780,1760-90*li(a,b,t)); return mini(sheet(cam),cam,1376,680 if n else 760,350,mins*ss(a+d0,a+d1,t),col,n,ss(a+d0+.3,a+d0+.7,t))
    return f
def nine(f,t,a,b):
    y=H*.885; q=ss(a+.1,a+.4,t); band=np.clip((yy-H*.80)/(H*.10),0,1)[...,None]*.50*q; f=f*(1-band)
    for i in range(9): x=W/2+(i-4)*118; on=ss(a+.5+i*.2,a+.75+i*.2,t); f=glow(f,[arc(x,y,24,24,0,360,40)],SC,4,.45*q); f=spot(f,x,y,34,1.1*on,(90,190,255))
    return f
RT=[pl((1385,560),(1385,700),(1370,900),(1390,1150),(1376,1330)),pl((1385,690),(1240,790),(1100,850),(930,870)),pl((1385,690),(1520,790),(1680,840),(1850,850)),pl((1380,820),(1260,960),(1140,1080)),pl((1380,830),(1500,980),(1620,1090))]
def rootglow(t,a,b):
    F4.trim(); cam=cm(lerp((.5,.42,.80),(.5,.58,.86),soft(li(a,b,t))),'roots'); return vig(view('roots',cam),.2)
def dim(k): return lambda f,t,a,b:f*k
def lamp(t,a,b): F4.trim(); cam=cm(lerp((.55,.5,.90),(.60,.55,.62),soft(li(a,b+.3,t))),'lampoff'); return vig(view('lampoff',cam),.25+.25*ss(a+.6,b,t))*(1-.22*ss(a+.8,b,t))
C_=(.5,.5,.96); SH=[]; LO=.3
def add(k,d,fn,x=LO): SH.append((fn,s_(k,d) if k else 0,x))
exec(open(HERE+'/shots.py').read())
SH.sort(key=lambda x:x[1]); ST=[x[1] for x in SH]
def shot(i,t): fn,a,_=SH[i]; b=SH[i+1][1] if i+1<len(SH) else T; return fn(t,a,b)
LIGHT=[i for i,x in enumerate(SH) if getattr(x[0],'nur',0)]; THR=set(LIGHT)|set(i+1 for i in LIGHT)      # pictures with the light come and go through plain warm light, never over a person
def frame(t):
    i=[k for k,x in enumerate(SH) if t>=x[1]-1e-6][-1]; f=shot(i,t); a,x=SH[i][1:]; x=max(x,.6) if i in THR else x
    if i in THR and i-1 in LIGHT and i in LIGHT and SH[i][2]<=.3: x=SH[i][2]
    if x and t<a+x: f=through(shot(i-1,t),f,li(a,a+x,t)) if i in THR and x>.3 else (lambda u:shot(i-1,t)*(1-u)+f*u)(ss(a,a+x,t))
    return np.clip(f*ss(-.02,.6,t)*(1-ss(T-1.6,T-.15,t)),0,255).astype(np.uint8)
if __name__=='__main__':
    os.makedirs(B,exist_ok=True)
    if sys.argv[1]=='--list':
        for i,x in enumerate(SH): print(i,round(x[1],2),round((SH[i+1][1] if i+1<len(SH) else T)-x[1],2))
        sys.exit()
    if sys.argv[1]=='--stills':
        for s in sys.argv[2:]: cv2.imwrite(f'{B}/s_{float(s):06.2f}.jpg',frame(float(s)),[1,88])
        sys.exit()
    if sys.argv[1]=='--mid':
        u=float(sys.argv[2]); a,b=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>3 else (0,len(SH))
        for i in range(a,min(b,len(SH))): e=SH[i+1][1] if i+1<len(SH) else T; t=SH[i][1]+(e-SH[i][1])*u; g=cv2.resize(frame(t),(480,270),interpolation=cv2.INTER_AREA); cv2.putText(g,f'{i} {t:.1f}',(8,262),0,.55,(0,0,0),3); cv2.putText(g,f'{i} {t:.1f}',(8,262),0,.55,(255,255,255),1); cv2.imwrite(f'{B}/m_{i:03d}.jpg',g,[1,86])
        sys.exit()
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,FR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-maxrate','9000k','-bufsize','14000k','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[1]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
