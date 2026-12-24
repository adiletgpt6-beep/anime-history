"""Hand-painted style static layers (original, procedural). Cached in build/."""
import numpy as np, cv2, os
import cairocffi as cairo
B=os.path.join(os.path.dirname(__file__),'..','build')
def rgb(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
def noise(h,w,sx,sy,seed,oct=4,ridge=False):
    r=np.random.default_rng(seed); out=np.zeros((h,w),np.float32); a=1;s=0
    for o in range(oct):
        gh,gw=max(2,int(h/sy*2**o)+3),max(2,int(w/sx*2**o)+3)
        n=cv2.resize(r.random((gh,gw),np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
        if ridge: n=1-np.abs(2*n-1)
        out+=a*n; s+=a; a*=.5
    return out/s
def mix(a,b,t): return a+(b-a)*t[...,None]
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)

# ---------- desk + notebook, world units; world origin offset ----------
OX,OY,S=520,760,1.5          # world(-520,-760) -> px 0,0 ; S px per unit
WW,WH=2120,3440
def world():
    p=B+'/world.png'
    if os.path.exists(p): return cv2.imread(p)
    w,h=int(WW*S),int(WH*S)
    X=np.arange(w,dtype=np.float32)/S-OX; Y=np.arange(h,dtype=np.float32)/S-OY
    # walnut: planks along x with painted grain
    g=noise(h,w,1500,26,3,4); g2=noise(h,w,900,9,4,2); warp=noise(h,w,700,500,5,3)
    v=.65*g+.35*g2+.25*warp
    d=np.empty((h,w,3),np.float32); d[:]=rgb('#6B432C')
    d=mix(d,rgb('#573727'),ss(.60,.63,v)); d=mix(d,rgb('#7A4E34'),1-ss(.50,.53,v)); d=mix(d,rgb('#452C23'),ss(.74,.76,v))
    for y in (-420,230,880,1530,2180):
        k=np.exp(-((Y-y)/2.6)**2)[:,None]*np.ones((1,w),np.float32); d=mix(d,rgb('#24181A'),k*.9)
    # page
    px0,px1,py0,py1=-62,1142,-250,2050
    def rr(x0,y0,x1,y1,r,blur=0,dx=0,dy=0):
        m=np.zeros((h,w),np.uint8)
        a=[int((x0+OX+dx)*S),int((y0+OY+dy)*S),int((x1+OX+dx)*S),int((y1+OY+dy)*S)];r=int(r*S)
        cv2.rectangle(m,(a[0]+r,a[1]),(a[2]-r,a[3]),255,-1);cv2.rectangle(m,(a[0],a[1]+r),(a[2],a[3]-r),255,-1)
        for cx in(a[0]+r,a[2]-r):
            for cy in(a[1]+r,a[3]-r): cv2.circle(m,(cx,cy),r,255,-1,cv2.LINE_AA)
        if blur: m=cv2.GaussianBlur(m,(0,0),blur*S)
        return m.astype(np.float32)/255
    d=mix(d,rgb('#1C1A26'),rr(px0,py0,px1,py1,22,4,26,30)*.72)
    d=mix(d,rgb('#22403F'),rr(px0-8,py0-10,px1+12,py1+14,24))      # cover
    d=mix(d,rgb('#1F2A37'),rr(px0-8,py0-10,px1+12,py1+14,24)-rr(px0-4,py0-6,px1+8,py1+10,22))
    d=mix(d,rgb('#CFC6B2'),rr(px0,py0,px1+5,py1+6,18))
    fib=noise(h,w,14,5,8,3); blot=noise(h,w,420,360,9,3); gr=np.random.default_rng(1).normal(0,1,(h,w)).astype(np.float32); gr=cv2.GaussianBlur(gr,(0,0),1.0)
    pap=np.empty((h,w,3),np.float32); pap[:]=rgb('#FAF6EC')
    pap=mix(pap,rgb('#F0E8D6'),ss(.40,.80,blot)*.45); pap=mix(pap,rgb('#E3D8C2'),ss(.60,.78,fib)*.28); pap+=gr[...,None]*2.6
    m=rr(px0,py0,px1,py1,18); d=mix(d,pap,m)
    e=m-rr(px0+2,py0+2,px1-2,py1-2,17); d=mix(d,rgb('#6D6252'),np.clip(e,0,1)*.8)
    img=np.clip(d[...,::-1],0,255).astype(np.uint8).copy()
    # punched holes and spiral wire
    arr=np.zeros((h,w,4),np.uint8); sf=cairo.ImageSurface.create_for_data(memoryview(arr).cast('B'),cairo.FORMAT_ARGB32,w,h); c=cairo.Context(sf); c.scale(S,S); c.translate(OX,OY)
    y=py0+46
    while y<py1-30:
        c.arc(-26,y,9.5,0,7); c.set_source_rgb(.12,.13,.17); c.fill()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for wd,col,dx,dy in((13,(.10,.11,.16,.35),5,8),(12,(.12,.16,.22,1),0,0),(8,(.55,.60,.62,1),0,0),(2.6,(.95,.93,.84,1),-1,-2.4)):
            c.move_to(-26+dx,y+dy); c.curve_to(-40+dx,y-24+dy,-96+dx,y-22+dy,-98+dx,y+4+dy); c.set_line_width(wd); c.set_source_rgba(*col); c.stroke()
        y+=58
    sf.flush(); a=arr[...,3:4].astype(np.float32)/255
    img=np.clip(img*(1-a)+arr[...,:3],0,255).astype(np.uint8)
    cv2.imwrite(p,img); return img

def leaves(W=1400,H=2200):
    """soft-edged leaf shadow mask 0..255 with a clear cel edge"""
    p=B+'/leaves.png'
    if os.path.exists(p): return cv2.imread(p,0)
    m=np.zeros((H,W),np.uint8); sf=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(sf); r=np.random.default_rng(12)
    def leaf(x,y,a,L):
        c.save(); c.translate(x,y); c.rotate(a); c.move_to(0,0); c.curve_to(L*.3,-L*.26,L*.75,-L*.2,L,0); c.curve_to(L*.75,L*.2,L*.3,L*.26,0,0); c.fill(); c.restore()
    for bx,by,ang,n in((1380,60,2.55,13),(1400,420,2.8,11),(1080,-40,2.2,10),(1410,820,2.95,8)):
        x,y,a=bx,by,ang
        for i in range(n):
            nx,ny=x+58*np.cos(a),y+58*np.sin(a); c.move_to(x,y); c.line_to(nx,ny); c.set_line_width(9-i*.5); c.stroke()
            for s in(-1,1): leaf(nx,ny,a+s*(.75+.25*r.random()),(150-i*5)*(.8+.4*r.random()))
            x,y=nx,ny; a+=r.uniform(-.13,.09)
    sf.flush(); b=np.frombuffer(sf.get_data(),np.uint8).reshape(H,sf.get_stride())[:,:W].copy()
    b=cv2.GaussianBlur(b,(0,0),5); cv2.imwrite(p,b); return b

# ---------- canyon, 1300x2100 layers ----------
LW,LH=1320,2400; LX,LY=120,90   # layer px of screen (0,0) at rest
TR=[(-160,1060,11),(0,1060,13),(200,1076,24),(380,1136,46),(500,1222,70),(610,1262,74),(720,1220,56),(772,1140,38),(770,1070,26),(800,1012,17),(858,975,10),(905,955,5),(930,948,2)]
def spline(pts,n=60):
    P=np.array(pts,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(P)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=P[i-1:i+3]
        o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.vstack(o)
def rock(base_y,seed,pal,sil,fs=1.0,ink=2.2,lit=0.0):
    """sil: function x-> top y. facets lit from left; three tones + deep crevice ink"""
    x=np.arange(LW,dtype=np.float32); top=sil(x).astype(np.float32)
    Y,X=np.mgrid[0:LH,0:LW].astype(np.float32)
    h1=noise(LH,LW,190*fs,520*fs,seed,5,True); h2=noise(LH,LW,60*fs,150*fs,seed+1,3,True); st=noise(LH,LW,900,46*fs,seed+2,3)
    H=h1*1.0+h2*.32+st*.30
    gx=cv2.Sobel(cv2.GaussianBlur(H,(0,0),2.2*fs),cv2.CV_32F,1,0,ksize=5); gy=cv2.Sobel(cv2.GaussianBlur(H,(0,0),2.2*fs),cv2.CV_32F,0,1,ksize=5)
    l=gx*1.0+gy*.55; l/=l.std()+1e-6; l+=lit+(noise(LH,LW,500,500,seed+3,3)-.5)*2.2
    c=np.empty((LH,LW,3),np.float32); c[:]=rgb(pal[1])
    c=mix(c,rgb(pal[2]),1-ss(-.42,-.34,l)); c=mix(c,rgb(pal[3]),1-ss(-1.35,-1.25,l)); c=mix(c,rgb(pal[0]),ss(.62,.70,l))
    br=noise(LH,LW,26,9,seed+4,3); c*=(1+(br-.5)*.22)[...,None]                 # dry brush pigment
    band=ss(.60,.62,st)*(1-ss(.66,.68,st)); c=mix(c,rgb(pal[2]),band*.35)
    cre=ss(.012,.03,cv2.GaussianBlur(h1,(0,0),7*fs)-h1); c=mix(c,rgb(pal[4]),cre*.85)
    a=np.clip(Y-top[None],0,1); rim=np.clip(1-np.abs(Y-top[None]-ink)/ink,0,1)*(.55+.45*np.sin(X*.021+seed)**2); c=mix(c,rgb(pal[4]),rim)
    rl=ss(ink*2,ink*2+1,Y-top[None])*(1-ss(9*fs,11*fs,Y-top[None])); c=mix(c,rgb(pal[0]),rl*.55)
    return c,a
def canyon():
    """returns list of (BGR uint8, alpha uint8, parallax)"""
    names=[B+f'/can{i}.png' for i in range(5)]; par=[.10,.22,.42,.70,1.35]
    if not all(map(os.path.exists,names)):
        Y,X=np.mgrid[0:LH,0:LW].astype(np.float32); xs=np.arange(LW)
        n1=lambda s,sc,amp:(noise(1,LW,sc,1,s,5)[0]-.5)*2*amp
        sx=X-LX; sy=Y-LY; out=[]
        # sky
        k=np.clip(sy/980,0,1); sky=mix(np.broadcast_to(rgb('#1F6E86'),(LH,LW,3)).copy(),rgb('#7FB4AE'),ss(0,.62,k)); sky=mix(sky,rgb('#F7D79A'),ss(.55,1.0,k))
        cl=noise(LH,LW,620,120,41,5)+.10*np.clip(1-np.abs(sy-560)/420,0,1); cm=ss(.565,.60,cl); sky=mix(sky,rgb('#F3D7AE'),cm*.9); sky=mix(sky,rgb('#C99A83'),ss(.565,.60,np.roll(cl,-16,0))*cm*.0+cm*(1-ss(.60,.66,np.roll(cl,14,0)))*.55)
        sd=np.hypot(sx-905,sy-845); sky=mix(sky,rgb('#FFF1C4'),np.exp(-(sd/250)**2)*.85); sky=mix(sky,rgb('#FFFBE8'),1-ss(54,57,sd))
        out.append((sky,np.ones((LH,LW),np.float32)))
        # distant ridge with a notch where the trail disappears
        f=lambda x:(LY+905+n1(51,260,70)[x.astype(int)]-120*np.exp(-((x-LX-620)/170)**2)-150*np.exp(-((x-LX-1130)/130)**2)+34*np.exp(-((x-LX-920)/70)**2))
        out.append(rock(0,61,['#D9A47C','#B9836C','#8E7078','#6E6474','#5A5366'],f,.55,1.4,.1))
        # mid walls both sides
        def f2(x):
            sxx=x-LX; l=250+ (np.clip(sxx-90,0,None)/330)**2.2*760 ; r=330+(np.clip(1010-sxx,0,None)/170)**2.0*650
            return LY+np.minimum(l,r)+n1(71,120,46)[x.astype(int)]
        c,a=rock(0,72,['#E9A85F','#C77A45','#7C5A5C','#2F5C64','#1F2A37'],f2,1.0,2.6,.05)
        # right wall in cool shade, left wall sunlit edge
        cool=mix(c,rgb('#285865'),np.ones((LH,LW),np.float32)*.55); c=mix(c,cool,ss(640,700,sx)); 
        haze=ss(700,1010,sy)*.35; c=mix(c,rgb('#E9B67C'),haze*(1-ss(640,700,sx))); out.append((c,a))
        # ground
        gy=1000+LY+n1(81,300,10); depth=np.clip((Y-gy[None])/900,0,1)
        gn=noise(LH,LW,300,34,82,5)+.25*noise(LH,LW,60,8,83,3); g=np.empty((LH,LW,3),np.float32); g[:]=rgb('#D79A58')
        g=mix(g,rgb('#EDBE78'),ss(.66,.68,gn)); g=mix(g,rgb('#B57645'),1-ss(.535,.555,gn)); g=mix(g,rgb('#8D5A43'),1-ss(.45,.47,gn))
        # long cool shadow from the right wall, irregular edge
        se=(sx-(900-.62*(sy-1000)))+ (noise(LH,LW,220,60,84,4)-.5)*300; sh=ss(0,8,se)*ss(1010,1040,sy); se2=(sx-(170-.5*(sy-1330)))*-1+(noise(LH,LW,200,70,85,4)-.5)*260; sh=np.maximum(sh,ss(0,8,se2)*ss(1300,1330,sy))
        sh=np.maximum(sh,ss(1480,1500,sy+(noise(LH,LW,260,90,86,4)-.5)*260))
        g=mix(g,rgb('#2D6670'),sh*.74)
        P=spline(TR); pm=np.zeros((LH,LW),np.uint8); pe=pm.copy(); wob=noise(1,len(P),40,1,87,3)[0]
        for M,ex in((pe,3.0),(pm,0)):
            u=np.gradient(P[:,:2],axis=0); nrm=np.stack([-u[:,1],u[:,0]],1); nrm/=np.linalg.norm(nrm,axis=1)[:,None]+1e-6
            hw=np.maximum(P[:,2]*(.40+.2*wob)*.5*2.0,1.2)+ex*np.clip(P[:,2]/30,.4,1); sq=np.stack([np.ones(len(P)),np.clip(.55+0*hw,0,1)],1)
            hw=hw*1.0; A=P[:,:2]+nrm*hw[:,None]; Bp=P[:,:2]-nrm*hw[:,None]
            for i in range(len(P)-1):
                q=np.array([A[i],A[i+1],Bp[i+1],Bp[i]])+[LX,LY]; cv2.fillConvexPoly(M,np.round(q*16).astype(np.int32),255,cv2.LINE_AA,4)
        tn=noise(LH,LW,70,14,88,3); g=mix(g,rgb('#5B3B35'),pe/255.*.9); t=np.empty((LH,LW,3),np.float32); t[:]=rgb('#FFE3A0'); t=mix(t,rgb('#F6C878'),ss(.52,.55,tn)); t=mix(t,rgb('#A9AE8C'),sh*.45); g=mix(g,t,pm/255.)
        # scattered pebbles
        r=np.random.default_rng(5); gi=np.clip(g[...,::-1],0,255).astype(np.uint8).copy()
        for _ in range(230):
            y=1030+850*r.random()**1.4; x=r.uniform(-110,1190); s=(2+16*(y-1000)/900)*r.uniform(.5,1.2); xi,yi=int(x+LX),int(y+LY)
            if yi>=LH-20 or pe[yi,min(xi,LW-1)]: continue
            dark=sh[yi,min(xi,LW-1)]>.5
            cv2.ellipse(gi,(int(xi+s*.8),int(yi+s*.35)),(int(s*1.5)+1,int(s*.45)+1),0,0,360,(70,62,58) if dark else (84,92,104),-1,cv2.LINE_AA)
            pts=np.array([(xi+s*np.cos(q)*r.uniform(.8,1.15),yi+s*.68*np.sin(q)*r.uniform(.8,1.1)-s*.2) for q in np.linspace(0,6.283,8)[:-1]],np.int32)
            cv2.fillPoly(gi,[pts],(46,92,150)[::1] if not dark else (92,84,64),cv2.LINE_AA); 
            cv2.fillPoly(gi,[((pts-[xi,yi])*.72+[xi-s*.18,yi-s*.26]).astype(np.int32)],(122,190,236) if not dark else (128,122,92),cv2.LINE_AA); cv2.polylines(gi,[pts],True,(55,42,31),1 if s<7 else 2,cv2.LINE_AA)
        out.append((gi.astype(np.float32),np.clip(Y-gy[None],0,1)))
        # foreground stones, cool silhouettes
        f3=lambda x:LY+1500+n1(91,150,40)[x.astype(int)]-420*np.exp(-((x-LX-1160)/170)**2)-260*np.exp(-((x-LX+70)/150)**2)+190*np.exp(-((x-LX-560)/260)**2)
        out.append(rock(0,93,['#C98350','#45656A','#2B4E5A','#213A48','#141D2A'],f3,1.25,3.6,-.25))
        for (c,a),nme in zip(out,names):
            im=np.dstack([np.clip(c[...,::-1] if nme!=names[3] else c,0,255),a*255]).astype(np.uint8); cv2.imwrite(nme,im)
    r=[]
    for nme,p in zip(names,par):
        im=cv2.imread(nme,-1); r.append((im[...,:3].copy(),im[...,3].copy(),p))
    return r
