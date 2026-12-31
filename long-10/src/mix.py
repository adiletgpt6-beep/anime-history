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
def A(name,k0,d0,k1,d1,db,**k): add(name,s(k0,d0),s(k1,d1) if int(str(k1).rstrip('abc'))<200 else T,db,**k)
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
def ticks(k,d0,d1,db=-19):
    t=s(k,d0); i=0
    while t<s(k,d1): tap(t,db,1250 if i%2==0 else 960); t+=.5; i+=1
A('wind',1,-1,4,-.1,-17,fi=.6); drops(1,-.5,2,0,-24); A('steps',3,0,4,-.1,-19,off=1); add('soil',s(4,.3),s(4,1.8),-16,off=1); A('under',5,-.2,6,-.1,-19,off=1); drops(5,0,6,0); A('wind',6,-.1,7,-.1,-19,off=4); A('watch',7,-.2,8,-.1,-18); A('steam',8,-.1,9,-.2,-16,off=2); A('wind',9,-.2,10,-.1,-18,off=5)
for i in range(14): tap(s(10,.35+i*.12),-25,230+14*i)
A('wind',11,-.2,12,-.3,-19,off=2); A('palm',12,-.3,13,-.2,-18,fi=.8); A('heat',13,-.2,14,-.1,-20,off=1); A('steps',13,0,14,-.1,-16,off=3); A('street',14,-.1,15,-.2,-15,off=4); A('heat',15,-.2,18,-.2,-17,off=2); A('wind',16,-.1,20,-.1,-18,off=8); A('steps',17,0,18,-.2,-17,off=4)
A('under',20,-.1,22,-.1,-18,off=3); drops(20,.1,22,0,-23,.6); add('pour',s(21,-.05),s(22,-.1),-20,off=3); A('wind',22,-.1,28,-.1,-18,off=3); pant(23,.1,25,-.1,-23); pant(25,0,26,-.1,-19)
ticks(28,0,1.2); A('wind',28,-.1,32,1.8,-18,off=6); pant(29,0,30,0,-22); drops(30,0,31,0,-25,.6); pant(32,0,32,1.7,-22); A('under',32,1.7,33,-.1,-18,off=2); drops(32,1.9,33,0,-22); A('wind',33,-.1,34,-.1,-19,off=1); pant(33,0,34,-.1,-21); A('watch',34,-.1,35,-.2,-17)
A('wind',35,-.2,38,-.1,-18,off=2,fi=.5); pant(36,.2,37,-.3,-24); pencil(38,-.1,1.0,-12,2)
A('wind',39,-.2,43,-.1,-14,off=5); A('birds',39,0,43,-.1,-26,off=7); ticks(42,1.7,3.0,-17); A('steps',43,-.1,44,-.1,-12,off=2); A('library',44,-.1,45,-.1,-18,off=5); A('steps',45,-.1,46,1.6,-14,off=5); pencil(46,1.7,3.1,-11); A('steps',47,-.1,48,-.1,-15,off=1); A('wind',48,-.1,49,0,-16,off=2); A('steps',49,-.1,50,-.1,-17,off=3)
pencil(50,-.1,.9,-12,2); A('rain',51,-.1,52,-.1,-15,off=3); pencil(52,0,1.6,-12,3); pencil(53,.2,1.0,-14,6); pencil(53,1.5,2.4,-14,5); A('watch',54,-.1,55,-.1,-19); A('rain',55,-.1,55,1.5,-19,off=5); A('street',55,1.5,56,-.1,-13,off=3); A('classr',56,-.1,57,-.2,-16,off=2)
A('wind',57,-.2,58,-.1,-18,off=1); add('thud',s(58,1.48),s(58,2.2),-7,fi=.01); A('wind',59,-.1,62,-.2,-18,off=4); pant(60,0,60,2.0,-23); add('soil',s(61,.1),s(61,1.4),-15,off=2); A('under',62,-.2,66,-.1,-17,off=1); add('pour',s(62,0),s(62,1.8),-17,off=2); drops(63,0,66,0,-22,.7); add('soil',s(64,.2),s(64,1.8),-19,off=1); A('wind',66,-.1,70,-.2,-18,off=2); add('soil',s(66,0),s(66,1.1),-17,off=1); add('pour',s(67,0),s(69,-.2),-24,off=5)
A('wind',70,-.3,73,-.1,-18,off=5,fi=.6); A('steps',70,0,72,-.1,-20,off=2); A('rain',73,-.1,75,0,-12,off=2); A('classr',75,-.1,76,-.1,-16,off=6); A('tape',76,-.2,83,-.1,-17,off=1); add('rub',s(77,.3),s(77,1.5),-24,off=.5); add('rub',s(79,.1),s(79,1.4),-24,off=.3)
for i in range(23): tap(s(81,1.0+i*.107),-28,420,1)
pencil(81,0,.8,-13,3); add('rub',s(82,.0),s(82,1.3),-20,off=.3); A('tape',83,-.1,89,-.1,-17,off=2)
for i in range(5): tap(s(89,.0+i*.14),-19,300+40*i)
add('rub',s(90,0),s(90,1.4),-20,off=.2); pencil(91,.8,2.9,-15,4); pencil(92,.8,2.9,-15,2); pencil(92,3.2,4.0,-13,5); A('tape',93,-.1,97,-.2,-19,off=0); A('tape',97,-.2,106,-.2,-18,off=3)
A('rain',106,-.2,107,-.1,-13,off=2); A('watch',107,-.1,108,-.1,-18); A('birds',108,-.1,110,1.1,-17,off=2); A('steps',108,-.1,109,-.1,-8,off=5,fi=.05); A('wind',109,-.1,110,1.1,-18,off=3); A('classr',110,1.1,110,2.6,-16,off=1); A('rain',110,2.6,111,-.2,-13,off=5); A('tape',111,-.2,112,-.1,-18,off=1)
for i in range(14): tap(s(112,.05+i*.13),-27,300)
pencil(112,-.1,.5,-14,4); A('steam',112,2.8,114,-.1,-24,off=1); add('rub',s(114,.1),s(114,1.4),-21,off=.5); A('tape',114,-.1,117,-.2,-19,off=1)
A('wind',117,-.2,122,-.1,-18,off=7,fi=.6); pant(120,0,121,0,-22); pant(122,-.1,123,-.1,-18); A('heat',123,-.1,124,-.3,-18,off=1); A('palm',124,-.3,125,1.2,-18,off=3,fi=.6); A('birds',125,1.3,128,-.2,-16,off=5,fi=.7); add('pour',s(125,1.5),s(128,-.2),-26,off=4,fi=.7)
A('wind',128,-.3,134,-.1,-18,off=2,fi=.6); pant(130,0,131,-.1,-22); add('pour',s(131,.3),s(131,3.2),-25,off=1); add('thud',s(134,.9),s(134,1.7),-17,fi=.01); A('wind',134,-.1,135,-.1,-20,off=8); A('under',135,-.1,137,-.1,-25,off=1); A('wind',137,-.1,142,-.3,-19,off=3)
A('watch',142,-.3,144,-.1,-19); A('under',144,-.1,146,-.1,-19,off=2); drops(144,.1,146,0); A('wind',146,-.1,147,0,-18,off=5); pant(146,.1,147,-.1,-23); A('under',147,-.1,148,-.1,-18,off=1); add('pour',s(147,0),s(147,2.0),-20,off=2); A('watch',148,-.1,150,-.1,-19); A('steam',150,-.1,151,-.3,-16,off=2)
A('library',151,-.3,151,3.9,-17,off=1); A('steam',151,3.9,152,-.1,-17,off=3); add('paperwind',s(152,.2),s(152,1.6),-19,off=2); A('wind',153,-.1,154,-.2,-17,off=4,fi=.6); A('under',154,-.2,155,0,-20,off=3); A('tape',155,-.1,159,-.2,-15,off=1); pencil(159,-.2,.4,-12,2); pencil(159,.4,1.2,-14,5); A('tape',160,-.1,161,-.2,-15,off=2)
add('paperwind',s(161,0),s(161,1.4),-19,off=1); A('library',161,-.1,164,-.2,-18,off=6)
for i,d in enumerate((.95,1.08,1.17,1.33,1.42,1.60,1.86,2.05)): tap(s(162,d),-19-i*.6,900+70*(i%4))
A('library',164,-.2,166,-.1,-15,off=5); A('watch',166,-.1,167,-.1,-13); A('steam',167,-.1,167,1.8,-16,off=1); A('wind',167,1.7,168,-.2,-18,off=2); A('wind',168,-.3,170,-.1,-19,off=5); A('classr',170,-.1,171,-.1,-14,off=3); A('watch',171,-.1,172,-.1,-14); A('rain',172,-.1,173,-.1,-12,off=2); A('street',172,-.1,173,-.1,-17,off=3); A('wind',173,-.1,174,-.2,-19,off=1)
A('watch',174,-.2,175,-.1,-16); add('vib',s(175,-.05),s(175,.5),-18,off=.1,fi=.03); A('rain',175,.4,176,-.1,-20,off=1); A('classr',176,-.1,177,-.2,-15,off=6); A('street',177,-.2,178,-.1,-13,off=3); A('birds',177,-.1,178,0,-20,off=4); A('wind',178,-.1,179,-.1,-19,off=2); pencil(179,-.1,.9,-12,2)
A('wind',180,-.1,183,-.1,-18,off=6); A('steps',180,0,181,-.1,-19,off=2); A('classr',183,-.1,184,-.1,-15,off=1); add('thud',s(184,.05),s(184,.7),-20,fi=.01); A('watch',185,-.1,187,-.1,-18); add('vib',s(187,-.05),s(187,.5),-18,off=.1,fi=.03); A('classr',188,-.1,189,-.1,-16,off=4)
A('birds',189,-.2,191,-.1,-14,off=3,fi=.6); add('pour',s(189,.8),s(189,2.8),-22,off=4); add('pour',s(189,2.8),s(190,2.0),-26,off=6); A('wind',191,-.2,195,-.2,-18,off=5,fi=.8); A('steps',191,0,193,-.1,-20,off=2)
pencil(195,0,.6,-13,2); pencil(195,.6,1.5,-12,4); pencil(196,-.1,.9,-12,6); pencil(197,.1,1.9,-12,3); A('wind',198,-.2,199,-.1,-18,off=4); add('pour',s(198,.1),s(199,-.3),-25,off=3); add('wind',s(199,-.3),T,-18,off=4,fi=.8,fo=2.0)
# ---- a very quiet air tone under everything: no dead silence between phrases ----
w=src('wind'); F=np.fft.rfft(w,axis=0); fr=np.fft.rfftfreq(len(w),1/SR)[:,None]; w=np.fft.irfft(F/np.sqrt(1+(fr/420)**4)*(fr>60),len(w),axis=0).astype(np.float32); k=SR//4; e=smooth((w**2).mean(1),k)**.5; _r['air']=w/np.maximum(e,np.percentile(e,20))[:,None]*10**((V-23)/20); add('air',0,T,-23,off=1,fi=.4,fo=1.5)
def hbed(n): x=src(n)[int(3*SR):int(26*SR)]; k=int(1.5*SR); e=smooth((x**2).mean(1),k)**.5; return x/np.maximum(e,np.percentile(e,15))[:,None]
HB={n:hbed(n) for n in ('hum','hum2','hum3','hum4')}
def hum_(n,t0,t1,db=0,fi=1.8,fo=1.8):
    b0=HB[n]; N_=int((t1-t0)*SR); x=b0[:N_]; k=int(2.5*SR); u=np.linspace(0,np.pi/2,k)[:,None]
    while len(x)<N_: x=np.concatenate([x[:-k],x[-k:]*np.cos(u)+b0[:k]*np.sin(u),b0[k:]])[:N_]
    x=x*10**((V-10+db)/20); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None]**2; x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None]**2; p=int(t0*SR); m=min(len(x),N-p); hm[p:p+m]+=x[:m].astype(np.float32)
