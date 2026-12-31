"""Shorts 10.1-10.3, 1080x1920. usage: GEN=dir render.py SHORT OUT.mp4 [first last] | render.py SHORT --stills t... | render.py SHORT --mid 0.6
Pictures and living pictures come from the long film 5 (long-10), the engine from long-04. Phrase times: config/times.json, common for both languages. Only numbers and drawings on screen."""
import sys,os,math,json,subprocess,importlib.util
os.environ['WH']='1080x1920'; HERE=os.path.dirname(os.path.abspath(__file__)); _p=importlib.util.spec_from_file_location('film2',HERE+'/../../../long-04/src/render.py'); F4=importlib.util.module_from_spec(_p); _p.loader.exec_module(F4)
import numpy as np,cv2
from ch1_render import *
import ch1_render as c1
from ch23_render import pnum,scr,zoom,sat,through
from ch49_render import lerp,soft,partm,pw,arc,pl,dens,HEART
live,wash,circ,arrow,INK,REDP,BLUE=F4.live,F4.wash,F4.circ,F4.arrow,F4.INK,F4.REDP,F4.BLUE; GRN=(96,150,72)
N=sys.argv[1]; Z=json.load(open(HERE+'/../config/times.json'))[N]; S,T=Z['S'],Z['T']; S.setdefault('palm',S.get('knew',0)+1.75); FR=round(T*FPS); OUTD=HERE+'/../build'
c1._i['deskv']=np.ascontiguousarray(cv2.imread(f'{G}/desk.png').transpose(1,0,2))
def trim():
    k=[x for x in c1._i if isinstance(x,str) and x not in('deskv','h','tip','hand')]
    while len(k)>12: c1._i.pop(k.pop(0))
F4.trim=trim; VW=835.
def cv(p,n): return fit(n,(p[0]*2752,p[1]*1536,p[2]*VW),(16,24))
def fin(g,t,a,b,fx,num_):
    if fx: g=fx(g,t,a,b)
    if num_: s,z,x,y,t0=num_; g=num(g,s,z,W*x,H*y,ss(t0,t0+.3,t))
    return g
def L(n,p,q=None,off=2,end=70,rate=None,v=.22,fx=None,num_=None):
    q=q or (p[0],p[1],p[2]*.92)
    def f(t,a,b): trim(); r=rate or min(1,(end-off)/24/(b-a+.45)); return fin(vig(live(n,off+(t-a+.12)*24*r,cv(lerp(p,q,soft(li(a,b+.3,t))),n)),v),t,a,b,fx,num_)
    return f
def P(n,p,q=None,v=.22,fx=None,num_=None):
    q=q or (p[0],p[1],p[2]*.9)
    def f(t,a,b): trim(); return fin(vig(view(n,cv(lerp(p,q,soft(li(a,b+.3,t))),n)),v),t,a,b,fx,num_)
    return f
