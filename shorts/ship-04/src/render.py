"""Shorts 4.1-4.3 of the ship, 1080x1920. usage: GEN=dir render.py SHORT OUT.mp4 [first last] | render.py SHORT --stills t... | render.py SHORT --mid 0.6
Pictures, living pictures and the pencil come from long-04/src/render.py. Phrase times: config/times.json, common for all voices. Only numbers and drawings on screen."""
import sys,os,math,json,subprocess,importlib.util
os.environ['WH']='1080x1920'; HERE=os.path.dirname(os.path.abspath(__file__)); _p=importlib.util.spec_from_file_location('film',HERE+'/../../../long-04/src/render.py'); F4=importlib.util.module_from_spec(_p); _p.loader.exec_module(F4)
import numpy as np,cv2
from ch1_render import *
import ch1_render as c1
from ch23_render import pnum,scr,zoom,sat,tipglow,through,nmask
from ch49_render import lerp,soft,partm,pw,arc,pl,dens,RED,HEART
from ch49_render import ic
live,wash,circ,arrow,person,blue_,INK,REDP=F4.live,F4.wash,F4.circ,F4.arrow,F4.person,F4.BLUE,F4.INK,F4.REDP
N=sys.argv[1]; Z=json.load(open(HERE+'/../config/times.json'))[N]; S,T=Z['S'],Z['T']; FR=round(T*FPS); OUTD=HERE+'/../build'; SC=(W/2,H/2,W)
c1._i['deskv']=np.ascontiguousarray(cv2.imread(f'{G}/desk.png').transpose(1,0,2))
def trim():
    k=[x for x in c1._i if isinstance(x,str) and x not in('deskv','h','tip','hand')]
    while len(k)>12: c1._i.pop(k.pop(0))
F4.trim=trim; VW=835.                                                       # widest upright cut of a 2752x1536 picture
def cv(p,n): return fit(n,(p[0]*2752,p[1]*1536,p[2]*VW),(16,24))
def L(n,p,q=None,off=2,end=70,rate=None,v=.22,fx=None,num_=None):
    """living picture; p,q = centre (parts of the picture) and width (1 = full height)"""
    q=q or (p[0],p[1],p[2]*.92)
    def f(t,a,b): trim(); r=rate or min(1,(end-off)/24/(b-a+.45)); return fin(vig(live(n,off+(t-a+.12)*24*r,cv(lerp(p,q,soft(li(a,b+.3,t))),n)),v),t,a,b,fx,num_)
    return f
def P(n,p,q=None,v=.22,fx=None,num_=None):
    q=q or (p[0],p[1],p[2]*.9)
    def f(t,a,b): trim(); return fin(vig(view(n,cv(lerp(p,q,soft(li(a,b+.3,t))),n)),v),t,a,b,fx,num_)
    return f
def fin(g,t,a,b,fx,num_):
    if fx: g=fx(g,t,a,b)
    if num_: s,z,x,y,t0=num_; g=num(g,s,z,W*x,H*y,ss(t0,t0+.3,t))
    return g
# ---- the sheet, upright ----
MX=745
def cp(y,w): return fit('deskv',(MX+4,y,w*.955))
def sheet(cam,v=.36): return vig(view('deskv',cam),v)
def hole5(t,a,b,t5):
    cam=cp(1325,1330-90*li(a,b,t)); C0=(MX,1240); c=circ(*C0,250); k=ss(a+.1,t5-.05,t); f=sheet(cam)
    if k<1: o,tip=partm([c],k); return put_hand(pw(f,o,cam,11),cam,tip,0,sc=.62)
    f=wash(f,c,cam,.45*ss(t5,t5+.3,t)); f=pw(f,[c],cam,11); o,_=partm(arrow((MX-245,1590),(MX+245,1590),34),ss(t5,t5+.4,t)); f=pw(f,o,cam,9); f=pnum(f,cam,'5',330,MX,1790,ss(t5+.05,t5+.4,t)); l=ss(t5,t5+.3,t); return put_hand(f,cam,c[-1]+pl((420*l,380*l))[0],.6*l,al=1-ss(t5+.1,t5+.35,t),sc=.62) if l<1 else f
