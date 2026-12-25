"""Suffa 01, version 2 "Nur". Same voice, same word timings, same drawing geometry as render.py.
Clips (Wan 3.0, 480p) are read from gen/v2/: s1 sand, s2 companions + light, s3 faces, s5 path, s7 night->city, s8 modern desk; gen/trail.mp4 trail.
usage: render_nur.py OUT.mp4 [first last] | --stills t..."""
import sys,os,math,subprocess,numpy as np,cv2,cairocffi as cairo
from PIL import Image,ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import render as R
from render import W,H,FPS,ss,win,c01,stroke,P_SQ,P_LN,P_TK,at,w,t_sq,t_ln,t_tk,EDGE,TICKS
G=os.path.join(HERE,'..','gen'); T_END=R.T_END
CREAM,GRN,ORG,INK='#FFF0CC','#3DE8A0','#FF9A4A','#1F2A37'
bgr=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
C1,C2,C3,C5,CT,C6,C7,C8,C9=w('Бул',0)-.05,w('Пайгамбарыбыз',0),w('Чарчынын',0)-.02,w('Адамдын',2)-.32,w('өмүрүнөн',0)-.05,w('Ал',2)-.02,w('Миң',0)-.04,w('түшүндүргөн',1,True)+.03,w('Келерки',0)-.05
# ---------- clips ----------
_c={}
def clip(n,t,rate=1.0):
    if n not in _c:
        v=cv2.VideoCapture(f'{G}/{n}.mp4'); f=v.get(cv2.CAP_PROP_FPS) or 30; fr=[]
        while 1:
            ok,x=v.read()
            if not ok: break
            fr.append(x)
        assert fr,n; _c[n]=(fr,f)
    fr,f=_c[n]; im=fr[min(len(fr)-1,max(0,int(round(t*f*rate))))]; h,wd=im.shape[:2]; hh=min(h,int(round(wd*16/9))); y=(h-hh)//2
    a=cv2.resize(im[y:y+hh],(W,H),interpolation=cv2.INTER_LANCZOS4); return cv2.addWeighted(a,1.5,cv2.GaussianBlur(a,(0,0),2.4),-.5,0)
def zoom(im,cx,cy,z,dx=0,dy=0):
    cx=min(max(cx,W/2/z),W-W/2/z); cy=min(max(cy,H/2/z),H-H/2/z); M=np.float32([[z,0,W/2-cx*z+dx],[0,z,H/2-cy*z+dy]])
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),(cx,cy,z,dx,dy)
def keys(K,t):
    for a,b in zip(K[:-1],K[1:]):
        if t<=b[0]: s=ss(a[0],b[0],t); return [a[i]+(b[i]-a[i])*s for i in range(1,len(a))]
    return list(K[-1][1:])
# ---------- light drawing ----------
def surf(): b=np.zeros((H,W,4),np.uint8); return b,cairo.ImageSurface.create_for_data(memoryview(b).cast('B'),cairo.FORMAT_ARGB32,W,H)
def lines(t,cam=None,mode='light',done=False,lw=8.6):
    """premultiplied BGRA of the drawing at time t; the only place the geometry is drawn"""
    b,sf=surf(); c=cairo.Context(sf)
    if cam: cx,cy,z,dx,dy=cam; c.translate(W/2+dx,H/2+dy); c.scale(z,z); c.translate(-cx,-cy)
    base=c01(INK if mode=='ink' else CREAM); e=(EDGE-213)/698
    f_sq=1 if done else min(1,max(0,(t-t_sq[0])/(t_sq[1]-t_sq[0]))); f_ln=1 if done else (0 if t<t_ln[0] else min(1,ss(*t_ln,t)*.35+.65*(t-t_ln[0])/(t_ln[1]-t_ln[0])))
    ex=C3-.4<t<C7+.2 and mode=='light'
    dim=win(t,R.t_tks-.3,C7+.1,.4) if ex else 0; col=tuple(x*(1-.35*dim) for x in base)
    stroke(c,P_SQ,f_sq,lw,col)
    if ex:
        per=min(1,max(0,(t-R.t_per[0])/(R.t_per[1]-R.t_per[0])))
        if per>0: stroke(c,P_SQ,per,lw*1.6,base,alpha=1-.8*dim)
    stroke(c,P_LN,f_ln,lw,col)
    if ex:
        g=ss(R.t_in,R.t_in+.75,t); o=ss(R.t_out[0],R.t_out[1],t)
        if g>0: stroke(c,P_LN,e*g,lw*1.75,c01(GRN),alpha=1-.45*dim)
        if o>0: stroke(c,P_LN,e+(1-e)*o,lw*1.8,c01(ORG),f0=e,alpha=1-.45*dim)
    for i,(P,(x,y)) in enumerate(zip(P_TK,t_tk)):
        f=1 if done else min(1,max(0,(t-x)/(y-x))); h=hit(t,i) if ex else 0
        k=tuple(p+(q-p)*min(1,h*1.3) for p,q in zip(base,c01(ORG))); stroke(c,P,f,lw*(1+.35*dim+1.3*h),k)
    sf.flush(); return b
