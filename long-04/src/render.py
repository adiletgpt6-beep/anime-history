"""Film 2, the ship. usage: GEN=dir render.py OUT.mp4 [first last] | --stills t... | --mid part [from to] (one small frame of every shot) | --list
Picture engine and pencil/sand drawing come from long-01/src. Phrase times: config/times.json, the same for every voice. Only numbers and drawings on screen."""
import sys,os,math,json,subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/../../long-01/src')
import numpy as np,cv2
from ch1_render import *
import ch1_render as c1
from ch23_render import pnum,scr,zoom,sat,tipglow,through
from ch49_render import lerp,soft,partm,pw,arc,pl,dens,sandw,RED
ZZ=json.load(open(HERE+'/../config/times.json')); S,T=ZZ['S'],ZZ['T']; FR=round(T*FPS); B=HERE+'/../build'; SC=(W/2,H/2,W)
s_=lambda k,d=0:S['s%03d'%k]+d
def keep(d,n):
    while len(d)>n: d.pop(next(iter(d)))
def trim():
    k=[x for x in c1._i if isinstance(x,str) and x not in('desk','sand','h','tip','hand')]
    while len(k)>12: c1._i.pop(k.pop(0))
# ---- living pictures: the motion of the 480p clip moves the sharp 2K drawing; where the clip shows something new, the clip itself is seen ----
_v={}
def lv(n):
    if n not in _v:
        keep(_v,3); v=cv2.VideoCapture(f'{G}/{n}.mp4'); f=[]
        while 1:
            ok,x=v.read()
            if not ok: break
            f.append(x)
        _v[n]=(f,{},cv2.resize(img(n),(f[0].shape[1],f[0].shape[0]),interpolation=cv2.INTER_AREA))
    return _v[n]
DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g8=lambda a:cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
def flow(n,k):
    f,c,s=lv(n)
    if k not in c:
        keep(c,3); F=DIS.calc(g8(f[k]),g8(s),None); F=cv2.GaussianBlur(np.dstack([cv2.medianBlur(F[...,0],5),cv2.medianBlur(F[...,1],5)]),(0,0),1.6); h,w=s.shape[:2]; gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); wp=cv2.remap(s,gx+F[...,0],gy+F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); d=f[k].astype(np.float32)-wp; e=np.maximum(cv2.GaussianBlur(np.abs(d).max(2),(0,0),3.2),cv2.GaussianBlur(cv2.dilate(cv2.GaussianBlur(np.abs(d).max(2),(0,0),.9),np.ones((9,9))),(0,0),3)*.55)
        big=cv2.GaussianBlur(np.hypot(F[...,0],F[...,1]),(0,0),5); gr=cv2.GaussianBlur(sum(np.abs(cv2.Sobel(F[...,i],cv2.CV_32F,1-j,j,ksize=3))/8 for i in (0,1) for j in (0,1)).astype(np.float32),(0,0),4); ok=(1-np.clip((e-15)/18,0,1))*(1-np.clip((big-9)/9,0,1))*(1-np.clip((gr-.22)/.3,0,1)); c[k]=(F,cv2.GaussianBlur(d*ok[...,None],(0,0),9),cv2.GaussianBlur(ok.astype(np.float32),(0,0),2.2))
    return c[k]
def live(n,q,cam):
    f,_,s=lv(n); q=min(max(q,0),len(f)-1.001); k=int(q); u=q-k; A_,B_=flow(n,k),flow(n,min(k+1,len(f)-1)); F,D,O=(a*(1-u)+b*u for a,b in zip(A_,B_)); h,w=s.shape[:2]; H0,W0=img(n).shape[:2]; cx,cy,cw=cam; z=cw/W; sx,sy=w/W0,h/H0
    px=(xx-W/2)*z+cx; py=(yy-H/2)*z+cy; mx,my=((px+.5)*sx-.5).astype(np.float32),((py+.5)*sy-.5).astype(np.float32); r=lambda a:cv2.remap(a.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    o=r(O)[...,None]; FF=r(F); hi=cv2.remap(img(n),(px+FF[...,0]/sx).astype(np.float32),(py+FF[...,1]/sy).astype(np.float32),cv2.INTER_CUBIC if z<1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)+r(D)
    if o.min()<.97: b=cv2.remap(f[k] if u<.5 else f[min(k+1,len(f)-1)],mx,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); b=np.clip(b+(b-cv2.GaussianBlur(b,(0,0),2.6))*.85,0,255); hi=hi*o+b*(1-o)
    return hi
def cm(p,n): return fit(n,(p[0]*2752,p[1]*1536,p[2]*2752),(16,40))
def fin(g,t,a,b,num_,fx):
    if fx: g=fx(g,t,a,b)
    for q in (num_ if isinstance(num_,list) else [num_] if num_ else []): s,z,x,y,d=q; g=num(g,s,z,W*x,H*y,ss(a+d,a+d+.3,t))
    return g
def K(n,p=(.5,.5,.96),q=None,off=2,rate=None,v=.2,num_=None,fx=None,end=70):
    """clip; p,q = centre and width in parts of the picture, off..end = its frames; long shots play slower"""
    q=q or (p[0],p[1],p[2]*.93)
    def f(t,a,b): trim(); r=rate or min(1,(end-off)/24/(b-a+.45)); return fin(vig(live(n,off+(t-a+.12)*24*r,cm(lerp(p,q,soft(li(a,b+.3,t))),n)),v),t,a,b,num_,fx)
    return f
def P(n,p=(.5,.5,.96),q=None,v=.2,num_=None,fx=None):
    q=q or (p[0],p[1],p[2]*.9)
    def f(t,a,b): trim(); return fin(vig(view(n,cm(lerp(p,q,soft(li(a,b+.3,t))),n)),v),t,a,b,num_,fx)
    return f
# ---- drawing on the sheet ----
BLUE=(176,118,40); INK=(50,48,54); REDP=(40,44,196)
def desk(x,y,w): return fit('desk',(x,y,w))
def sheet(cam,v=.38): return vig(view('desk',cam),v)
def wash(f,poly,cam,al,col=BLUE):
    if al<=0: return f
    M=mat(cam); q=np.asarray(poly,np.float32)@M[:,:2].T+M[:,2]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(np.clip(q,-4000,6000)*8).astype(np.int32)],255,cv2.LINE_AA,3); m=cv2.GaussianBlur(m,(0,0),1.6).astype(np.float32)/255; m=(m*(.80+.10*grain(cam))*al)[...,None]; m=np.clip(m,0,1); return f*(1-m)+(f*C(*col)/255*1.15+C(*col)*.12)*m
