"""Shorts 1.1-1.3 of topic 1 (the four lines), 1080x1920. usage: GEN=dir render.py SHORT OUT.mp4 [first last] | render.py SHORT --stills t... | render.py SHORT --mid 0.6
The picture engine and the drawings come from long-01/src. Phrase times: config/times.json, common for all voices. Only numbers and drawings on screen."""
import sys,os,math,json,subprocess
os.environ['WH']='1080x1920'; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/../../../long-01/src')
import numpy as np,cv2
from ch1_render import *
import ch1_render as c1, ch49_render as R4
from ch23_render import pnum,nmask,scr,zoom,sat,wr,tipglow,through
from ch49_render import lerp,soft,partm,pw,scrib,ic,sandw,RED,arc,pl,IC
N=sys.argv[1]; Z=json.load(open(HERE+'/../config/times.json'))[N]; S,T=Z['S'],Z['T']; FR=round(T*FPS); OUTD=HERE+'/../build'
for n in ('desk','sand'):                                                   # the sheet and the sand turned upright, the light stays top left
    if n+'v' not in c1._i: c1._i[n+'v']=np.ascontiguousarray(cv2.imread(f'{G}/{n}.png').transpose(1,0,2))
# ---- live pictures: the motion of the 480p clip moves the sharp 2K drawing ----
_v={}
def lv(n):
    if n not in _v:
        while len(_v)>3: _v.pop(next(iter(_v)))
        v=cv2.VideoCapture(f'{G}/{n}.mp4'); f=[]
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
        while len(c)>3: c.pop(next(iter(c)))
        F=DIS.calc(g8(f[k]),g8(s),None); F=cv2.GaussianBlur(np.dstack([cv2.medianBlur(F[...,0],5),cv2.medianBlur(F[...,1],5)]),(0,0),1.6); h,w=s.shape[:2]; gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); wp=cv2.remap(s,gx+F[...,0],gy+F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); d=f[k].astype(np.float32)-wp; e=cv2.GaussianBlur(np.abs(d).max(2),(0,0),3.2); ok=1-np.clip((e-20)/26,0,1); c[k]=(F,cv2.GaussianBlur(d*ok[...,None],(0,0),9),cv2.GaussianBlur(ok,(0,0),2.2))
    return c[k]
