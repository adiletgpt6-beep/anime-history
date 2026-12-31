"""usage: SND=dir mix.py NAME   build/voice_NAME.wav (voice.py lay) -> build/mix_NAME.wav
Voice first; natural sounds under it; the wordless humming is silent while the hadiths are told."""
import sys,os,json,subprocess as sp,numpy as np
def key(k):
    """12 or '12a' -> s012, s012a; a phrase that is gone gives the next one"""
    m=str(k); n=int(m.rstrip('abc')); q='s%03d'%n+m[len(m.rstrip('abc')):]
    while q not in S: n+=1; q='s%03d'%n
    return q
H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H+'/..'); Z=json.load(open('config/times.json')); S,E_,T=Z['S'],Z['E'],Z['T']; L=sys.argv[1]; SR=48000; N=int(round(T*SR)); D=os.environ.get('SND','snd'); s=lambda k,d=0:S[key(k)]+d; V=-19
def rd(f,ch=2): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).copy()
def lev(x): k=SR//10; e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,max(1,len(x)-k),k)]); return 20*np.log10(np.percentile(e,80)+1e-9)
def smooth(x,k): c=np.cumsum(np.r_[0,x.astype(np.float64)]); n=len(x); i=np.arange(n); a=np.clip(i-k//2,0,n); b=np.clip(i+k-k//2,0,n); return ((c[b]-c[a])/k).astype(np.float32)
W=rd(f'build/voice_{L}.wav',1)[:,0]; W=np.pad(W,(0,max(0,N-len(W))))[:N]; v=np.zeros(N,np.float32); JB=[min(N,int(t*SR)) for t in json.load(open(f'config/words_{L}.json'))['parts']]; k=SR//10
for a,b in zip(JB,JB[1:]): x=W[a:b]; e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,len(x)-k,k)]); q=20*np.log10(np.percentile(e[e>10**(-45/20)],70)); print('voice part',round(q,1)); v[a:b]=x*10**((V+1.2-q)/20)      # all recordings equally loud
fx=np.zeros((N,2),np.float32); hm=np.zeros((N,2),np.float32); _r={}
def src(n):
    if n not in _r: _r[n]=rd(f'{D}/{n}.mp3')
    return _r[n]
