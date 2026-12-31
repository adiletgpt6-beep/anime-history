"""Film 5, "he knew the answer". usage: GEN=dir render.py OUT.mp4 [first last] | --stills t... | --mid part [from to] | --list
Living pictures and the pencil come from long-04/src/render.py, the sand and glow from long-01/src. Phrase times: config/times.json, the same for every voice. Only numbers and drawings on screen."""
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
# ---- drawings on the sheet ----
def box(x0,y0,x1,y1): return pl((x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0))
def fill(f,x0,y0,x1,y1,cam,al,col=BLUE): return wash(f,box(x0,y0,x1,y1),cam,al,col) if y1-y0>1 and x1-x0>1 and al>0 else f
def drop(x,y,r): a=np.linspace(math.radians(-35),math.radians(215),52); return np.vstack([pl((x,y-1.75*r)),np.stack([x+r*np.cos(a),y+r*np.sin(a)],1),pl((x,y-1.75*r))]).astype(np.float32)
FIRE=(40,140,240); ORA=(60,130,226); GREY=(150,150,150)
def dash(L,n=3): return [np.asarray(c[j:j+n],np.float32) for c in L for j in range(0,len(c)-n+1,2*n-1)]
def tree(x,y,s):
    """a tree in general: a round wavy crown and a trunk; it must not show which tree it is"""
    a=np.linspace(0,2*np.pi,150); r=s*(.90+.13*np.abs(np.sin(a*4.5+.5))); return [np.stack([x+r*np.cos(a+1.57),y+.86*r*np.sin(a+1.57)],1).astype(np.float32)]+[np.stack([np.linspace(x+q*.13*s,x+q*.19*s,26),np.linspace(y+.80*s,y+1.75*s,26)],1).astype(np.float32) for q in (-1,1)]
def riddle(count=False):
    """an empty dashed tree and a question; count = five seconds to think"""
    def f(t,a,b):
        cam=desk(1376,780,(1900 if count else 2050)-90*li(a,b,t)); f=sheet(cam); X=1000 if count else 1376; q=1 if count else ss(a+.1,a+1.3,t); L=dash(tree(X,640,330),4); n=int(len(L)*q); f=pw(f,L[:n],cam,12); f=pnum(f,cam,'?',330,X,640,1 if count else ss(a+1.0,a+1.5,t),1,REDP)
        if not count: return f
        s=E_[key(8)]+.15; d=t-s; k=min(5,max(0,d)); c=circ(1800,740,270); f=pw(f,[c],cam,9,.45)
        if k<5: f=pw(f,[arc(1800,740,270,270,-90+72*k,270,90)],cam,20,1,REDP)
        m=5-int(k) if k<5 else 0; return pnum(f,cam,str(m),300,1800,740,1,1,INK) if m else f
    return f
def star5(x,y,r): a=np.radians(np.arange(11)*36-90); q=np.where(np.arange(11)%2==0,r,.42*r); return np.stack([x+q*np.cos(a),y+q*np.sin(a)],1).astype(np.float32)
def moon(x,y,r): return np.vstack([arc(x,y,r,r,-60,-300,40),arc(x+.52*r,y,.86*r,.86*r,-263,-97,30)[::1]]).astype(np.float32)
def fish(x,y,r): u=np.linspace(0,1,24); return np.vstack([np.stack([x-r+1.6*r*u,y-.5*r*np.sin(np.pi*u)],1),pl((x+r,y-.45*r),(x+r,y+.45*r)),np.stack([x+.6*r-1.6*r*u,y+.5*r*np.sin(np.pi*u)],1)]).astype(np.float32)
def key_(x,y,r): return [circ(x-.5*r,y,.36*r),pl((x-.14*r,y),(x+.9*r,y)),pl((x+.62*r,y),(x+.62*r,y+.3*r)),pl((x+.86*r,y),(x+.86*r,y+.36*r))]
def pair(mode):
    """two cards: star and night. 0 both are shown, 1 only the first, the second is a question, 2 the guesses are wrong and then the right one comes"""
    def f(t,a,b):
        cam=desk(1376,760,1850-90*li(a,b,t)); f=sheet(cam); x0,x1=1010,1742
        for x,d in ((x0,0),(x1,.35)): q=ss(a+d,a+d+.4,t) if mode<2 else 1; f=fill(f,x-250,440,x+250,1080,cam,.30*q,(200,190,170)); f=pw(f,partm([box(x-250,440,x+250,1080)],q)[0],cam,11)
        k=ss(a+.25,a+.7,t) if mode<2 else 1; D=star5(x0,760,165); f=wash(f,D,cam,.9*k,(50,190,240)); f=pw(f,partm([D],k)[0],cam,10); N=moon(x1-30,760,165)
        if mode==0: k=ss(a+.7,a+1.2,t); f=wash(f,N,cam,.85*k,(150,90,50)); return pw(f,partm([N],k)[0],cam,10)
        if mode==1: return pnum(f,cam,'?',380,x1,770,ss(a+.6,a+1.0,t),1,REDP)
        L=b-a; c=a+L*.62; W_=[[fish(x1,760,170)],key_(x1,760,190)]; X_=[pl((x1-190,570),(x1+190,950)),pl((x1+190,570),(x1-190,950))]
        for i,(p,q) in enumerate(((a+.1,a+L*.33),(a+L*.33,c))):
            if p<=t<q: f=pw(f,partm(W_[i],ss(p,p+.3,t))[0],cam,10); f=pw(f,partm(X_,ss(p+.45,p+.7,t))[0],cam,20,1,REDP)
        k=ss(c,c+.5,t); f=wash(f,N,cam,.85*k,(150,90,50)); return pw(f,partm([N],k)[0],cam,10) if k>0 else f
    return f