def live(n,q,cam):
    """q = position in the clip (frames, may be fractional), cam in picture coordinates"""
    f,_,s=lv(n); q=min(max(q,0),len(f)-1.001); k=int(q); u=q-k; A_,B_=flow(n,k),flow(n,min(k+1,len(f)-1)); F,D,O=(a*(1-u)+b*u for a,b in zip(A_,B_)); h,w=s.shape[:2]; H0,W0=img(n).shape[:2]; cx,cy,cw=cam; z=cw/W; sx,sy=w/W0,h/H0
    px=(xx-W/2)*z+cx; py=(yy-H/2)*z+cy; mx,my=((px+.5)*sx-.5).astype(np.float32),((py+.5)*sy-.5).astype(np.float32); r=lambda a:cv2.remap(a.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    FF=r(F); hi=cv2.remap(img(n),(px+FF[...,0]/sx).astype(np.float32),(py+FF[...,1]/sy).astype(np.float32),cv2.INTER_CUBIC if z<1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)+r(D); o=r(O)[...,None]
    if o.min()<.97: b=cv2.remap(f[k],mx,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); b=b*(1-u)+cv2.remap(f[min(k+1,len(f)-1)],mx,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)*u; b=np.clip(b+(b-cv2.GaussianBlur(b,(0,0),3))*.8,0,255); hi=hi*o+b*(1-o)
    return hi
VW=835.                                                                     # widest upright cut of a 2752x1536 picture
def cv(p,n): return fit(n,(p[0]*2752,p[1]*1536,p[2]*VW))
def L(n,p,q=None,off=2,rate=None,v=.22,fx=None):
    """living picture; p,q = centre (parts of the picture) and width (1 = full height)"""
    q=q or (p[0],p[1],p[2]*.93)
    def f(t,a,b):
        while len(c1._i)>16: c1._i.pop(next(k for k in c1._i if isinstance(k,str) and k not in('deskv','sandv','h','tip','hand')))
        m=len(lv(n)[0]); r=rate or min(1,(m-2-off)/24/(b-a+.45)); g=vig(live(n,off+(t-a+.15)*24*r,cv(lerp(p,q,soft(li(a,b+.3,t))),n)),v); return fx(g,t,a,b) if fx else g
    return f
def P(n,p,q=None,v=.22,fx=None):
    q=q or (p[0],p[1],p[2]*.9)
    def f(t,a,b): g=vig(view(n,cv(lerp(p,q,soft(li(a,b+.3,t))),n)),v); return fx(g,t,a,b) if fx else g
    return f
def big(f,s,size,x,y,al): return num(f,s,size,W*x,H*y,al)
def shake(f,v,k=1): return zoom(f,1.014,11*k*math.exp(-v*8)*math.sin(v*60),8*k*math.exp(-v*8)*math.cos(v*50)) if v>0 else f
# ---- the drawing, upright: the line goes up and out ----
X0,Y0,A0=782,1560,330
SQ=[wob((X0-A0,Y0+A0),(X0-A0,Y0-A0-3),seed=1),wob((X0-A0,Y0-A0-3),(X0+A0,Y0-A0+2),seed=2),wob((X0+A0,Y0-A0+2),(X0+A0+3,Y0+A0),seed=3),wob((X0+A0+3,Y0+A0),(X0-A0,Y0+A0),seed=4)]
LN=wob((X0,Y0),(X0+6,0),n=60,a=2.6,seed=5); KE=A0/(Y0+0.); INS=wob((X0,Y0),(X0+2,Y0-A0),seed=6); OUT=wob((X0+2,Y0-A0),(X0+6,0),n=50,seed=7)
TK=[wob((X0+s*155,Y0-y),(X0+s*20,Y0-y-d),n=8,a=1.2,seed=10+i) for i,(y,d,s) in enumerate(((62,-8,-1),(125,10,1),(190,-8,-1),(255,8,1)))]
desk=lambda cam:view('deskv',cam); sandp=lambda cam,t:c1.shade(view('sandv',cam),t)
def cp(x,y,w): return fit('deskv',(x,y,w))
def cs(x,y,w): return fit('sandv',(x,y,w))
def seq(Ls,ks): return [part(l,k)[0] for l,k in zip(Ls,ks) if k>0]
def tipof(Ls,ks): i=[j for j,k in enumerate(ks) if k>0]; return part(Ls[i[-1]],ks[i[-1]])[1] if i else Ls[0][0]
def flowx(f,k): return f*k
# ================= 1.1 This is your whole life =================
def whole(t,a,b):
    """a life goes by inside the square"""
    u=soft(li(0,b,t)); bg=cv2.GaussianBlur(cv2.resize(view('ages',cv((.24+.30*u,.5,1),'ages')),(W//4,H//4)),(0,0),7); bg=cv2.resize(bg,(W,H))*.42; s=430; x,y=W/2,H*.50; cx=560+1500*ss(0,b-.2,t); m=np.float32([[1,0,0],[0,1,0]]); q=2*s/900.; w=cv2.warpAffine(img('ages'),np.float32([[q,0,x-cx*q],[0,q,y-930*q]]),(W,H),flags=cv2.INTER_AREA).astype(np.float32)*1.04
    M_=np.zeros((H,W),np.uint8); cv2.rectangle(M_,(int(x-s),int(y-s)),(int(x+s),int(y+s)),255,-1); sh=cv2.GaussianBlur(M_,(0,0),34).astype(np.float32)[...,None]/255; M_=M_.astype(np.float32)[...,None]/255; f=bg*(1-.35*sh); f=f*(1-M_)+w*M_
    e=[pl((x-s,y+s),(x-s,y-s)),pl((x-s,y-s),(x+s,y-s)),pl((x+s,y-s),(x+s,y+s)),pl((x+s,y+s),(x-s,y+s))]; f=glow(f,e,(W/2,H/2,W),9,.95); return vig(f,.3)
def one(t,a,b):
    s=S['one']; ks=[ss(s-.12+i*.24,s+.13+i*.24,t) for i in range(4)]; k=ss(s+1.12,s+2.15,t); cam=cp(X0,1430-130*ss(s+.9,s+2.2,t),1290+180*ss(s+.9,s+2.2,t)); tip=tipof(SQ,ks) if t<s+.95 else part(LN,k)[1]; f=paper(desk(cam),seq(SQ,ks)+([part(LN,k)[0]] if k>0 else []),cam); lift=ss(s+.86,s+1.0,t)*(1-ss(s+1.0,s+1.14,t))+1.3*ss(s+2.15,s+2.5,t); f=vig(put_hand(f,cam,tip,lift=lift,sc=.62),.4); p=part(LN,k)[0]; q=p[p[:,1]<500]; return glow(f,[q],cam,9,.9) if len(q)>1 else f
def turn(t,a,b):
    s=S['cent']; u=ss(a+.05,s+.75,t); cam=cs(768,1376,1480-90*li(a,b,t)); c2=cp(768,1376,cam[2]); g=vig(sand(sandp(cam,t),[*SQ,LN,*TK],cam),.22)
    if u<1: p=vig(paper(desk(c2),[*SQ,LN],c2)*.86,.5,.3); n=grain((768,1376,900))*.5+.5; d=np.hypot((xx-W*.5)/W*.6,(yy-H*.58)/H); m=np.clip((u*1.9-d*1.3-.10-n*.10)/.16,0,1)[...,None]; g=p*(1-m)+g*m
    return big(g,'1400',300,.5,.20,ss(s+.15,s+.55,t))
def med(t,a,b): return vig(view('med',cv(lerp((.5,.5,1),(.5,.55,.86),soft(li(a,b+.3,t))),'med')),.18)
NX,NY=871,1112
def nurdraw(t,a,b):
    u=soft(li(a,b+.2,t)); cam=cv(lerp((.40,.60,.86),(.42,.70,.62),u),'nur'); f=view('nur',cam); k=ss(a+.35,b-.05,t)
    if k>0: p=part(wob((NX+10,NY+4),(NX+640,NY+46),n=30,a=2,seed=31),k)[0]; f=sand(f,[p],cam,.85); f=glow(f,[p],cam,10,.8); q=scr(p[-1],cam); f=spot(f,q[0],q[1],80,.6,(120,205,255))
    return vig(f,.2)
def span(t,a,b):
    s=S['span']; cam=cs(X0,Y0-40-60*li(a,b,t),1180-110*li(a,b,t)); f=vig(sand(sandp(cam,t),[*SQ,LN,*TK],cam),.26)*(1-.30*ss(a,a+.5,t)); P_=np.vstack(SQ); n=len(P_); k=li(s-.05,s+1.15,t); i=int(k*(n-1)); f=glow(f,[P_[:i+1]],cam,15,.95) if i>1 else f; return tipglow(f,P_[i],cam,150,.6*(1-ss(s+1.15,s+1.5,t)))
def round_(t,a,b):
    s=S['round']; cam=fit('aer',(AX+20,AY,VW-40*li(a,b,t))); f=view('aer',cam); f=sand(f,AS,cam,.9)*(1-.14*ss(a,a+.4,t)); at=(.25,.62,.98,1.34)
    for i,o in enumerate(at): u=t-s-o; f=glow(f,[AS[i]],cam,16,ss(0,.14,u)*(1-.35*ss(.5,1.2,u)))
    q=scr((1376,752),cam); return vig(spot(f,q[0],q[1],170,.3,(120,205,255)),.3)
def inline(t,a,b):
    s=S['line']; cam=cs(X0,Y0-120,1000-120*li(a,b,t)); f=vig(sand(sandp(cam,t),[*SQ,LN],cam),.28)*.66; k=ss(s+.0,s+.9,t); f=glow(f,[part(INS,k)[0]],cam,18,.95) if k>0 else f; return tipglow(f,part(INS,k)[1],cam,130,.7)
def you(t,a,b): return vig(view('mirror',cv(lerp((.385,.42,.80),(.375,.40,.66),soft(li(a,b+.2,t))),'mirror')),.3)
def ticks(t,a,b):
    s=S['ticks']; cam=cs(X0,Y0-165,760-80*li(a,b,t)); f=sand(sandp(cam,t),[*SQ,LN],cam)
    for i in range(4):
        at=s+.12+i*.30; sd=(-1,1,-1,1)[i]; h=ss(at-.55,at-.25,t); d=1-ss(at-.22,at,t); Q=TK[i]+pl((sd*70*d,0))
        if d>0: f=glow(f,[Q],cam,11,.7*h)
        else: v=t-at; f=sand(f,[Q],cam); f=glow(f,[Q],cam,14,1-.6*ss(0,.7,v),**RED); f=tipglow(f,Q[-1],cam,90,.5*(1-ss(0,.4,v)))
    return vig(f,.28)
def hit(t,a,b):
    s=S['hit']; cam=cs(X0,Y0-150,860-70*li(a,b,t)); f=vig(sand(sandp(cam,t),[*SQ,LN,TK[0]],cam),.28)*.86
    def fly(f,t0,p,q,red,go):
        u=li(t0,t0+.40,t)
        if 0<u<1: p,q=np.array(p,np.float32),np.array(q,np.float32); e=p+(q-p)*u; d=(q-p)/np.hypot(*(q-p)); f=glow(f,[pl(e-d*190,e)],cam,13,.95,**(RED if red else {}))
        return f
    f=fly(f,s+.38,(X0+560,Y0-700),(X0+120,Y0+620),False,1); f=fly(f,s+1.18,(X0-520,Y0-330),tuple(TK[2][-1]),True,0); v=t-(s+1.57)
    if v>0: f=sand(f,[TK[2]],cam); f=glow(f,[TK[2]],cam,15,1-.6*ss(0,.9,v),**RED); f=tipglow(f,TK[2][-1],cam,190,.9*math.exp(-v*4)); f=shake(f,v,1.2)
    return f
def lookup(t,a,b):
    s=S['look']; k=ss(s+.1,b+.35,t); y=Y0-60-(A0+260)*k; cam=cs(X0,y,900); f=vig(sand(sandp(cam,t),[*SQ,LN,*TK],cam),.26)*.88; p=part(LN,.02+.60*k)[0]; f=glow(f,[p],cam,11,.75); return tipglow(f,p[-1],cam,170,.9)
def edge(t,a,b):
    s=S['edge']; cam=cs(X0,Y0-A0-60-150*ss(a,b,t),600-40*li(a,b,t)); f=vig(sand(sandp(cam,t),[*SQ,LN],cam),.3)*.72; v=t-s-.05; f=glow(f,[SQ[1]],cam,16,.9*ss(0,.1,v)*(1-.4*ss(.3,1,v)),**RED); k=.05+.95*ss(s,b+.2,t); f=glow(f,[part(OUT,k*.6)[0]],cam,14,.95); return tipglow(f,part(OUT,k*.6)[1],cam,190,.8)
def longer(t,a,b):
    """the square stays small below, the line goes on into the sky"""
    u=ss(a,b,t); f=vig(view('medempty',cv((.5,.5,1-.03*u),'medempty')),.2)*.92; Q=(W/2,H*.80); s=104-10*u; q=pl((Q[0]-s,Q[1]-s),(Q[0]+s,Q[1]-s),(Q[0]+s,Q[1]+s),(Q[0]-s,Q[1]+s),(Q[0]-s,Q[1]-s)); SCR=(W/2,H/2,W); f=glow(f,[q],SCR,9,.95); k=ss(a+.15,b-.35,t); y=Q[1]-(Q[1]+60)*(.12+.88*k); f=glow(f,[pl(Q,(Q[0],y))],SCR,9,.95); return spot(f,Q[0],y,130,.8,(120,205,255))
HP=(X0+20,640); HI=(X0,Y0+70)
def icon(f,cam,n,x,y,s,al=1,col=(44,42,48),w=9): return pw(f,ic(n,x,y,s,4),cam,w,al,col)
def move(t,a,b):
    s=S['move']; k=ss(s+.25,s+1.55,t); cam=cp(X0,1210+170*k,1440-230*k); f=paper(desk(cam),[*SQ,LN],cam); x=HP[0]+230*math.sin(math.pi*k)*.9+(HI[0]-HP[0])*k+150*(1-k); y=HP[1]+(HI[1]-HP[1])*k; z=1+.10*math.sin(math.pi*k)
    if 0<k<1: tr=[pl(*[(HP[0]+207*math.sin(math.pi*j)+(HI[0]-HP[0])*j+150*(1-j),HP[1]+(HI[1]-HP[1])*j) for j in np.linspace(max(0,k-.35),k,14)])]; f=glow(f,tr,cam,30,.35,blur=16)
    f=tipglow(f,(x,y),cam,210,.16+.5*(1-abs(2*k-1))); f=icon(f,cam,'home',x,y,92*z); v=t-(s+1.55); f=glow(f,SQ,cam,13,.9*ss(0,.15,v)) if v>0 else f; return vig(f,.36)
# ================= 1.2 You will be late =================
def latepan(t,a,b):
    """from the tail lights of the train to the one who runs after it"""
    u=1-(1-li(-.1,b+.1,t))**2.4; cam=cv(lerp((.37,.50,.90),(.70,.52,1),u),'late'); f=view('late',cam); d=(1-u)*26; f=cv2.blur(f,(int(d)*2+1,1)) if d>=1 else f; return vig(zoom(f,1.02,3*math.sin(t*19),7*math.sin(t*13)),.22)
def n37(f,t,a,b): return big(f,'37',430,.5,.21,ss(S['stud'],S['stud']+.35,t))
BX,BY=600,2060; KY=lambda d:BY-d*24.5                                       # a day is 24.5 px of the sheet, the line grows upwards
def ruler(cam,t,d,marks,red=0,al=1):
    f=desk(cam); f=pw(f,[wob((BX-150,BY),(BX+150,BY),n=12,a=1.5,seed=90)],cam,9); 
    for n,al_ in marks:
        if al_>0: y=KY(n); f=pw(f,[part(wob((BX-95,y),(BX+95,y-2),n=10,a=1.5,seed=n),min(1,al_*2))[0]],cam,9); f=pnum(f,cam,str(n),190,BX+330,y+{34:0,49:26,55:-44}[n],li(.35,1,al_),1,(40,44,190) if n==55 else (46,44,50))
    if d>0:
        g=wob((BX,BY),(BX+2,KY(d)),n=max(4,int(d)),a=1.6,seed=33); f=pw(f,[g],cam,13)
        if red>0 and d>49: f=glow(f,[g[g[:,1]<KY(49)+4]],cam,14,red,**RED)
    return f
def rul(t):
    """how many days the line has grown"""
    return 34*ss(S['n34']+.05,S['n34']+1.45,t)+15*ss(S['n49']+.05,S['n49']+.75,t)+6*ss(S['n55']+.35,S['n55']+1.25,t) if t<900 else 55
def n34(t,a,b): d=rul(t); cam=cp(760,1480-60*li(a,b,t),1330-60*li(a,b,t)); s=S['n34']; f=ruler(cam,t,d,[(34,li(s+1.0,s+1.75,t))]); return vig(put_hand(f,cam,(BX+2,KY(d)) if t<s+1.45 else wr(li(s+1.45,s+1.75,t),BX+230,BX+430,KY(34)),lift=.8*(1-ss(a,s+.05,t))+1.5*ss(s+1.8,s+2.2,t),sc=.58),.38)
def n49(t,a,b): d=rul(t); s=S['n49']; cam=cp(760,1330-50*li(a,b,t),1250); return vig(put_hand(ruler(cam,t,d,[(34,1),(49,li(s+.5,s+.98,t))]),cam,(BX+2,KY(d)) if t<s+.72 else wr(li(s+.74,s+.98,t),BX+230,BX+430,KY(49)+26),lift=1.4*ss(s+1.0,s+1.3,t),sc=.58),.38)
def n55(t,a,b): d=rul(t); s=S['n55']; v=t-(s+1.0); cam=cp(760,1130-70*ss(a,b,t),1130-120*ss(a,b,t)); f=vig(ruler(cam,t,d,[(34,1),(49,1),(55,li(s+.75,s+1.15,t))],red=ss(s+.4,s+.7,t)),.42); f=tipglow(f,(BX+2,KY(d)),cam,170,.5*ss(s+.3,s+.6,t)); return shake(f,v)
def gap(t,a,b):
    cam=cp(740,1000-20*li(a,b,t),900-90*li(a,b,t)); f=vig(ruler(cam,t,55,[(34,1),(49,1),(55,1)],red=.9)*(1-.22*ss(a,a+.5,t)),.5); p=.5+.5*math.sin((t-a)*7); y0,y1=KY(49),KY(55); return glow(f,[pl((BX-175,y0),(BX-175,y1)),pl((BX-215,y0),(BX-135,y0)),pl((BX-215,y1),(BX-135,y1))],cam,8,.55+.35*p,blur=6,**RED)
FT=[wob((X0+s*330,Y0-y),(X0+s*20,Y0-y-d),n=9,a=1.4,seed=50+i) for i,(y,d,s) in enumerate(((-150,-10,-1),(30,14,1),(190,-12,-1),(420,12,1),(600,-10,-1)))]
def clean(t,a,b):
    s=S['forget']; k=ss(a+.15,s+1.05,t); g=wob((X0,Y0+430),(X0+4,560),n=60,a=2.4,seed=71); p,tip=part(g,k); cam=cp(X0,1360,1380-60*li(a,b,t)); f=pw(desk(cam),[p] if k>0 else [],cam,11); return vig(put_hand(f,cam,tip,lift=1.6*ss(s+1.05,s+1.4,t),sc=.62),.38)
def fall(t,a,b):
    s=S['forget']+1.35; g=wob((X0,Y0+430),(X0+4,560),n=60,a=2.4,seed=71); cam=cp(X0,1370,1190-90*li(a,b,t)); f=pw(desk(cam),[g],cam,11); vv=9
    for i in range(5):
        at=s+.12+i*.27; sd=(-1,1,-1,1,-1)[i]; u=li(at-.26,at,t); Q=FT[i]+pl((sd*760*(1-u)**1.0,0)); v=t-at
        if 0<u<1: f=glow(f,[Q],cam,15,.9,**RED)
        elif v>=0: f=pw(f,[Q],cam,15,1,(40,44,190)); f=glow(f,[Q],cam,12,.8*math.exp(-v*3),**RED); f=tipglow(f,Q[-1],cam,120,.6*math.exp(-v*6)); vv=v
    return shake(vig(f,.4),vv,.8)
def half(t,a,b):
    s=S['half']; cam=cp(X0-20,1390,1330-70*li(a,b,t)); y0,y1,y2=2020,1300,940; f=desk(cam); g=wob((X0-150,y0),(X0-148,y1),n=30,a=2,seed=81); f=pw(f,[g,wob((X0-260,y0),(X0-40,y0),n=8,a=1,seed=82),wob((X0-240,y1),(X0-60,y1),n=8,a=1,seed=83)],cam,13); k=ss(s+.75,s+1.55,t); h=wob((X0-148,y1),(X0-146,y2),n=20,a=2,seed=84); p,tip=part(h,k); f=pw(f,[p],cam,13) if k>0 else f; f=glow(f,[p],cam,13,.85) if k>0 else f; kt=ss(s+1.5,s+1.65,t); f=pw(f,[part(wob((X0-240,y2),(X0-60,y2),n=8,a=1,seed=85),kt)[0]],cam,13) if kt>0 else f
    kn=li(s+1.3,s+2.0,t); f=pnum(f,cam,'+50%',220,X0+205,(y1+y2)/2,kn); w=nmask('+50%',220).shape[1]; return vig(put_hand(f,cam,tip if t<s+1.3 else wr(kn,X0+205-w/2,X0+205+w/2,(y1+y2)/2),lift=.9*(1-ss(s+.35,s+.75,t))+1.6*ss(s+2.05,s+2.4,t),sc=.6),.38)
# ================= 1.3 Four thousand boxes =================
CE=20.; GX,GY=X0-26*CE,1385-40*CE                                          # 52 weeks across, 80 years down
def grid(f,cam,rows=80,al=1):
    y1=GY+rows*CE; seg=[[(GX+i*CE,GY),(GX+i*CE,y1)] for i in range(53)]+[[(GX,min(GY+j*CE,y1)),(GX+52*CE,min(GY+j*CE,y1))] for j in range(int(math.ceil(rows))+1)]; m=stroke(seg,cam,1.8)*al; m=(m*(.85+.15*grain(cam)))[...,None]; return f*(1-m*.62)+C(70,66,74)*m*.62
def fill(f,cam,n):
    if n<=0: return f
    m=np.zeros((H,W),np.uint8); M=mat(cam); z=M[0,0]; d=max(.8,1.5*z)/z; r=int(n//52); c=int(n-r*52); sh=4
    for j in range(r+1):
        for i in range(52 if j<r else c): p=np.array([(GX+i*CE+d,GY+j*CE+d),(GX+(i+1)*CE-d,GY+(j+1)*CE-d)])*z+M[:,2]; cv2.rectangle(m,tuple(int(v*8) for v in p[0]),tuple(int(v*8) for v in p[1]),255,-1,cv2.LINE_AA,3)
    h=.78+.22*np.sin((xx+yy)*.55); m=np.clip(m.astype(np.float32)/255*h*(.9+.12*grain(cam)),0,1)[...,None]; return f*(1-m*.82)+C(58,54,60)*m*.82
def have(t,a,b):
    s=S['have']; u=ss(-.1,1.5,t); cam=cp(X0-150*(1-u),1385-330*(1-u),420+1060*u); f=grid(desk(cam),cam); return big(vig(f,.42),'4000',330,.5,.5,ss(s+.28,s+.65,t)*(1-ss(b-.15,b+.1,t)))
def many(t,a,b):
    s=S['many']; k=ss(a,b+.2,t); n=52*46*k; cam=cp(X0,1385-150*(1-k),1240+150*k); f=fill(grid(desk(cam),cam),cam,n); y=GY+n/52*CE; return vig(put_hand(f,cam,(X0+470*math.sin(t*17),y),lift=.0,sc=.55),.42)
def n80(f,t,a,b): return big(f,'80',340,.5,.137,ss(S['eighty']+.05,S['eighty']+.4,t))
def mult(t,a,b):
    s=S['eighty']+1.75; cam=cp(X0,1300,1290-80*li(a,b,t)); f=desk(cam); k1,k2,k3,k4=li(a,a+.32,t),li(a+.42,a+.8,t),li(a+.9,a+1.05,t),li(a+1.15,a+1.95,t); f=pnum(f,cam,'80',330,X0+60,820,k1); f=pnum(f,cam,'× 52',330,X0-30,1200,k2); f=pw(f,[part(wob((X0-400,1420),(X0+400,1416),n=20,a=2,seed=95),k3)[0]],cam,12) if k3>0 else f; f=pnum(f,cam,'4160',380,X0,1670,k4); w=nmask('4160',380).shape[1]
    tip=wr(k1,X0-120,X0+240,820) if k1<1 else wr(k2,X0-370,X0+300,1200) if k2<1 else (X0-400+800*k3,1418) if k3<1 else wr(k4,X0-w/2,X0+w/2,1670); return vig(put_hand(f,cam,tip,lift=1.5*ss(a+2.0,a+2.4,t),sc=.6),.38)
def page(t,a,b):
    s=S['page']; u=ss(a,s+1.3,t); cam=cp(X0-14*u,1385,900+620*u); f=grid(desk(cam),cam); e=pl((166,508),(1398,508),(1398,2262),(166,2262),(166,508)); k=ss(s+.75,s+1.6,t); f=glow(f,partm([e],k)[0],cam,9,.95) if k>0 else f; return vig(f,.34)
QC=(X0,1330); QA=360; Q4=[wob((QC[0]-QA,QC[1]-QA),(QC[0]+QA,QC[1]-QA-4),seed=1),wob((QC[0]+QA,QC[1]-QA-4),(QC[0]+QA+3,QC[1]+QA),seed=2),wob((QC[0]+QA+3,QC[1]+QA),(QC[0]-QA-2,QC[1]+QA+3),seed=3),wob((QC[0]-QA-2,QC[1]+QA+3),(QC[0]-QA,QC[1]-QA),seed=4)]
IP=(QC[0]-10,QC[1]-60)
def dsq(t,a,b): s=S['sq']; ks=[ss(s+.02+i*.27,s+.30+i*.27,t) for i in range(4)]; cam=cp(X0,1385,1330-50*li(a,b,t)); return vig(put_hand(paper(desk(cam),seq(Q4,ks),cam),cam,tipof(Q4,ks),lift=.7*(1-ss(a,s+.02,t))+.9*ss(s+1.1,s+1.4,t),sc=.62),.38)
def deed(f,cam,k=1,x=0,y=0,rot=0,s=150): q,tip=partm(ic('phone',IP[0]+x,IP[1]+y,s,4),k); return pw(f,q,cam,11),tip
def dwrite(t,a,b): s=S['write']; cam=cp(X0,1360,1060-90*li(a,b,t)); f=paper(desk(cam),Q4,cam); k=li(s+.1,s+1.55,t); f,tip=deed(f,cam,k); return vig(put_hand(f,cam,tip,lift=.7*(1-ss(a,s+.1,t))+1.3*ss(s+1.55,s+1.9,t),sc=.6),.38)
DY=QC[1]+225; DT=lambda f,cam,k=1:pnum(f,cam,'12.03',150,QC[0]+10,DY,k,1,(40,44,190))
def ddate(t,a,b): s=S['date']; cam=cp(X0,1430,980-60*li(a,b,t)); f=paper(desk(cam),Q4,cam); f,_=deed(f,cam); k=li(s+.12,s+1.0,t); w=nmask('12.03',150).shape[1]; return vig(put_hand(DT(f,cam,k),cam,wr(k,QC[0]+10-w/2,QC[0]+10+w/2,DY),lift=.8*(1-ss(a,s+.12,t))+1.4*ss(s+1.0,s+1.3,t),sc=.58),.38)
def dcirc(t,a,b): cam=cp(QC[0]+10,DY-40,800-70*li(a,b,t)); f=paper(desk(cam),Q4,cam); f,_=deed(f,cam); f=DT(f,cam); k=ss(a+.2,a+1.0,t); e=arc(QC[0]+10,DY,265,120,-150,235,60)+np.random.default_rng(5).normal(0,1.2,(60,2)); p,tip=part(e.astype(np.float32),k); f=pw(f,[p],cam,9,1,(40,44,190)); f=glow(f,[p],cam,9,.55*ss(a+1.0,a+1.3,t)); return vig(put_hand(f,cam,tip,lift=1.4*ss(a+1.05,a+1.4,t),sc=.55),.4)
_pg={}
def pgsmall():
    """the sheet with the finished drawing, for the window"""
    if 0 not in _pg:
        cam=(X0,1385,1232*1.0); g0=desk(cam); g0=np.maximum(g0,g0[::-1,::-1]); global_f=paper(g0,Q4,cam); global_f,_=deed(global_f,cam); global_f=DT(global_f,cam); _pg[0]=np.clip(global_f,0,255); 
    return _pg[0]
def window(cam,t,tint=None):
    f=view('glass',cam); M=mat(cam); u=np.clip((yy-0)/H,0,1)
    q=scr((1985,900),cam); sx=np.exp(-((xx-q[0])/(170*M[0,0]))**2)*np.clip((q[1]+60*M[0,0]-yy)/(200*M[0,0]),0,1); f=cv2.remap(f,(xx+sx*9*np.sin(yy/38+t*3.2)).astype(np.float32),yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if tint is not None: f=f*tint
    p=pgsmall(); zc=W/1232; ax,ay=166,508; sz=330/1232.; X1,Y1=1545,265; m=np.float32([[1,0,0],[0,1,0]]); src=np.float32([[0,(508-1385)*zc+H/2],[W,(508-1385)*zc+H/2],[0,(2262-1385)*zc+H/2]]); w_,h_=330,330*1754/1232; r=.03; R_=lambda x,y:(X1+x*math.cos(r)-y*math.sin(r),Y1+x*math.sin(r)+y*math.cos(r)); dst=np.array([R_(0,0),R_(w_,0),R_(0,h_)],np.float32)@M[:,:2].T+M[:,2]; A2=cv2.getAffineTransform(src,dst.astype(np.float32)); al=np.zeros((H,W),np.float32); al[int(src[0,1])+2:int(src[2,1])-2,2:W-2]=1; al=cv2.warpAffine(al,A2,(W,H),flags=cv2.INTER_AREA); g=cv2.warpAffine(p,A2,(W,H),flags=cv2.INTER_AREA); s_=cv2.GaussianBlur(np.roll(al,(int(10*M[0,0]),int(7*M[0,0])),(0,1)),(0,0),9*M[0,0])[...,None]*.5; f=f*(1-s_); k=C(.92,.94,.97) if tint is None else .25+.75*tint; al=al[...,None]; f=f*(1-al)+g*k*al
    tp=np.array(R_(w_/2,-8),np.float32)@M[:,:2].T+M[:,2]; T_=np.zeros((H,W),np.uint8); a1,a2=46*M[0,0],15*M[0,0]; cv2.fillPoly(T_,[np.round(np.array([(tp[0]+x*math.cos(-.05)-y*math.sin(-.05),tp[1]+x*math.sin(-.05)+y*math.cos(-.05)) for x,y in ((-a1,-a2),(a1,-a2),(a1,a2),(-a1,a2))])).astype(np.int32)],255,cv2.LINE_AA); T_=T_.astype(np.float32)[...,None]/255*.8; return f*(1-T_)+C(150,205,225)*T_
def tea(t,a,b): u=soft(li(a,b+.2,t)); return vig(window(cv(lerp((.665,.5,1.0),(.665,.5,.90),u),'glass'),t),.24)
def week(t,a,b):
    s=S['week']; k=li(s,s+1.25,t)*7; i=min(6,int(k)); u=k-int(k) if k<7 else .5; d=.5-.5*math.cos(2*math.pi*u) if k<7 else 1; day=C(1.25,1.18,1.12); nig=C(.62,.42,.34); tint=nig+(day-nig)*d if t>s else C(1,1,1)*1.; f=window(cv(lerp((.665,.5,.90),(.625,.40,.52),ss(s+1.2,b+.1,t)),'glass'),t,tint); f=vig(f,.24); return big(f,str(i+1),400,.26,.80,ss(s,s+.12,t)*(1-ss(s+1.45,s+1.75,t)))
def still(t,a,b):
    s=S['still']; cam=cp(X0,1370,1130-90*li(a,b,t)); f=paper(desk(cam),Q4,cam); f,_=deed(f,cam); f=DT(f,cam); p=ss(s+.55,s+.95,t); f=glow(f,Q4,cam,13,.9*p); return vig(f,.38)
def again(t,a,b):
    """the deed walks out of the square on little legs"""
    s=S['again']; k=ss(s+.30,s+1.95,t); cam=cp(X0,1370-420*ss(s+.5,s+1.9,t),1040+80*k); f=paper(desk(cam),Q4,cam); f=DT(f,cam); hop=abs(math.sin(k*math.pi*6))*34*(0<k<1); x=60*math.sin(k*5); y=-1330*k-hop; w=ss(s+.02,s+.25,t); sh=0 if k>0 else 6*math.sin(t*46)*w
    f,_=deed(f,cam,1,x+sh,y); ph=math.sin(k*math.pi*12)*24; bx,by=IP[0]+x+sh,IP[1]+y+128
    if w>0: f=pw(f,[pl((bx-30,by),(bx-34,by+44*w),(bx-46-ph*.5,by+(84+ph*.6)*w),(bx-20-ph*.5,by+(84+ph*.6)*w)),pl((bx+30,by),(bx+34,by+44*w),(bx+26+ph*.5,by+(84-ph*.6)*w),(bx+54+ph*.5,by+(84-ph*.6)*w))],cam,10)
    v=t-(s+.30+1.65*.36); f=glow(f,[Q4[0]],cam,14,.95*ss(0,.12,v)*(1-.5*ss(.5,1.6,v)),**RED) if v>0 else f; return vig(f,.38+.12*k)
s_=lambda k,d=0:S[k]+d
if N=='1': SH=[(whole,0,0),(one,s_('one',-.25),.3),(turn,s_('cent',-.15),0),(med,s_('cent',1.45),.5),(nurdraw,s_('cent',3.05),.5),(L('sah',(.20,.52,.94),(.32,.50,.90)),s_('cent',4.25),.5),(span,s_('span',-.2),.4),(round_,s_('round',-.15),.35),(inline,s_('line',-.12),.3),(you,s_('line',1.15),.22),(ticks,s_('ticks',-.12),.25),(L('storm',(.5,.52,1),(.5,.66,.70)),s_('ticks',1.22),.25),(hit,s_('hit',-.12),.25),(lookup,s_('look',-.12),.35),(edge,s_('edge',-.1),.2),(L('hope',(.485,.5,1),(.485,.44,.84)),s_('hope',-.1),.35),(longer,s_('longer',-.12),.4),
 (L('mother',(.665,.5,1),(.665,.42,.80)),s_('later',-.12),.35),(L('walkkid',(.385,.52,1),(.375,.52,.88)),s_('later',.85),.25),(move,s_('move',-.12),.3),(L('calling',(.615,.5,1),(.62,.42,.82)),s_('today',-.12),.3)]
if N=='2': SH=[(latepan,0,0),(L('late2',(.30,.52,1),(.29,.44,.80)),s_('even',-.1),.2),(L('storm',(.5,.52,1),(.5,.66,.66)),s_('even',1.45),.25),(L('students',(.37,.5,1),(.62,.52,.94),fx=n37),s_('stud',-.12),.3),(L('ask',(.235,.5,1),(.24,.46,.90)),s_('ask',-.12),.3),(L('ask',(.655,.5,.98),(.655,.46,.86),off=30),s_('ask',1.0),.25),(n34,s_('n34',-.12),.3),(L('bad',(.50,.55,1),(.58,.58,.90)),s_('bad',-.15),.25),(n49,s_('n49',-.1),.2),(n55,s_('n55',-.15),.2),(L('latenight',(.50,.5,1),(.52,.46,.84)),s_('worse',-.12),.3),(gap,s_('worse',1.75),.3),(L('psych',(.36,.5,1),(.62,.5,.96)),s_('fall',-.15),.3),(clean,s_('forget',-.15),.3),(fall,s_('forget',1.35),0),(half,s_('half',-.12),.3),(L('dawn',(.695,.5,1),(.70,.44,.82)),s_('what',-.15),.35),(P('pen',(.62,.5,1),(.56,.52,.84)),s_('what',1.75),.35)]
if N=='3': SH=[(have,0,0),(many,s_('many',-.1),.2),(L('grand',(.52,.5,1),(.52,.45,.86),fx=n80),s_('eighty',-.12),.3),(mult,s_('eighty',1.62),.25),(page,s_('page',-.1),.3),(dsq,s_('sq',-.15),.3),(dwrite,s_('write',-.1),.25),(L('call',(.615,.5,1),(.62,.46,.84)),s_('write',1.85),.3),(ddate,s_('date',-.12),.25),(L('fog',(.40,.5,1),(.40,.52,.80),v=.1),s_('not',-.12),.3),(dcirc,s_('not',1.42),.25),(tea,s_('tea',-.12),.35),(week,s_('week',-.1),0),(still,s_('still',-.12),.3),(again,s_('again',-.1),0)]
THR={i for i,x in enumerate(SH) if x[0] in (med,nurdraw)}|({i for i,x in enumerate(SH) if N=='1' and i>0 and SH[i-1][0] is nurdraw})
ST=[x[1] for x in SH]; assert ST==sorted(ST)
def shot(i,t): fn,a,_=SH[i]; b=SH[i+1][1] if i+1<len(SH) else T; return fn(t,a,b)
def frame(t):
    i=[k for k,x in enumerate(SH) if t>=x[1]-1e-6][-1]; f=shot(i,t); a,x=SH[i][1:]
    if x and t<a+x: u=ss(a,a+x,t); f=through(shot(i-1,t),f,li(a,a+x,t)) if i in THR else shot(i-1,t)*(1-u)+f*u
    return np.clip(f*(1-ss(T-.5,T-.04,t)),0,255).astype(np.uint8)
if __name__=='__main__':
    os.makedirs(OUTD,exist_ok=True)
    if sys.argv[2]=='--stills':
        for s in sys.argv[3:]: cv2.imwrite(f'{OUTD}/s{N}_{float(s):05.2f}.jpg',frame(float(s)),[1,90])
        sys.exit()
    if sys.argv[2]=='--mid':
        I=[]
        for i,(fn,s,x) in enumerate(SH): e=SH[i+1][1] if i+1<len(SH) else T; t=s+(e-s)*float(sys.argv[3]); g=cv2.resize(frame(t),(216,384),interpolation=cv2.INTER_AREA); cv2.putText(g,f'{t:.1f}',(6,376),0,.5,(0,0,0),3); cv2.putText(g,f'{t:.1f}',(6,376),0,.5,(255,255,255),1); I.append(g)
        c=8; r=(len(I)+c-1)//c; Q=np.zeros((r*388,c*220,3),np.uint8)
        for i,g in enumerate(I): Q[i//c*388:i//c*388+384,i%c*220:i%c*220+216]=g
        cv2.imwrite(f'{OUTD}/mid{N}.jpg',Q,[1,80]); sys.exit()
    a,b=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,FR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[2]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
