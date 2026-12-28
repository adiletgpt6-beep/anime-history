"""Suffa 02 v6 "Half an hour or three by ten?": science only, one narrator, no recurring characters. Numbers and timers only, no words on screen.
usage: render_v6.py OUT.mp4 [first last]  |  render_v6.py --stills t...      cues: config/cues_v6.json
Media gen/v6: a b c e f g .mp4, b h h0 .png (ids in config/costs.json; f = the Medina scene of v3)"""
import sys,os,json,math,subprocess,importlib.util,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..'); os.makedirs(HERE+'/../../suffa-01/build',exist_ok=True); os.makedirs(ROOT+'/build',exist_ok=True)
sp=importlib.util.spec_from_file_location('s02base',HERE+'/render.py'); S=importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
import cairocffi as cairo
from render_nur import W,H,FPS,ss,win,zoom,text,CREAM,ORG
S.N.G=ROOT+'/gen/v6'; clip=S.clip; dots=S.dots
Q=json.load(open(ROOT+'/config/cues_v6.json')); T_END=Q['end']; FR=round(T_END*FPS); _,C2,C3,C4,C5,C6,C7,C8=[c-.04 for c in Q['cut']]; C2b=Q['others']-.12
hexb=lambda *c:np.array(c,np.float32)
def slow(n,u,last,mix=True):
    """clip at any speed; neighbouring frames are blended in slow motion unless something small moves fast (it would leave a double image)"""
    u=min(max(u,0),last); k=u*24 if mix else round(u*24); i=math.floor(k); a=k-i; f=clip(n,i/24).astype(np.float32); return f if a<.02 else f*(1-a)+clip(n,min(last,(i+1)/24)).astype(np.float32)*a
def push(im,cx,cy,z): f,_=zoom(np.clip(im,0,255).astype(np.uint8),cx,cy,z); return f.astype(np.float32)
def still(n,_i={}):
    if n not in _i: im=cv2.imread(f'{ROOT}/gen/v6/{n}.png'); hh=int(im.shape[1]*16/9); hh=min(hh,im.shape[0]); w=int(hh*9/16); y=(im.shape[0]-hh)//2; x=(im.shape[1]-w)//2; _i[n]=cv2.resize(im[y:y+hh,x:x+w],(W,H),interpolation=cv2.INTER_AREA)
    return _i[n]