def times2(t,a,b):
    """the same time for both: the first learn all of it, the second guess more than half of it"""
    cam=desk(1376,760,2050-90*li(a,b,t)); f=sheet(cam); s1,s2=s_(58),s_(59); x0,x1=760,2080; q=ss(a+.1,a+1.0,t)
    for y,s,part in ((560,s1,0),(960,s2,.6)):
        p=person(590,y+10,150); f=pw(f,partm(p,q)[0],cam,10); f=pw(f,partm([box(x0,y-90,x1,y+90)],q)[0],cam,11); k=ss(s+.2,s+1.9,t); X=x0+(x1-x0)*k; m=x0+(x1-x0)*part
        if part: f=fill(f,x0,y-90,min(X,m),y+90,cam,.9,ORA)
        if X>m: f=fill(f,m,y-90,X,y+90,cam,.9,BLUE)
        if part:
            for i in range(4): f=pnum(f,cam,'?',150,x0+(m-x0)*(i+.5)/4,y,ss(s+.3+i*.27,s+.6+i*.27,t),1,INK)
    return f
def memo(t,a,b):
    """what is remembered: the second group about ten per cent more"""
    cam=desk(1376,760,1900-80*li(a,b,t)); f=pw(sheet(cam),[pl((800,1130),(1960,1130))],cam,10); H1=560
    for x,h,c,d in ((1130,H1,BLUE,.05),(1630,H1*1.12,ORA,.35)): q=ss(a+d,a+d+.8,t); f=fill(f,x-130,1130-h*q,x+130,1130,cam,.88,c); f=pw(f,[box(x-130,1130-max(4,h*q),x+130,1130)],cam,11,ss(a+d,a+d+.2,t))
    k=ss(a+1.0,a+1.4,t); f=pw(f,dash([np.stack([np.linspace(1000,1780,40),np.full(40,1130-H1)],1)],2),cam,8,k,REDP); return pnum(f,cam,'10%',170,1980,520,ss(a+1.1,a+1.6,t),1,REDP)
def sun(x,y,r,k=1): return [circ(x,y,r*.6,k)]+[pl((x+math.cos(i*math.pi/4)*r*.78,y+math.sin(i*math.pi/4)*r*.78),(x+math.cos(i*math.pi/4)*r*1.08,y+math.sin(i*math.pi/4)*r*1.08)) for i in range(8)]
def daynight(t,a,b):
    """a day and a half: a day, a night, and once more a day"""
    cam=desk(1376,760,1950-90*li(a,b,t)); f=sheet(cam)
    for i,x in enumerate((790,1376,1962)):
        q=ss(a+.2+i*.5,a+.7+i*.5,t)
        if i==1: N=moon(x-20,740,150); f=wash(f,N,cam,.85*q,(150,90,50)); f=pw(f,partm([N],q)[0],cam,10)
        else: f=wash(f,circ(x,740,96),cam,.9*q,(50,190,240)); f=pw(f,partm(sun(x,740,160),q)[0],cam,10)
        if i: f=pw(f,arrow((x-410,740),(x-190,740),30)[:2] and [pl((x-400,740),(x-200,740)),pl((x-245,700),(x-196,740),(x-245,780))],cam,10,q)
    return f
