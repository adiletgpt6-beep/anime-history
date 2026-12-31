"""Shorts 23.1-23.4, 1080x1920. usage: GEN=dir render.py SHORT OUT.mp4 [first last] | render.py SHORT --stills t... | render.py SHORT --mid 0.6
Pictures and living pictures come from the long film 4 (long-23), the engine from long-04. Phrase times: config/times.json, common for both languages. Only numbers and drawings on screen."""
import sys,os,math,json,subprocess,importlib.util
os.environ['WH']='1080x1920'; HERE=os.path.dirname(os.path.abspath(__file__)); _p=importlib.util.spec_from_file_location('film2',HERE+'/../../../long-04/src/render.py'); F4=importlib.util.module_from_spec(_p); _p.loader.exec_module(F4)
import numpy as np,cv2
from ch1_render import *
import ch1_render as c1
from ch23_render import pnum,scr,zoom,sat,through
from ch49_render import lerp,soft,partm,pw,arc,pl,dens,HEART
live,wash,circ,arrow,INK,REDP,BLUE=F4.live,F4.wash,F4.circ,F4.arrow,F4.INK,F4.REDP,F4.BLUE; GRN=(96,150,72)
N=sys.argv[1]; Z=json.load(open(HERE+'/../config/times.json'))[N]; S,T=Z['S'],Z['T']; FR=round(T*FPS); OUTD=HERE+'/../build'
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
def bootl(x,y,z): return np.array([(-.42,-1),(.42,-1),(.38,.18),(.95,.45),(1.02,.86),(-.44,.86),(-.36,.1),(-.42,-1)],np.float32)*z+pl((x,y))
def twice(t1,t2):
    """one way down and up for himself, the second one for the dog"""
    WT,WB,r=1080,2060,175
    def f(t,a,b):
        cam=cp(1325,1400-90*li(a,b,t)); g=sheet(cam); q=ss(a,a+.5,t); g=wash(g,box(MX-r,WB-170,MX+r,WB),cam,.8*q,BLUE); LN=[pl((MX-560,WT),(MX-r-45,WT),(MX-r-45,WT-110),(MX-r,WT-110),(MX-r,WB)),pl((MX+560,WT),(MX+r+45,WT),(MX+r+45,WT-110),(MX+r,WT-110),(MX+r,WB)),pl((MX-r,WB),(MX+r,WB)),np.stack([np.linspace(MX-r,MX+r,30),WB-170+8*np.sin(np.linspace(0,16,30))],1).astype(np.float32)]; g=pw(g,partm(LN,q)[0],cam,14); g=pw(g,[pl((MX+z*(r+10),y),(MX+z*(r+66),y)) for z in (-1,1) for y in range(WT+100,WB,130)],cam,7,.6*q)
        def way(g,x,k0,k1,c):
            y0,y1=WT-50,WB-210
            if k0>0: y=y0+(y1-y0)*k0; g=pw(g,[pl((x-40,y0),(x-40,y)),pl((x-78,y-48),(x-40,y+4),(x-2,y-48))],cam,21,1,c)
            if k1>0: y=y1-(y1-y0)*k1; g=pw(g,[pl((x+44,y1),(x+44,y)),pl((x+6,y+48),(x+44,y-4),(x+82,y+48))],cam,21,1,c)
            return g
        g=way(g,MX-84,ss(t1+.3,t1+.9,t),ss(t1+1.0,t1+1.6,t),BLUE); g=way(g,MX+84,ss(t2-.1,t2+.6,t),ss(t2+.7,t2+1.5,t),GRN); k=ss(t1+1.3,t1+1.8,t); D=drop(MX-370,800,115)
        if k>0: g=wash(g,D,cam,.85*k,BLUE); g=pw(g,partm([D],k)[0],cam,13)
        k=ss(t2+1.1,t2+1.7,t); D=bootl(MX+340,790,165)
        if k>0: g=wash(g,D,cam,.8*k,(60,96,150)); g=pw(g,partm([D],k)[0],cam,14)
        return g
    return f
def week(t,a,b):
    """day after day"""
    cam=cp(1325,1380-80*li(a,b,t)); g=sheet(cam); sg=[]
    for i in range(7): y=640+i*200; q=ss(a+.1+i*.17,a+.34+i*.17,t); g=fill(g,MX-250,y,MX+250,y+165,cam,.8*q,GRN); sg.append(box(MX-250,y,MX+250,y+165)); g=pw(g,partm([pl((MX-60,y+84),(MX-10,y+130),(MX+80,y+36))],q)[0],cam,15) if q>0 else g
    return pw(g,sg,cam,11)
def cent(t0):
    """fourteen centuries, stone by stone"""
    def f(t,a,b):
        cam=cp(1325,1400-90*li(a,b,t)); g=sheet(cam); sg=[]
        for i in range(14): c_,r=i%4,i//4; x=MX+(c_-1.5)*235+(235 if r==3 else 0); y=1080+r*235; q=ss(t0+i*.11,t0+.28+i*.11,t); c=circ(x,y,88); g=wash(g,c,cam,.85*q,(70,130,190)); sg+=partm([c],q)[0] if q>0 else []
        return pnum(pw(g,sg,cam,12) if sg else g,cam,'14',380,MX,740,ss(t0+1.3,t0+1.7,t))
    return f