def deep(t,a,b,t2):
    cam=cp(1325,1360-90*li(a,b,t)); f=sheet(cam); u=np.linspace(0,math.pi,60); Y=930; hull=np.stack([MX-400*np.cos(u),Y+800*np.sin(u)**.72],1).astype(np.float32); y0=1080; yh=1560; xh=MX+400*math.cos(math.asin(((yh-Y)/800)**(1/.72)))
    w=lambda x0,x1:np.stack([np.linspace(x0,x1,26),y0+8*np.sin(np.linspace(0,12,26))],1); f=wash(f,np.vstack([[(128,2262),(128,y0)],hull[hull[:,1]>y0],[(1372,y0),(1372,2262)]]),cam,.5*ss(a+.1,a+.6,t)); f=pw(f,[hull],cam,15); o,_=partm([w(150,350),w(1140,1340)],ss(a,a+.4,t)); f=pw(f,o,cam,8); f=pw(f,[circ(xh,yh,30)],cam,11,1,REDP)
    k=ss(t2-.25,t2+.35,t); xd=xh-150; o,_=partm([pl((xh-42,yh),(xd-40,yh)),pl((350,y0),(1140,y0))][:1]+arrow((xd,yh-6),(xd,y0+6),32),k); f=pw(f,o,cam,8); f=pw(f,[np.stack([np.linspace(352,1138,40),np.full(40,y0)],1)[i:i+2] for i in range(0,40,3)],cam,6,.7*k); return pnum(f,cam,'2',330,xd-190,(y0+yh)/2,ss(t2-.05,t2+.3,t))
def root(x,y,s): return dens(pl((-1.45,.05),(-1.25,-.06),(-1.02,.52),(-.72,-.72),(1.35,-.72),(1.35,-.58)),.05)*s+pl((x,y))
def formula(t,a,b):
    s=S['root']; cam=cp(1325,1300-80*li(a,b,t)); f=sheet(cam); y=1300; k=ss(s+1.05,s+1.65,t); o,tip=partm([root(MX+10,y,385)],k); f=pw(f,o,cam,15) if k>0 else f; k2=ss(s+1.72,s+2.75,t); f=pnum(f,cam,'2gh',360,MX+135,y-10,k2)
    if t>s+.6: p=tip if k<1 else (MX-170+640*k2,y+60*math.sin(k2*22)); f=put_hand(f,cam,p,1-ss(s+.7,s+1.05,t)+1.6*ss(s+2.8,s+3.15,t),sc=.62)
    return f
def times(t,a,b):
    s=S['area']; cam=cp(1325,1320-80*li(a,b,t)); f=sheet(cam); f=pw(f,[root(MX+10,900,300)],cam,12); f=pnum(f,cam,'2gh',280,MX+108,893); k=ss(s-.05,s+.35,t); o,_=partm([pl((MX-80,1220),(MX+80,1380)),pl((MX+80,1220),(MX-80,1380))],k); f=pw(f,o,cam,17) if k>0 else f
    c=circ(MX,1760,230); o,_=partm([c],ss(s+.35,s+.85,t)); f=pw(f,o,cam,11) if t>s+.35 else f; return wash(f,c,cam,.75*ss(s+.75,s+1.15,t))
def jug(x,y,s): return [pl((-.28,-1),(.28,-1),(.28,-.72),(.52,-.42),(.52,.95),(-.52,.95),(-.52,-.42),(-.28,-.72),(-.28,-1))*s+pl((x,y))]
def seven(t,a,b):
    s=S['seven']; cam=cp(1325,1380-80*li(a,b,t)); f=sheet(cam)
    for i in range(7):
        x,y=((MX-420+i*280,1270) if i<4 else (MX-280+(i-4)*280,1790)); q=ss(s+.05+i*.15,s+.30+i*.15,t)
        if q<=0: continue
        z=170*(.6+.4*q); j=jug(x,y,z)[0]; h=.42*z; lv=y+.95*z-1.3*z*ss(s+.15+i*.15,s+.45+i*.15,t); f=wash(f,pl((x-.50*z,lv),(x+.50*z,lv),(x+.50*z,y+.93*z),(x-.50*z,y+.93*z)),cam,.8*q); f=pw(f,[j],cam,10,q)
    return pnum(f,cam,'>7',330,MX,800,ss(s+.55,s+.95,t))