LX,L3,LB=660,(1180,1440,1700),900; LL=390; LH=(270,390,530)
def lines(f,cam,k0=1,k3=1,good=0,al=1):
    f=pw(f,partm([pl((LX,LB),(LX,LB-LL))],k0)[0],cam,20,al)
    if k3>0:
        for i,(x,h) in enumerate(zip(L3,LH)): q=li(i*.25,i*.25+.5,k3); f=pw(f,partm([pl((x,LB),(x,LB-h))],q)[0],cam,20,al); f=pnum(f,cam,str(i+1),160,x,LB+115,q,al)
        if good>0: f=pw(f,partm([box(L3[1]-105,LB-LL-70,L3[1]+105,LB+200)],good)[0],cam,14,1,GRN)
    return f
def asch(t,a,b):
    """76-81: one line on the left, three on the right, two seconds to look, the second one is right"""
    cam=desk(1300,730,1900-70*li(a,b,t)); return lines(sheet(cam),cam,ss(s_(77)+.1,s_(77)+.8,t),ss(s_(78)+.1,s_(78)+1.0,t),ss(s_(81)+.0,s_(81)+.5,t))
def onlylines(t,a,b):
    """because of these simple lines"""
    cam=desk(1230,700,1750-260*li(a,b,t)); return lines(sheet(cam),cam)
def votes(k=(85,86,87),me=0):
    """the others name the third line one after another; me = our own turn, all the arrows already point there"""
    def f(t,a,b):
        cam=desk(1290,800,2060-60*li(a,b,t)); f=lines(sheet(cam),cam); f=pw(f,[box(L3[2]-105,LB-LH[2]-60,L3[2]+105,LB+275)],cam,13,.9 if me else ss(s_(k[0])+.5,s_(k[0])+.9,t),REDP)
        for i in range(3):
            x=610+i*200; q=1 if me else ss(s_(k[i]),s_(k[i])+.4,t); p=person(x,1255,150); f=wash(f,p[0],cam,.8*q,GREY); f=pw(f,partm(p,q)[0],cam,9) if q>0 else f; u=1 if me else ss(s_(k[i])+.4,s_(k[i])+.9,t); e=(L3[2]-130,LB+195+i*30); h=(x+16,1138)
            if u>0: v=np.array(e)-np.array(h); v=v/np.hypot(*v); n=np.array((-v[1],v[0])); f=pw(f,partm([pl(h,e),pl(tuple(np.array(e)-v*46+n*30),e,tuple(np.array(e)-v*46-n*30))],u)[0],cam,12,1,REDP)
        if me: q=ss(a+.1,a+.5,t); p=person(1260,1290,130); f=wash(f,p[0],cam,.9*q,(60,190,240)); f=pw(f,partm(p,q)[0],cam,12); f=pnum(f,cam,'?',170,1410,1290,q*(.0+ss(a+.3,a+.7,t)),1,REDP)
        return f
    return f