def circ(x,y,r,k=1,a0=-90): return arc(x,y,r,r,a0,a0+360*k+(8 if k>=1 else 0),max(8,int(90*k)))
def pen(f,cam,segs,k,w=8,col=INK,hand=True,lift=0,sc=.62):
    o,tip=partm(segs,k); f=pw(f,o,cam,w,1,col); return put_hand(f,cam,tip,lift+(1.2*(k>=1)),sc=sc) if hand else f
def arrow(p,q,h=26):
    p,q=np.array(p,np.float32),np.array(q,np.float32); d=(q-p)/np.hypot(*(q-p)); n=np.array([-d[1],d[0]]); return [np.array([p,q]),np.array([p+d*h+n*h*.55,p,p+d*h-n*h*.55]),np.array([q-d*h+n*h*.55,q,q-d*h-n*h*.55])]
def pt(k,a,b): return li(a,b,k)
CX0,CY0=1376,760
# the ship made of lines
def ship(x,y,s):
    u=np.linspace(0,1,24)[:,None]; bz=lambda a,b,c,d:(1-u)**3*np.array(a)+3*(1-u)**2*u*np.array(b)+3*(1-u)*u*u*np.array(c)+u**3*np.array(d); L=[np.vstack([bz((-1,-.12),(-.95,.45),(-.7,.5),(-.2,.5)),bz((-.2,.5),(.5,.5),(.85,.3),(1.2,-.32))]),bz((-1,-.12),(-.4,.06),(.5,.06),(1.2,-.32)),pl((-.38,.0),(-.38,-1.12)),pl((.38,-.02),(.38,-1.0)),np.vstack([pl((-.95,-.30)),pl((-.22,-1.25)),bz((-.22,-1.25),(-.02,-.8),(.02,-.5),(.12,-.24)),bz((.12,-.24),(-.3,-.16),(-.6,-.18),(-.95,-.30))]),np.vstack([pl((.16,-.34)),pl((.55,-1.1)),bz((.55,-1.1),(.72,-.8),(.82,-.6),(.98,-.36)),bz((.98,-.36),(.7,-.24),(.4,-.25),(.16,-.34))]),np.stack([np.linspace(-1.55,1.65,70),.30+.035*np.sin(np.linspace(0,26,70))],1)]
    return [dens(np.asarray(q,np.float32)*s+pl((x,y)),9.) for q in L]
SH1=ship(1330,900,430)
def sandship(k0,k1,z0=1.0,z1=.88,glowk=None):
    def f(t,a,b):
        cam=fit('sand',(1376,790,2400*(z0+(z1-z0)*li(a,b,t)))); k=ss(a+k0,a+k1,t) if k1 else 1; o,tip=partm(SH1,k); g=vig(sandw(c1.shade(view('sand',cam),t),o,cam,22),.24)
        if k1 and 0<k<1: g=tipglow(g,tip,cam,60,.22)
        if glowk is not None: g=glow(g,o,cam,10,.75*ss(a+glowk,a+glowk+.5,t))
        return g
    return f
def hole0(t,a,b):
    cam=desk(1376,760,1900-120*li(a,b,t)); return pen(sheet(cam),cam,[circ(CX0,CY0,210)],ss(a+.15,b-.05,t),9)
def five(t,a,b):
    cam=desk(1376,860,1900-80*li(a,b,t)); f=pw(sheet(cam),[circ(CX0,CY0,210)],cam,9); k=ss(a+.05,a+.5,t); f=wash(f,circ(CX0,CY0,206),cam,.35); o,_=partm(arrow((CX0-205,CY0+290),(CX0+205,CY0+290)),k); f=pw(f,o,cam,7); return pnum(f,cam,'5',230,CX0,CY0+440,ss(a+.15,a+.5,t))
def section(t,a,b):
    s=a; cam=desk(1400,740,1950-110*li(a,b,t)); f=sheet(cam); u=np.linspace(0,math.pi,60); hull=np.stack([1280-520*np.cos(u),420+620*np.sin(u)**.75],1).astype(np.float32); y0=560; yh=930; xh=1280+520*math.cos(math.asin(((yh-420)/620)**(1/.75)))
    wl=[np.stack([np.linspace(560,772,24),y0+7*np.sin(np.linspace(0,14,24))],1),np.stack([np.linspace(1790,2150,30),y0+7*np.sin(np.linspace(0,18,30))],1)]
    f=wash(f,np.vstack([[(560,1240),(560,y0)],hull[(hull[:,1]>y0)],[(2150,y0),(2150,1240)]]),cam,.5*ss(a+.7,a+1.5,t)); f=pw(f,[hull],cam,13); o,_=partm(wl,ss(a+.5,a+1.1,t)); f=pw(f,o,cam,7); f=pw(f,[circ(xh,yh,26)],cam,9,ss(a+.1,a+.3,t),REDP)
    x=xh+230; k=ss(a+.8,a+1.5,t); o,_=partm([pl((xh+40,yh),(x+30,yh))]+arrow((x,y0+6),(x,yh)),k); f=pw(f,o,cam,7); return pnum(f,cam,'2',230,x+130,(y0+yh)/2,ss(a+.8,a+1.15,t))