def ton(t,a,b):
    s=S['ton']; cam=cp(1325,1360-90*li(a,b,t)); f=sheet(cam); D=640; x0,y1=MX-D/2,1985; k=li(s+.2,s+2.6,t); y=y1-D*k; x=np.linspace(x0,x0+D,40); top=np.stack([x,y+7*np.sin(x/40+t*7)],1); f=wash(f,np.vstack([[(x0,y1)],top,[(x0+D,y1)]]),cam,.85*ss(0,.03,k)); f=pw(f,[pl((x0,y1-D),(x0+D,y1-D),(x0+D,y1),(x0,y1),(x0,y1-D))],cam,13)
    o=arrow((x0,y1+80),(x0+D,y1+80),32)+arrow((x0+D+80,y1-D),(x0+D+80,y1),32); f=pw(f,o,cam,7,.9); f=pnum(f,cam,'1',190,MX,y1+185); f=pnum(f,cam,'1',190,x0+D+165,y1-D/2)
    c=(MX,900); R_=245; g=360*k*2.25; f=wash(f,np.vstack([pl(c),arc(*c,R_,R_,-90,-90+min(360,g),70)]),cam,.55,REDP) if g>1 else f; f=pw(f,[circ(*c,R_)],cam,12); tk=[pl((c[0]+math.cos(i*math.pi/6)*(R_-34),c[1]+math.sin(i*math.pi/6)*(R_-34)),(c[0]+math.cos(i*math.pi/6)*(R_-8),c[1]+math.sin(i*math.pi/6)*(R_-8))) for i in range(12)]; f=pw(f,tk,cam,8); h=math.radians(-90+g); f=pw(f,[pl(c,(c[0]+math.cos(h)*R_*.84,c[1]+math.sin(h)*R_*.84))],cam,13)
    return pnum(f,cam,'2',240,MX+430,900,ss(s+1.75,s+2.05,t))
def coin(x,y,s): return [circ(x,y,s*.8),circ(x,y,s*.56)]+[arc(x+s*.18*i,y+s*.18*i,s*.8,s*.8,-25,115) for i in (1,2)]
def brk(x,y,s): return [HEART*s*1.15+pl((x,y)),pl((.02,-.42),(-.14,-.12),(.14,.12),(-.04,.40),(.02,.80))*s+pl((x,y))]
def three(t,a,b):
    """three small holes in the hull: a lie, a debt, a hurt"""
    cam=cp(1325,1400-90*li(a,b,t)); f=sheet(cam)
    for i,(k,y) in enumerate((('lie',760),('debt',1330),('hurt',1900))):
        s=S[k]-.05; q=ss(s,s+.4,t); u=ss(s+.35,s+.7,t); xh=1010; f=pw(f,[np.stack([np.linspace(150,1340,30),y+230+4*np.sin(np.linspace(0,9+i,30))],1)],cam,7,.55)
        if q<=0: continue
        I=ic('bubble',470,y-10,175,3) if i==0 else coin(450,y-25,190) if i==1 else brk(470,y-20,215); o,_=partm(I,q); f=pw(f,o,cam,12)
        if u>0: Y_=np.linspace(y,y+215*u,24); ph=t*9+i; f=wash(f,np.vstack([np.stack([xh-20+6*np.sin(Y_/30-ph),Y_],1),np.stack([xh+20+6*np.sin(Y_/30-ph+1),Y_],1)[::-1]]),cam,.85)
        f=pw(f,[circ(xh,y,52)],cam,12,q,REDP)
    return f