def N_(fn): fn.nur=1; return fn
MX=745
def cp(y,w): return fit('deskv',(MX+4,y,w*.955))
def sheet(cam,v=.36): return vig(view('deskv',cam),v)
def box(x0,y0,x1,y1): return pl((x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0))
def fill(f,x0,y0,x1,y1,cam,al,col=BLUE): return wash(f,box(x0,y0,x1,y1),cam,al,col) if y1-y0>1 and x1-x0>1 and al>0 else f
def drop(x,y,r): a=np.linspace(math.radians(-35),math.radians(215),52); return np.vstack([pl((x,y-1.75*r)),np.stack([x+r*np.cos(a),y+r*np.sin(a)],1),pl((x,y-1.75*r))]).astype(np.float32)
ORA=(60,130,226); GREY=(150,150,150); person=F4.person
def dash(Q,n=3): return [np.asarray(c[k:k+n],np.float32) for c in Q for k in range(0,len(c)-n+1,2*n-1)]
def riddle(t0):
    """an empty tree and three seconds to think; the tree must not show which one it is"""
    def f(t,a,b):
        cam=cp(1325,1420-60*li(a,b,t)); g=sheet(cam); a_=np.linspace(0,2*np.pi,150); z=370; r=z*(.90+.13*np.abs(np.sin(a_*4.5+.5))); TR=[np.stack([MX+r*np.cos(a_+1.57),930+.86*r*np.sin(a_+1.57)],1).astype(np.float32)]+[np.stack([np.linspace(MX+q*.13*z,MX+q*.19*z,26),np.linspace(930+.80*z,930+1.6*z,26)],1).astype(np.float32) for q in (-1,1)]
        Q=dash(TR,4); g=pw(g,Q[:int(len(Q)*ss(a,a+.7,t))],cam,14); g=pnum(g,cam,'?',400,MX,920,ss(a+.3,a+.7,t),1,REDP); d=t-t0; k=min(3,max(0,d)); g=pw(g,[circ(MX,1850,235)],cam,11,.45); 
        if k<3: g=pw(g,[arc(MX,1850,235,235,-90+120*k,270,90)],cam,24,1,REDP); g=pnum(g,cam,str(3-int(k)),290,MX,1850)
        return g
    return f
XL,X3,YB=265,(700,945,1190),1560; HL=520; H3=(350,520,740)
def lines(g,cam,k0=1,k3=1,good=0,bad=0):
    """one line on the left, three on the right, the second is the same"""
    g=pw(g,partm([pl((XL,YB),(XL,YB-HL))],k0)[0],cam,26)
    for i,(x,h) in enumerate(zip(X3,H3)):
        q=li(i*.25,i*.25+.5,k3)
        if q>0: g=pw(g,partm([pl((x,YB),(x,YB-h))],q)[0],cam,26); g=pnum(g,cam,str(i+1),190,x,YB+150,q)
    if good>0: g=pw(g,partm([box(X3[1]-100,YB-HL-70,X3[1]+100,YB+270)],good)[0],cam,17,1,GRN)
    return pw(g,partm([box(X3[2]-100,YB-H3[2]-70,X3[2]+100,YB+270)],bad)[0],cam,17,1,REDP) if bad>0 else g
def look(t,a,b): cam=cp(1325,1400-70*li(a,b,t)); return lines(sheet(cam),cam,ss(a-.4,a+.3,t),ss(a+.1,a+.9,t),ss(a+1.2,a+1.6,t))
def others(t,a,b):
    cam=cp(1405,1430-50*li(a,b,t)); g=lines(sheet(cam),cam,bad=ss(a+1.0,a+1.4,t))
    for i in range(3):
        x=300+i*230; q=ss(a+i*.22,a+.35+i*.22,t); p=person(x,2110,190); g=wash(g,p[0],cam,.8*q,GREY); g=pw(g,partm(p,q)[0],cam,11) if q>0 else g; u=ss(a+.35+i*.22,a+.8+i*.22,t); h,e=np.array((x+16,1968.)),np.array((X3[2]-125,YB+262+i*40.)); v=(e-h)/np.hypot(*(e-h)); n=np.array((-v[1],v[0]))
        if u>0: g=pw(g,partm([pl(tuple(h),tuple(e)),pl(tuple(e-v*50+n*32),tuple(e),tuple(e-v*50-n*32))],u)[0],cam,14,1,REDP)
    return g
def of4(t,a,b):
    """three of four"""
    cam=cp(1325,1400-80*li(a,b,t)); g=sheet(cam)
    for i in range(4):
        x,y=MX+(i%2*2-1)*270,1010+i//2*640; p=person(x,y,430); q=ss(a+i*.1,a+.3+i*.1,t); c=REDP if i<3 else GREY; k=ss(a+.3+i*.25,a+.6+i*.25,t) if i<3 else .5*q; g=wash(g,np.vstack([p[1],p[1][:1]]),cam,.85*k,c); g=wash(g,p[0],cam,.85*k,c); g=pw(g,partm(p,q)[0],cam,14) if q>0 else g
    return g