def tub(x,y,s): return [np.array([(-1.1,-.45),(-.92,.42),(-.78,.55),(.78,.55),(.92,.42),(1.1,-.45),(-1.1,-.45)],np.float32)*s+pl((x,y)),np.array([(-1.18,-.45),(1.18,-.45)],np.float32)*s+pl((x,y)),np.array([(-.66,.55),(-.72,.76)],np.float32)*s+pl((x,y)),np.array([(.66,.55),(.72,.76)],np.float32)*s+pl((x,y))]
def tubs(t,a,b):
    cam=desk(1376,760,1980-120*li(a,b,t)); f=sheet(cam); at=(1.2,1.95,2.7)
    for i in range(3):
        x=800+i*576; y=800; q=ss(a+.15+i*.22,a+.55+i*.22,t); o,_=partm(tub(x,y,225),q); h=ss(a+at[i],a+at[i]+.75,t)*(.86 if i<2 else .74)
        if h>0: yb=.52; yt=yb-.92*h; e=lambda v:(1.1-(v+.45)/.87*.18 if v<.42 else .86)*.985; f=wash(f,np.array([(-e(yt),yt),(-.90,.40),(-.76,yb),(.76,yb),(.90,.40),(e(yt),yt)],np.float32)*225+pl((x,y)),cam,.85)
        f=pw(f,o,cam,8)
    return pnum(f,cam,'3',240,1376,400,ss(a+2.2,a+2.6,t))
DR=400
def sector(m0,m1,r=DR): return np.vstack([pl((CX0,CY0)),arc(CX0,CY0,r,r,-90+m0*6,-90+m1*6,80)])
def dial(f,cam,mins,col,al=.8,n=None,nk=1,ncol=INK):
    if mins>.2: f=wash(f,sector(0,mins),cam,al,col)
    tk=[pl((CX0+math.cos(i*math.pi/6)*(DR-(46 if i%3==0 else 26)),CY0+math.sin(i*math.pi/6)*(DR-(46 if i%3==0 else 26))),(CX0+math.cos(i*math.pi/6)*(DR-8),CY0+math.sin(i*math.pi/6)*(DR-8))) for i in range(12)]; f=pw(f,[circ(CX0,CY0,DR)],cam,11); f=pw(f,tk,cam,8); g=math.radians(-90+mins*6); f=pw(f,[pl((CX0,CY0),(CX0,CY0-DR*.8)),pl((CX0,CY0),(CX0+math.cos(g)*DR*.86,CY0+math.sin(g)*DR*.86))],cam,12)
    return pnum(f,cam,n,250,CX0+690,CY0,nk,1,ncol) if n else f
def d45(t,a,b): cam=desk(1530,760,1950-110*li(a,b,t)); return dial(sheet(cam),cam,45*ss(a+.3,a+1.9,t),BLUE,.8,'45',ss(a+1.2,a+1.7,t))
def dask(t,a,b): cam=desk(1376,760,1560-120*li(a,b,t)); return dial(sheet(cam),cam,45,BLUE,.8*(.75+.25*math.cos((t-a)*5)))
def dhalf(t,a,b): cam=desk(1376,760,1440-30*li(a,b,t)); return dial(sheet(cam),cam,45-22.5*ss(a+.05,a+.5,t),BLUE,.8)
def dno(t,a,b):
    cam=desk(1376,760,1410); f=dial(sheet(cam),cam,22.5,BLUE,.8); k=ss(a+.05,a+.32,t); o,_=partm([wob((CX0-300,CY0-260),(CX0+300,CY0+270),seed=1),wob((CX0+290,CY0-270),(CX0-290,CY0+260),seed=2)],k); return pw(f,o,cam,26,1,REDP)
def d11(t,a,b): cam=desk(1530,760,1900-200*li(a,b,t)); return dial(sheet(cam),cam,45-34*ss(a+.05,a+.95,t),(60,70,214),.85,'11',ss(a+.6,a+1.0,t),REDP)
XA,XB,YC,RA=870,1660,760,190
def circles(t,a,b):
    cam=desk(1376,760,2050-120*li(a,b,t)); f=sheet(cam); k1=ss(a+.45,a+1.45,t); k2=ss(a+1.95,a+3.05,t); A_,B_=circ(XA,YC,RA),circ(XB,YC,2*RA); f=wash(f,A_,cam,.75*ss(a+1.3,a+1.7,t))
    if k1<1: return pen(f,cam,[A_],k1,10)
    f=pw(f,[A_],cam,10); return pen(f,cam,[B_],k2,10) if k2>0 else put_hand(f,cam,lerp(tuple(A_[-1]),tuple(B_[0]),ss(a+1.45,a+1.95,t)),1,sc=.62)
def quarter(i,n=60):
    g=np.linspace(0,1,n); c=np.array((XB,YC),np.float32); a0=-90+90*i; R_=2*RA*.985; return np.vstack([[c+(np.array((math.cos(math.radians(a0)),math.sin(math.radians(a0))))*R_)*u for u in np.linspace(0,1,15,endpoint=False)],arc(XB,YC,R_,R_,a0,a0+90,30),[c+(np.array((math.cos(math.radians(a0+90)),math.sin(math.radians(a0+90))))*R_)*u for u in np.linspace(1,0,15)]]).astype(np.float32)
