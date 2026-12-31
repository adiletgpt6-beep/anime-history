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
def A(name,k0,d0,k1,d1,db,**k): add(name,s(k0,d0),s(k1,d1) if int(str(k1).rstrip('abc'))<193 else T,db,**k)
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
A('wind',1,-1,4,-.1,-17,fi=.6); A('steps',2,.1,3,-.1,-19,off=1); drops(1,-.5,2,0,-24); add('soil',s(3,.4),s(3,2.4),-16,off=1); A('under',4,-.2,5,-.1,-19,off=1); drops(4,0,5,0); A('wind',5,-.1,6,-.1,-19,off=4); A('steps',6,-.1,6,2.2,-13,off=2); A('tape',6,3.8,7,-.2,-15,off=1); A('watch',7,-.2,8,-.2,-19); A('heat',8,-.2,9,-.2,-20,off=2); A('steps',8,0,9,-.3,-18,off=4)
A('palm',9,-.3,10,-.2,-18,fi=.8); A('heat',10,-.2,13,-.1,-20,off=1); A('steps',10,0,11,-.1,-16,off=3); A('wind',11,-.2,13,-.1,-17,off=8); A('under',13,-.1,14,-.2,-18,off=3); drops(13,.2,14,-.3,-23,.6); add('pour',s(13,1.6),s(13,3.0),-22,off=3)
A('wind',14,-.2,17,-.2,-18,off=3); pant(14,0,17,-.2,-21); pant(17,-.1,18,-.1,-18); A('street',18,-.1,19,-.1,-14,off=4); pant(20,0,21,-.1,-20); pencil(21,0,.8); add('steam',s(21,.5),s(22,.6),-19,off=1); pencil(22,-.1,.6,-12,5); add('pour',s(22,1.0),s(23,.9),-24,off=6); pencil(23,.1,.5,-11,4)
A('wind',24,-.3,29,-.1,-18,off=6); pant(24,0,26,-.2,-23); A('under',28,-.1,29,-.1,-19,off=1); drops(28,.1,29,0); A('wind',29,-.1,30,-.2,-17,off=2)
A('library',30,-.2,31,-.1,-17,off=2); A('wind',30,-.2,31,-.1,-19,off=9); A('steps',31,-.1,33,-.2,-12,off=2); add('paperwind',s(32,0),s(32,1.2),-19,off=2); A('wind',33,-.2,36,-.1,-14,off=5); A('birds',33,0,36,-.1,-26,off=7); A('library',36,-.1,37,-.1,-18,off=5); A('steps',37,-.1,38,1.8,-14,off=5); pencil(38,1.9,3.3,-11)
A('wind',39,-.2,41,-.1,-16,off=2); add('paperwind',s(41,0),s(41,1.2),-20,off=3); A('steps',41,1.8,43,-.1,-16,off=1); A('under',43,-.1,44,-.1,-19,off=2); A('rain',44,-.1,45,-.1,-17,off=2); A('rain',45,-.1,45,1.4,-20,off=5); A('street',45,1.4,46,-.1,-13,off=3); A('watch',46,-.1,47,-.2,-11)
A('rain',47,-.2,48,-.1,-15,off=3); pencil(48,0,.9,-11,3); pencil(48,1.1,2.2,-12,6); A('rain',49,-.1,50,-.1,-17,off=6); A('library',50,-.1,51,-.3,-17,off=4)
A('wind',51,-.3,61,-.1,-18,off=1,fi=.8); pant(57,0,58,0,-23); pant(59,0,60,-.2,-24); add('soil',s(61,.2),s(61,1.8),-15,off=2); A('under',62,-.2,66,-.2,-17,off=1); add('pour',s(62,0),s(62,1.9),-17,off=2); drops(63,0,66,-.3,-22,.7); add('soil',s(64,.3),s(64,2.0),-19,off=1)
pencil(66,-.1,.9,-12,2); pencil(66,1.0,2.2,-11,5); pencil(67,0,.6,-12,3); pencil(68,.3,1.7,-11,6); A('wind',69,-.2,74,-.3,-18,off=4,fi=.6); pant(69,.2,70,-.2,-24); add('pour',s(70,0),s(70,2.0),-24,off=5)
A('tape',74,-.2,79,-.1,-17,off=1); add('rub',s(75,.4),s(75,1.8),-24,off=.5); 
for i in range(23): tap(s(78,1.0+i*.107),-28,420,1)
pencil(78,0,.8,-13,3); add('rub',s(78,5.2),s(78,6.4),-21,off=.3); A('tape',79,-.1,84,-.1,-18,off=2); add('rub',s(82,.1),s(82,1.2),-22,off=.4); A('tape',84,-.1,92,-.1,-18,off=0); add('rub',s(87,.1),s(87,1.5),-21,off=.2); A('tape',92,-.1,97,-.1,-18,off=3)
for i in range(14): tap(s(97,.05+i*.13),-27,300)
pencil(97,-.1,.5,-14,4); A('steam',97,3.0,97,5.0,-24,off=1); add('rub',s(97,5.2),s(97,6.3),-21,off=.5); A('tape',97,5.0,99,-.2,-19,off=1)
A('wind',99,-.3,102,-.2,-18,off=7,fi=.6); pant(100,2.1,101,-.1,-23); A('palm',102,-.3,103,1.2,-18,off=3,fi=.6); A('birds',103,1.3,106,-.2,-16,off=5,fi=.7); add('pour',s(103,1.5),s(106,-.2),-26,off=4,fi=.7)
A('wind',106,-.3,111,-.2,-18,off=2,fi=.6); pant(107,0,108,0,-23); add('pour',s(109,.2),s(109,3.0),-25,off=1); A('wind',111,-.2,114,-.1,-20,off=8); add('thud',s(113,1.1),s(113,1.9),-17,fi=.01); A('under',114,-.1,117,-.2,-25,off=1); A('wind',117,-.2,121,-.3,-19,off=3); pant(119,.2,119,2.4,-24)
A('watch',121,-.3,122,-.1,-19); A('under',122,-.1,124,-.1,-19,off=2); drops(122,.1,124,0); A('wind',124,-.1,125,0,-18,off=5); A('watch',125,0,126,-.1,-19); A('steam',126,-.1,127,-.3,-16,off=2)
A('library',127,-.3,130,-.2,-17,off=1); add('paperwind',s(129,.2),s(129,1.6),-19,off=2); A('wind',129,2.6,130,-.1,-17,off=4,fi=.6); A('library',130,-.2,131,0,-13,off=5); A('wind',131,-.1,132,-.2,-18,off=2); A('under',132,-.2,133,0,-20,off=3); A('tape',133,-.1,136,3.9,-15,off=1); pencil(136,4.1,4.9,-12,2); pencil(136,5.0,6.3,-14,5); A('tape',137,-.1,139,-.2,-15,off=2)
A('birds',139,-.2,140,0,-20,off=3); add('paperwind',s(140,0),s(140,1.4),-19,off=1); A('library',140,-.1,143,-.2,-18,off=6)
for i,d in enumerate((.95,1.08,1.17,1.33,1.42,1.60,1.86,2.05)): tap(s(141,d),-19-i*.6,900+70*(i%4))
A('wind',143,-.2,145,-.2,-17,off=6,fi=.6); A('steam',145,-.2,146,-.1,-17,off=1); A('library',146,-.1,147,-.1,-18,off=2); A('street',147,-.1,148,-.2,-16,off=2); A('street',148,3.4,150,-.1,-17,off=5,fi=.6); A('wind',150,-.1,151,-.2,-14,off=9); A('steps',150,0,151,-.2,-13,off=2); A('street',151,-.2,153,-.1,-17,off=1); A('tape',153,-.1,154,-.1,-20,off=0); A('watch',153,-.1,154,-.1,-12); A('birds',154,-.1,155,-.2,-16,off=6); A('steps',154,.6,155,-.2,-14,off=1)
A('wind',155,-.2,157,-.1,-18,off=3); add('soil',s(156,1.7),s(157,-.2),-16,off=1); A('birds',157,-.1,158,-.2,-18,off=2); A('under',158,-.2,161,-.1,-20,off=2,fi=.6); drops(158,.2,161,-.2,-26,1.1); A('classr',161,-.1,162,-.1,-14,off=3); A('watch',162,-.1,163,-.1,-14); A('rain',163,-.1,164,-.2,-12,off=2); A('street',163,-.1,164,-.2,-17,off=3)
A('watch',164,-.2,165,-.1,-16); A('rain',165,-.1,166,-.1,-16,off=5); add('pour',s(166,-.1),s(166,1.0),-23,off=2); add('vib',s(167,-.05),s(167,.5),-19,off=.1,fi=.03); A('rain',167,.4,168,-.1,-20,off=1); A('classr',168,-.1,169,-.2,-15,off=6); A('rain',169,-.2,171,-.1,-15,off=3); A('classr',171,-.1,172,-.1,-15,off=1); A('rain',172,-.1,173,-.1,-11,off=2); add('thud',s(173,.05),s(173,.7),-20,fi=.01); A('classr',174,-.1,174,1.9,-18,off=4); A('rain',174,2.0,175,-.2,-14,off=4)
A('birds',175,-.2,180,1.0,-14,off=3,fi=.6); add('pour',s(175,.8),s(175,3.0),-22,off=4); add('pour',s(176,0),s(178,0),-26,off=6); A('wind',180,1.0,186,-.2,-18,off=5,fi=.8); A('steps',182,0,183,.5,-20,off=2); add('pour',s(185,.1),s(186,-.3),-26,off=3)
pencil(186,0,.6,-13,2); pencil(186,.6,1.5,-12,4); pencil(187,-.1,.9,-12,6); pencil(188,.1,1.9,-12,3)
for i in range(14): tap(s(189,.35+i*.12),-25,230+14*i)
A('wind',190,-.3,192,-.2,-19,off=2); A('rain',190,-.3,192,-.2,-24,off=6); add('wind',s(192,-.3),T,-18,off=4,fi=.8,fo=2.0)
# ---- a very quiet air tone under everything: no dead silence between phrases ----
w=src('wind'); F=np.fft.rfft(w,axis=0); fr=np.fft.rfftfreq(len(w),1/SR)[:,None]; w=np.fft.irfft(F/np.sqrt(1+(fr/420)**4)*(fr>60),len(w),axis=0).astype(np.float32); k=SR//4; e=smooth((w**2).mean(1),k)**.5; _r['air']=w/np.maximum(e,np.percentile(e,20))[:,None]*10**((V-23)/20); add('air',0,T,-23,off=1,fi=.4,fo=1.5)
def hbed(n): x=src(n)[int(3*SR):int(26*SR)]; k=int(1.5*SR); e=smooth((x**2).mean(1),k)**.5; return x/np.maximum(e,np.percentile(e,15))[:,None]
HB={n:hbed(n) for n in ('hum','hum2','hum3','hum4')}
def hum_(n,t0,t1,db=0,fi=1.8,fo=1.8):
    b0=HB[n]; N_=int((t1-t0)*SR); x=b0[:N_]; k=int(2.5*SR); u=np.linspace(0,np.pi/2,k)[:,None]
    while len(x)<N_: x=np.concatenate([x[:-k],x[-k:]*np.cos(u)+b0[:k]*np.sin(u),b0[k:]])[:N_]
    x=x*10**((V-10+db)/20); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None]**2; x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None]**2; p=int(t0*SR); m=min(len(x),N-p); hm[p:p+m]+=x[:m].astype(np.float32)