for n,a,b,db in (('hum',.2,s(9,-.1),0),('hum2',s(18,-.2),s(29,.6),-.5),('hum4',s(35,-.9),s(47,.6),0),('hum3',s(47,-.9),s(60,-.1),-.5),('hum2',s(70,-.2),s(83,.9),0),('hum4',s(83,-.9),s(97,.9),0),('hum',s(97,-.9),s(111,.9),-.5),('hum3',s(111,-.9),s(124,-.4),0),('hum2',s(142,-.3),s(154,.9),0),('hum4',s(154,-.9),s(168,.9),-.5),('hum3',s(168,-.9),s(180,.9),.5),('hum2',s(180,-.9),s(191,.6),0),('hum3',s(198,-.1),T,1)): hum_(n,a,b,db)
e=np.sqrt(np.maximum(smooth(v**2,4800),0)); act=smooth(smooth((e>10**(-42/20)).astype(np.float32),12000),12000)[:,None]; fx*=1-.28*act; hm*=1-.25*act; out=v[:,None].repeat(2,1)+fx+hm
for n,x in (('voice',v),('fx',fx),('hum',hm)): print(n,round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1),'peak',round(20*np.log10(np.abs(x).max()+1e-9),1))
for a,b in ((s(9),s(18,-.2)),(s(60),s(70,-.3)),(s(124),s(142,-.4)),(s(191,.7),s(198,-.2))): print('humming under the hadith',np.abs(hm[int(a*SR):int(b*SR)]).max())
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',f'build/mix_{L}.wav'],input=out.astype(np.float32).tobytes(),check=True)
