"""Long film 1, chapter 1 (hook). usage: ch1_render.py OUT.mp4 [first last]  |  --stills t...
Drawings are made in screen space after the camera move, so pencil lines and grooves stay sharp at any zoom. No words on screen."""
import sys,os,math,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); G=os.environ.get('GEN',R+'/gen'); W,H=map(int,os.environ.get('WH','1920x1080').split('x')); FPS=24; T=43.6; FR=round(T*FPS)
def ss(a,b,t): u=min(1,max(0,(t-a)/(b-a))); return u*u*(3-2*u)
def li(a,b,t): return min(1,max(0,(t-a)/(b-a)))
C=lambda *c:np.array(c,np.float32)
_i={}
def img(n):
    if n not in _i:
        a=cv2.imread(f'{G}/{n}.png'); h,w=a.shape[:2]; _i[n]=a
    return _i[n]
def mat(cam): cx,cy,w=cam; s=W/w; return np.float32([[s,0,W/2-cx*s],[0,s,H/2-cy*s]])
def fit(n,cam,m=(14,26)):
    """keep the camera inside the picture (thin borders of the source are cut)"""
    h,w=img(n).shape[:2]; x,y,cw=cam; cw=min(cw,w-2*m[0],(h-2*m[1])*W/H); ch=cw*H/W; return min(max(x,m[0]+cw/2),w-m[0]-cw/2),min(max(y,m[1]+ch/2),h-m[1]-ch/2),cw