for n,a,b,db in (('hum',.2,s(9,-.3),0),('hum2',s(14,-.2),s(25,.6),-.5),('hum4',s(27,-.9),s(39,.6),0),('hum3',s(39,-.9),s(51,.9),-.5),('hum2',s(51,-.9),s(60,.4),0),('hum4',s(72,-.2),s(84,.9),0),('hum',s(84,-.9),s(95,.9),0),('hum3',s(95,-.9),s(102,-.4),0),('hum2',s(121,-.3),s(132,.9),0),('hum4',s(132,-.9),s(143,.9),-.5),('hum',s(143,-.9),s(148,-.3),0),('hum3',s(150,-.1),s(158,.9),0),('hum4',s(158,-.9),s(169,.9),.5),('hum2',s(169,-.9),s(180,.9),0),('hum3',s(190,-.3),T,1)): hum_(n,a,b,db)
e=np.sqrt(np.maximum(smooth(v**2,4800),0)); act=smooth(smooth((e>10**(-42/20)).astype(np.float32),12000),12000)[:,None]; fx*=1-.28*act; hm*=1-.25*act; out=v[:,None].repeat(2,1)+fx+hm
for n,x in (('voice',v),('fx',fx),('hum',hm)): print(n,round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1),'peak',round(20*np.log10(np.abs(x).max()+1e-9),1))
for a,b in ((s(9),s(14,-.2)),(s(60,.5),s(72,-.3)),(s(102),s(121,-.4)),(s(148),s(150,-.2)),(s(182),s(190,-.4))): print('humming under the hadith',np.abs(hm[int(a*SR):int(b*SR)]).max())
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',f'build/mix_{L}.wav'],input=out.astype(np.float32).tobytes(),check=True)
