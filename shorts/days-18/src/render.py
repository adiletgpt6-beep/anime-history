"""Shorts 18.1-18.3, 1080x1920. usage: GEN=dir render.py SHORT OUT.mp4 [first last] | render.py SHORT --stills t... | render.py SHORT --mid 0.6
Pictures and living pictures come from the long film 3 (long-18), the engine from long-04. Phrase times: config/times.json, common for both languages. Only numbers and drawings on screen."""
import sys,os,math,json,subprocess,importlib.util
os.environ['WH']='1080x1920'; HERE=os.path.dirname(os.path.abspath(__file__)); _p=importlib.util.spec_from_file_location('film2',HERE+'/../../../long-04/src/render.py'); F4=importlib.util.module_from_spec(_p); _p.loader.exec_module(F4)
import numpy as np,cv2
from ch1_render import *
import ch1_render as c1
from ch23_render import pnum,scr,zoom,sat,through
from ch49_render import lerp,soft,partm,pw,arc,pl,dens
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
def grid(n,s,d1,dn,c=13):
    def f(t,a,b):
        cam=cp(1325,1400-90*li(a,b,t)); g=sheet(cam); k=li(a,a+d1,t)*n; M=mat(cam); m=np.zeros((H,W),np.uint8); e=np.zeros((H,W),np.uint8)
        for i in range(n):
            if i<k: x,y=MX-456+(i%c)*76,(830 if s else 640)+(i//c)*52; p=[np.round((box(x-29,y-19,x+29,y+19)@M[:,:2].T+M[:,2])*8).astype(np.int32)]; cv2.fillPoly(m,p,255,cv2.LINE_AA,3); cv2.polylines(e,p,True,255,2,cv2.LINE_AA,3)
        for q,cl,al in ((m,BLUE,.62),(e,INK,.8)): z=(q.astype(np.float32)/255*(.86+.1*grain(cam)))[...,None]*al; g=g*(1-z)+C(*cl)*z
        return pnum(g,cam,s,330,MX,640,ss(a+dn,a+dn+.4,t)) if s else g
    return f
def breaks(t0,t1,winner=None):
    """one long piece, and the same work with pauses"""
    def f(t,a,b):
        cam=cp(1325,1400-90*li(a,b,t)); g=sheet(cam); q=ss(t0,t0+.7,t); w=ss(winner,winner+.4,t) if winner else 0; x0,x1=MX-240,MX+240; dm=1-.55*w
        g=fill(g,x0-240,850,x0-240+330,850+930*q,cam,.85*dm,BLUE); g=pw(g,[box(x0-240,850,x0-240+330,850+930*max(q,.01))],cam,12,dm)
        for i in range(3):
            k=ss(t1+i*.28,t1+i*.28+.4,t); y=680+i*470; g=fill(g,x1-90,y,x1+240,y+310*k,cam,.85,GRN); g=pw(g,[box(x1-90,y,x1+240,y+310*k)],cam,12,k) if k>0 else g
            if i<2: d=ss(t1+.9+i*.2,t1+1.2+i*.2,t)*(.7+.3*math.sin((t-t1)*6)); g=pw(g,arrow((x1+75,y+325),(x1+75,y+455),26),cam,13,d,REDP)
        if w>0: g=pw(g,partm([pl((x1-60,2060),(x1+50,2170),(x1+250,1930))],w)[0],cam,30,1,GRN)
        return g
    return f
DX=[MX+(i-3)*166 for i in range(7)]; Y0,Y1=880,1700
def days(f,cam,q=1):
    s=[]
    for i,x in enumerate(DX): s+=partm([pl((x-66,Y0),(x-66,Y1),(x+66,Y1),(x+66,Y0))],ss(i*.09,i*.09+.4,q) if q<1 else 1)[0]
    return pw(f,s,cam,10)
def thursday(t,a,b): cam=cp(1325,1400-80*li(a,b,t)); f=sheet(cam); f=fill(f,DX[3]-58,Y1-8-560*ss(a+.3,a+.85,t),DX[3]+58,Y1-8,cam,.85); return days(f,cam,li(a,a+.7,t))
def six(tc):
    """the hour of Sunday against six days of ten minutes"""
    def f(t,a,b):
        cam=cp(1325,1420-80*li(a,b,t)); g=sheet(cam); hh=112; k=ss(a+.1,a+.6,t)
        for i in range(6): v=ss(tc+i*.12,tc+.6+i*.12,t); y=(Y1-8-(i+1)*hh)*(1-v)+(Y1-8-hh)*v-230*math.sin(math.pi*v); x=DX[6]*(1-v)+DX[i]*v; g=fill(g,x-58,y+3,x+58,y+hh-3 if v>0 else y+hh,cam,.85*k,GRN if v>.98 else BLUE)
        return pnum(days(g,cam),cam,'6 × 10',250,MX,1960,ss(tc+1.0,tc+1.45,t))
    return f
def longer(t,a,b):
    """the same start, but one memory lasts longer"""
    cam=cp(1325,1380-80*li(a,b,t)); f=sheet(cam); q=ss(a+.9,a+2.6,t)
    for x,L_,c in ((MX-230,430,BLUE),(MX+230,1050,GRN)): h=40+max(0,min(L_,1050*q)-40) if q>0 else 40; f=fill(f,x-130,1900-h,x+130,1900,cam,.85,c); f=pw(f,[box(x-130,1900-h,x+130,1900)],cam,12)
    return pw(f,[pl((MX-470,1906),(MX+470,1906))],cam,11)
def cutup(tc):
    def f(t,a,b):
        cam=cp(1325,1390-90*li(a,b,t)); g=sheet(cam); h=170
        for i in range(6): v=ss(tc+i*.09,tc+.5+i*.09,t); y=850+i*h+(i-2.5)*46*v; x=MX+((-1)**i)*70*v; g=fill(g,x-260,y,x+260,y+h,cam,.85,GRN if v>.98 else BLUE); g=pw(g,[box(x-260,y,x+260,y+h)],cam,11,v) if v>0 else g
        return pw(g,[box(MX-260,850,MX+260,850+6*h)],cam,12,1-ss(tc,tc+.2,t)) if t<tc+.2 else g
    return f
def clock(mins,t0,t1,s=None,col=GRN,ring=None):
    def f(t,a,b):
        cam=cp(1325,1330-70*li(a,b,t)); g=sheet(cam); y=1200 if s else 1325; m=mins*ss(t0,t1,t); x=MX+(9*math.sin(t*70) if ring and ring<t<ring+.75 else 0); r=400
        if m>.2: g=wash(g,np.vstack([pl((x,y)),arc(x,y,r,r,-90,-90+m*6,60)]),cam,.8,col)
        tk=[pl((x+math.cos(i*math.pi/6)*r*.90,y+math.sin(i*math.pi/6)*r*.90),(x+math.cos(i*math.pi/6)*r*.98,y+math.sin(i*math.pi/6)*r*.98)) for i in range(12)]; h=math.radians(-90+m*6); g=pw(g,[circ(x,y,r)]+tk,cam,13); g=pw(g,[pl((x,y),(x,y-r*.78)),pl((x,y),(x+math.cos(h)*r*.84,y+math.sin(h)*r*.84))],cam,14)
        if ring and t>ring: d=1-li(ring+.1,ring+.9,t); g=pw(g,[arc(x,y,r+60+j*46,r+60+j*46,a_,a_+34,16) for j in range(2) for a_ in (-152,-62)],cam,15,d,REDP)
        return pnum(g,cam,s,330,MX,1860,ss(t0+.2,t0+.6,t)) if s else g
    return f
def ninth(t0):
    """three hours in pieces of twenty minutes, one of them is study"""
    def f(t,a,b):
        cam=cp(1325,1380-90*li(a,b,t)); g=sheet(cam); sg=[]
        for i in range(9): c,r=i%3,i//3; x,y=MX+(c-1)*330,850+r*330; g=fill(g,x-145,y-145,x+145,y+145,cam,.85*ss(t0,t0+.4,t) if i==4 else .22,GRN if i==4 else (120,116,112)); sg.append(box(x-145,y-145,x+145,y+145))
        return pnum(pw(g,sg,cam,11),cam,'20',330,MX,1960,ss(t0+.2,t0+.6,t))
    return f
s_=lambda k,d=0:S[k]+d; X=[]
def add(fn,k,d,x=.28): X.append((fn,s_(k,d) if k else 0,x))
if N=='1':
    add(L('askday',(.36,.48,1),(.35,.42,.86)),None,0,0); add(L('faces',(.33,.48,1),(.32,.44,.86)),'beg',1.35); add(L('no',(.50,.48,1),(.51,.42,.84)),'no',-.18,.25); add(L('circle',(.70,.5,1),(.73,.5,.90)),'thu',-.18); add(thursday,'thu',1.55); add(P('mas',(.55,.45,1),(.55,.40,.84)),'lazy',-.15); add(L('no',(.52,.40,.80),(.52,.38,.68),off=24),'tire',-.15)
    add(N_(P('med',(.5,.5,1),(.5,.52,.94))),'nur',-.3,.6); add(L('psych',(.50,.5,1),(.50,.46,.90)),'lab',-.2,.6); add(grid(312,None,1.3,0),'lab',1.35); add(breaks(s_('gap',2.0) if 0 else s_('gap',1.7),s_('gap',.0)),'gap',-.2)
    add(L('can',(.52,.5,1),(.50,.52,.88)),'drop',-.2,.3); add(L('pour',(.42,.5,1),(.40,.5,.90)),'pail',-.18); add(L('flood',(.50,.5,1),(.51,.56,.80)),'you',-.25,.3)
if N=='2':
    add(grid(317,'317',1.6,.5),None,0,0); add(L('latenight',(.42,.5,1),(.40,.45,.86)),'out',-.2); add(L('students',(.50,.5,1),(.50,.56,.86)),'hund',-.2,.3); add(P('lang',(.30,.5,1),(.42,.5,.94)),'hund',1.9); add(breaks(s_('cmp',.75),s_('cmp',1.75),s_('win',.05)),'cmp',-.2); add(longer,'same',-.18); add(six(s_('hour',1.75)),'hour',-.2,.3)
    add(P('mas',(.55,.45,1),(.55,.40,.86)),'mas',-.22,.3); add(L('circle',(.70,.5,1),(.73,.5,.88)),'mas',1.75); add(P('pile',(.53,.55,1),(.57,.45,.90)),'cut',-.25,.3); add(cutup(s_('cut',2.35)),'cut',1.75)
if N=='3':
    add(L('homework',(.37,.5,1),(.35,.48,.86)),None,0,0); add(ninth(s_('twenty',.25)),'twenty',-.2); add(L('boy10',(.45,.5,1),(.45,.46,.86)),'do',-.18,.25); add(clock(10,s_('ten',0),s_('timer',.05),'10',GRN,s_('timer',.12)),'ten',-.15,.25)
    add(L('jump',(.50,.45,1),(.50,.44,.90),num_=('5',380,.5,.17,s_('five',.1))),'five',-.18,.2); add(L('sip',(.42,.5,1),(.44,.46,.86)),'five',2.05,.18); add(P('sip',(.72,.45,.90),(.76,.42,.78)),'five',2.65,.18); add(clock(10,s_('again',.0),s_('again',.9),'10',GRN),'again',-.12,.2)
    add(P('think',(.46,.5,1),(.46,.44,.84)),'tom',-.22,.3); add(P('think',(.60,.66,.72),(.62,.70,.60)),'closed',-.15); add(L('closeb',(.42,.5,1),(.42,.46,.84)),'stop',-.22,.3); add(L('asleep',(.38,.5,1),(.38,.48,.86)),'lying',-.15); add(L('runb',(.37,.5,1),(.42,.5,.94)),'back',-.18); add(L('restman',(.68,.48,1),(.70,.42,.80)),'you',-.25,.3)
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
