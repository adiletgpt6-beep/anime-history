"""Film 4, "he had already drunk". usage: GEN=dir render.py OUT.mp4 [first last] | --stills t... | --mid part [from to] | --list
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
def drop(x,y,r): a=np.linspace(math.radians(-52),math.radians(232),46); return np.vstack([pl((x,y-1.75*r)),np.stack([x+r*np.cos(a),y+r*np.sin(a)],1),pl((x,y-1.75*r))]).astype(np.float32)
def cool(t,a,b):
    """the dog cools down and loses water: the thermometer falls and the water falls with it"""
    s1,s2,s3=s_(21),s_(22),s_(23); cam=desk(1376,760,1900-80*li(a,b,t)); f=sheet(cam); u=ss(s1+.5,s1+2.4,t); w=1-.80*ss(s2+1.0,s2+2.8,t); w*=1-ss(s3+.1,s3+1.1,t)
    x,y0,y1=960,380,1010; yt=y1-(560-330*u); hot=np.array(REDP)*(1-u)+np.array(BLUE)*u; q=ss(a+.05,a+.6,t); f=fill(f,x-34,yt,x+34,y1+40,cam,.9*q,tuple(hot)); f=wash(f,circ(x,1110,92),cam,.9*q,tuple(hot)); f=pw(f,partm([np.vstack([arc(x,y0,52,52,180,360,20),arc(x,1110,108,108,-60,240,60),pl((x-52,y0))])],q)[0],cam,11); f=pw(f,[pl((x+74,y0+60+i*110),(x+(120 if i%2 else 146),y0+60+i*110)) for i in range(6)],cam,7,q)
    x,r=1760,250; y=860; D=drop(x,y,r); k=ss(s2-.2,s2+.4,t)
    if k>0:
        top=y+r-(2.75*r)*w; M=D[:,1]>=top
        if w>.02 and M.sum()>2:
            P_=D[M]; f=wash(f,np.vstack([P_,P_[:1]]),cam,.85*k,BLUE)
        f=pw(f,partm([D],k)[0],cam,12)
        if t>s3: f=pw(f,[D],cam,12,.6+.4*math.sin((t-s3)*7),REDP)
    for i in range(3):
        d=ss(s1+.2,s1+.6,t)*(1-ss(s2-.4,s2,t)); v=((t-a)*.55+i/3)%1; f=pw(f,[np.stack([1300+i*150+26*np.sin(np.linspace(0,7,30)+t*3+i),np.linspace(1000-v*260,760-v*260,30)],1).astype(np.float32)],cam,9,d*math.sin(math.pi*v),BLUE)
    return f
def bars(h1,h2,t1,t2,ico=None):
    """two groups, the second bar is taller; no numbers, the script gives none"""
    def f(t,a,b):
        cam=desk(1376,760,1850-90*li(a,b,t)); f=pw(sheet(cam),[pl((860,1130),(1900,1130))],cam,10)
        for x,h,c,t0 in ((1130,h1,BLUE,t1),(1630,h2,(60,110,214),t2)):
            q=ss(a+t0,a+t0+.8,t); f=fill(f,x-130,1130-h*q,x+130,1130,cam,.88,c); f=pw(f,[box(x-130,1130-max(4,h*q),x+130,1130)],cam,11,ss(a+t0,a+t0+.2,t))
            if ico and q>.5: D=ico(x,1130-h-95); k=ss(a+t0+.5,a+t0+.9,t); f=wash(f,D,cam,.8*k,BLUE); f=pw(f,partm([D],k)[0],cam,9)
        return f
    return f
def seems(t,a,b):
    """a big trouble, and how small it looks from the warm side"""
    cam=desk(1376,760,1960-80*li(a,b,t)); f=sheet(cam); q=ss(a+.1,a+.9,t); f=wash(f,circ(960,760,330),cam,.8*q,(64,70,200)); f=pw(f,partm([circ(960,760,330)],q)[0],cam,12); k=ss(a+1.6,a+2.3,t); r=330-225*k
    if k>0: f=wash(f,circ(1830,760,r),cam,.8,(64,70,200)); f=pw(f,[circ(1830,760,r)],cam,12); f=pw(f,[c[j:j+3] for c in [circ(1830,760,330)] for j in range(0,len(c)-2,6)],cam,7,.55*k)
    d=ss(a+1.1,a+1.6,t); return pw(f,partm([pl((1350,760),(1470,760)),pl((1430,715),(1475,760),(1430,805))],d)[0],cam,13,1,REDP) if d>0 else f
WX,WT,WB=1376,430,1210
def well(f,cam,k=1):
    """a well cut open, water at the bottom"""
    r=150; f=wash(f,box(WX-r,WB-130,WX+r,WB),cam,.8*k,BLUE); L=[pl((WX-760,WT),(WX-r-40,WT),(WX-r-40,WT-95),(WX-r,WT-95),(WX-r,WB)),pl((WX+760,WT),(WX+r+40,WT),(WX+r+40,WT-95),(WX+r,WT-95),(WX+r,WB)),pl((WX-r,WB),(WX+r,WB)),np.stack([np.linspace(WX-r,WX+r,30),WB-130+7*np.sin(np.linspace(0,16,30))],1).astype(np.float32)]
    f=pw(f,partm(L,k)[0],cam,11); S_=[pl((WX+s*(r+8),y),(WX+s*(r+58),y)) for s in (-1,1) for y in range(WT+80,WB,110)]; return pw(f,S_,cam,6,.6*k)
def bootl(x,y,s): return [np.array([(-.42,-1),(.42,-1),(.38,.18),(.95,.45),(1.02,.86),(-.44,.86),(-.36,.1),(-.42,-1)],np.float32)*s+pl((x,y))]
def way(f,cam,x,k0,k1,col):
    """down k0, up k1, with arrow heads"""
    y0,y1=WT-40,WB-160
    if k0>0: y=y0+(y1-y0)*k0; f=pw(f,[pl((x-36,y0),(x-36,y)),pl((x-70,y-42),(x-36,y+4),(x-2,y-42))],cam,17,1,col)
    if k1>0: y=y1-(y1-y0)*k1; f=pw(f,[pl((x+46,y1),(x+46,y)),pl((x+12,y+42),(x+46,y-4),(x+80,y+42))],cam,17,1,col)
    return f
def twice(t,a,b):
    """first time for himself, second time with a boot of water"""
    s1,s2,s3=s_(66),s_(67),s_(68); cam=desk(1376,790,1960-90*li(a,b,t)); f=well(sheet(cam),cam,ss(a,a+.7,t)); g=ss(s2-.1,s2+.3,t)
    f=way(f,cam,WX-8,ss(s1+.6,s1+1.7,t),0,(60,110,214)) if t<s2+.0 else f
    if t>=s2: f=way(f,cam,WX-70,li(s2,s2+.5,t),ss(s2+.4,s2+1.0,t),BLUE); D=drop(WX-460,WT-190,70); k=ss(s2+.7,s2+1.1,t); f=wash(f,D,cam,.85*k,BLUE); f=pw(f,partm([D],k)[0],cam,10)
    if t>=s3: f=way(f,cam,WX+74,li(s3-.1,s3+.3,t),ss(s3+.4,s3+1.7,t),GRN); k=ss(s3+1.5,s3+2.0,t); BT=bootl(WX+470,WT-190,120); f=wash(f,BT[0],cam,.8*k,(60,96,150)); f=pw(f,partm(BT,k)[0],cam,11)
    return f
def ends(k1,k2,k3):
    """the same well at the end of the film"""
    def f(t,a,b):
        s1,s2,s3=s_(k1),s_(k2),s_(k3); cam=desk(1376,790,1960-110*li(a,b,t)); f=well(sheet(cam),cam,ss(a,a+.7,t)); f=way(f,cam,WX-70,ss(s1+.5,s1+1.5,t),ss(s2-.1,s2+.8,t),BLUE); D=drop(WX-460,WT-190,70); k=ss(s2+.5,s2+1.0,t); f=wash(f,D,cam,.85*k,BLUE); f=pw(f,partm([D],k)[0],cam,10) if k>0 else f
        f=way(f,cam,WX+74,ss(s3+.1,s3+.9,t),ss(s3+1.0,s3+1.9,t),GRN); k=ss(s3+1.1,s3+1.8,t); H_=HEART*105+pl((WX+470,WT-190)); f=wash(f,H_,cam,.8*k,(84,92,222)); return pw(f,partm([H_],k)[0],cam,11) if k>0 else f
    return f
def rat(x,y,s,m=1):
    u=np.linspace(0,1,30)[:,None]; bz=lambda a,b,c,d:(1-u)**3*np.array(a)+3*(1-u)**2*u*np.array(b)+3*(1-u)*u*u*np.array(c)+u**3*np.array(d); g=lambda q:np.asarray(q,np.float32)*[s*m,s]+pl((x,y)); body=np.vstack([bz((-.78,.38),(-.95,-.45),(-.1,-.62),(.35,-.28)),bz((.35,-.28),(.62,-.30),(.85,-.05),(1.0,.12)),bz((1.0,.12),(.85,.34),(.5,.40),(-.78,.38))]); return g(body).astype(np.float32),[g(body),g(arc(.42,-.32,.15,.17,0,360,20)),g(bz((-.80,.30),(-1.25,.34),(-1.20,-.18),(-1.55,-.10))),g(arc(.74,-.02,.035,.035,0,360,8))]
def rats30(t,a,b):
    cam=desk(1450,760,2060-110*li(a,b,t)); f=sheet(cam); s=s_(78); k=ss(a+.1,a+.9,t)*30; n=li(s+.9,s+3.4,t)*23; M=mat(cam); m=np.zeros((H,W),np.uint8); Q=[(610+(i%6)*205,400+(i//6)*185) for i in range(30)]; Ln=[]
    for i,(x,y) in enumerate(Q):
        if i<k:
            p,l=rat(x,y,78); Ln+=l
            if i<n: cv2.fillPoly(m,[np.round((p@M[:,:2].T+M[:,2])*8).astype(np.int32)],255,cv2.LINE_AA,3)
    z=(m.astype(np.float32)/255*(.86+.1*grain(cam)))[...,None]*.75; f=f*(1-z)+C(*GRN)*z; f=pw(f,[np.asarray(q,np.float32) for q in Ln],cam,6); f=pnum(f,cam,'23',330,2020,610,ss(s+1.2,s+1.7,t),1,GRN); f=pw(f,[pl((1860,800),(2180,800))],cam,11,ss(s+1.9,s+2.2,t)); return pnum(f,cam,'30',250,2020,990,ss(s+2.0,s+2.4,t))
def twoweeks(t,a,b):
    cam=desk(1376,760,1900-90*li(a,b,t)); f=sheet(cam); sg=[]
    for i in range(14): c,r=i%7,i//7; x,y=1376+(c-3)*200,620+r*250; q=ss(a+.15+i*.13,a+.40+i*.13,t); f=fill(f,x-82,y-100,x+82,y+100,cam,.8*q,GRN); sg.append(box(x-82,y-100,x+82,y+100))
    f=pw(f,sg,cam,9); return pnum(f,cam,'14',230,1376,1150,ss(a+1.7,a+2.1,t))
def waves(t,a,b):
    """the brain of the storyteller and the brain of the listener: the same line, one, two, three seconds later"""
    s=s_(136); cam=desk(1376,760,2030-70*li(a,b,t)); f=sheet(cam); X=np.linspace(560,2190,260); w=lambda u:70*np.sin(u/57)+46*np.sin(u/31+1.2)+30*np.sin(u/19+.4); k=ss(a+.05,a+.9,t); n=max(2,int(260*k)); c=s+5.1; st=(0 if t<c else 1 if t<c+.55 else 2 if t<c+1.05 else 3); sh=95*(ss(c-.15,c+.15,t)+ss(c+.45,c+.65,t)+ss(c+.95,c+1.15,t))
    f=pw(f,[np.stack([X[:n],520+w(X[:n])],1).astype(np.float32)],cam,15,1,(40,150,235)); f=pw(f,[np.stack([X[:n],980+w(X[:n]-sh)],1).astype(np.float32)],cam,15,1,BLUE)
    if sh>4: x0=1376-57*0+0; j=1262; f=pw(f,[pl((j,350),(j,1150))],cam,5,.6,REDP); f=pw(f,[pl((j+sh,810),(j+sh,1150))],cam,5,.6,REDP); f=pw(f,arrow((j,1190),(j+sh,1190),24) if sh>70 else [pl((j,1190),(j+sh,1190))],cam,10,1,REDP)
    for i in (1,2,3): v=ss(c+(i-1)*.5-.1,c+(i-1)*.5+.2,t); f=pnum(f,cam,str(i),220 if st==i else 170,1700+(i-1)*190,1230,v,1,REDP if st==i else INK)
    return f
ND=[(.13,.40),(.17,.30),(.22,.24),(.27,.27),(.29,.36),(.24,.38),(.19,.45)]
def twoheads(sync=True,d0=.3):
    """lights run in the left head, the same lights run a little later in the right one; without understanding they do not"""
    def f(t,a,b):
        F4.trim(); cam=cm(lerp((.5,.5,.98),(.5,.48,.88),soft(li(a,b+.3,t))),'heads'); g=vig(view('heads',cam),.2); r=np.random.default_rng(3)
        for side,dl in ((0,0),(1,.55)):
            for j in range(int((b-a)/.32)+2):
                u=t-(a+d0+j*.32+dl); 
                if not 0<=u<.85: continue
                i=j*3%len(ND) if side==0 or sync else int(r.integers(len(ND))); x,y=ND[i]; x+=.5*side; q=scr((x*2752,y*1536),cam); al=min(1,u/.08)*(1-u/.85); al*=1 if side==0 or sync else .28; g=spot(g,q[0],q[1],74,.95*al,(90,190,255) if side==0 or sync else (190,150,120)); g=glow(g,[arc(q[0],q[1],12,12,0,360,18)],SC,8,al)
        return g
    return f
def cent(t,a,b):
    """fourteen centuries, stone by stone"""
    cam=desk(1376,760,2050-90*li(a,b,t)); f=sheet(cam); s=s_(189); sg=[]
    for i in range(14): x=1376+(i-6.5)*112; q=ss(s+.2+i*.12,s+.5+i*.12,t); c=circ(x,800+18*math.sin(i*1.7),44); f=wash(f,c,cam,.85*q,(70,130,190)); sg+=partm([c],q)[0] if q>0 else []
    return pnum(pw(f,sg,cam,9),cam,'14',300,1376,500,ss(s+1.5,s+1.9,t))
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