def halo(f,L):
    """soft round lights: x, y, radius, strength, colour"""
    ov=np.zeros((H//4,W//4,3),np.float32)
    for x,y,rad,a,c in L:
        rq=rad/4; x0,x1=max(0,int(x/4-3*rq)),min(W//4,int(x/4+3*rq)+1); y0,y1=max(0,int(y/4-3*rq)),min(H//4,int(y/4+3*rq)+1)
        if x1>x0 and y1>y0: yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32); ov[y0:y1,x0:x1]+=(np.exp(-((xx-x/4)**2+(yy-y/4)**2)/rq**2)*a)[...,None]*hexb(*c)
    return f+cv2.resize(ov,(W,H))
def clock(m,s=0): return f'{m}:{s:02d}'
def run(total,a,b,t): s=int(round(total*60*(1-ss(a,b,t)))); return clock(s//60,s%60)
def shade(f,y,h,al):
    """soft dark band behind numbers on bright pictures"""
    if al<=.004: return f
    g=np.exp(-((np.arange(H)-y)/h)**2).astype(np.float32)[:,None,None]*al; return f*(1-g)+hexb(38,26,14)*g
# ---------- 1 question ----------
def s1(t):
    f=push(slow('a',t*.50,4.95),540,1130,1+.03*ss(0,C2,t))
    f=text(f,['30:00'],150,[CREAM],290,205,win(t,Q['h1']-.05,C2+.1,.3)); return text(f,['3 × 10:00'],104,[ORG],740,900,win(t,Q['h2']-.05,C2+.1,.3))
# ---------- 2 experiment ----------
def s2(t):
    f=push(slow('b',(t-C2)*.72+.05,3.95,False),560,1080,1+.05*ss(C2,C2b,t)); a=win(t,Q['w20']-.05,Q['one']-.05,.25); f=text(f,['20'],260,[CREAM],540,300,a)
    return text(f,[run(30,Q['r1'][0],Q['r1'][1],t)],190,[CREAM],540,330,win(t,Q['one']+.1,C2b+.1,.3))
def days(f,xs,y,r,cur,al,t,t0):
    if al<=.004: return f
    for i,x in enumerate(xs):
        on=i<cur; now=i==cur-1; q=r+(7*math.sin(min(1,max(0,(t-t0[i])/.4))*math.pi) if now else 0); m=np.zeros((H//2,W//2),np.uint8); cv2.circle(m,(int(x*4),int(y*4)),int(q*4),255,-1 if on else 4,cv2.LINE_AA,3); m=cv2.resize(m,(W,H)).astype(np.float32)/255
        sh=np.clip(cv2.GaussianBlur(m,(0,0),13),0,1)*.5*al; f=f*(1-sh[...,None])+hexb(38,26,14)*sh[...,None]; k=(m*al*(.96 if on else .8))[...,None]; f=f*(1-k)+(hexb(60,130,232) if on else hexb(205,232,245))*k
        f=text(f,[str(i+1)],int(r*1.2),[CREAM],x,y-r*.90,al*(1 if on else .75))
    return f
def s2b(t):
    D=Q['d3']; f=push(slow('c',t-C2b+.05,3.95,False),560,1000,1+.05*ss(C2b,C3,t)); al=win(t,C2b+.1,C3+.05,.25); f=shade(f,300,260,.30*al)
    k=sum(t>=x for x in D); n=max(0,k-1); f=days(f,(340,540,740),215,66,k,al,t,D)       # every day has its own short session
    return text(f,[run(10,D[n],D[n]+.55,t) if k else '10:00'],150,[CREAM],540,330,al)
# ---------- 3-4 what is left in memory ----------
def icons():
    """20 word cards: plain picture instead of a written word"""
    O=[]
    def P(fn):
        b=np.zeros((118*2,92*2,4),np.uint8); s=cairo.ImageSurface.create_for_data(memoryview(b).cast('B'),cairo.FORMAT_ARGB32,184,236); c=cairo.Context(s); c.scale(2,2); c.translate(46,59); c.set_source_rgba(.24,.18,.15,1); c.set_line_width(4.2); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); fn(c); s.flush(); O.append(b[...,3].astype(np.float32)/255)
    arc=lambda c,x,y,r,a=0,b=6.2832:(c.new_sub_path(),c.arc(x,y,r,a,b))
    def L(c,*p):
        c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]
    def sun(c): arc(c,0,0,11); [L(c,(17*math.cos(a),17*math.sin(a)),(24*math.cos(a),24*math.sin(a))) for a in np.arange(8)*math.pi/4]; c.stroke()
    def moon(c): c.arc(0,0,20,.6,4.9); c.arc_negative(9,-6,16,4.3,1.0); c.close_path(); c.stroke()
    def drop(c): c.move_to(0,-24); c.curve_to(6,-10,16,-2,16,8); c.arc(0,8,16,0,math.pi); c.curve_to(-16,-2,-6,-10,0,-24); c.stroke()
    def leaf(c): c.move_to(-16,18); c.curve_to(-22,-14,4,-24,20,-20); c.curve_to(22,0,12,20,-16,18); c.stroke(); L(c,(-20,24),(6,-6)); c.stroke()
    def key(c): arc(c,-11,-8,10); L(c,(-4,-1),(18,20)); L(c,(10,13),(16,7)); c.stroke()
    def house(c): L(c,(-22,-2),(0,-22),(22,-2)); L(c,(-16,-6),(-16,20),(16,20),(16,-6)); L(c,(-5,20),(-5,6),(5,6),(5,20)); c.stroke()
    def book(c): L(c,(0,-14),(0,20)); c.move_to(0,-14); c.curve_to(-8,-21,-18,-20,-24,-17); c.line_to(-24,16); c.curve_to(-18,13,-8,13,0,20); c.curve_to(8,13,18,13,24,16); c.line_to(24,-17); c.curve_to(18,-20,8,-21,0,-14); c.stroke()
    def tree(c): arc(c,0,-8,16); L(c,(0,8),(0,24)); L(c,(0,2),(7,-6)); c.stroke()
    def fish(c): c.move_to(-22,0); c.curve_to(-12,-17,8,-15,14,0); c.curve_to(8,15,-12,17,-22,0); L(c,(14,0),(25,-11),(25,11),(14,0)); c.stroke(); arc(c,-11,-3,2.2); c.fill()
    def cup(c): L(c,(-17,-10),(-13,18),(9,18),(13,-10),(-17,-10)); c.new_sub_path(); c.arc(14,2,8,-1.3,1.5); c.stroke()
    def star(c): L(c,*[((23 if i%2==0 else 10)*math.sin(i*math.pi/5),-(23 if i%2==0 else 10)*math.cos(i*math.pi/5)) for i in range(10)]); c.close_path(); c.stroke()
    def cloud(c): c.move_to(-16,12); c.curve_to(-28,10,-26,-6,-14,-5); c.curve_to(-12,-20,8,-20,10,-7); c.curve_to(24,-9,26,11,14,12); c.close_path(); c.stroke()
    def flower(c): [arc(c,11*math.cos(a),-6+11*math.sin(a),6.5) for a in np.arange(5)*2*math.pi/5-math.pi/2]; c.stroke(); L(c,(0,14),(0,26)); c.stroke()
    def apple(c): c.move_to(0,-8); c.curve_to(-10,-16,-22,-8,-19,6); c.curve_to(-16,20,-6,23,0,19); c.curve_to(6,23,16,20,19,6); c.curve_to(22,-8,10,-16,0,-8); L(c,(0,-8),(4,-21)); c.stroke()
    def boat(c): L(c,(-22,8),(-14,20),(14,20),(22,8),(-22,8)); L(c,(0,8),(0,-22),(16,2),(0,2)); c.stroke()
    def lamp(c): L(c,(-9,-20),(9,-20),(16,0),(-16,0),(-9,-20)); L(c,(0,0),(0,20)); L(c,(-10,20),(10,20)); c.stroke()
    def hill(c): L(c,(-24,18),(-6,-14),(4,4),(10,-6),(24,18),(-24,18)); c.stroke()
    def bird(c): c.move_to(-22,-4); c.curve_to(-14,-16,-4,-12,0,2); c.curve_to(4,-12,14,-16,22,-4); c.stroke()
    def bread(c): c.move_to(-22,6); c.curve_to(-22,-16,22,-16,22,6); c.line_to(22,14); c.line_to(-22,14); c.close_path(); L(c,(-9,-8),(-5,0)); L(c,(2,-10),(6,-2)); c.stroke()
    def bell(c): c.move_to(-18,12); c.curve_to(-10,4,-14,-18,0,-18); c.curve_to(14,-18,10,4,18,12); c.close_path(); c.stroke(); arc(c,0,18,3); c.fill()
    for fn in (sun,key,leaf,house,fish,moon,cup,tree,drop,book,star,boat,flower,lamp,apple,cloud,bell,hill,bird,bread): P(fn)
    return O
CW,CH,GX,GY=92,118,14,16; Y0=850
XS=[540-24-(4*CW+3*GX)-14,540+24+14]; ORD=[7,2,13,16,10,5,18,9,0]    # cards that are lost first
_B={}
def board():
    if not _B:
        im=cv2.imread(f'{ROOT}/gen/v6/b.png'); im=im[40:1040,60:622]; im=cv2.GaussianBlur(cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),3).astype(np.float32); yy=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; _B['bg']=im*(.95-.30*yy)
        _B['ic']=[cv2.resize(x,(CW,CH),interpolation=cv2.INTER_AREA) for x in icons()]
        m=np.zeros((CH*4,CW*4),np.uint8); r=13*4; cv2.rectangle(m,(r,0),(CW*4-r,CH*4),255,-1); cv2.rectangle(m,(0,r),(CW*4,CH*4-r),255,-1); [cv2.circle(m,(x,y),r,255,-1) for x in (r,CW*4-r) for y in (r,CH*4-r)]; m=cv2.resize(m,(CW,CH),interpolation=cv2.INTER_AREA).astype(np.float32)/255; _B['m']=m
        e=cv2.erode(np.pad(m,4),np.ones((3,3)),iterations=3)[4:-4,4:-4]; _B['rim']=np.clip(m-e,0,1)
    return _B
def lit(side,i,t):
    """1 = remembered; four cards never made it on either side, then the cards named by the study go out one by one"""
    if i in ORD[:4]: return 0.
    lost=ORD[4:9] if side==0 else ORD[4:5]; a,b=Q['j1'] if side==0 else Q['j2']
    if i in lost: k=lost.index(i); u=a+(b-a)*(k+.5)/len(lost); return 1-ss(u-.14,u+.22,t)
    return 1.
DOTY=300
def s34(t):
    B=board(); f=B['bg'].copy(); four=Q['four']                          # four nights pass over the board
    if four[0]<t<four[1]+.5: ph=(t-four[0])/(four[1]-four[0])*4; day=.5-.5*math.cos(2*math.pi*min(4,ph)); f=f*(1+.55*day)+hexb(26,52,92)*.5*day
    glow=np.zeros((H//4,W//4),np.float32); app=t-C3; P=[]
    for s,x0 in enumerate(XS):
        for i in range(20):
            x=x0+(i%4)*(CW+GX); y=Y0+(i//4)*(CH+GY); a=ss(.05+.018*i,.40+.018*i,app)
            if a<=0: continue
            y=int(y+24*(1-a)); l=lit(s,i,t); R_=f[y:y+CH,x:x+CW]; m=B['m'][...,None]*a
            dark=R_*.62+hexb(70,48,30)*.38; paper=hexb(198,226,243); c=dark*(1-l)+paper*l; ink=B['ic'][i][...,None]*(l*.95+.28*(1-l)); inkc=hexb(38,46,62)*l+hexb(170,150,125)*(1-l); c=c*(1-ink)+inkc*ink
            f[y:y+CH,x:x+CW]=R_*(1-m)+c*m; r=B['rim'][...,None]*a*.5*(1-l); f[y:y+CH,x:x+CW]=f[y:y+CH,x:x+CW]*(1-r)+hexb(190,165,135)*r
            glow[y//4:(y+CH)//4,x//4:(x+CW)//4]+=l*a
            if 0<l<.98 and i not in ORD[:4]:                              # a word that slips away leaves a few sparks
                for q in range(7): z=(1-l); P.append((x+CW*(.15+.12*q)+14*math.sin(q*3+t*2),y+CH*.6-150*z*(.5+.1*q),4.5,1.0*math.sin(math.pi*z)))
    g=cv2.GaussianBlur(glow,(0,0),9)*.20+cv2.GaussianBlur(glow,(0,0),26)*.22; f=f+cv2.resize(g,(W,H))[...,None]*hexb(45,140,235)*(.96+.04*math.sin(t*2.1))
    if P: f=f+dots(P)
    al=ss(C3+.2,C3+.6,t)
    for s,x0 in enumerate(XS):
        cx=x0+(4*CW+3*GX)/2; n=round(sum(lit(s,i,t) for i in range(20))); f=text(f,[('30:00','3 × 10:00')[s]],66,[(CREAM,ORG)[s]],cx,395,al); f=text(f,[str(n)],200,[(CREAM,ORG)[s]],cx,500,al); f=text(f,['/ 20'],62,[CREAM],cx,745,al*.9)
    a=win(t,four[0]-.1,Q['j1'][0]+.3,.3); k=min(4,max(0,int((t-four[0])/(four[1]-four[0])*4)+1))
    if a>.004:
        for i in range(4):
            x=540+(i-1.5)*120; m=np.zeros((H//2,W//2),np.uint8); cv2.circle(m,(int(x*4),DOTY*4),34*4,255,-1 if i<k else 5,cv2.LINE_AA,3); m=cv2.resize(m,(W,H)).astype(np.float32)[...,None]/255*a; f=f*(1-m)+(hexb(90,190,250) if i<k else hexb(170,150,125))*m
    return push(f,540,1000,1+.03*ss(C3,C5,t))
# ---------- 5 the path of memory ----------
PTS=np.array([[440,1920],[590,1820],[710,1710],[775,1620],[785,1560],[750,1500],[650,1460],[520,1430],[430,1400],[400,1375],[450,1345],[600,1312],[730,1270],[820,1215],[850,1165],[825,1120],[740,1085],[600,1060],[470,1030],[405,995],[410,965],[480,937],[600,912],[675,888],[660,868],[560,848],[555,838],[640,818]],np.float32)
YS=np.linspace(0,1,H,dtype=np.float32)[:,None]
def along(u):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(PTS,axis=0).T))]; d/=d[-1]; return np.interp(u,d,PTS[:,0]),np.interp(u,d,PTS[:,1])
CARD=None                                                               # v7 puts a word card above the path
def s5(t):
    f=slow('e',(t-C5)%4.95,4.95); g=f/255; warm=np.clip((g[...,2]-g[...,0])*2.6+.12,0,1); warm=cv2.GaussianBlur(cv2.resize(warm,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),2.2); warm=cv2.resize(np.clip(warm*1.5,0,1),(W,H))
    F0,F1=Q['forget']; p=1-.90*ss(F0,F1-.55,t); P=[]; HL=[]; full=np.full((H,1),p,np.float32)
    for (a,b),lv in zip(Q['walk'],(.62,1.30)):                          # each recall walks the whole path and leaves it brighter
        u=ss(a,b,t)*1.02
        if t>a:
            hx,hy=along(min(1,u)); full=full+(lv-full)*np.clip((YS*H-hy+30)/60,0,1)*min(1,(t-a)/.3) if u<1 else np.full((H,1),lv,np.float32)
            if u<1.0:
                z=.35+.65*(hy-800)/1120; HL+=[(hx,hy,34*z,1.3,(200,235,255)),(hx,hy,110*z,.75,(60,150,240))]
                for q in range(1,16): x,y=along(max(0,u-.012*q)); P.append((x+18*z*math.sin(q*2.1+t*7),y-10*z*math.cos(q*1.7+t*6),(16-q*.7)*z,.8*(1-q/16)))
    k=(warm*full)[...,None]; w=warm[...,None]; dim=f*hexb(.62,.44,.30)*.55+hexb(52,34,20)*.45                      # an overgrown, almost unlit track
    f=f*(1-w)+(dim*w)*(1-np.clip(full,0,1)[...,None])+f*w*np.clip(full,0,1)[...,None]
    ex=np.clip(k-1,0,.4); f=f+ex*hexb(70,150,215)*1.1; bl=cv2.GaussianBlur(cv2.resize((warm*np.clip(full-.55,0,1)).astype(np.float32),(W//8,H//8)),(0,0),7); f=f+cv2.resize(bl,(W,H))[...,None]*hexb(35,115,205)*.8
    if P: f=f+dots(P)
    if HL: f=halo(f,HL)
    if CARD: f=CARD(f)
    return push(f,560,1150,1.02+.09*ss(C5,C6,t))
# ---------- 6 Medina ----------
def s6(t):
    f=clip('f',(t-C6+.4)%8.0).astype(np.float32); ov=0; g=Q['const']
    for k in range(5):
        u=t-(g+k*.95)
        if 0<u<2.4: r=70+520*u; ov=ov+(np.exp(-((S.ELL-r)/(16+22*u))**2)+.3*np.exp(-((S.ELL-r+70)/(60+40*u))**2))*S.GR*(1-u/2.4)**1.3*min(1,u/.2)
    if not np.isscalar(ov): f=f+cv2.resize(ov.astype(np.float32),(W,H))[...,None]*hexb(95,170,225)*.8
    return push(f,560,1050,1+.06*ss(C6,C7,t))
# ---------- 7 little by little ----------
def s7(t): return push(slow('g',(t-C7+.1)*.63,4.95,False),545,1250,1.03+.12*ss(C7,C8,t))
# ---------- 8 three lights ----------
LX=(270,545,826); FY=1290
def s8(t):
    a,b=still('h0').astype(np.float32),still('h').astype(np.float32); D=Q['lamps']; xx=np.arange(W,dtype=np.float32); 
    yy=np.arange(H,dtype=np.float32)[:,None]; keep=1.; on=0; low=np.clip((yy-1300)/90,0,1)              # the lit picture appears around each lamp; the sky stays one piece
    for i,x in enumerate(LX):
        o=ss(D[i],D[i]+.45,t); on=on+o/3; keep=keep*(1-o*np.exp(-((xx-x)/150)**2-((yy-1370)/200)**2)**.55)
    ma=np.clip(np.maximum((1-keep)*np.clip((yy-1090)/120,0,1),low*on**2),0,1)[...,None]; f=a*(1-ma)+b*ma; P=[]; HL=[]
    for i,x in enumerate(LX):
        u=t-D[i]
        if u>0: HL.append((x,FY-6,120+170*max(0,.5-u),.42*min(1,u/.2)*(1+1.2*max(0,1-u/.6)+.07*math.sin(t*8+i*2)+.05*math.sin(t*19+i)),(50,135,225)))
        for q in range(9):
            v=(u-.1*q)%1.9
            if u>.1*q: P.append((x+26*math.sin(q*2.3+v*2.4),FY-30-200*v,3.2,.7*max(0,1-v/1.9)))
    dawn=ss(D[2],T_END,t); f=f+(np.exp(-((np.arange(H,dtype=np.float32)-1040)/230)**2)[:,None,None]*hexb(70,130,205)*.38*dawn)*(np.arange(H)[:,None,None]<1330); f=halo(f+dots(P),HL) if P else f; f=push(f,545,1150,1.02+.07*ss(C8,T_END,t))
    f=text(f,['30:00'],190,[CREAM],540,430,win(t,Q['no30'][0],Q['no30'][1],.25))
    for i,x in enumerate(LX): f=text(f,['10:00'],78,[ORG if t<D[i]+.6 else CREAM],540+(x-540)*1.02,1000,ss(D[i],D[i]+.35,t))
    return f
SC=[(s1,C2,.35,.25),(s2,C2b,.28,.3),(s2b,C3,.32,.2),(s34,C5,.42,.2),(s5,C6,.42,.45),(s6,C7,.42,.35),(s7,C8,.42,.2),(s8,999,0,0)]
def frame(t):
    for i,(fn,e,h,bl) in enumerate(SC):
        if t<e+h:
            f=fn(t)
            if t>e-h: k=ss(e-h,e+h,t); f=f*(1-k)+SC[i+1][0](t)*k+hexb(70,125,170)*bl*math.sin(math.pi*k)**2*.7
            break
    for c in (C5,C6): f=S.sweep(f,t,c)
    f=f*(1-ss(T_END-.6,T_END,t)*.85); return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='--stills':
        for s in sys.argv[2:]: cv2.imwrite(f'{ROOT}/build/y6_{float(s):05.2f}.jpg',frame(float(s)))
        sys.exit()
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,FR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-x264-params','keyint=48',sys.argv[1]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