def small(i,n=60):   # the same area as a circle, points begin on the side of the middle
    a0=-90+90*i+45+180; return arc(XA,YC,RA,RA,a0,a0+360,n)
def four_in(t,a,b,at=(1.55,1.85,2.15,2.45),d=.55):
    cam=desk(1376,760,1930-60*li(a,b,t)); f=sheet(cam); f=wash(f,circ(XA,YC,RA),cam,.75); cs=((176,118,40),(190,140,64),(160,100,34),(184,130,54))
    for i in range(4):
        u=ss(a+at[i],a+at[i]+d,t)
        if u>0: q=small(i)*(1-u)+quarter(i)*u; q=q+pl((0,-150*math.sin(math.pi*u))); f=wash(f,q,cam,.78,cs[i]); f=pw(f,[np.vstack([q,q[:1]])],cam,5,.7)
    return pw(f,[circ(XA,YC,RA),circ(XB,YC,2*RA)],cam,10)
def streams(t,a,b):
    cam=desk(1376,760,1870-60*li(a,b,t)); f=sheet(cam); y=520; r=105; xa,xb=900,1690
    def st(f,x,k,i): 
        if k<=0: return f
        y1=y+20+(1300-y)*k; Y_=np.linspace(y+10,y1,40); w=30; ph=t*9+i; L_=np.stack([x-w+7*np.sin(Y_/46-ph),Y_],1); R_=np.stack([x+w+7*np.sin(Y_/46-ph+1),Y_],1); return wash(f,np.vstack([L_,R_[::-1]]),cam,.85)
    f=st(f,xa,ss(a+.6,a+1.1,t),0)
    for i in range(4): f=st(f,xb-135+i*90,ss(a+1.4+i*.18,a+1.9+i*.18,t),i)
    return pnum(pw(f,[circ(xa,y,r),circ(xb,y,2*r)],cam,10),cam,'4',230,2090,600,ss(a+1.6,a+1.95,t))
def slits(t,a,b):
    """six narrow slits; the same area gathers into one square"""
    s=s_(60); D=560.; u=ss(s+.1,s+1.6,t); cam=desk(1376,760+95*u,2020-150*li(a,b,t)); f=sheet(cam); L0=1240.; t0=D*D/6/L0; X=(1376,1290,1450,1330,1420,1370); lo=1/L0; 
    for i in range(6):
        k=ss(s_(59,4.15)+i*.17,s_(59,4.40)+i*.17,t)
        if k<=0: continue
        l=1/((1-u)/L0+u/D); th=D*D/6/l; x=X[i]*(1-u)+1376*u; y=(300+i*184)*(1-u)+(760-D/2+D/12+i*D/6)*u; l*=k; q=pl((x-l/2,y-th/2),(x+l/2,y-th/2),(x+l/2,y+th/2),(x-l/2,y+th/2),(x-l/2,y-th/2)); f=wash(f,q,cam,1,(70,52,40)); f=pw(f,[q],cam,4,.8)
    k=ss(s+2.0,s+2.8,t); o,_=partm(arrow((1376-D/2,760+D/2+70),(1376+D/2,760+D/2+70))+arrow((1376-D/2-70,760-D/2),(1376-D/2-70,760+D/2)),k); f=pw(f,o,cam,7) if k>0 else f; f=pnum(f,cam,'1',190,1376,760+D/2+185,ss(s+2.2,s+2.6,t)); return pnum(f,cam,'1',190,1376-D/2-170,760,ss(s+2.4,s+2.8,t))
def doorsq(f,t,a,b):
    cam=cm(lerp((.5,.5,.96),(.5,.52,.86),soft(li(a,b+.3,t))),'door'); m=585; x,y=1660,1430; q=pl((x,y),(x,y-m),(x+m,y-m),(x+m,y),(x,y)); f=wash(f,q,cam,.55*ss(a+.1,a+.5,t),(70,60,50)); return glow(f,[part(dens(q),ss(a+.05,a+.6,t))[0]],cam,12,.9)