def dark(k0,k1): return lambda f,t,a,b:f*(k0+(k1-k0)*ss(a,b,t))
s_=lambda k,d=0:S[k]+d; X=[]
def add(fn,k,d,x=.28): X.append((fn,s_(k,d) if k else 0,x))
if N=='1':
    add(L('climbout',(.51,.48,1),(.51,.38,.84)),None,0,0); add(L('goback',(.66,.5,1),(.68,.46,.88),end=44),'back',-.18); add(L('road',(.50,.52,1),(.50,.56,.80)),'thirst',-.2); add(L('drink',(.50,.5,1),(.50,.50,.84)),'thirst',1.75); add(L('dog',(.56,.5,1),(.54,.48,.88)),'dog',-.2,.3); add(L('lick',(.44,.55,.96),(.46,.66,.76)),'earth',-.18)
    add(L('feelsame',(.56,.5,1),(.56,.44,.84),end=46),'same',-.2,.3); add(P('fill',(.55,.5,1),(.57,.56,.86)),'fill',-.18); add(L('teethface',(.50,.5,1),(.50,.46,.90),end=40),'teeth',-.15); add(L('teeth',(.55,.5,1),(.55,.42,.90)),'up',-.15); add(L('dogdrink',(.55,.5,1),(.545,.52,.90)),'drink',-.2,.3); add(L('dawnwell',(.56,.5,1),(.56,.6,.74)),'forgive',-.2,.4)
    add(N_(P('med',(.5,.5,1),(.5,.52,.94))),'ask',-.3,.6); add(L('sah',(.44,.5,1),(.42,.46,.88)),'ask',2.0,.6); add(L('animals',(.36,.52,1),(.62,.58,.92)),'every',-.2,.35); add(twice(s_('once'),s_('second')),'once',-.25,.35); add(L('edge',(.505,.5,1),(.50,.55,.95)),'you',-.25,.4)
if N=='2':
    add(L('choco',(.42,.5,1),(.41,.55,.86)),None,0,0); add(L('open',(.50,.5,1),(.52,.55,.86)),'open',-.18); add(L('share',(.505,.5,1),(.505,.56,.88)),'share',-.18); add(P('ratlab',(.56,.5,1),(.56,.47,.92),num_=('2011',270,.5,.90,s_('chic',.8))),'chic',-.22,.3); add(P('tube',(.60,.55,.96),(.60,.62,.74)),'lock',-.18); add(L('tube',(.44,.55,1),(.42,.60,.80)),'free',-.18)
    add(week,'learn',-.18); add(L('open',(.48,.5,1),(.52,.55,.84),off=16),'learn',1.65); add(P('friends',(.49,.52,1),(.49,.58,.82)),'let',-.18); add(P('choco',(.40,.55,.90),(.42,.52,1)),'both',-.2); add(L('open',(.50,.52,.94),(.52,.55,.80),off=20),'both',1.75); add(L('share',(.505,.54,.94),(.505,.60,.76),off=10),'both',3.7)
    add(L('ratlab',(.56,.5,1),(.56,.46,.88)),'argue',-.22,.3); add(L('watcher',(.60,.5,1),(.60,.44,.84)),'know',-.2,.3); add(L('courier',(.57,.5,1),(.56,.46,.88)),'you',-.25,.35)
if N=='3':
    add(L('sofa',(.55,.5,1),(.56,.48,.92)),None,0,0); add(P('sofa',(.58,.36,.72),(.58,.30,.62)),'sat',-.15); add(P('courier',(.36,.5,1),(.37,.40,.80)),'help',-.18); add(L('goback',(.66,.5,1),(.69,.46,.84),end=44),'second',-.22,.3); add(L('drink',(.50,.5,1),(.50,.50,.86)),'first',-.18); add(P('man',(.53,.48,1),(.53,.36,.82)),'feat',-.15); add(P('city',(.50,.5,1),(.50,.48,.90)),'world',-.22,.3)
    add(L('bowl',(.55,.52,1),(.54,.60,.90)),'bowl',-.18); add(P('lift',(.60,.5,.98),(.73,.5,.98)),'lift',-.18); add(P('message',(.46,.5,1),(.46,.42,.84)),'msg',-.15); add(P('boot',(.55,.5,1),(.52,.44,.84)),'shoe',-.2,.3); add(P('putbowl',(.62,.5,1),(.62,.50,.90)),'hand',-.18); add(L('edge',(.505,.5,1),(.50,.55,.95)),'you',-.22,.35)
if N=='4':
    add(P('shaft',(.5,.42,1),(.5,.38,.92),fx=dark(.12,.55)),None,0,0); add(P('teeth',(.13,.62,.80),(.15,.52,.74)),'stones',-.15,.35); add(L('teeth',(.50,.52,1),(.55,.42,.88)),'hang',-.2,.35); add(L('teethface',(.50,.5,1),(.50,.46,.90),end=40),'teeth',-.18); add(P('teethface',(.49,.74,.60),(.49,.76,.48)),'water',-.12); add(P('teethface',(.50,.42,.80),(.50,.36,.68)),'jaw',-.12)
    add(L('climbout',(.51,.48,1),(.51,.40,.88)),'top',-.22,.35); add(P('man',(.53,.36,.80),(.53,.30,.70)),'alive',-.12); add(L('drink',(.50,.5,.96),(.50,.48,.84)),'drunk',-.12); add(P('longroad',(.55,.5,1),(.56,.48,.92)),'free',-.12); add(L('goback',(.66,.5,1),(.69,.46,.84),end=44),'back',-.2,.3); add(P('dogwait',(.58,.5,1),(.55,.42,.84)),'who',-.15)
    add(P('nightwell',(.5,.56,1),(.5,.50,.90)),'none',-.18,.3); add(P('longroad',(.40,.46,.92),(.43,.42,.74)),'pay',-.15); add(P('dawnwell',(.56,.55,1),(.56,.60,.84)),'know',-.15); add(L('teller',(.48,.5,1),(.48,.50,.88)),'did',-.22,.35); add(cent(s_('told',.1)),'told',-.18); add(L('shaft',(.5,.45,1),(.5,.32,.70),end=44),'we',-.25,.4)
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