def less80(t0):
    """about eighty per cent fewer"""
    def f(t,a,b):
        cam=cp(1325,1400-80*li(a,b,t)); g=pw(sheet(cam),[pl((MX-430,1950),(MX+430,1950))],cam,13); H1=1000; h=H1*(1-.8*ss(a+.35,a+1.4,t)); q=ss(a-.1,a+.25,t); g=fill(g,MX-210,1950-h*q,MX+210,1950,cam,.92,REDP); g=pw(g,[box(MX-210,1950-h*q,MX+210,1950)],cam,15); g=pw(g,dash([np.stack([np.linspace(MX-290,MX+290,30),np.full(30,1950.-H1)],1)],2),cam,9,.6*q)
        k=ss(t0,t0+.4,t); return pnum(g,cam,'80%',330,MX,1330,k,1,INK) if k>0 else g
    return f
def five(t0):
    """five seconds, not aloud"""
    def f(t,a,b):
        cam=cp(1325,1420-70*li(a,b,t)); g=sheet(cam); k=min(5,max(0,t-t0)); g=pw(g,[circ(MX,1290,430)],cam,13,.45*ss(a,a+.4,t))
        if k<5: g=pw(g,[arc(MX,1290,430,430,-90+72*k,270,120)],cam,30,ss(a,a+.5,t),REDP)
        n=5-int(k); return pnum(g,cam,str(n),560,MX,1290,ss(a+.1,a+.5,t)) if n>0 else g
    return f
def dark(k0,k1): return lambda f,t,a,b:f*(k0+(k1-k0)*ss(a,b,t))
s_=lambda k,d=0:S[k]+d; X=[]
def add(fn,k,d,x=.28): X.append((fn,s_(k,d) if k else 0,x))
if N=='1':
    add(L('lampsmall',(.5,.5,1),(.5,.52,.90)),None,0,0); add(L('lampdim',(.5,.52,1),(.5,.58,.84),off=64,rate=-.6),'told',-.18); add(N_(P('nurring',(.53,.5,1),(.53,.5,.95))),'riddle',-.3,.6); add(L('hint1',(.50,.5,1),(.50,.5,.92)),'riddle',2.0,.6); add(riddle(S['adults']-3.15),'three',-.2,.3)
    add(L('acacia',(.34,.5,1),(.36,.5,.92)),'adults',-.18); add(P('tamarisk',(.52,.5,1),(.58,.46,.92)),'adults',1.05); add(P('sidr',(.53,.5,1),(.53,.48,.90)),'miss',-.15); add(L('lampsmall',(.5,.52,.92),(.5,.54,.84),off=20),'knew',-.18); add(L('palm',(.5,.5,1),(.5,.46,.92)),'palm',-.1); add(L('lampdim',(.5,.54,.94),(.5,.60,.76),off=60,rate=-.5),'shy',-.2,.3)
    add(L('twoway',(.445,.55,.98),(.445,.6,.86)),'father',-.22,.35); add(P('twonear',(.455,.5,1),(.465,.54,.88)),'umar',-.18,.3); add(P('dear',(.40,.52,1),(.49,.56,.90)),'umar',2.9,.35); add(P('lampdim',(.5,.52,1),(.5,.56,.90)),'not',-.18,.3); add(L('lampsmall',(.5,.52,.96),(.5,.54,.84),off=8),'price',-.15); add(L('knows',(.60,.5,1),(.60,.42,.84)),'you',-.22,.35)