def hundred1(t,a,b):
    """less than one mistake in a hundred"""
    cam=desk(1376,760,2100-90*li(a,b,t)); f=sheet(cam); M=mat(cam); m=np.zeros((H,W),np.uint8); k=ss(a,a+.7,t)*100; Q=[(1376+(i%20-9.5)*78,520+(i//20)*110) for i in range(100)]
    for i,(x,y) in enumerate(Q):
        if i<k: c=circ(x,y,27)@M[:,:2].T+M[:,2]; cv2.fillPoly(m,[np.round(c*8).astype(np.int32)],255,cv2.LINE_AA,3)
    z=(m.astype(np.float32)/255*(.8+.1*grain(cam)))[...,None]*.8; f=f*(1-z)+C(*BLUE)*z; x,y=Q[73]; q=ss(a+.7,a+1.1,t); f=wash(f,circ(x,y,30),cam,1.6*q,REDP); f=pw(f,partm([circ(x,y,58)],q)[0],cam,9,1,REDP); return f
def third(t,a,b):
    """more than a third"""
    cam=desk(1376,760,1700-80*li(a,b,t)); f=sheet(cam); R_=390; q=ss(a+.1,a+.7,t); k=ss(a+1.2,a+2.3,t)*.37; c=(1376,760); sec=lambda u:np.vstack([pl(c),arc(c[0],c[1],R_,R_,-90,-90+360*u,80),pl(c)]).astype(np.float32)
    f=wash(f,circ(c[0],c[1],R_),cam,.5*q,BLUE); f=wash(f,sec(k),cam,1.1,REDP) if k>.01 else f; f=pw(f,partm([circ(c[0],c[1],R_)],q)[0],cam,12); return pw(f,[pl(c,(c[0]+math.cos(math.radians(-90+i*120))*R_,c[1]+math.sin(math.radians(-90+i*120))*R_)) for i in range(3)],cam,9,ss(a+.8,a+1.3,t))
def of4(last=False):
    """three of four agreed at least once; the fourth never"""
    def f(t,a,b):
        cam=desk(1376,760,1950-90*li(a,b,t)); f=sheet(cam)
        for i in range(4):
            x=1376+(i-1.5)*350; p=person(x,760,330); q=1 if last else ss(a+.0+i*.12,a+.4+i*.12,t); col=(REDP if i<3 else (GRN if last else GREY)); k=(1 if last else ss(a+.3+i*.22,a+.6+i*.22,t)) if i<3 else (ss(a+.4,a+1.0,t) if last else .6*q); al=.35 if last and i<3 else .85
            f=wash(f,np.vstack([p[1],p[1][:1]]),cam,al*k,col); f=wash(f,p[0],cam,al*k,col); f=pw(f,partm(p,q)[0],cam,11,.4 if last and i<3 else 1)
        return f
    return f
def quarter4(back=False):
    """four times fewer mistakes; when the ally goes over, they are back"""
    def f(t,a,b):
        cam=desk(1376,760,1850-90*li(a,b,t)); f=pw(sheet(cam),[pl((860,1130),(1900,1130))],cam,10); H1=600; h=H1*(1 if back is False else .25); k=ss(a+.5,a+1.5,t); h=H1*(1-.75*k) if not back else H1*(.25+.65*ss(a+1.6,a+2.5,t)); q=1 if back else ss(a,a+.4,t)
        f=fill(f,1376-170,1130-h*q,1376+170,1130,cam,.92,REDP); f=pw(f,[box(1376-170,1130-h*q,1376+170,1130)],cam,12); f=pw(f,dash([box(1376-170,1130-H1,1376+170,1130-h) if 0 else np.stack([np.linspace(1150,1602,24),np.full(24,1130-H1)],1)],2),cam,7,.6*q)
        return pw(f,partm([pl((1376-170,1130-H1*i/4),(1376+170,1130-H1*i/4)) for i in (1,2,3)],1)[0],cam,6,.5*q)
    return f
def stopw(t,a,b):
    """a stop watch: one second goes by"""
    cam=desk(1376,760,1700-60*li(a,b,t)); f=sheet(cam); s=E_[key(152)]+.02; k=li(s,s+1.0,t); q=ss(a,a+.4,t); f=wash(f,np.vstack([pl((1376,790)),arc(1376,790,330,330,-90,-90+360*k,80),pl((1376,790))]).astype(np.float32),cam,.85,REDP) if k>.01 else f
    f=pw(f,[circ(1376,790,360),pl((1330,395),(1422,395)),pl((1376,398),(1376,430))],cam,14,q); f=pw(f,[pl((1376+math.cos(i*math.pi/6)*318,790+math.sin(i*math.pi/6)*318),(1376+math.cos(i*math.pi/6)*350,790+math.sin(i*math.pi/6)*350)) for i in range(12)],cam,8,q); g=math.radians(-90+360*k); f=pw(f,[pl((1376,790),(1376+math.cos(g)*290,790+math.sin(g)*290))],cam,15,q); return pnum(f,cam,'1',300,1950,790,ss(s+.75,s+1.0,t),1,REDP)
def pupils(t,a,b):
    """six or seven pupils take more than half of the talking time"""
    cam=desk(1376,780,2100-90*li(a,b,t)); f=sheet(cam); P_=[(1376+(i%10-4.5)*150,430+(i//10)*190) for i in range(30)]; HOT={2,7,11,14,18,23,25}; q=ss(a,a+.7,t)*30; u=ss(a+2.6,a+3.4,t); L=[]
    for i,(x,y) in enumerate(P_):
        if i<q:
            p=person(x,y,130); L+=p
            if i in HOT: f=wash(f,p[0],cam,1.2*u,ORA); f=wash(f,np.vstack([p[1],p[1][:1]]),cam,1.0*u,ORA)
    f=pw(f,L,cam,7); k=ss(a+1.3,a+2.4,t); x0,x1=700,2052; f=pw(f,[box(x0,1080,x1,1220)],cam,10,ss(a+.6,a+1.0,t)); f=fill(f,x0,1080,x0+(x1-x0)*.57*k,1220,cam,.95,ORA); return pw(f,[pl(((x0+x1)/2,1050),((x0+x1)/2,1250))],cam,9,ss(a+1.0,a+1.3,t),REDP)
def count3(k,step=.98,d=.15):
    """silence: 1, 2, 3"""
    def f(t,a,b):
        cam=desk(1376,760,1900-80*li(a,b,t)); f=sheet(cam); s=E_[key(k)]+d
        for i in range(3): x=1376+(i-1)*520; q=ss(s+i*step,s+i*step+.3,t); f=pw(f,[circ(x,760,190)],cam,9,ss(a+i*.1,a+.3+i*.1,t)*.5); f=wash(f,circ(x,760,190),cam,.7*q,(80,190,240)); f=pnum(f,cam,str(i+1),260,x,760,q)
        return f
    return f
def roles(t,a,b):
    """three roles: the one who asks, the second voice, the one who knows and is silent"""
    cam=desk(1376,760,2050-90*li(a,b,t)); f=sheet(cam)
    for i in range(3):
        x=1376+(i-1)*560; q=ss(a+.5+i*.45,a+.9+i*.45,t); f=wash(f,circ(x,760,220),cam,.55*q,((80,190,240),(176,118,40),GRN)[i]); f=pw(f,partm([circ(x,760,220)],q)[0],cam,11)
        if i==0: f=pnum(f,cam,'?',300,x,765,ss(a+.8,a+1.2,t))
        elif q>0:
            u=ss(a+.8+i*.45,a+1.2+i*.45,t); p=person(x-(62 if i==1 else 0),790,230); f=pw(f,partm(p,u)[0],cam,10)
            if i==1: f=pw(f,partm([arc(x+20,700,r,r,-50,50,16) for r in (50,90,130)],u)[0],cam,10)
            else: f=pw(f,[pl((x-26,712),(x+26,712))],cam,9,u,REDP)
    return f
def twice(t,a,b):
    """the knowledge was there the first time too, but the light came with the second question"""
    cam=desk(1376,760,2000-90*li(a,b,t)); f=sheet(cam); s1,s2=s_(140),s_(141)
    for i,(x,s) in enumerate(((930,s1),(1700,s2))):
        q=ss(s+(.1 if i==0 else .0),s+.5,t); f=pnum(f,cam,'?',230,x,430,q,1,REDP); f=pw(f,[pl((x,570),(x,680)),pl((x-34,645),(x,684),(x+34,645))],cam,10,q,REDP); L=[np.stack([x+170*np.cos(np.linspace(0,math.pi,30)),1060+90*np.sin(np.linspace(0,math.pi,30))],1).astype(np.float32),pl((x-170,1060),(x+170,1060))]; f=wash(f,np.vstack(L),cam,.7*q,(70,110,170)); f=pw(f,partm(L,q)[0],cam,11); r=(26 if i==0 else 105)*ss(s+.5,s+1.0,t); D=drop(x,1040-r,max(1,r)); f=wash(f,D,cam,1.1,FIRE) if r>2 else f; f=pw(f,[D],cam,9) if r>2 else f
        if i==1 and r>60: f=pw(f,[pl((x+math.cos(g)*200,890+math.sin(g)*200),(x+math.cos(g)*265,890+math.sin(g)*265)) for g in np.radians([-150,-122,-58,-30])],cam,9,ss(s+.9,s+1.3,t),ORA)
    return f
def ten(t,a,b):
    """ten people, the last one is the youngest"""
    cam=desk(1376,760,2150-90*li(a,b,t)); f=sheet(cam); s=s_(25)
    for i in range(10):
        r=64 if i<9 else 36; x=1290+(i-4.5)*138; q=ss(s+.1+i*.09,s+.35+i*.09,t); D=drop(x,880-r,r); u=ss(s+1.9,s+2.3,t) if i==9 else 0; f=wash(f,D,cam,.9*q,FIRE if i<9 else (70,170,250)); f=pw(f,partm([D],q)[0],cam,9)
        if i==9: f=pw(f,partm([circ(x,832,86)],u)[0],cam,11,1,REDP) if u>0 else f
    return pnum(f,cam,'10',260,1376,1130,ss(s+.9,s+1.3,t))
def cent(t,a,b):
    """fourteen centuries, stone by stone"""
    cam=desk(1376,760,2050-90*li(a,b,t)); f=sheet(cam); s=a; sg=[]
    for i in range(14): x=1376+(i-6.5)*112; q=ss(s+.1+i*.08,s+.3+i*.08,t); c=circ(x,800+18*math.sin(i*1.7),44); f=wash(f,c,cam,.85*q,(70,130,190)); sg+=partm([c],q)[0] if q>0 else []
    return pnum(pw(f,sg,cam,9),cam,'14',300,1376,500,ss(s+1.0,s+1.4,t))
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