def view(n,cam): return cv2.warpAffine(img(n),mat(cam),(W,H),flags=cv2.INTER_AREA if cam[2]>W*1.2 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
_c={}
def clip(n,t,cam=(.5,.5,1.0)):
    """generated clip: sharpened, borders cut; cam = centre and width in parts of the frame"""
    if n not in _c:
        v=cv2.VideoCapture(f'{G}/{n}.mp4'); f=[]
        while 1:
            ok,x=v.read()
            if not ok: break
            f.append(x)
        _c[n]=f
    f=_c[n]; k=min(max(t*24,0),len(f)-1); a=f[int(round(k))]; h,w=a.shape[:2]; cw=min(cam[2]*w,w*.955,(h-16)*W/H); ch=cw*H/W; x=min(max(cam[0]*w,cw/2+4),w-4-cw/2); y=min(max(cam[1]*h,ch/2+8),h-8-ch/2); s=W/cw
    b=cv2.warpAffine(a,np.float32([[s,0,W/2-x*s],[0,s,H/2-y*s]]),(W,H),flags=cv2.INTER_LANCZOS4).astype(np.float32); return np.clip(b+(b-cv2.GaussianBlur(b,(0,0),2.4))*.75,0,255)
rng=np.random.default_rng(7); NOISE=cv2.GaussianBlur(rng.random((1536,2752)).astype(np.float32),(0,0),1.1); NOISE=(NOISE-NOISE.mean())/NOISE.std()
def grain(cam): return cv2.warpAffine(NOISE,mat(cam),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def stroke(segs,cam,width):
    """mask of lines given in picture coordinates"""
    m=np.zeros((H,W),np.uint8); M=mat(cam); s=M[0,0]; th=max(1,int(round(width*s)))
    for p in segs:
        q=np.array(p,np.float32)@M[:,:2].T+M[:,2]
        if len(q)>1: cv2.polylines(m,[np.round(np.clip(q,-4000,6000)*8).astype(np.int32)],False,255,th,cv2.LINE_AA,3)
    return m.astype(np.float32)/255
def wob(p,q,n=26,a=2.2,seed=0):
    r=np.random.default_rng(seed); u=np.linspace(0,1,n)[:,None]; P=np.array(p,np.float32)*(1-u)+np.array(q,np.float32)*u; w=np.convolve(r.normal(0,1,n+6),np.ones(7)/7,'valid')*a*np.sin(np.pi*u[:,0])**.5; d=np.array(q,np.float32)-np.array(p,np.float32); d/=np.hypot(*d)+1e-6; return P+np.stack([-d[1]*w,d[0]*w],1)
def part(P,k):
    """first k (0..1) of a polyline and its end point"""
    if k<=0: return P[:1],P[0]
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; x=k*L[-1]; i=int(np.searchsorted(L,x)); i=min(max(i,1),len(P)-1); u=(x-L[i-1])/(L[i]-L[i-1]+1e-6); e=P[i-1]*(1-u)+P[i]*u; return np.vstack([P[:i],e]),e
# ---- the drawing (picture coordinates 2752x1536, the same on paper and on sand) ----
CX,CY,A=1180,770,310
SQ=[wob((CX-A,CY-A),(CX+A,CY-A-4),seed=1),wob((CX+A,CY-A-4),(CX+A+3,CY+A),seed=2),wob((CX+A+3,CY+A),(CX-A-2,CY+A+3),seed=3),wob((CX-A-2,CY+A+3),(CX-A,CY-A),seed=4)]
LN=wob((CX,CY),(2752,CY-6),n=60,a=2.6,seed=5); INS=wob((CX,CY),(CX+A,CY-2),seed=6); OUT=wob((CX+A,CY-2),(2752,CY-6),n=50,seed=7)
TK=[wob((CX+x,CY+s*150),(CX+x+dx,CY+s*22),n=8,a=1.2,seed=10+i) for i,(x,dx,s) in enumerate(((60,10,-1),(120,-8,1),(180,8,-1),(238,-6,1)))]
def paper(f,segs,cam,al=1,red=None):
    g=grain(cam); m=stroke(segs,cam,9)*al; m=np.clip(m*(.88+.16*g),0,1)[...,None]; f=f*(1-m*.86)+C(52,50,56)*m*.86
    if red: k,a=red; r=stroke(k,cam,11)*a; b=cv2.GaussianBlur(cv2.resize(r,(W//4,H//4)),(0,0),9); f=f*(1-.80*r[...,None])+C(30,52,214)*.80*r[...,None]; f=f+cv2.resize(b,(W,H))[...,None]*C(10,30,150)*1.5
    return f
def sand(f,segs,cam,al=1):
    """a groove: dark side, light side, little ridge"""
    s=W/cam[2]; m=cv2.GaussianBlur(stroke(segs,cam,24),(0,0),max(.8,2.2*s)); o=max(1,int(round(7*s))); sh=np.roll(m,(-o,-o),(0,1)); hi=np.roll(m,(o,o),(0,1)); g=grain(cam); d=np.clip(m*.55+(sh-hi)*.55,0,1)*al; l=np.clip((hi-m)*.9,0,1)*al
    d=np.clip(d*(1+.10*g),0,1)[...,None]; f=f*(1-d*.52)+C(48,74,112)*d*.52; return f+(255-f)*(l*.55)[...,None]
def glow(f,segs,cam,width,al,col=(60,165,255),core=(190,235,255),blur=10):
    if al<=.004: return f
    m=stroke(segs,cam,width); q=cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(q,(0,0),blur*.35)*.8+cv2.GaussianBlur(q,(0,0),blur)*.9; f=f+cv2.resize(b,(W,H))[...,None]*C(*col)*al; k=(m*al)[...,None]; return f*(1-k*.75)+C(*core)*k*.75
def spot(f,x,y,r,a,col):
    q=4; yy,xx=np.mgrid[0:H//q,0:W//q].astype(np.float32); g=np.exp(-((xx-x/q)**2+(yy-y/q)**2)/(r/q)**2)*a; return f+cv2.resize(g,(W,H))[...,None]*C(*col)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); RAD=np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2)); VG=np.clip((RAD-.35)/.95,0,1)[...,None]**1.5
def vig(f,a,cool=0): return f*(1-VG*a)*(1-cool*C(.10,.28,.36))
# ---- hand with a pencil ----
def hand():
    if 'h' not in _i:
        a=cv2.imread(f'{G}/hand.png').astype(np.float32); a=a[14:-26]; b,g,r=a[...,0],a[...,1],a[...,2]; k=g-np.maximum(r,b); al=1-np.clip((k-18)/60,0,1); al=cv2.GaussianBlur(cv2.erode(al,np.ones((3,3))),(0,0),.9); a[...,1]=np.minimum(g,np.maximum(r,b)*1.02+4)
        n=900; h,w=al.shape; A2=np.zeros((h+n,w+800),np.float32); B2=np.zeros((h+n,w+800,3),np.float32); A2[:h,:w]=al; B2[:h,:w]=a; ra,rb=al[h-4],a[h-4]
        for i in range(n): d=int(i*.79); A2[h-3+i if h-3+i<h+n else -1,d:d+w]=np.maximum(A2[min(h-3+i,h+n-1),d:d+w],ra) if i<3 else ra; B2[min(h-3+i,h+n-1),d:d+w]=rb
        ys,xs=np.where(al>.6); i=xs.argmin(); _i['tip']=(float(xs[i]),float(ys[i])); _i['h']=(B2,A2)
    return _i['h']
def put_hand(f,cam,tip,lift=0,al=1,sc=.70):
    B,Al=hand(); tx,ty=_i['tip']; M=mat(cam); s=M[0,0]*sc; x,y=np.array(tip,np.float32)@M[:,:2].T+M[:,2]; x+=lift*60*M[0,0]; y+=lift*36*M[0,0]
    m=np.float32([[s,0,x-tx*s],[0,s,y-ty*s]]); a=cv2.warpAffine(Al,m,(W,H),flags=cv2.INTER_AREA if s<.8 else cv2.INTER_LINEAR); b=cv2.warpAffine(B,m,(W,H),flags=cv2.INTER_AREA if s<.8 else cv2.INTER_LINEAR)
    d=(10+70*lift)*M[0,0]; sm=np.float32([[s,0,x-tx*s+d*1.5],[0,s,y-ty*s+d]]); q=cv2.warpAffine(Al,np.float32(sm*.25),(W//4,H//4)); q=cv2.resize(cv2.GaussianBlur(q,(0,0),1.6+3*lift),(W,H))[...,None]*.42*al; f=f*(1-q)+C(46,30,22)*q; a=a[...,None]*al
    lum=1-.10*np.clip((yy/H)[...,None],0,1); return f*(1-a)+b*C(.90,.96,1.0)*lum*a
def num(f,s,size,x,y,al,col=(204,240,255)):
    if al<=.004: return f
    k=(s,size)
    if k not in _i: fo=ImageFont.truetype(R+'/../shorts/suffa-01/fonts/NotoSans-Bold.ttf',size); w=int(fo.getlength(s))+80; m=Image.new('L',(w,int(size*1.5)),0); ImageDraw.Draw(m).text((40,10),s,font=fo,fill=255); _i[k]=np.asarray(m,np.float32)/255
    m=np.zeros((H,W),np.float32); q=_i[k]; h,w=q.shape; x0,y0=int(x-w/2),int(y-h/2); m[y0:y0+h,x0:x0+w]=q; sh=np.clip(cv2.GaussianBlur(m,(0,0),14)*1.4,0,1)[...,None]*.55*al; f=f*(1-sh)+C(38,26,14)*sh; m=m[...,None]*al; return f*(1-m)+C(*col)*m
# ================= shots =================
def pick(t): return vig(clip('pen',t*1.12,(.5,.5,.95-.03*t/2.4)),.35)
SQT=(2.55,3.12,3.72,4.32,4.95)
def draw_sq(t):
    seg=[];tip=SQ[0][0];lift=0
    for i in range(4):
        k=ss(SQT[i],SQT[i+1],t) if t<SQT[4] else 1
        if t>=SQT[i]: p,tip=part(SQ[i],k); seg.append(p)
    if t<SQT[0]: lift=1-li(2.35,SQT[0],t)
    return seg,tip,lift
def square_w(t): cam=fit('desk',(1330,800,2560-120*li(2.35,3.75,t))); s,tip,l=draw_sq(t); return vig(put_hand(paper(view('desk',cam),s,cam),cam,tip,l),.45)
def square_c(t):
    s,tip,l=draw_sq(t); q=tuple(np.mean([draw_sq(t+d)[1] for d in np.linspace(-.35,.35,9)],0)); u=ss(4.85,5.2,t); cam=(q[0]+120,q[1]+60,1180+60*li(3.75,5.2,t)); cam=fit('desk',cam); return vig(put_hand(paper(view('desk',cam),s,cam),cam,tip,l+.8*u),.4)
LT=(6.30,8.70)
def line_k(t): return .44*ss(6.30,7.75,t)/1.0+.56*ss(7.55,8.85,t) if t>LT[0] else 0
def line_a(t):
    k=line_k(t); p,tip=part(LN,k); l=.9*(1-ss(5.75,6.28,t)); s=[*SQ]+([p] if k>0 else []); cam=fit('desk',(1240+40*li(5.2,6.9,t),790,1240-90*li(5.2,6.9,t))); return vig(put_hand(paper(view('desk',cam),s,cam),cam,tip,l),.4)
def line_b(t):
    p,tip=part(LN,line_k(t)); u=ss(6.9,8.9,t); cam=fit('desk',(1300+560*u,790,1750-60*u)); f=paper(view('desk',cam),[*SQ,p],cam); q=p[p[:,0]>2262]; f=vig(put_hand(f,cam,tip,0),.4); return glow(f,[q],cam,9,.9) if len(q)>1 else f
def road(t):
    cam=fit('road',(1390,800-20*li(9.4,11.4,t),2500-330*li(9.4,11.4,t))); f=view('road',cam); vx,vy=1390,771; u=ss(9.2,10.9,t); y=lambda s:vy+(1560-vy)/(1+26*s**1.7); S=np.linspace(0,u,60); P=[]
    X=lambda yy_:vx+(1363-vx)*(yy_-vy)/(1536-vy)
    pts=np.array([[X(y(s)),y(s)] for s in S],np.float32); M=mat(cam); q=pts@M[:,:2].T+M[:,2]; w=np.clip((pts[:,1]-vy)/(1560-vy),0,1)*46*M[0,0]+1.2; poly=np.vstack([np.stack([q[:,0]-w/2,q[:,1]],1),np.stack([q[:,0]+w/2,q[:,1]],1)[::-1]]); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(poly*8).astype(np.int32)],255,cv2.LINE_AA,3); m=m.astype(np.float32)/255
    b=cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),12); f=f+cv2.resize(b,(W,H))[...,None]*C(40,130,235)*1.25; f=f*(1-m[...,None]*.85)+C(175,230,255)*m[...,None]*.85; e=q[-1]; f=spot(f,e[0],e[1],30+150*(1-u)+70*ss(10.6,11.1,t),.9,(120,200,255)); return vig(f,.35)
def man(t): return vig(clip('man',.95+(t-11.35),(.56,.47,.90-.035*(t-11.35))),.35)
def whole(t): cam=fit('desk',(1420,780,2320-160*li(12.8,13.7,t))); return vig(paper(view('desk',cam),[*SQ,LN],cam),.45)
def ages(t): return vig(clip('ages',(t-13.7)*1.05,(.5,.47,.955-.03*(t-13.7)/2.2)),.25)
def scary(t): u=li(15.9,17.5,t); cam=fit('desk',(1330+110*u,780,1900-700*u)); return vig(paper(view('desk',cam),[*SQ,LN],cam),.55+.35*u,.25+.45*u)
def eyes(t): cam=fit('man',(1800,470,820-60*li(17.45,18.2,t))); return vig(view('man',cam),.5,.15)
def edge(t):
    u=li(18.15,19.5,t); cam=fit('desk',(1560+40*u,CY-6,760-110*u)); f=vig(view('desk',cam)*.62,.75,.6); return paper(f,[*SQ,LN],cam,red=([OUT],ss(18.2,18.9,t)))
def shade(f,t):
    """palm shadows breathe a little"""
    return f*(1+.012*math.sin(t*1.7))
def turn(t):
    """paper becomes sand, the drawing stays"""
    u=ss(19.75,20.75,t); cam=fit('sand',(1400,775,2280-160*li(19.5,22.1,t))); cp=fit('desk',cam); s=view('sand',cam); s=sand(s,[*SQ,LN,*TK],cam); s=vig(s,.22)
    if u<1:
        p=vig(paper(view('desk',cam),[*SQ,LN],cam)*.8,.6,.35); g=grain((1376,768,1500))*.5+.5; d=np.hypot((xx-W*.42)/W,(yy-H*.5)/H); m=np.clip((u*1.9-d*1.2-.10-g*.10)/.16,0,1)[...,None]; s=p*(1-m)+s*m
    return num(s,'1400',220,W*.75,H*.26,ss(20.15,20.6,t)*(1-ss(21.85,22.1,t)))
def med_w(t): return vig(clip('med',.2+(t-22.1),(.5,.52,.955-.05*(t-22.1)/2.2)),.18)
def med_c(t): cam=fit('med',(1560+40*li(24.2,25.6,t),1010,1420-70*li(24.2,25.6,t))); f=view('med',cam); return vig(f*(1+.02*math.sin(t*2.2)),.22)
def empty(t): cam=fit('sand',(1250-60*li(25.6,27.1,t),770,2100)); return vig(shade(view('sand',cam),t),.2)
def groove(t):
    k=[ss(27.15+i*.26,27.41+i*.26,t) for i in range(4)]; seg=[part(SQ[i],k[i])[0] for i in range(4) if k[i]>0]; e=ss(28.15,28.65,t); seg+=[part(LN,e*.6)[0]] if e>0 else []; cam=fit('sand',(1290,790,1500-60*li(27.1,28.7,t))); f=sand(view('sand',cam),seg,cam)
    tip=part(SQ[max(i for i in range(4) if k[i]>0)],k[max(i for i in range(4) if k[i]>0)])[1] if any(x>0 for x in k) else SQ[0][0]; tip=part(LN,e*.6)[1] if e>0 else tip; M=mat(cam); q=np.array(tip)@M[:,:2].T+M[:,2]; return vig(spot(f,q[0],q[1],95,.55,(120,205,255)),.2)       # only light touches the sand
def sahaba(t): return vig(clip('sah',(t-28.7),(.45,.5,.90-.03*(t-28.7)/2.6)),.2)
def plan(t):
    cam=fit('sand',(1420,775,2250-210*li(31.3,35.5,t))); f=vig(sand(view('sand',cam),[*SQ,LN,*TK],cam),.28); K=(33.90,34.28,34.62,34.96); dark=ss(33.7,33.95,t)*.38; f=f*(1-dark)
    for i,g in enumerate((SQ,[INS],TK,[OUT])): u=t-K[i]; f=glow(f,g,cam,15,(ss(0,.12,u)*(1-.55*ss(.35,.8,u))) if u>0 else 0,col=(60,165,255) if i<3 else (40,80,255),core=(190,235,255) if i<3 else (150,190,255))
    return f
def lab_w(t): cam=fit('lab',(1376,768,2700-200*li(35.5,36.95,t))); return vig(view('lab',cam),.2)
def lab_c(t): cam=fit('lab',(1000-40*li(36.95,38.2,t),930,1080-60*li(36.95,38.2,t))); return vig(view('lab',cam),.25)
AX,AY=1262,776; AS=[wob((AX-390,AY-390),(AX+390,AY-390),seed=21),wob((AX+390,AY-390),(AX+390,AY+390),seed=22),wob((AX+390,AY+390),(AX-390,AY+390),seed=23),wob((AX-390,AY+390),(AX-390,AY-390),seed=24)]; AL=wob((AX,AY),(2790,AY-4),n=60,seed=25)
def aerial(t):
    u=ss(38.2,42.6,t); cam=fit('aer',(1390+0*u,772,1150+1540*u)); f=view('aer',cam); k=ss(38.5,39.9,t); L4=[part(AS[i],min(1,max(0,k*4-i)))[0] for i in range(4) if k*4>i]; e=ss(39.7,41.2,t); L4+=[part(AL,e)[0]] if e>0 else []
    f=sand(f,L4,cam,.9); M=mat(cam); sx,sy=np.array((1376,752))@M[:,:2].T+M[:,2]; f=glow(f,L4,cam,9,.62*ss(38.6,39.4,t)); p=ss(40.35,40.8,t); f=spot(f,sx,sy,150+60*p,.28*p,(120,205,255)); return vig(f,.30)
SH=[(pick,0),(square_w,2.35),(square_c,3.75),(line_a,5.20),(line_b,6.95),(road,9.40),(man,11.35),(whole,12.80),(ages,13.70),(scary,15.90),(eyes,17.45),(edge,18.15),(turn,19.50),(med_w,22.10),(med_c,24.20),(empty,25.60),(groove,27.10),(sahaba,28.70),(plan,31.30),(lab_w,35.50),(lab_c,36.95),(aerial,38.20)]
def frame(t):
    f=[fn for fn,a in SH if t>=a-1e-6][-1](t); f=f*ss(-.02,.35,t)*(1-ss(T-.45,T-.02,t)); return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='--stills':
        for s in sys.argv[2:]: cv2.imwrite(f'{R}/build/c1_{float(s):05.2f}.jpg',frame(float(s)),[1,90])
        sys.exit()
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,FR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[1]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