if N=='2':
    add(look,None,0,0); add(others,'all',-.18); add(P('aschback',(.32,.5,1),(.56,.5,.96)),'asch',-.22,.3); add(P('alonet',(.51,.5,1),(.51,.42,.80)),'alone',-.18); add(L('plot',(.50,.5,1),(.52,.42,.88)),'actors',-.2,.3); add(of4,'repeat',-.18)
    add(L('ally',(.19,.5,1),(.21,.42,.86)),'ally',-.22,.3); add(less80(s_('less',1.2)),'less',-.12); add(L('speaks',(.50,.5,1),(.50,.42,.84)),'one',-.2,.3); add(P('unsure',(.75,.48,1),(.75,.44,.86)),'near',-.18); add(P('shyone',(.50,.5,1),(.51,.44,.86)),'you',-.18,.3)
if N=='3':
    add(L('heartb',(.55,.5,1),(.55,.44,.88)),None,0,0); add(P('desklook',(.50,.5,1),(.50,.46,.88)),'start',-.18); add(P('shyone',(.50,.5,1),(.50,.42,.80)),'maybe',-.2,.3); add(P('second',(.33,.5,1),(.34,.46,.86)),'go',-.18); add(L('unsure',(.74,.48,1),(.74,.44,.88)),'promise',-.2,.3); add(L('seed',(.55,.52,1),(.53,.60,.88)),'put',-.18)
    add(L('kidtalk',(.51,.5,1),(.51,.46,.76)),'child',-.22,.35); add(L('asker',(.40,.5,1),(.41,.44,.88)),'say',-.2,.3); add(L('asker',(.66,.5,1),(.66,.50,.84),off=20),'say',1.25); add(five(s_('wait',.7)),'wait',-.15); add(L('quietg',(.53,.5,.98),(.52,.46,.62)),'silence',-.2,.35); add(P('gspeaks',(.52,.48,.80),(.52,.42,.58)),'silence',2.0,.35); add(L('dinnerq',(.57,.5,1),(.55,.46,.86)),'you',-.22,.35)
SH=X; ST=[x[1] for x in SH]; assert ST==sorted(ST),ST; LI=[i for i,x in enumerate(SH) if getattr(x[0],'nur',0)]; THR=set(LI)|set(i+1 for i in LI)
def shot(i,t): fn,a,_=SH[i]; b=SH[i+1][1] if i+1<len(SH) else T; return fn(t,a,b)
def frame(t):
    i=[k for k,x in enumerate(SH) if t>=x[1]-1e-6][-1]; f=shot(i,t); a,x=SH[i][1:]
    if x and t<a+x: f=through(shot(i-1,t),f,li(a,a+x,t)) if i in THR else (lambda u:shot(i-1,t)*(1-u)+f*u)(ss(a,a+x,t))
    return np.clip(f*(1-ss(T-.5,T-.04,t)),0,255).astype(np.uint8)
if __name__=='__main__':
    os.makedirs(OUTD,exist_ok=True)
    if sys.argv[2]=='--stills':
        for s in sys.argv[3:]: cv2.imwrite(f'{OUTD}/s{N}_{float(s):05.2f}.jpg',frame(float(s)),[1,90])
        sys.exit()
    if sys.argv[2]=='--mid':
        I=[]
        for i,(fn,s,x) in enumerate(SH): e=SH[i+1][1] if i+1<len(SH) else T; t=s+(e-s)*float(sys.argv[3]); g=cv2.resize(frame(t),(216,384),interpolation=cv2.INTER_AREA); cv2.putText(g,f'{t:.1f}',(6,376),0,.5,(0,0,0),3); cv2.putText(g,f'{t:.1f}',(6,376),0,.5,(255,255,255),1); I.append(g)
        c=7; r=(len(I)+c-1)//c; Q=np.zeros((r*388,c*220,3),np.uint8)
        for i,g in enumerate(I): Q[i//c*388:i//c*388+384,i%c*220:i%c*220+216]=g
        cv2.imwrite(f'{OUTD}/mid{N}.jpg',Q,[1,80]); sys.exit()
    a,b=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,FR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[2]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