def person(x,y,s): return [circ(x,y-.42*s,.24*s),np.vstack([arc(x,y+.55*s,.42*s,.62*s,180,360,16),pl((x-.42*s,y+.55*s))])]
def hundred(n,col,k0=.1,k1=.9,nk=.35):
    G_=[(640+(i%10)*112,250+(i//10)*108) for i in range(100)]; order=[(c,r) for c in range(10) for r in range(10)]
    def f(t,a,b):
        cam=desk(1410,738,2130-60*li(a,b,t)); g=sheet(cam); k=ss(a+k0,a+k1,t)*n
        for j,(c,r) in enumerate(order):
            if j<k: x,y=G_[r*10+c]; q=person(x,y,78); g=wash(g,q[0],cam,.95,col) if 0 else g
        Q=[person(*G_[r*10+c],78) for j,(c,r) in enumerate(order) if j<k]; M=mat(cam); m=np.zeros((H,W),np.uint8)
        for q in Q:
            for p in q: cv2.fillPoly(m,[np.round((p@M[:,:2].T+M[:,2])*8).astype(np.int32)],255,cv2.LINE_AA,3)
        m=(m.astype(np.float32)/255*(.86+.10*grain(cam)))[...,None]; g=g*(1-m*.88)+C(*col)*m*.88; g=pw(g,[p for x,y in G_ for p in person(x,y,78)],cam,3.2,.75); return pnum(g,cam,str(n),300,2010,745,ss(a+nk,a+nk+.4,t),1,col)
    return f
def ten(f,t,a,b):
    y=H*.885; q=ss(a+.1,a+.4,t); band=np.clip((yy-H*.80)/(H*.10),0,1)[...,None]*.55*q; f=f*(1-band)
    for i in range(10):
        x=W/2+(i-4.5)*118; p=[z.astype(np.float32) for z in person(x,y,84)]; on=ss(a+.45+i*.09,a+.6+i*.09,t) if i<9 else 0; m=np.zeros((H,W),np.uint8)
        for z in p: cv2.fillPoly(m,[np.round(z*8).astype(np.int32)],255,cv2.LINE_AA,3)
        m=m.astype(np.float32)[...,None]/255*q; f=f*(1-m*.9)+(C(140,120,104)*(1-on)+C(120,214,255)*on)*m*.9
        if 0<on: f=glow(f,p,SC,3,.35*on)
    return f
def deckfocus(f,t,a,b):   # the upper people, then the lower ones
    c=cm(lerp((.5,.36,.80),(.5,.56,.80),ss(a+1.1,a+1.9,t)),'cut'); return f
def cutpan(t,a,b):
    trim(); u=ss(a+1.05,a+1.75,t); cam=cm(lerp((.55,.34,.74),(.5,.55,.66),u),'cut'); f=view('cut',cam); y=scr((0,690),cam)[1]; m=1/(1+np.exp(-(yy-y)/16))[...,None]; k=ss(a+.15,a+.5,t)*(1-ss(b-.3,b+.1,t)); return vig(f*(1-.60*k*(m*(1-u)+(1-m)*u)),.2)
def splitpan(t,a,b):
    trim(); u=ss(a+1.15,a+1.75,t); r=min(1,68/24/(b-a+.45)); f=live('split',2+(t-a+.12)*24*r,cm(lerp((.55,.34,.66),(.5,.66,.68),u),'split')); return vig(f,.2)
def shieldred(f,t,a,b): k=ss(a+.2,a+1.2,t); g=sat(f,1-.35*k); return g*(1-.22*k)+C(30,20,90)*.22*k
def dark(k): return lambda f,t,a,b:f*k
def wavefx(f,t,a,b):
    X=np.linspace(0,W,220); A_=(26+60*abs(math.sin((t-a)*3.1)))*np.exp(-((X-W*.5)/(W*.33))**2); y=H*.86+A_*np.sin(X/21+(t-a)*22)*np.sin(X/67+(t-a)*5); return glow(f,[np.stack([X,y],1)],SC,5,.8*ss(a,a+.3,t),**RED)
def endfade(f,t,a,b): return f
LO=.3
SH=[]
def add(k,d,fn,x=LO): SH.append((fn,s_(k,d),x))
C_=(.5,.5,.96)
SH.append((K('sea',C_,(.56,.48,.80)),0,0)); add(3,-.2,P('top',(.5,.5,.55),(.5,.5,.95)),.4); add(4,-.25,K('under',C_,(.5,.42,.78)),.5)
add(5,-.35,P('ladder',(.5,.62,.60),(.5,.66,.44)),.4); add(6,-.12,K('axe',(.45,.45,.92),(.44,.45,.70)),.2); add(7,-.2,K('listen',C_,(.5,.42,.72))); add(8,-.2,P('ladder',(.5,.5,.94),(.5,.62,.60)))
add(9,-.35,K('med',C_,(.5,.54,.80)),.7); add(10,-.25,K('sit',(.5,.5,.95),(.5,.58,.80)),.45); add(10,2.95,P('river',(.45,.5,.94),(.5,.55,.82)),.25); add(10,3.65,K('bee',(.5,.5,.90),(.56,.45,.72)),.25); add(10,4.45,P('shade',(.5,.40,.92),(.5,.30,.80)),.25); add(11,-.1,sandship(.7,2.35),.4)
add(12,-.25,P('board',C_,(.62,.5,.78)),.45); add(12,2.45,P('lots',(.5,.5,.95),(.5,.5,.74)),.25); add(13,-.15,cutpan); add(14,-.2,P('two',C_,(.5,.42,.78))); add(15,-.15,P('lots',(.52,.42,.55),(.52,.42,.46)),.25)
add(16,-.4,K('bucket',(.5,.5,.95),(.62,.52,.72))); add(17,-.15,P('thirsty',(.46,.5,.88),(.45,.55,.68))); add(17,1.75,K('climb',C_,(.55,.42,.80)),.25); add(17,3.45,K('pass',(.5,.5,.95),(.5,.45,.80)),.25)
for d,n,z,e in ((-.25,'1',2,22),(.72,'2',10,34),(1.5,'10',20,50)): add(18,d,K('climb',(.55,.45,.72),(.55,.42,.66),off=z,end=e+20,rate=1,num_=(n,330,.17,.42,.12)),.18)
add(19,-.2,P('annoyed',C_,(.5,.38,.72)))
add(20,-.35,K('idea',C_,(.48,.45,.80)),.4); add(20,2.1,K('idea',(.48,.62,.62),(.52,.72,.48),off=30),.25); add(21,-.15,P('floor',C_,(.42,.6,.78))); add(22,-.2,P('idea',(.47,.30,.56),(.47,.28,.46))); add(22,1.45,P('annoyed',(.5,.40,.70),(.5,.36,.62)),.25)
add(23,-.25,K('idea',(.49,.34,.52),(.49,.32,.44),off=34)); add(24,-.2,K('kind',C_,(.47,.40,.66)),.35); add(26,-.2,P('cut',(.5,.55,.70),(.5,.68,.52))); add(27,-.15,splitpan); add(28,-.2,P('cut',(.5,.5,.80),(.5,.5,.97)),.35)
add(29,-.3,P('yard',(.5,.5,.80),(.5,.5,.95)),.5); add(30,-.2,K('trash',(.48,.5,.92),(.44,.55,.78),end=60)); add(30,2.35,K('drink',C_,(.42,.55,.80)),.3); add(31,-.45,K('drive',C_,(.42,.55,.74)),.35); add(31,2.7,K('road',(.385,.56,.68),(.385,.56,.65)),.25)
add(32,-.35,P('shrug',C_,(.52,.40,.72)),.35); add(33,-.12,P('drink',(.34,.36,.50),(.36,.38,.42)))
add(34,-.3,P('palm1',(.62,.45,.86),(.68,.42,.60)),.4); add(35,-.15,hole0,.35); add(36,-.15,P('palm1',(.66,.42,.66),(.70,.42,.46))); add(37,-.15,five); add(38,-.15,section,.35)
add(39,-.25,K('jet',C_,(.55,.42,.72),num_=('20',300,.20,.24,2.4)),.35); add(39,4.35,P('cyclist',(.5,.5,.95),(.58,.52,.86),num_=('20',340,.24,.36,.0)),.25); add(40,-.15,tubs,.35)
add(41,-.3,K('hold',C_,(.48,.5,.80),num_=('20',300,.5,.72,2.1)),.4); add(42,-.15,d45,.35); add(43,-.2,P('calm',C_,(.45,.45,.76)),.35)
add(44,-.25,K('chop',(.5,.5,.94),(.55,.55,.80),end=62),.2); add(45,-.2,P('hole2',C_,(.38,.45,.66))); add(46,-.2,dask,.35); add(47,-.12,dhalf,.2); add(48,-.12,dno,.1); add(49,-.2,circles,.3); add(50,-.12,four_in,.25); add(51,-.15,streams); add(52,-.15,d11,.35)
add(53,-.25,K('hold',(.38,.5,.62),(.30,.52,.48)),.4); add(54,-.2,P('palm1',(.60,.46,.80),(.68,.42,.56))); add(55,-.15,P('palms',C_,(.45,.45,.74)))
add(56,-.35,K('titanic',(.5,.5,.95),(.5,.5,.80)),.6); add(57,-.15,K('titanic',(.48,.45,.62),(.46,.44,.52),off=20)); add(58,-.3,P('wound',(.36,.5,.62),(.44,.54,.48),v=.3),.45); add(59,-.35,K('sonar',C_,(.55,.42,.80)),.5); add(59,3.95,slits,.3); add(61,-.15,P('door',C_,(.5,.52,.86),fx=doorsq)); add(62,-.35,K('titanic2',C_,(.5,.5,.86)),.45); add(62,3.75,K('titanic2',(.5,.55,.70),(.44,.60,.54),off=36),.3)
add(63,-.3,P('hole2',(.34,.40,.62),(.32,.38,.44)),.4); add(64,-.15,P('palms',(.55,.36,.62),(.55,.32,.50))); add(65,-.25,P('ladder',(.5,.55,.66),(.5,.45,.92))); add(66,-.2,P('calm',(.5,.5,.94),(.5,.5,.84))); add(66,1.05,K('ear',C_,(.5,.35,.70)),.25)
add(67,-.35,P('med',(.5,.5,.96),(.5,.56,.80)),.8); add(68,-.35,P('silent',C_,(.68,.42,.74)),.5); add(68,1.6,K('axe',(.45,.45,.80),(.44,.46,.68)),.25); add(68,3.3,K('sink',C_,(.5,.5,.80)),.35); add(69,-.2,K('stop',(.42,.45,.80),(.45,.42,.66)),.35); add(69,2.55,K('saved',C_,(.5,.45,.78)),.3)
add(70,-.2,P('saved',(.54,.36,.56),(.55,.32,.44))); add(71,-.2,P('stop',(.46,.36,.56),(.50,.32,.44))); add(72,-.2,K('saved',(.5,.42,.78),(.48,.38,.62),off=26))
add(73,-.3,sandship(0,0,.92,.80),.45); add(74,-.2,P('split',(.5,.40,.62),(.5,.62,.62))); add(75,-.25,K('we',C_,(.5,.45,.76)),.4); add(76,-.2,P('guard',(.6,.5,.92),(.66,.52,.70)),.35); add(77,-.15,K('axe',(.45,.45,.90),(.44,.45,.76))); add(78,-.2,P('silent',(.70,.42,.62),(.72,.38,.52))); add(79,-.25,K('up',C_,(.55,.5,.80)),.35)
add(80,-.3,K('sit',(.5,.55,.90),(.5,.6,.76)),.6); add(81,-.2,K('axe',(.44,.36,.66),(.44,.36,.54),off=30)); add(82,-.2,K('ask',C_,(.55,.42,.66)),.35); add(83,-.15,P('dry',(.42,.42,.86),(.40,.36,.66))); add(83,1.0,P('pass',(.48,.36,.62),(.48,.34,.52)),.25); add(84,-.15,P('dry',(.42,.62,.80),(.40,.72,.60)),.3)
add(85,-.12,K('ask',(.44,.34,.56),(.43,.33,.48),off=30)); add(86,-.2,P('thirsty',(.45,.62,.72),(.46,.72,.50))); add(87,-.2,K('down',(.55,.45,.74),(.55,.42,.62)),.35)
add(88,-.3,K('ear',(.48,.40,.80),(.48,.34,.62)),.35); add(88,1.75,P('down',(.56,.36,.66),(.56,.42,.56)),.3); add(89,-.2,K('listen',(.5,.5,.90),(.5,.40,.70)))
add(90,-.35,P('ny',C_,(.5,.45,.84)),.6); add(90,2.8,P('ny',(.5,.34,.60),(.5,.32,.50)),.3); add(91,-.2,K('phones',C_,(.46,.42,.70)),.35); add(92,-.2,P('booths',(.38,.5,.70),(.62,.5,.70))); add(93,-.3,K('scare',C_,(.5,.4,.80)),.25); add(94,-.12,P('scare',(.50,.34,.62),(.50,.30,.46),fx=wavefx),.2)
add(95,-.25,K('tape',(.36,.5,.68),(.34,.52,.54)),.4); add(96,-.2,P('phones',(.42,.30,.50),(.42,.27,.42)))
add(97,-.3,P('freeze',(.42,.42,.70),(.46,.40,.80)),.4); add(97,2.75,K('run',C_,(.5,.45,.86)),.2); add(98,-.15,hundred(85,(150,104,36)),.3); add(99,-.15,P('booths',(.5,.5,.60),(.5,.5,.96)),.3); add(99,2.35,hundred(31,(52,66,196),.25,1.3,.75),.3)
add(100,-.3,P('freeze',(.5,.5,.95),(.42,.42,.70)),.4); add(101,-.15,K('tremble',C_,(.42,.45,.74)),.25); add(103,-.15,P('scare',(.5,.36,.58),(.5,.33,.48))); add(104,-.2,P('booths',(.62,.5,.60),(.36,.5,.60)))
add(105,-.3,P('listen',C_,(.5,.40,.70)),.45); add(106,-.15,K('ear',(.48,.36,.66),(.48,.34,.56),off=24)); add(107,-.2,P('listen',(.28,.36,.50),(.30,.36,.42))); add(107,.75,P('listen',(.72,.36,.50),(.70,.36,.42)),.25)
add(108,-.25,P('cctv',C_,(.5,.4,.80)),.5); add(109,.55,P('cctv',(.55,.30,.62),(.5,.24,.42)),.3); add(110,-.3,K('fight',C_,(.5,.52,.80),num_=('219',290,.20,.22,.4)),.4); add(111,-.2,P('stepin',C_,(.5,.50,.84),fx=ten),.35)
add(112,-.2,P('look',(.44,.56,.76),(.45,.52,.68)),.35); add(113,1.0,P('look',(.45,.36,.54),(.44,.34,.46)),.3); add(114,-.2,K('first',C_,(.52,.5,.86)),.35); add(115,-.2,P('first',(.58,.30,.60),(.62,.26,.46))); add(116,-.15,K('stand',(.62,.5,.80),(.66,.48,.70),end=52))
add(117,-.3,K('sea',(.55,.45,.86),(.55,.45,.98)),.5); add(117,1.75,P('earth',(.60,.5,.60),(.54,.5,.95)),.8); add(119,-.35,K('shield',(.42,.45,.74),(.42,.40,.66)),.5); add(120,1.5,P('shield',(.42,.55,.72),(.40,.40,.56)),.4)
add(121,-.35,P('lab70',C_,(.5,.42,.80)),.4); add(121,2.55,K('spray',C_,(.5,.42,.80)),.3); add(121,4.6,P('home',(.5,.62,.66),(.5,.34,.70)),.3); add(121,6.1,P('shield',(.40,.40,.66),(.40,.34,.50),fx=shieldred),.35)
add(122,-.25,K('spray',(.40,.40,.62),(.38,.40,.52),off=20),.35); add(123,-.15,P('home',(.36,.46,.34),(.36,.46,.28))); add(124,-.12,P('home',(.5,.5,.60),(.5,.5,.95))); add(125,-.15,P('idea',(.49,.32,.50),(.49,.30,.42)))
add(126,-.3,K('antarc',(.29,.46,.55),(.27,.45,.48),num_=('11',240,.52,.22,.45)),.45); add(126,2.95,P('ozhole',C_,(.5,.5,.72)),.45); add(127,-.15,P('ozhole',(.5,.5,.72),(.5,.5,.52)),.3); add(128,-.12,P('hole2',(.36,.42,.72),(.34,.40,.56)),.35)
add(129,-.3,K('meet',C_,(.5,.5,.82)),.45); add(130,1.55,P('meet',(.5,.78,.50),(.46,.80,.40)),.3); add(131,-.25,P('fridge',C_,(.62,.5,.76)),.4); add(132,-.4,P('heal',(.5,.5,.60),(.5,.5,.80)),.8); add(133,2.0,P('heal',(.5,.5,.80),(.5,.5,.95),num_=('2040',210,.15,.20,1.6)),.3); add(134,-.15,P('heal',(.5,.5,.74),(.5,.5,.50),num_=('2066',210,.15,.20,1.25)),.35)
add(135,-.3,P('close',C_,(.5,.45,.80)),.5); add(136,-.15,P('down',(.55,.45,.74),(.55,.44,.62))); add(137,-.12,K('close',C_,(.5,.42,.76)))
add(138,-.3,P('paper',C_,(.48,.5,.72)),.6); add(139,-.15,P('family',C_),.18); add(140,-.12,P('class',C_),.15); add(141,-.1,P('office',C_),.15); add(142,-.12,P('yard',C_),.15)
add(143,-.25,P('class',(.5,.5,.95),(.55,.5,.80)),.3); add(144,-.2,K('tease',C_,(.5,.5,.80))); add(145,-.15,P('tease',(.5,.44,.62),(.52,.42,.46))); add(146,-.15,P('palm1',(.68,.42,.56),(.70,.42,.44))); add(147,-.15,P('eyes',C_,(.5,.5,.86))); add(148,-.15,P('eyes',(.53,.52,.46),(.54,.50,.40)),.25); add(148,1.55,P('eyes',(.84,.50,.42),(.84,.47,.36)),.25); add(149,-.15,P('eyes',(.62,.42,.50),(.62,.44,.30)),.3); add(150,-.2,P('gate',(.5,.5,.95),(.5,.54,.66)),.4)
add(151,-.3,P('sit2',(.28,.42,.50),(.29,.38,.42)),.4); add(152,-.2,K('sit2',C_,(.46,.45,.80)),.3); add(153,-.15,K('sit2',(.42,.40,.62),(.42,.40,.54),off=40))
add(154,-.3,P('family',(.5,.5,.80),(.45,.48,.95)),.5); add(155,-.25,K('grandpa',C_,(.62,.45,.76)),.4); add(156,1.05,P('grandpa',(.52,.5,.56),(.44,.52,.40)),.35); add(157,-.2,P('notice1',(.28,.42,.52),(.28,.40,.46)),.25); add(158,-.15,P('notice1',(.74,.36,.52),(.75,.34,.46)),.2); add(159,-.15,P('notice2',(.36,.42,.46),(.34,.38,.36)),.2); add(160,-.15,P('notice2',(.5,.5,.80),(.5,.5,.95))); add(161,-.3,K('window',C_,(.52,.42,.74)),.5)
add(162,-.25,P('paper',(.48,.5,.66),(.48,.5,.80)),.45); add(163,-.15,lambda t,a,b:four_in(t,a,b,(-9,-9,-9,-9)) if t>a+1.05 else circles(a+3.2,a,b),.3); add(164,-.15,P('palm1',(.64,.44,.70),(.70,.42,.50))); add(165,-.15,P('hole2',(.36,.42,.76),(.36,.42,.66))); add(165,1.55,P('four',(.48,.5,.94),(.44,.5,.70)),.3)
add(166,-.3,K('ear',(.48,.42,.84),(.48,.36,.66)),.4); add(166,1.75,K('bench',C_,(.52,.40,.70)),.35); add(167,-.15,P('bench',(.44,.38,.52),(.42,.36,.44)),.3); add(168,-.2,K('stop',(.44,.45,.86),(.45,.42,.66)),.35); add(168,2.5,P('palm1',(.62,.45,.80),(.70,.42,.52)),.3)
add(169,-.2,K('three',(.56,.42,.66),(.56,.42,.58)),.35); add(170,-.15,P('rescue',(.51,.45,.45),(.51,.46,.41)),.25); add(171,-.2,K('kid',C_,(.55,.42,.76)))
add(172,-.25,P('quiet',(.66,.72,.50),(.66,.74,.40)),.4); add(173,-.2,K('give',C_,(.5,.42,.70)),.35); add(174,-.35,P('dry',(.42,.42,.80),(.40,.36,.60)),.4); add(174,2.55,K('axe',(.45,.45,.84),(.44,.45,.70)),.3)
add(175,-.3,P('crowd',(.46,.58,.82),(.46,.58,.64)),.45); add(175,2.6,P('crowd',(.46,.56,.42),(.46,.56,.34)),.25); add(176,-.15,P('phones',(.44,.36,.62),(.43,.32,.50))); add(177,-.2,P('point',(.50,.58,.66),(.52,.55,.54)),.3); add(177,1.35,P('point',(.61,.45,.40),(.61,.42,.32)),.2); add(177,2.65,K('blue',(.55,.5,.62),(.60,.45,.50)),.25); add(178,-.1,K('blue',(.52,.56,.80),(.52,.54,.68),off=24))
add(179,-.35,K('sea',(.56,.48,.80),(.5,.5,.96)),.7); add(181,-.2,K('axe',(.45,.45,.92),(.44,.45,.78)),.3); add(182,-.12,K('listen',(.5,.42,.80),(.5,.40,.72)),.2); add(183,-.12,P('calm',(.5,.46,.86),(.5,.44,.78)),.2)
add(184,-.25,K('stand',C_,(.62,.5,.80)),.4); add(185,-.25,K('three',(.55,.45,.76),(.56,.44,.66)),.35); add(187,-.3,P('quiet',(.5,.5,.95),(.5,.62,.70)),.5)
add(188,-.35,K('dawn',C_,(.5,.5,.84)),.7); add(189,1.5,P('family',C_),.2); add(189,2.2,P('class',C_),.2); add(189,2.9,P('office',C_),.2); add(189,3.65,P('yard',C_),.2); add(190,-.35,K('dawn',(.5,.5,.80),(.5,.5,.96),rate=.38),.6)
ST=[x[1] for x in SH]; assert ST==sorted(ST),[(i,ST[i]) for i in range(1,len(ST)) if ST[i]<ST[i-1]]
THR=set(i for i,x in enumerate(SH) if any(abs(x[1]-s_(*q))<1e-6 for q in ((9,-.35),(10,-.25),(67,-.35),(68,-.35))))
def shot(i,t): fn,a,_=SH[i]; b=SH[i+1][1] if i+1<len(SH) else T; return fn(t,a,b)
def frame(t):
    i=[k for k,x in enumerate(SH) if t>=x[1]-1e-6][-1]; f=shot(i,t); a,x=SH[i][1:]
    if x and t<a+x: f=through(shot(i-1,t),f,li(a,a+x,t)) if i in THR else (lambda u:shot(i-1,t)*(1-u)+f*u)(ss(a,a+x,t))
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
        for i in range(a,min(b,len(SH))): e=SH[i+1][1] if i+1<len(SH) else T; t=SH[i][1]+(e-SH[i][1])*u; cv2.imwrite(f'{B}/m_{i:03d}.jpg',cv2.resize(frame(t),(480,270),interpolation=cv2.INTER_AREA),[1,86])
        sys.exit()
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,FR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-maxrate','9000k','-bufsize','14000k','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[1]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