def add(name,t0,t1,db,off=0,fi=.3,fo=.5):
    x0=src(name); n=int((t1-t0)*SR); x=x0[int(off*SR)%max(1,len(x0)-SR):][:n]
    while len(x)<n: k=int(min(.5,len(x0)/SR/6)*SR); r=np.linspace(0,1,k)[:,None].astype(np.float32); y=x0[int(.3*SR):]; x=np.concatenate([x[:-k],x[-k:]*(1-r)+y[:k]*r,y[k:]])[:n]
    x=x*10**((V+db-lev(x))/20); c=10**((V+db+9)/20); x=np.where(abs(x)>c*.6,np.sign(x)*(c*.6+c*.4*np.tanh((abs(x)-c*.6)/(c*.4))),x).astype(np.float32); a,b=min(n//2,int(fi*SR)),min(n//2,int(fo*SR)); x[:a]*=np.linspace(0,1,a)[:,None]**2; x[-b:]*=np.linspace(1,0,b)[:,None]**2; p=int(t0*SR); q=max(0,-p); p=max(0,p); x=x[q:]; m=min(len(x),N-p); fx[p:p+m]+=x[:m]
def A(name,k0,d0,k1,d1,db,**k): add(name,s(k0,d0),s(k1,d1),db,**k)
# ---- a short dull knock, made here ----
def tap(t,db,f0=190,soft=0):
    n=int(.18*SR); u=np.arange(n)/SR; r=np.random.default_rng(int(t*1000)); x=np.sin(2*np.pi*f0*u)*np.exp(-u*44)+.5*np.sin(2*np.pi*f0*2.7*u)*np.exp(-u*78)+(0 if soft else .35)*r.normal(0,1,n)*np.exp(-u*260); x=(x/np.abs(x).max()*10**(db/20)).astype(np.float32)[:,None]; p=int(t*SR); m=min(n,N-p); fx[p:p+m]+=x[:m]
def pencil(k,d0,d1,db=-12,off=2): add('pencil',s(k,d0),s(k,d1),db,off=off,fi=.03,fo=.1)
def drops(k0,d0,k1,d1,db=-26,step=.9):
    """drops of water in the well"""
    t=s(k0,d0); r=np.random.default_rng(int(str(k0).rstrip('abc'))+7)
    while t<s(k1,d1): tap(t,db+r.uniform(-4,1),r.uniform(560,820),1); t+=step*r.uniform(.6,1.5)
def pant(k0,d0,k1,d1,db=-20):
    """the dog breathes fast: short soft breaths made of filtered noise"""
    t=s(k0,d0); r=np.random.default_rng(int(str(k0).rstrip('abc'))+3)
    while t<s(k1,d1):
        for a,q in ((1.,.13),(.62,.12)):
            n=int(q*SR); x=r.normal(0,1,n+400); x=np.convolve(x,np.ones(9)/9,'same')-np.convolve(x,np.ones(60)/60,'same'); x=x[200:200+n]*np.sin(np.linspace(0,np.pi,n))**2; x=(x/np.abs(x).max()*a*10**(db/20)).astype(np.float32)[:,None]; p=int(t*SR); m=min(n,N-p); fx[p:p+m]+=x[:m]; t+=q+.045
        t+=r.uniform(.02,.06)
# ---- places ----
def ticks(k,d0,d1,db=-19,step=.5):
    t=s(k,d0); i=0
    while t<s(k,d1): tap(t,db,1250 if i%2==0 else 960); t+=step; i+=1
def e_(k,d=0): return E_[key(k)]+d
def heart(k,d0,d1,db=-9):
    t=s(k,d0)
    while t<s(k,d1): tap(t,db,62,1); tap(t+.2,db-4,54,1); t+=.86
pencil(1,.0,1.4,-12,2); pencil(2,.0,1.2,-13,5); A('paperwind',3,-.1,5,-.1,-17,off=1); A('wind',3,-.1,5,-.1,-18,off=5); A('birds',5,-.1,7,-.2,-15,off=2); pencil(7,-.1,.5,-13,3)
for i in range(5): tap(e_(8,.15+i),-13,1250); tap(e_(8,.65+i),-18,960)
tap(e_(8,5.15),-10,700,1); A('watch',9,-.1,12,-.2,-20)
A('wind',12,-.3,17,-.3,-18,off=2,fi=.6); A('steam',12,-.2,15,-.1,-20,off=2); A('steps',16,.2,17,-.4,-20,off=2); A('palm',17,-.3,20,-.2,-18,fi=.8); A('steam',20,-.2,21,-.1,-19,off=4); A('heat',21,-.1,24,-.2,-17,off=1); A('wind',21,-.1,24,-.2,-17,off=6)
A('wind',24,-.2,32,-.2,-19,off=1); A('steam',24,-.1,25,-.1,-20,off=3)
for i in range(10): tap(s(25,.1+i*.09),-24,250+20*i,1)
pencil(25,1.9,2.3,-13,4); A('steam',26,-.1,26,1.8,-15,off=1); A('palm',26,1.7,27,-.1,-12,off=1,fi=.4); A('birds',26,1.7,27,.1,-20,off=3); A('steam',27,-.1,32,-.2,-19,off=5)
A('classr',32,-.2,34,-.1,-17,off=2); heart(33,.1,1.3,-13); heart(34,0,1.4); heart(35,0,3.0,-14); A('watch',36,-.1,37,-.1,-15); A('watch',37,-.1,38,-.2,-19)
A('wind',38,-.2,39,-.1,-19,off=3); A('palm',39,-.2,40,-.2,-17,off=2,fi=.6); A('steam',40,-.2,42,-.2,-19,off=1); A('wind',40,-.2,42,-.2,-19,off=6)
A('watch',42,-.2,43,-.1,-20); A('palm',43,-.1,46,0,-19,off=4); A('palm',46,-.1,49,-.2,-13,off=1); A('birds',46,-.1,49,-.2,-18,off=4); add('rub',s(48,.3),s(48,1.1),-14,off=.4); add('paperwind',s(48,.9),s(48,2.0),-17,off=1)
A('watch',49,-.2,52,-.2,-20); A('library',52,-.2,53,-.1,-15,off=1); pencil(53,.2,1.2,-12,2); A('library',54,-.1,55,-.1,-16,off=4); pencil(55,.2,.7,-12,5); pencil(56,.1,.8,-13,3); pencil(56,1.1,1.8,-13,6); pencil(57,-.1,.9,-13,2); pencil(58,.2,1.9,-13,4); pencil(59,.3,1.9,-13,6)
A('library',60,-.1,62,-.1,-16,off=2); pencil(62,0,1.0,-12,3); pencil(63,.2,1.8,-13,5); A('library',64,-.1,65,-.2,-17,off=6)
A('birds',65,-.2,68,-.1,-19,off=1,fi=.5); A('soil',65,0,66,-.1,-13,off=1); add('thud',s(66,1.0),s(66,1.6),-20,fi=.01); A('classr',68,-.1,69,-.2,-18,off=4); A('library',69,-.2,70,-.2,-17,off=1)
A('wind',70,-.2,74,-.2,-18,off=4); A('steam',70,-.2,74,-.2,-19,off=2); A('watch',74,-.2,76,-.1,-20); pencil(76,.0,.6,-14,2); pencil(77,.1,.8,-12,3); pencil(78,.1,1.0,-12,5)
tap(e_(79,.45),-15,1250); tap(e_(79,1.45),-15,1250); pencil(81,0,.5,-11,2); A('classr',82,-.1,83,-.2,-18,off=3)
A('watch',83,-.2,85,-.1,-15)
for k in (85,86,87): pencil(k,0,.4,-13,2); pencil(k,.4,.9,-11,5)
A('watch',88,-.1,90,-.1,-14); heart(89,.2,1.6,-13); pencil(90,.1,.5,-13,3)
for i in range(3): tap(e_(90,.15+i*.86),-9,62,1); tap(e_(90,.35+i*.86),-13,54,1)
A('watch',91,-.2,95,-.1,-17); pencil(95,-.1,1.1,-13,2); A('watch',96,-.1,96,2.0,-18); pencil(96,2.1,2.7,-13,4); pencil(96,4.2,5.6,-13,6); pencil(97,0,1.2,-13,3); pencil(98,.1,.7,-14,2); A('watch',98,-.1,101,-.1,-18); pencil(101,.3,1.0,-14,4)
A('watch',102,-.2,105,-.1,-17); add('rub',s(103,.4),s(103,1.0),-22,off=.4); pencil(105,.4,1.5,-12,3); A('watch',106,-.1,106,2.6,-17); pencil(106,4.0,5.1,-12,5); A('watch',107,-.1,109,-.2,-18)
A('wind',109,-.2,111,-.1,-18,off=2); A('steam',109,-.2,111,-.1,-19,off=1); heart(111,.0,1.6,-12); A('watch',112,-.1,113,-.1,-13); add('rub',s(113,.2),s(113,1.0),-23,off=.3); add('thud',s(114,.5),s(114,1.0),-22,fi=.01); A('watch',114,-.1,115,-.3,-19)
A('wind',115,-.3,125,-.2,-18,off=5,fi=.6); A('steps',115,0,116,-.1,-17,off=1); A('steps',116,-.1,117,-.1,-19,off=4); A('steam',117,-.1,125,-.2,-19,off=2)
A('wind',125,-.2,126,-.1,-15,off=1,fi=.5); A('palm',125,-.2,126,-.1,-18,off=2); A('classr',126,-.1,127,-.1,-15,off=5); A('library',127,-.1,128,-.1,-14,off=2); A('classr',128,-.1,129,-.2,-14,off=1); A('street',129,-.2,130,-.1,-16,off=3); add('thud',s(129,1.2),s(129,1.7),-17,fi=.01); A('wind',130,-.1,131,-.3,-17,off=4)
A('palm',131,-.3,139,-.2,-19,off=1,fi=.8); A('steam',131,0,139,-.2,-20,off=3); A('wind',133,-.2,137,0,-20,off=6); A('watch',139,-.2,140,-.1,-20); pencil(140,.1,1.0,-13,2); pencil(141,0,1.2,-12,5)
A('classr',142,-.2,143,0,-15,off=3); A('library',143,-.1,143,1.9,-17,off=5); A('classr',143,1.9,144,-.1,-16,off=6); A('birds',144,-.1,146,-.1,-15,off=2); add('paperwind',s(145,.6),s(145,1.6),-20,off=2); A('steam',146,-.1,148,-.2,-18,off=1); add('paperwind',s(146,.6),s(146,1.8),-19,off=1)
A('classr',148,-.2,149,-.1,-18,off=1); A('tape',149,-.1,150,-.1,-13,off=1); A('classr',150,-.1,152,-.1,-17,off=4); tap(e_(152,.02),-10,1250); tap(e_(152,.27),-17,960); tap(e_(152,.52),-14,1250); tap(e_(152,.77),-17,960); tap(e_(152,1.02),-8,700)
A('classr',155,-.1,157,-.1,-10,off=2); pencil(157,0,.9,-13,3); pencil(157,1.3,2.4,-13,6); A('watch',159,-.1,161,-.2,-16); A('palm',160,2.8,161,-.1,-18,off=2); A('watch',161,-.2,161,2.7,-15); A('classr',161,2.6,163,-.2,-18,off=1)
for i in range(3): tap(e_(163,.15+i*.98),-13,1100); 
A('classr',164,-.1,165,-.2,-19,off=5); A('watch',165,-.2,166,-.1,-20); pencil(166,.5,2.3,-13,2); A('watch',167,-.1,172,-.2,-18); A('library',172,-.2,175,-.2,-15,off=3); add('rub',s(174,.1),s(174,.8),-22,off=.4)
A('steam',175,-.2,176,-.1,-18,off=2); A('library',176,-.1,178,-.1,-16,off=1); A('birds',178,-.1,179,-.2,-20,off=5); A('classr',179,-.2,181,-.1,-15,off=2); A('watch',181,-.1,184,-.2,-17)
for i in range(3): tap(e_(181,-.15+i*.72),-15,1100)
A('wind',184,-.2,190,-.2,-18,off=2,fi=.5); A('steam',184,-.2,189,2.2,-19,off=1)
for i in range(14): tap(s(189,2.4+i*.08),-25,230+14*i)
A('watch',190,-.2,191,-.1,-19); add('palm',s(191,-.1),T,-15,off=1,fi=.5,fo=2.0); add('wind',s(192,-.3),T,-19,off=4,fi=.8,fo=2.0)
# ---- a very quiet air tone under everything: no dead silence between phrases ----
w=src('wind'); F=np.fft.rfft(w,axis=0); fr=np.fft.rfftfreq(len(w),1/SR)[:,None]; w=np.fft.irfft(F/np.sqrt(1+(fr/420)**4)*(fr>60),len(w),axis=0).astype(np.float32); k=SR//4; e=smooth((w**2).mean(1),k)**.5; _r['air']=w/np.maximum(e,np.percentile(e,20))[:,None]*10**((V-23)/20); add('air',0,T,-23,off=1,fi=.4,fo=1.5)
def hbed(n): x=src(n)[int(3*SR):int(26*SR)]; k=int(1.5*SR); e=smooth((x**2).mean(1),k)**.5; return x/np.maximum(e,np.percentile(e,15))[:,None]
HB={n:hbed(n) for n in ('hum','hum2','hum3','hum4')}
def hum_(n,t0,t1,db=0,fi=1.8,fo=1.8):
    b0=HB[n]; N_=int((t1-t0)*SR); x=b0[:N_]; k=int(2.5*SR); u=np.linspace(0,np.pi/2,k)[:,None]
    while len(x)<N_: x=np.concatenate([x[:-k],x[-k:]*np.cos(u)+b0[:k]*np.sin(u),b0[k:]])[:N_]
    x=x*10**((V-10+db)/20); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None]**2; x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None]**2; p=int(t0*SR); m=min(len(x),N-p); hm[p:p+m]+=x[:m].astype(np.float32)