HITS=[R.t_tks+.05+i*(w('болот',0)-.05-R.t_tks)/5 for i in range(6)]
def hit(t,i): u=t-HITS[i]; return 0 if u<0 else math.exp(-u*3.2)*min(1,u/.05)
def lit(fr,b,glow=1.0,groove=.5):
    """engrave the lines in the ground and make them shine"""
    a=b[...,3]; f=fr.astype(np.float32)
    if a.any():
        sh=cv2.GaussianBlur(np.roll(a,(5,4),(0,1)),(0,0),4).astype(np.float32)[...,None]/255; f*=1-groove*sh
        f=f*(1-a[...,None].astype(np.float32)/255)+b[...,:3]
        q=cv2.resize(b[...,:3],(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); g=cv2.GaussianBlur(q,(0,0),4)*1.0+cv2.GaussianBlur(q,(0,0),15)*1.75
        f+=cv2.resize(g,(W,H))*glow*np.array([.50,.80,.92],np.float32)
    return f
RN=np.random.default_rng(21); N=900; SP=np.c_[RN.normal(0,1,N),RN.normal(0,1,N),RN.uniform(.35,1,N),RN.uniform(1.5,4.2,N)]
def sparks(f,t,tip,t0,t1,cam=None,rate=70,spd=95,col=(120,205,255)):
    k0=int(max(0,(t-1.0-t0)*rate)); k1=int((min(t,t1)-t0)*rate); ov=np.zeros((H//2,W//2),np.float32)
    for k in range(k0,k1+1):
        te=t0+k/rate; u=t-te; vx,vy,l,r=SP[k%N]
        if u<0 or u>l: continue
        x,y=tip(te); x+=vx*spd*u; y+=vy*spd*u-70*u*u
        if cam: cx,cy,z,dx,dy=cam; x,y=(x-cx)*z+W/2+dx,(y-cy)*z+H/2+dy
        cv2.circle(ov,(int(x*8),int(y*8)),int(r*8),float((1-u/l)**1.5),-1,cv2.LINE_AA,4)
    if ov.any(): ov=ov+cv2.GaussianBlur(ov,(0,0),5)*1.6; f+=cv2.resize(ov,(W,H))[...,None]*np.array(col,np.float32)
    return f
def tipglow(f,x,y,r=46,s=1.0,col=(150,220,255)):
    x0,y0=int(x)-3*r,int(y)-3*r; g=np.mgrid[0:6*r,0:6*r]-3*r; m=np.exp(-(g[0]**2+g[1]**2)/(2*(r*.55)**2))*s
    a,b,c,d=max(0,y0),min(H,y0+6*r),max(0,x0),min(W,x0+6*r)
    if b>a and d>c: f[a:b,c:d]+=m[a-y0:b-y0,c-x0:d-x0][...,None]*np.array(col,np.float32)
    return f
_t={}
def text(f,ls,size,cols,x,y,al,ink=False):
    if al<=.004: return f
    k=(str(ls),size,ink)
    if k not in _t:
        fo=R.font(size); ws=[fo.getlength(l) for l in ls]; assert max(ws)<=W-180,(ls,max(ws)); mw=int(max(ws))+120; mh=int(size*1.22*len(ls)+size*.5)+100
        rgb=np.zeros((mh,mw,3),np.float32); A=np.zeros((mh,mw),np.float32)
        for i,l in enumerate(ls):
            m=Image.new('L',(mw,mh),0); ImageDraw.Draw(m).text(((mw-ws[i])/2,50+i*size*1.22),l,font=fo,fill=255); m=np.asarray(m,np.float32)/255; A=np.maximum(A,m); rgb+=m[...,None]*bgr(cols[i])
        h=np.clip(cv2.GaussianBlur(cv2.dilate(A,np.ones((7,7))),(0,0),13)*1.25,0,1)*.62; _t[k]=(rgb,A,h)
    rgb,A,h=_t[k]; mh,mw=A.shape; x0,y0=int(x-mw/2),int(y-50+10*(1-al)); a,b,c,d=max(0,y0),min(H,y0+mh),max(0,x0),min(W,x0+mw); s=np.s_[a-y0:b-y0,c-x0:d-x0]
    r=f[a:b,c:d]; r=r*(1-(h[s]*al)[...,None])+np.array([38,26,14],np.float32)*(h[s]*al)[...,None]; f[a:b,c:d]=r*(1-(A[s]*al)[...,None])+rgb[s]*al; return f
def lab(f,ls,size,cols,x,y,a0,a1,t,cam=None):
    al=win(t,a0,a1) if a0>=0 else 1-ss(a1-.22,a1,t)
    if cam: cx,cy,z,dx,dy=cam; x,y=(x-cx)*z+W/2+dx,(y-cy)*z+H/2+dy
    return text(f,ls,size,cols,x,y,al)
VIG=cv2.resize(np.clip(1.08-.42*(((R.xx-540)/900)**2+((R.yy-900)/1500)**2),.55,1),(W,H))[...,None]
# ---------- scenes ----------
def tip(t): return R.pen_state(t)[0]
def s1(t):
    im,cam=zoom(clip('v2/s1',t),*keys([(0,450,900,1.24),(1.3,455,930,1.19),(2.3,455,930,1.19),(4.6,610,938,1.14),(6.9,540,955,1.0)],t)); f=im.astype(np.float32)*VIG*.86
    pulse=.55*math.exp(-3*max(0,t-t_sq[1])) if t>t_sq[1] else 0; end=1.6*ss(C1-.45,C1+.25,t)
    f=lit(f,lines(t,cam),1+pulse+end); b=t_tk[-1][1]
    act=[(t_sq[0],t_sq[1]),t_ln]+list(t_tk)
    for a,e in act: f=sparks(f,t,tip,a,e,cam)
    if any(a<=t<=e for a,e in act):
        x,y=tip(t); cx,cy,z,dx,dy=cam; f=tipglow(f,(x-cx)*z+W/2,(y-cy)*z+H/2)
    for ls,s,cs,y,a,e in(([['Ал МУНУ','чийген'],104,[ORG,CREAM],250,-1,2.5]),(['Чарчы'],96,[CREAM],1370,t_sq[1]+.05,t_ln[0]+.2),(['Сызык'],96,[CREAM],1370,t_ln[1]-.1,t_tk[0][0]+.22),(['Сызыкчалар'],96,[CREAM],1370,w('сызыкчалар',0)-.02,C1+.05)): f=lab(f,ls,s,cs,500,y,a,e,t)
    return f
def warp(b,quad,rect):
    x0,y0,x1,y1=rect; M=cv2.getPerspectiveTransform(np.float32([[x0,y0],[x1,y0],[x1,y1],[x0,y1]]),np.float32(quad)); return cv2.warpPerspective(b,M,(W,H),flags=cv2.INTER_AREA)
def s2(t):
    u=t-C1; f=clip('v2/s2',u+.25).astype(np.float32); b=warp(lines(t,done=True,lw=13),[(372,1196),(722,1196),(846,1420),(236,1420)],(130,640,950,1230)); f=lit(f,b,.75*(1+.8*math.exp(-1.6*max(0,u))),.95)
    f,_=zoom(np.clip(f,0,255).astype(np.uint8),540,1010,1+.07*ss(C1-.3,C2+.3,t)); f=f.astype(np.float32)
    return lab(f,['Сахих аль-Бухари • 6417'],66,[CREAM],540,1490,w('Имам',0)-.1,w('айтылат',0,True)-.02,t)
def s3(t): f,_=zoom(clip('v2/s3',t-C2+.1),480,850,1.10+.03*ss(C2,C3,t)); return f.astype(np.float32)
def s4(t):
    im,cam=zoom(clip('v2/s1',(t-C3)*.98+.1 if t-C3<6.6 else 6.9-(t-C3-6.6)),*keys([(C3-.4,540,955,1.0),(R.t_q,540,950,1.05),(R.t_q+1.7,650,945,1.24),(C5+.4,652,945,1.27)],t)); f=lit(im.astype(np.float32)*VIG*.86,lines(t,cam,done=True),1.05+.5*ss(C5-.5,C5+.2,t))
    if R.t_per[0]<t<R.t_per[1]+1: f=sparks(f,t,lambda q:at(P_SQ,min(1,(q-R.t_per[0])/(R.t_per[1]-R.t_per[0]))),*R.t_per,cam,rate=60)
    e=(EDGE-213)/698
    if R.t_out[0]<t<R.t_out[1]+1.2: f=sparks(f,t,lambda q:at(P_LN,e+(1-e)*ss(*R.t_out,q)),R.t_out[0],R.t_out[1]+.5,cam,rate=110,spd=130,col=(70,160,255))
    f=lab(f,['Адам'],88,[GRN],420,1035,R.t_adam-.05,R.t_q+.3,t,cam); f=lab(f,['Өмүр мөөнөтү'],82,[CREAM],440,540,R.t_om-.05,R.t_q+.3,t,cam)
    return lab(f,['Үмүт'],98,[ORG],800,768,R.t_um-.12,C5+.2,t,cam)
VX,VY=551,971
def s5(t):
    """the line of hope runs away between the listeners to the horizon"""
    u=(t-C5)/(CT-C5); f=clip('v2/s5',(t-C5)+1.9).astype(np.float32); p=min(1,max(0,u*1.18+.05))**.62; hy=1930+(VY-1930)*p
    y=np.linspace(1930,hy,90); k=(y-VY)/(1930-VY); x=VX+(540-VX)*k+np.sin(k*7)*5*k; wd=1.2+34*k**1.15; b,sf=surf(); c=cairo.Context(sf)
    for m,col in((1,ORG),(.42,CREAM)):
        c.move_to(x[0]-wd[0]*m,y[0]); [c.line_to(q-e*m,r) for q,r,e in zip(x,y,wd)]; [c.line_to(q+e*m,r) for q,r,e in list(zip(x,y,wd))[::-1]]; c.close_path(); c.set_source_rgb(*c01(col)); c.fill()
    sf.flush(); f=lit(f,b,1.25,.4); f=tipglow(f,x[-1],y[-1],int(24+60*k[-1]),1.4)
    f=sparks(f,t,lambda q:(VX,1930+(VY-1930)*min(1,max(0,(q-C5)/(CT-C5)*1.18+.05))**.62),C5,CT,rate=120,spd=170,col=(80,170,255))
    fl=ss(.72,1.1,u); return tipglow(f,VX,VY,170,2.2*fl)
def trail(t): f,_=zoom(clip('trail',t-CT+.5),540,960,1+.05*ss(CT,C6,t)); return f.astype(np.float32)*np.array([.80,.90,1.0],np.float32)
def s6(t):
    sh=sum(hit(t,i) for i in range(6)); dx,dy=13*sh*math.sin(t*61),10*sh*math.sin(t*47+1); im,cam=zoom(clip('v2/s1',(t-C6)*1.05+.3),500,950,1.12+.02*sh,dx,dy); f=im.astype(np.float32)*VIG*(np.array([.62,.74,.86],np.float32)*(1+.14*sh))
    f=gust(f,t,.75,1500,0,.55); f=lit(f,lines(t,cam,done=True),1.0+.9*sh); f=gust(f,t,1.0,2600,1,.30+.38*min(1,sh))
    for i in range(6):
        if 0<t-HITS[i]<1: a,b=TICKS[i]; m=((a[0]+b[0])/2,(a[1]+b[1])/2); f=sparks(f,t,lambda q:m,HITS[i],HITS[i]+.18,cam,rate=170,spd=230,col=(70,150,255))
    return lab(f,['Сыноолор'],94,[CREAM],420,676,R.t_syn-.05,C7+.05,t,cam)
SN=[np.clip((R.art.noise(H//4,3000,520/4*(1+i),34/(1+i),301+i,5)-.53)*6.5,0,1) for i in(0,1)]
def gust(f,t,amp,speed,i,op):
    """wind-driven sand streaks, drawn locally so that no accidental shapes appear"""
    u=t-C6+.5; x=(np.arange(W//4)-int(u*speed/4))%3000; m=SN[i][:,x]*np.clip(ss(C6-.2,C6+.5,t)*(.72+.28*math.sin(u*5.1+i*2)),0,1)
    m=cv2.warpAffine(m,np.float32([[1,0,0],[-.16,1,22]]),(W//4,H//4),borderMode=cv2.BORDER_REFLECT); m=cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*op*amp
    return f*(1-m)+np.array([118,186,236],np.float32)*m
def s7(t):
    """the same drawing hangs in the sky as a constellation while 1400 years pass"""
    u=t-C7; f=clip('v2/s7',u*5/(C8-C7+.35)).astype(np.float32); cam=(540,960,1,0,-20); f=lit(f,(lines(t,cam,done=True,lw=4.2)*(.35+.5*ss(0,.9,u))).astype(np.uint8),.8,0)
    for i,(x,y) in enumerate([(165,680),(675,680),(675,1190),(165,1190),(213,935),(911,935)]+[a for a,_ in TICKS]): f=tipglow(f,x,y-20,15 if i<6 else 10,(1.1+.35*math.sin(t*5+i*1.9))*ss(.0,.7,u),(255,240,225))
    return lab(f,['1400 жыл','мурда'],108,[CREAM,CREAM],500,250,R.t_1400+.05,C8-.1,t)
def s8(t):
    u=t-C8; im=clip('v2/s8',u+.3).astype(np.float32); b=warp(lines(t,mode='ink',done=True,lw=9),[(110,1128),(978,1128),(1072,1838),(28,1838)],(70,590,1010,1290)); a=b[...,3:].astype(np.float32)/255*.92; f=im*(1-a)+b[...,:3]*.92
    f,_=zoom(np.clip(f,0,255).astype(np.uint8),540,1000+120*ss(C8,C9,t),1+.10*ss(C8,C9+.3,t)); return f.astype(np.float32)
ER=cv2.resize(R.art.noise(H//4,W//4,60,30,9,4),(W,H))
def s9(t):
    im,cam=zoom(clip('v2/s1',t-C9+.2),*keys([(C9-.4,540,955,1.0),(T_END,540,945,1.07)],t)); b=lines(t,cam,done=True); q=ss(T_END-.62,T_END+.05,t)
    if q>0: m=np.clip((ER+R.XX/W*.5-q*1.6+.25)*7,0,1); b=(b*m[...,None]).astype(np.uint8)
    f=lit(im.astype(np.float32)*VIG*.86,b,1.05+.2*math.sin(t*2.4)); k2=w('бул',1)
    f=lab(f,['Келерки жылга','түзгөн','пландарыңыз'],90,[CREAM]*3,500,235,R.t_k1-.03,k2+.02,t); return lab(f,['бул сызыктын','кайсы жеринде?'],96,[CREAM,ORG],500,290,k2,T_END-.04,t)
SC=[(s1,C1,.30,.9),(s2,C2,.28,.25),(s3,C3,.28,.5),(s4,C5,.16,.7),(s5,CT,.16,1.0),(trail,C6,.22,.35),(s6,C7,.28,.3),(s7,C8,.30,.9),(s8,C9,.28,.6),(s9,99,0,0)]
def frame(t):
    for i,(fn,e,h,bl) in enumerate(SC):
        if t<e+h:
            f=fn(t)
            if t>e-h: k=ss(e-h,e+h,t); f=f*(1-k)+SC[i+1][0](t)*k; f=f+np.array([70,120,160],np.float32)*bl*math.sin(math.pi*k)**2*.75
            return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='--stills':
        for s in sys.argv[2:]: cv2.imwrite(f'{HERE}/../build/n_{float(s):05.2f}.jpg',frame(float(s)))
        sys.exit()
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,round(T_END*FPS))
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[1]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