def hundred(n,col,t0,t1,tn):
    G_=[(MX-500+(i%10)*111,960+(i//10)*122) for i in range(100)]; O_=[(c,r) for c in range(10) for r in range(10)]
    def f(t,a,b):
        cam=cp(1340,1420-80*li(a,b,t)); g=sheet(cam); k=ss(t0,t1,t)*n; M=mat(cam); m=np.zeros((H,W),np.uint8)
        for j,(c,r) in enumerate(O_):
            if j<k:
                for p in person(*G_[r*10+c],84): cv2.fillPoly(m,[np.round((p@M[:,:2].T+M[:,2])*8).astype(np.int32)],255,cv2.LINE_AA,3)
        m=(m.astype(np.float32)/255*(.86+.10*grain(cam)))[...,None]; g=g*(1-m*.88)+C(*col)*m*.88; g=pw(g,[p for x,y in G_ for p in person(x,y,84)],cam,3.6,.75); return pnum(g,cam,str(n),330,MX,700,ss(tn,tn+.35,t),1,col)
    return f
_mk={}
def manmask():
    if not _mk:
        im=img('point'); h,w=im.shape[:2]; x0,x1,y0,y1=int(.545*w),int(.70*w),int(.21*h),int(.78*h); c_=im[y0:y1,x0:x1]; r=(int(.581*w)-x0,int(.272*h)-y0,int(.088*w),int(.462*h)); m=np.zeros(c_.shape[:2],np.uint8); cv2.grabCut(c_,m,r,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_RECT); q=((m==1)|(m==3)).astype(np.uint8); o_=np.int32([x0,y0]); cv2.fillPoly(q,[np.int32([(1741,430),(1815,430),(1815,572),(1790,560),(1768,540),(1748,526),(1743,500)])-o_],0); cv2.fillPoly(q,[np.int32([(1678,560),(1722,560),(1728,740),(1676,740)])-o_],1); n,lb,st,_=cv2.connectedComponentsWithStats(q); q=(lb==1+st[1:,4].argmax()).astype(np.uint8); q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((15,15))); M_=np.zeros((h,w),np.float32); M_[y0:y1,x0:x1]=q; _mk[0]=cv2.GaussianBlur(M_,(0,0),1.6)
    return _mk[0]
def alone(f,t,a,b):
    """the crowd goes, one man stays"""
    k=ss(S['crowd']+.15,S['crowd']+1.25,t); cam=F4_cam[0]; m=cv2.warpAffine(manmask(),mat(cam),(W,H),flags=cv2.INTER_LINEAR)[...,None]; q=scr((.622*2752,.715*1536),cam); z=W/cam[2]; sh=np.exp(-(((xx-q[0])/(170*z))**2+((yy-q[1])/(26*z))**2))[...,None]*.42; pale=(C(196,206,214)*.93+cv2.GaussianBlur(f,(0,0),24)*.07)*(1-sh); return f*(1-k*(1-m))+pale*k*(1-m)
F4_cam=[None]
def one_left(t,a,b): trim(); F4_cam[0]=cv(lerp((.60,.46,.80),(.612,.44,.66),soft(li(a,b,t))),'point'); return vig(alone(view('point',F4_cam[0]),t,a,b),.2)
def pan(n,x0,x1,w=1,y=.5,v=.22,t0=0): return P(n,(x0,y,w),(x1,y,w*.98),v)
s_=lambda k,d=0:S[k]+d; X=[]
def add(fn,k,d,x=.28): X.append((fn,s_(k,d) if k else 0,x))
if N=='1':
    add(L('sea',(.44,.5,1),(.64,.5,1)),None,0,0); add(L('axe',(.47,.52,1),(.46,.50,.90)),'own',-.18,.2); add(P('lots',(.50,.5,1),(.50,.5,.86)),'lots',-.15); add(L('climb',(.53,.45,1),(.54,.40,.90)),'water',-.15); add(L('pass',(.50,.5,1),(.50,.45,.86)),'water',2.15)
    add(L('idea',(.51,.5,1),(.50,.45,.86)),'hole',-.2); add(L('chop',(.60,.5,1),(.58,.5,.92),off=28,end=66,rate=.75),'hole',1.12,.18); add(L('idea',(.515,.32,.56),(.515,.30,.48),off=34),'nobody',-.12)
    add(lambda t,a,b:hole5(t,a,b,S['litres']+.55),'litres',-.12); add(lambda t,a,b:deep(t,a,b,S['litres']+2.0),'litres',1.35); add(L('jet',(.60,.5,1),(.62,.5,.94),num_=('>400',290,.38,.20,s_('litres',3.75))),'litres',2.85)
    add(P('silent',(.54,.5,1),(.58,.45,.90)),'silent',-.2,.3); add(L('sink',(.40,.5,1),(.42,.5,.90)),'silent',1.5); add(L('stop',(.49,.5,1),(.50,.42,.78)),'stop',-.2); add(L('saved',(.525,.48,1),(.53,.44,.90)),'stop',1.05); add(L('ear',(.49,.45,1),(.49,.38,.78)),'knock',-.2,.3); add(P('ladder',(.47,.5,1),(.475,.62,.62),v=.35),'who',-.2,.3)
if N=='2':
    add(P('palm1',(.66,.45,1),(.70,.42,.78)),None,0,0); add(L('sink',(.40,.5,1),(.42,.5,.88)),'drown',-.18); add(lambda t,a,b:hole5(t,a,b,S['five']+.15) if 0 else hole5(t,a-.45,b,S['five']+.42),'five',-.25); add(lambda t,a,b:deep(t,a,b,S['depth']+.5),'depth',-.18); add(L('jet',(.62,.5,1),(.60,.5,.92)),'root',-.18); add(formula,'root',.72)
    add(L('jet',(.60,.5,1),(.62,.5,.90),off=20,num_=('>6',400,.32,.20,s_('six',.35))),'six',-.15); add(times,'area',-.18); add(seven,'seven',-.15); add(ton,'ton',-.15); add(P('listen',(.31,.5,1),(.60,.5,1)),'talk',-.18); add(L('close',(.24,.5,1),(.26,.5,.86)),'plug',-.18); add(three,'lie',-.22,.3); add(P('hole2',(.40,.45,1),(.38,.42,.80)),'which',-.22,.3); add(P('palm1',(.67,.45,.90),(.70,.42,.64)),'which',1.05,.3)
if N=='3':
    add(P('crowd',(.46,.55,1),(.46,.58,.62)),None,0,0); add(P('crowd',(.20,.5,1),(.72,.5,1)),'cry',-.15); add(L('phones',(.45,.5,1),(.45,.42,.80),num_=('1968',300,.5,.13,s_('one',.45))),'one',-.2,.3); add(L('run',(.505,.5,1),(.505,.45,.9)),'one',3.0,.2); add(hundred(85,(150,104,36),s_('one',4.35),s_('one',5.6),s_('one',4.45)),'one',4.2)
    add(P('booths',(.20,.47,.90),(.80,.47,.90)),'many',-.18,.3); add(hundred(31,(52,66,196),s_('many',3.0),s_('many',3.8),s_('many',3.15)),'many',2.55); add(P('freeze',(.36,.5,1),(.40,.5,.94)),'wait',-.2,.3); add(P('point',(.57,.55,1),(.60,.48,.80)),'pick',-.2,.3); add(P('point',(.612,.42,.62),(.612,.36,.42)),'look',-.15); add(P('point',(.585,.47,.84),(.60,.44,.70)),'blue',-.15); add(L('blue',(.655,.5,.92),(.66,.45,.74)),'call',-.15); add(one_left,'crowd',-.18); add(L('kid',(.60,.5,1),(.60,.45,.86)),'kids',-.2,.3); add(P('family',(.30,.5,1),(.66,.5,1)),'whom',-.2,.3)
SH=X; ST=[x[1] for x in SH]; assert ST==sorted(ST)
def shot(i,t): fn,a,_=SH[i]; b=SH[i+1][1] if i+1<len(SH) else T; return fn(t,a,b)
def frame(t):
    i=[k for k,x in enumerate(SH) if t>=x[1]-1e-6][-1]; f=shot(i,t); a,x=SH[i][1:]
    if x and t<a+x: u=ss(a,a+x,t); f=shot(i-1,t)*(1-u)+f*u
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