for n,a,b,db in (('hum',.2,s(17,-.5),0),('hum2',s(32,-.3),s(38,.2),-.5),('hum4',s(49,-.6),s(60,.9),0),('hum3',s(60,-.9),s(69,.2),-.5),('hum',s(74,-.4),s(79,.6),-.5),('hum2',s(83,-.4),s(94,.9),0),('hum4',s(94,-.9),s(107,.9),0),('hum3',s(107,-.9),s(109,.6),0),('hum',s(125,-.6),s(131,-.4),0),('hum2',s(142,-.4),s(148,.9),.5),('hum4',s(148,-.9),s(163,-.3),0),('hum3',s(164,-.4),s(175,.9),-.5),('hum2',s(175,-.9),s(184,.3),0),('hum3',s(189,-.4),T,1)): hum_(n,a,b,db)
e=np.sqrt(np.maximum(smooth(v**2,4800),0)); act=smooth(smooth((e>10**(-42/20)).astype(np.float32),12000),12000)[:,None]; fx*=1-.28*act; hm*=1-.25*act; out=v[:,None].repeat(2,1)+fx+hm
for n,x in (('voice',v),('fx',fx),('hum',hm)): print(n,round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1),'peak',round(20*np.log10(np.abs(x).max()+1e-9),1))
for a,b in ((s(17,-.3),s(32,-.4)),(s(38,.3),s(49,-.7)),(s(109,.8),s(125,-.7)),(s(131,-.2),s(142,-.5)),(s(184,.5),s(189,-.5))): print('humming under the hadith',np.abs(hm[int(a*SR):int(b*SR)]).max())
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',f'build/mix_{L}.wav'],input=out.astype(np.float32).tobytes(),check=True)
