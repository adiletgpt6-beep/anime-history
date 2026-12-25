"""Suffa 01 renderer. usage: render.py OUT.mp4 | render.py --stills t1 t2 ..."""
import sys,os,json,subprocess,math,numpy as np,cv2,cairocffi as cairo
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..'); sys.path.insert(0,HERE)
import art
from PIL import ImageFont,Image,ImageDraw
W,H,FPS=1080,1920,24; T_END=50.5; YL=1320
INK,GREEN,ORG='#1F2A37','#0F6B5C','#B8431F'
c01=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
def ss(a,b,x):
    t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def win(t,a,b,f=.22): return ss(a,a+f,t)*(1-ss(b-f,b,t))
def lerpc(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
# ---- geometry: single source for every shot ----
SQ=[(165,680),(675,680),(675,1190),(165,1190),(165,680)]; LINE=[(213,935),(911,935)]; EDGE=675
TICKS=[((302,858),(296,930)),((352,1012),(357,940)),((424,856),(420,930)),((476,1014),(480,940)),((546,859),(541,930)),((596,1011),(601,940))]
def handpath(P,seed,amp=1.5,step=3.0):
    """dense static path with slight wobble; returns pts, cumulative length, width factor"""
    out=[]
    for a,b in zip(P[:-1],P[1:]):
        n=max(2,int(math.dist(a,b)/step)); out+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    out.append(P[-1]); A=np.array(out,float); n=len(A); r=np.random.default_rng(seed)
    def sm(k):
        g=r.normal(0,1,max(4,n//k+4)); return np.interp(np.arange(n),np.linspace(0,n,len(g)),g)
    d=np.gradient(A,axis=0); N=np.stack([-d[:,1],d[:,0]],1); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    env=np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/12); A=A+N*(sm(28)*amp*env)[:,None]
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]; w=1+.17*sm(22)+.06*sm(6)
    w*=np.clip(np.minimum(L/9,1),.55,1)*np.clip(.5+(L[-1]-L)/26,.5,1); return A,L,np.clip(w,.45,1.5)
P_SQ=handpath(SQ,1); P_LN=handpath(LINE,2,1.1); P_TK=[handpath(t,10+i,.7,2) for i,t in enumerate(TICKS)]
def at(P,f): L=P[1]; return (np.interp(f*L[-1],L,P[0][:,0]),np.interp(f*L[-1],L,P[0][:,1]))
def stroke(c,P,f,wd,col,f0=0,alpha=1):
    if f<=f0 or alpha<=0: return
    A,L,w=P; a,b=f0*L[-1],f*L[-1]; m=(L>a)&(L<b); X=np.vstack([at(P,f0),A[m],at(P,f)]); ww=np.r_[np.interp(a,L,w),w[m],np.interp(b,L,w)]*wd/2
    if len(X)<2: return
    d=np.gradient(X,axis=0); N=np.stack([-d[:,1],d[:,0]],1); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    # split at corners so offset polygons never fold
    c.set_source_rgba(*col,alpha); c.push_group()if alpha<1 else None
    c.set_source_rgb(*col)
    for i in range(len(X)-1):
        p,q=X[i]+N[i]*ww[i],X[i+1]+N[i+1]*ww[i+1]; r,s=X[i+1]-N[i+1]*ww[i+1],X[i]-N[i]*ww[i]
        c.move_to(*p);c.line_to(*s);c.line_to(*r);c.line_to(*q);c.close_path()
        c.new_sub_path(); c.arc(X[i][0],X[i][1],ww[i],0,6.2832)
    c.new_sub_path(); c.arc(X[-1][0],X[-1][1],ww[-1],0,6.2832); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.set_antialias(cairo.ANTIALIAS_BEST); c.fill()
    if alpha<1: c.pop_group_to_source(); c.paint_with_alpha(alpha)
# ---- timing, tied to words.json ----
WD=json.load(open(ROOT+'/config/words.json'))['words']
def w(word,n=0,end=False):
    k=[x for x in WD if x[0].strip('.,?—').lower()==word.lower()]; return k[n][2 if end else 1]
t_sq=(-.38,w('чарчы',0,True)-.06)
t_ln=(w('кеткен',0)+.12,w('сызык',0,True)-.12)
a=w('майда',0); b=w('сызыкчалар',0,True); t_tk=[(a+i*(b-a)/6,a+i*(b-a)/6+.15) for i in range(6)]
t_pen_out=b+.12
t_in=w('сызык',1); t_adam=w('адам',0); t_per=(w('чарчы',1),w('өмүрүнүн',0,True)+.35); t_om=w('өмүрүнүн',0)
t_q=w('А',0); t_out=(w('Ал',1)+.10,w('үмүтү',0)+.05); t_um=w('үмүтү',0)
t_go=(w('Адамдын',2)-.10,w('Адамдын',2)+.50); t_back=(w('узун',1,True)-.62,w('узун',1,True)+.10)
t_tks=w('сызыкчалар',1); t_syn=w('сыноолор',0); t_bir=w('Биринен',0); t_eki=w('экинчисине',0); t_bol=w('болот',0,True)
t_1400=w('Миң',0); t_clear=w('түшүндүргөн',1,True); t_look=w('Эми',0); t_k1=w('Келерки',0); t_k2=w('бул',1)
# ---- camera keyframes: t, centre x, centre y, zoom (holds between moves) ----
PCY=935-(YL-960)/1.31
CAM=[(-1,392,905,1.62),(0,392,905,1.62),(1.5,420,935,1.50),(2.5,420,935,1.50),(4.7,560,935,1.28),(5.4,540,935,1.30),(6.2,450,935,1.52),(7.5,450,935,1.52),(9.9,540,930,.70),(15.2,540,915,.73),(18.6,540,915,.75),(21.0,530,930,1.02),(27.6,530,935,1.06),(29.3,690,935,1.30),(30.5,694,935,1.31),(32.45,722,PCY,1.31),(35.4,722,PCY,1.31),(36.5,440,935,1.42),(41.0,452,935,1.46),(42.5,540,935,.79),(46.3,540,935,.81),(48.2,540,935,1.06),(53.0,540,935,1.09),(54.7,540,935,1.12)]
_o=json.load(open(ROOT+'/config/words_take1.json'))['words']   # camera was timed on take 1; carry it over word by word
CAM=[(k[0] if k[0]<=0 else T_END if k[0]>54.6 else float(np.interp(k[0],[0]+[x[1] for x in _o]+[_o[-1][2]],[0]+[x[1] for x in WD]+[WD[-1][2]])),)+k[1:] for k in CAM]
def cam(t):
    for k,q in zip(CAM[:-1],CAM[1:]):
        if t<=q[0]: s=ss(k[0],q[0],t); return [k[i]+(q[i]-k[i])*s for i in(1,2,3)]
    return list(CAM[-1][1:])
def pan(t): return ss(*t_go,t)*(1-ss(*t_back,t))
# ---- pen: modern gel pen, hand stays outside the frame ----
def pen_state(t):
    if t<t_sq[1]: return at(P_SQ,(t-t_sq[0])/(t_sq[1]-t_sq[0])),0
    if t<t_ln[0]:
        s=ss(t_sq[1]+.1,t_ln[0]-.06,t); p,q=np.array(at(P_SQ,1)),np.array(at(P_LN,0)); return tuple(p+(q-p)*s),math.sin(math.pi*s)*26
    if t<t_ln[1]: return at(P_LN,ss(*t_ln,t)*.35+.65*(t-t_ln[0])/(t_ln[1]-t_ln[0])),0
    prev,te=at(P_LN,1),t_ln[1]
    for P,(x,y) in zip(P_TK,t_tk):
        if t<x: s=ss(te,x-.01,t); q=at(P,0); return (prev[0]+(q[0]-prev[0])*s,prev[1]+(q[1]-prev[1])*s),math.sin(math.pi*s)*(30 if te==t_ln[1] else 11)
        if t<y: return at(P,(t-x)/(y-x)),0
        prev,te=at(P,1),y
    s=ss(te+.1,te+1.0,t); return (prev[0]+620*s,prev[1]+760*s),60*s
def pen(c,p,lift,shadow):
    c.save(); c.translate(*p); ang=math.radians(54)
    if shadow: c.translate(lift*.9,lift*.55); c.rotate(math.radians(27)); c.scale(1,.8)
    else: c.translate(0,-lift*.55); c.rotate(ang)
    def cone(x0,r0,x1,r1): c.move_to(x0,-r0);c.line_to(x1,-r1);c.line_to(x1,r1);c.line_to(x0,r0);c.close_path()
    if shadow:
        cone(0,1.5,58,14); c.fill(); cone(58,17,1500,19); c.fill(); c.restore(); return
    def part(x0,r0,x1,r1,base,sh,hi):
        cone(x0,r0,x1,r1); c.set_source_rgb(*c01(base)); c.fill()
        c.move_to(x0,r0*.15);c.line_to(x1,r1*.15);c.line_to(x1,r1);c.line_to(x0,r0);c.close_path(); c.set_source_rgb(*c01(sh)); c.fill()
        c.move_to(x0,-r0*.72);c.line_to(x1,-r1*.72);c.line_to(x1,-r1*.42);c.line_to(x0,-r0*.42);c.close_path(); c.set_source_rgb(*c01(hi)); c.fill()
        cone(x0,r0,x1,r1); c.set_line_width(2.4); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(*c01('#141C28')); c.stroke()
    part(0,1.6,15,2.6,'#C9CDCB','#7E8A92','#FFFFFF'); part(15,4.5,62,14,'#D9D3C4','#8C8E94','#FFFDF4')
    part(62,17.5,84,18,'#E8B04E','#A9672F','#FFE9AE'); part(84,19,330,21,'#28424E','#182833','#5C8C93')
    for i in range(9): x=104+i*24; c.move_to(x,-20);c.curve_to(x+6,-8,x+6,8,x,20); c.set_line_width(3); c.set_source_rgba(*c01('#0F1A24'),.8); c.stroke()
    part(330,21.5,346,21.5,'#D9D3C4','#8C8E94','#FFFDF4'); part(346,21,1500,22,'#1F6B62','#12433F','#6DB5A3')
    c.restore()
# ---- titles ----
FT={}
def font(s): return FT.setdefault(s,ImageFont.truetype(ROOT+'/fonts/NotoSans-Bold.ttf',s))
TC={}
def text_layer(lines,size,cols,align='c',halo=True,lh=1.22):
    k=(str(lines),size,str(cols),align)
    if k in TC: return TC[k]
    f=font(size); asc,desc=f.getmetrics(); ws=[sum(f.getlength(x) for x in l) for l in lines]; mw=int(max(ws))+60; mh=int(size*lh*len(lines)+desc+50)
    assert max(ws)<=W-192, (lines,max(ws))
    im=Image.new('RGBA',(mw,mh),(250,246,236,0)); m=Image.new('L',(mw,mh),0); d=ImageDraw.Draw(im); dm=ImageDraw.Draw(m)
    for i,l in enumerate(lines):
        x=30 if align=='l' else (mw-ws[i])/2; y=20+i*size*lh
        for j,s in enumerate(l): dm.text((x,y),s,font=f,fill=255); d.text((x,y),s,font=f,fill=cols[i][j]); x+=f.getlength(s)
    rgb=np.array(im.convert('RGB'))[...,::-1].astype(np.float32); al=np.array(m).astype(np.float32)/255
    if halo:
        g=np.clip(cv2.GaussianBlur(cv2.dilate(al,np.ones((9,9))),(0,0),9)*1.0,0,1)*.86
    else: g=al*0
    col=np.where(al[...,None]>.02,rgb,np.array([236,246,250],np.float32)); full=np.empty((mh,mw,3),np.float32); full[:]=(236,246,250)
    # ink colour spreads under antialiased edge
    kk=cv2.dilate((al*255).astype(np.uint8),np.ones((3,3)))>0; full[kk]=0
    base=np.zeros_like(full); 
    for i,l in enumerate(lines):
        y=int(20+i*size*lh); x=30 if align=='l' else (mw-ws[i])/2
        for j,s in enumerate(l): n=f.getlength(s); base[y:y+int(size*lh)+desc,int(x):int(x+n)+2]=ImageC(cols[i][j]); x+=n
    a=al+g*(1-al); out=(base*al[...,None]+np.array([236,246,250],np.float32)*(g*(1-al))[...,None])
    TC[k]=(out,a); return TC[k]
def ImageC(h): return np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
def put(fr,layer,cx,y,alpha,align='c',rise=0):
    if alpha<=.003: return
    o,a=layer; h,wd=a.shape; x=int(cx-wd/2) if align=='c' else int(cx-30); y=int(y-20+rise*(1-alpha))
    x0,y0,x1,y1=max(x,0),max(y,0),min(x+wd,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    r=fr[y0:y1,x0:x1].astype(np.float32); s=np.s_[y0-y:y1-y,x0-x:x1-x]; fr[y0:y1,x0:x1]=np.clip(r*(1-a[s][...,None]*alpha)+o[s]*alpha,0,255)
# ---- light ----
yy,xx=np.mgrid[0:H//4,0:W//4].astype(np.float32); yy*=4;xx*=4
LEAF=art.leaves(); WORLD=art.world(); CAN=art.canyon()
SHC=np.array([.70,.60,.52],np.float32)   # BGR multiply of cool shadow on warm paper
warm=np.clip(1.05-.24*np.hypot((xx+150)/1500,(yy-250)/2300)**1.5,.74,1.03)
WARM=np.stack([warm**1.30*.985,warm**1.06*1.0,warm**.95*1.005],-1)
LIGHT=cv2.resize(WARM,(W,H)); RNG=np.random.default_rng(8); DUST=[(RNG.uniform(0,W),RNG.uniform(0,H),RNG.uniform(1.2,3.4),RNG.uniform(6,20),RNG.uniform(0,6.28)) for _ in range(34)]
def paper(t):
    cx,cy,z=cam(t); p=pan(t)
    M=np.float32([[z/art.S,0,W/2-(cx+art.OX)*z],[0,z/art.S,H/2-(cy+art.OY)*z]])
    fr=cv2.warpAffine(WORLD,M,(W,H),flags=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    # leaf shadow, attached to the desk, sways with one loop per clip
    q=2*math.pi*t/T_END; an=math.radians(1.6*math.sin(q*13)+.8*math.sin(q*7)); dx,dy=9*math.sin(q*9),7*math.sin(q*11+.0); k=.94*z
    ca,sa=math.cos(an)*k,math.sin(an)*k; px,py=1400,300; wx,wy=1262+dx,-190+dy
    ML=np.float32([[ca,-sa,(wx-cx)*z+W/2-ca*px+sa*py],[sa,ca,(wy-cy)*z+H/2-sa*px-ca*py]])
    lf=cv2.warpAffine(LEAF,ML,(W,H),flags=cv2.INTER_LINEAR)
    # vector ink
    buf=np.zeros((H,W,4),np.uint8); sf=cairo.ImageSurface.create_for_data(memoryview(buf).cast('B'),cairo.FORMAT_ARGB32,W,H); c=cairo.Context(sf)
    c.translate(W/2,H/2); c.scale(z,z); c.translate(-cx,-cy)
    ink=c01(INK); clear=1-ss(t_clear-.5,t_clear+.35,t)
    f_sq=min(1,max(0,(t-t_sq[0])/(t_sq[1]-t_sq[0]))); f_ln=0 if t<t_ln[0] else min(1,ss(*t_ln,t)*.35+.65*(t-t_ln[0])/(t_ln[1]-t_ln[0]))
    dim=win(t,t_tks-.3,t_bol+.35,.4)                              # square and line step back while ticks speak
    lw=8.2/max(.86,min(1,z)) if z<1 else 8.2
    stroke(c,P_SQ,f_sq,lw,lerpc(ink,c01('#A7A9A6'),.62*dim))
    per=min(1,max(0,(t-t_per[0])/(t_per[1]-t_per[0])))*1.0
    if per>0: stroke(c,P_SQ,per,13.5,ink,alpha=clear*(1-.0*dim)*(1-dim))
    e=(EDGE-213)/698
    stroke(c,P_LN,f_ln,lw,lerpc(ink,c01('#A7A9A6'),.62*dim))
    g=ss(t_in,t_in+.75,t); 
    if g>0: stroke(c,P_LN,e*g,14,c01(GREEN),alpha=clear*(1-.55*dim))
    o=ss(*t_out,t)
    if o>0: stroke(c,P_LN,e+(1-e)*o,14.5,c01(ORG),f0=e,alpha=clear*(1-.55*dim))
    for i,(P,(x,y)) in enumerate(zip(P_TK,t_tk)):
        f=min(1,max(0,(t-x)/(y-x)))
        ap=ss(t_tks+i*.28,t_tks+i*.28+.22,t)*(1-ss(t_bol+.05,t_bol+.6,t))
        seq=[t_bir+.1+i*(t_bol-.35-t_bir)/6 for i in range(7)]; foc=win(t,seq[i]-.05,seq[i+1]+.16,.16) if t>t_bir-.2 else 0
        after=ss(t_bir-.05,t_bir+.2,t)*(1-ss(t_bol-.2,t_bol+.2,t))
        stroke(c,P,f,lw*(1+.62*ap*(1-.55*after)+.95*foc),ink)
    pv=t<t_pen_out+1.1 or t>T_END-.42
    sf.flush()
    sh=np.zeros((H,W),np.uint8)
    if pv:
        s2=cairo.ImageSurface(cairo.FORMAT_A8,W,H); d=cairo.Context(s2); d.translate(W/2,H/2); d.scale(z,z); d.translate(-cx,-cy)
        if t<t_pen_out+1.1: tip,lift=pen_state(t)
        else: k=ss(T_END-.42,T_END,t); tip,lift=(760+(1-k)*330,1500+(1-k)*300),60
        d.set_source_rgba(1,1,1,1); pen(d,tip,lift,True); s2.flush(); sh=np.frombuffer(s2.get_data(),np.uint8).reshape(H,s2.get_stride())[:,:W]
        sh=cv2.GaussianBlur(sh,(0,0),(2.2+lift*.12)*z)
    al=buf[...,3]
    if al.any():
        inv=cv2.cvtColor(255-al,cv2.COLOR_GRAY2BGR); fr=cv2.add(cv2.multiply(fr,inv,scale=1/255),buf[...,:3])
    s=np.maximum(lf.astype(np.float32)*.80,sh.astype(np.float32)*.95)/255
    fr=fr.astype(np.float32)*LIGHT; fr*=1-s[...,None]*(1-SHC); 
    if pv and t<t_pen_out+1.1:
        b2=np.zeros((H,W,4),np.uint8); s3=cairo.ImageSurface.create_for_data(memoryview(b2).cast('B'),cairo.FORMAT_ARGB32,W,H); d=cairo.Context(s3); d.translate(W/2,H/2); d.scale(z,z); d.translate(-cx,-cy); pen(d,tip,lift,False); s3.flush()
        a=b2[...,3:4].astype(np.float32)/255; fr=fr*(1-a)+b2[...,:3]
    # sunlit dust
    fr=np.clip(fr,0,255).astype(np.uint8)
    ov=np.zeros((H//2,W//2),np.uint8)
    for x,y,r,v,ph in DUST:
        X=(x+v*t+14*math.sin(.6*t+ph))%W; Y=(y-v*.6*t)%H; cv2.circle(ov,(int(X*8),int(Y*8)),int(r*8),int(90+60*math.sin(t*1.3+ph)),-1,cv2.LINE_AA,4)
    ov=cv2.resize(cv2.GaussianBlur(ov,(0,0),1.2),(W,H)); fr=cv2.add(fr,cv2.merge([(ov*.30).astype(np.uint8),(ov*.42).astype(np.uint8),(ov*.5).astype(np.uint8)]))
    return fr,(cx,cy,z)
def trail(t):
    """parallax dolly along the trail; far end is the fixed point"""
    u=(t-t_go[0])/(t_back[1]-t_go[0]); g=1+.10*u; fx,fy=905,950; out=None
    for b,a,p in CAN:
        k=1+(g-1)*p*1.6; dx=-26*u*p; M=np.float32([[k,0,fx-k*(fx+art.LX)+dx],[0,k,fy-k*(fy+art.LY)]])
        im=cv2.warpAffine(b,M,(W,H+260),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        if out is None: out=im; continue
        al=cv2.warpAffine(a,M,(W,H+260),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); al3=cv2.merge([al]*3)
        if p>1: out=puff(out,t)
        out=cv2.add(cv2.multiply(out,255-al3,scale=1/255),cv2.multiply(im,al3,scale=1/255))
    out[:H]=cv2.add(out[:H],GLOW); return out
_g=np.exp(-((xx-900)**2+(yy-860)**2)/(2*360**2)); GLOW=cv2.resize((np.stack([_g*18,_g*40,_g*58],-1)).astype(np.uint8),(W,H))
_n=art.noise(300,900,150,46,77,5)
def puff(fr,t):
    s=_n[:,int(60*(t-32)):int(60*(t-32))+270]; e=np.exp(-((np.arange(300)-150)/52)**2)[:,None]*np.sin(np.linspace(0,np.pi,270))[None]; m=np.clip((s-.50)*5,0,1)*e*.42
    m=cv2.resize(m.astype(np.float32),(W,420))[...,None]; y=1010; r=fr[y:y+420].astype(np.float32); fr=fr.copy(); fr[y:y+420]=r*(1-m)+np.array([176,214,242],np.float32)*m; return fr
EDGE_N=(art.noise(H,1,2,170,31,5)[:,0]-.5)*230; EDGE_N2=(art.noise(H,W//2,40,40,32,3)-.5)*70; EDGE_N2=cv2.resize(EDGE_N2,(W,H))
XX=np.arange(W,dtype=np.float32)[None]
I=INK
TITLES=[ # lines,size,colors,center x,y,start,end,anchor
 ([['Ал ','МУНУ']  ,['чийген']],100,[[I,ORG],[I]],500,250,-1,2.55,None),
 ([['Чарчы']],92,[[I]],500,1392,t_sq[1]+.05,t_ln[0]+.25,None),
 ([['Сызык']],92,[[I]],500,1392,t_ln[1],t_tk[0][0]+.30,None),
 ([['Сызыкчалар']],92,[[I]],500,1392,b-.02,b+1.35,None),
 ([['Сахих аль-Бухари'],['6417']],80,[[I],[GREEN]],540,1290,w('Имам',0)-.1,w('айтылат',0,True)+.06,None),
 ([['Адам']],84,[[GREEN]],420,1040,t_adam-.05,t_q+.35,'w'),
 ([['Өмүр мөөнөтү']],80,[[I]],440,548,t_om-.05,t_q+.35,'w'),
 ([['Үмүт']],90,[[ORG]],800,770,t_um-.02,t_go[0]+.45,'w'),
 ([['Сыноолор']],88,[[I]],420,690,t_syn-.05,t_bol+.2,'w'),
 ([['1400 жыл'],['мурда']],100,[[I],[I]],500,300,t_1400+.05,t_clear-.2,None),
 ([['Келерки жылга'],['түзгөн'],['пландарыңыз']],86,[[I],[I],[I]],500,240,t_k1-.05,t_k2+.02,None),
 ([['бул сызыктын'],['кайсы жеринде?']],90,[[I],[ORG]],500,292,t_k2,T_END-.10,None)]
def frame(t):
    p=pan(t)
    if p<.9995:
        fr,(cx,cy,z)=paper(t)
        for ls,s,cs,x,y,a0,b0,an in TITLES:
            al=win(t,a0,b0) if a0>-1 else 1-ss(b0-.22,b0,t)
            if al>0:
                if an: X,Y=(x-cx)*z+W/2,(y-cy)*z+H/2; put(fr,text_layer(ls,s,cs),X,Y,al,rise=10)
                else: put(fr,text_layer(ls,s,cs),x,y,al,rise=10)
    if p>0:
        if p>=.9995: return trailcrop(t)
        s=min(W,int(round(W*1.10*p))); x0=W-s; T=trailcrop(t); base=np.empty((H,W,3),np.uint8)
        base[:,:W-s]=fr[:,s:]; base[:,W-s:]=fr[:,-1:]
        rel=np.arange(W)-x0; land=T[:,np.clip(np.abs(rel),0,W-1)]          # mirrored bleed under the torn wash edge
        a=min(1,(1-p)*6); m=np.clip((XX-(x0+40+(EDGE_N[:,None]*.8+EDGE_N2)*a-90*(1-a)))/14,0,1)
        # drawn line continues across the seam and turns into the trail
        z=1.31; yl=YL; xl=(911-722)*z+W/2-s; xr=x0+60; ln=np.zeros((H,W),np.uint8)
        if xr>xl: 
            pts=np.array([[xl-8,yl-7],[xr,yl-7],[xr,yl+7],[xl-8,yl+7]]); cv2.fillPoly(ln,[np.round(pts*16).astype(np.int32)],255,cv2.LINE_AA,4)
        fade=np.clip((x0+60-XX)/50,0,1); lm=(ln/255.*fade)[...,None]
        wash=np.clip((XX-(x0-30+(EDGE_N[:,None]*.8+EDGE_N2)*a))/60,0,1)*(1-m)
        o=base*(1-.30*wash[...,None]*np.array([.55,.8,1.])*a); o=o*(1-m[...,None])+land*m[...,None]; o=o*(1-lm)+ImageC(ORG)*lm
        fr=np.clip(o,0,255).astype(np.uint8)
    return fr
CLIP=None
def load_clip():
    """gen/trail.mp4 (Wan 3.0) if present, otherwise the still key image"""
    global CLIP
    f=ROOT+'/gen/trail.mp4'; CLIP=[]
    if os.path.exists(f):
        v=cv2.VideoCapture(f); fps=v.get(cv2.CAP_PROP_FPS)
        while len(CLIP)<fps*3.2:
            ok,x=v.read()
            if not ok: break
            CLIP.append(x)
        CLIP=(CLIP,fps)
    else: CLIP=([cv2.imread(ROOT+'/gen/trail_key.jpg')],24)
# bend of the trail (screen px) at the start / end of the used part: measured on the clip
TRK=json.load(open(ROOT+'/config/trail_track.json'))
def trailcrop(t):
    if CLIP is None: load_clip()
    fr,fps=CLIP; k=min(len(fr)-1,max(0,int(round((t-t_go[0])*fps)))); im=fr[k]; h,wd=im.shape[:2]
    hh=int(round(wd*16/9)); y0=max(0,(h-hh)//2); T=cv2.resize(im[y0:y0+hh],(W,H),interpolation=cv2.INTER_LANCZOS4)
    T=cv2.addWeighted(T,1.45,cv2.GaussianBlur(T,(0,0),2.2),-.45,0)
    u=t-t_go[0]; bx=np.interp(u,TRK['t'],TRK['x']); by=np.interp(u,TRK['t'],TRK['y'])
    al=max(1-ss(t_go[1]+.05,t_go[1]+.60,t),ss(t_back[0]-.35,t_back[0],t))
    if al>.003:                                  # ink line runs over the sand and dissolves into the lit trail
        n=70; q=np.linspace(0,1,n); X=q*(bx+26); Y=YL+(by-YL)*(q*q*(3-2*q)); wt=(7+np.sin(q*9)*.8)+7*q**2
        m=np.zeros((H,W),np.uint8); poly=np.r_[np.c_[X,Y-wt],np.c_[X,Y+wt][::-1]]; cv2.fillPoly(m,[np.round(poly*16).astype(np.int32)],255,cv2.LINE_AA,4)
        g=np.clip((bx+26-XX)/(bx*.55),0,1)*al; c=ImageC(ORG)*g[...,None]+np.array([176,222,250],np.float32)*(1-g[...,None]); a=(m/255.*np.clip((bx+26-XX)/60,0,1)*al)[...,None]
        T=np.clip(T*(1-a)+c*a,0,255).astype(np.uint8)
    return T
if __name__=='__main__':
    if sys.argv[1]=='--stills':
        for s in sys.argv[2:]: cv2.imwrite(f'{ROOT}/build/s_{float(s):05.2f}.jpg',frame(float(s)))
        sys.exit()
    out=sys.argv[1]; a0=int(sys.argv[2]) if len(sys.argv)>2 else 0; n=round(T_END*FPS); b0=int(sys.argv[3]) if len(sys.argv)>3 else n
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',out],stdin=subprocess.PIPE)
    for i in range(a0,b0): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
