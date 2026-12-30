"""usage: SND=dir mix.py NAME   build/voice_NAME.wav (voice.py lay) -> build/mix_NAME.wav
Voice first; natural sounds under it; the finger taps follow the counting words of the language; the wordless humming is silent while the hadiths are told."""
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
def A(name,k0,d0,k1,d1,db,**k): add(name,s(k0,d0),s(k1,d1) if str(k1)<'201' or len(str(k1))<3 else T,db,**k)
# ---- a finger on the table, made here: a short dull knock ----
LG='en' if L.endswith('en') else 'ru'; TP=json.load(open(f'config/taps_{LG}.json'))
def tap(t,db,f0=190,soft=0):
    n=int(.18*SR); u=np.arange(n)/SR; r=np.random.default_rng(int(t*1000)); x=np.sin(2*np.pi*f0*u)*np.exp(-u*44)+.5*np.sin(2*np.pi*f0*2.7*u)*np.exp(-u*78)+(0 if soft else .35)*r.normal(0,1,n)*np.exp(-u*260); x=(x/np.abs(x).max()*10**(db/20)).astype(np.float32)[:,None]; p=int(t*SR); m=min(n,N-p); fx[p:p+m]+=x[:m]
F0=dict(zip((1,2,3,4),(176,196,216,240)))
for k in TP:
    for c,t in zip((4,1,3,2,4)*9,TP[k]): tap(t,-17 if k in('s039','s040','s058') else -20,F0[c])
for c in (1,2,3,4): tap(s(34+c,.32),-24,F0[c])
def mindtaps(k,d,step,gap,k1,d1,db):          # the same knocks far away: the brain repeats them
    t=s(k,d); j=0
    while t+5*step<s(k1,d1):
        for i,c in enumerate((4,1,3,2,4)): tap(t+i*step,db,F0[c]*2,1)
        t+=5*step+gap
mindtaps(46,.85,.30,.5,47,-.2,-27); mindtaps(53,.7,.36,.5,54,-.1,-26); mindtaps(55,-.12,.07,.12,56,-.2,-30); mindtaps(60,.35,.30,.5,61,-.2,-28); mindtaps(170,.0,.34,.5,171,-.1,-29); mindtaps(185,2.7,.26,.5,186,-.3,-29)
# ---- places ----
A('palm',1,-1,2,0,-14,fi=.6); A('birds',1,-1,2,0,-19,off=2,fi=.6); A('classr',2,-.2,4,-.1,-12,off=2); A('palm',4,-.2,7,-.1,-15,off=6); A('library',7,-.2,7,2.6,-12,off=2); add('pencil',s(7,2.7),s(7,4.6),-11,off=2,fi=.03,fo=.1); A('watch',8,-.2,9,-.2,-17,off=0)
A('palm',9,-.4,23,-.3,-17,fi=.8); A('birds',9,-.2,10,0,-20,off=5); A('steps',9,0,10,-.2,-19,off=1); add('pencil',s(11,.3),s(11,.95),-13,off=4,fi=.03,fo=.08); A('steps',12,.1,13,-.2,-18,off=3); A('birds',14,0,17,-.3,-20,off=9); add('pour',s(22,2.0),s(23,-.3),-27,off=3)
A('classr',23,-.2,24,-.1,-17,off=8); add('pencil',s(23,0),s(23,2.2),-15,off=6,fi=.1); A('palm',24,-.1,25,-.2,-18,off=2); A('classr',25,-.2,27,-.1,-12,off=5); A('watch',27,-.1,30,-.1,-14,off=0); add('pencil',s(28,.1),s(29,-.1),-14,off=2,fi=.05); add('paperwind',s(30,-.1),s(32,-.1),-16,off=1); add('thud',s(31,.5),s(31,1.4),-15,fi=.01); A('classr',32,-.1,33,-.1,-17,off=1); A('watch',32,-.1,33,0,-12,off=1)
TK=E_['s041b']+.10
for i in range(5): tap(TK+i,-19,1250); tap(TK+i+.5,-25,900)
tap(TK+5,-14,620)      # five seconds of ticking; the next five are silent
A('under',46,-.2,47,0,-18,off=1); A('tape',48,-.2,49,0,-16,off=1)
for i in range(5): add('pencil',s(47,-.2+i*.2),s(47,-.02+i*.2),-12,off=1+i,fi=.02,fo=.05)
add('pencil',s(49,.2),s(49,.6),-10,off=2,fi=.03); add('pencil',s(49,1.6),s(49,2.05),-10,off=5,fi=.03)
for i in range(10): tap(s(50,-.05+i*.12),-26,320)
A('tape',51,-.1,53,-.1,-15,off=2); A('under',53,-.2,54,0,-17,off=3); A('under',55,-.1,56,0,-15,off=5)
for i in range(25): tap(s(56,1.4+i*.075),-27,420)
add('pencil',s(57,2.3),s(57,3.3),-10,off=4,fi=.03); A('steam',61,-.2,63,-.2,-15,off=1); A('birds',61,0,63,-.1,-18,off=6); A('library',64,-.1,65,-.2,-12,off=4); A('classr',65,-.2,66,-.1,-12,off=1); add('pencil',s(66,0),s(66,1.0),-11,off=3,fi=.03); A('watch',67,-.1,69,-.2,-12,off=0); A('classr',69,-.2,70,0,-17,off=4); add('pencil',s(69,.1),s(70,-.1),-13,off=1); A('wind',71,-.1,72,-.1,-18,off=3)
for i in range(4): add('pencil',s(72,-.05+i*.26),s(72,.2+i*.26),-10,off=1+i,fi=.02,fo=.05)
add('pencil',s(73,.9),s(73,2.2),-12,off=3,fi=.03); add('pencil',s(74,.4),s(74,1.5),-12,off=5,fi=.03); A('watch',75,-.1,76,0,-13,off=1); add('pencil',s(77,.9),s(77,1.5),-11,off=2,fi=.03); add('pencil',s(78,-.2),s(78,1.0),-12,off=4,fi=.03); add('pencil',s(79,.0),s(79,.35),-7,off=3,fi=.02,fo=.05); A('library',80,-.1,80,1.7,-13,off=6); add('paperwind',s(80,1.6),s(81,-.2),-13,off=2); add('whoosh',s(81,1.5),s(81,3.0),-16,off=.6)
A('watch',82,-.2,83,-.2,-13,off=0); A('library',82,-.2,83,-.2,-18,off=1); A('steps',83,-.1,84,-.1,-11,off=2); A('street',83,-.2,84,-.1,-17,off=3); A('tape',84,-.1,85,-.1,-13,off=3); A('watch',85,-.1,87,-.1,-13,off=1); A('tape',87,-.1,87,1.7,-14,off=1); add('pencil',s(87,1.8),s(87,3.8),-13,off=2,fi=.03); add('pencil',s(88,.1),s(88,1.7),-12,off=4,fi=.03); add('pencil',s(89,.9),s(89,1.5),-10,off=6,fi=.03)
def keys(k0,d0,k1,d1,db):
    t=s(k0,d0); r=np.random.default_rng(int(str(k0).rstrip('abc')))
    while t<s(k1,d1): tap(t,db+r.uniform(-3,2),r.uniform(520,760)); t+=r.uniform(.09,.24)
keys(84,0,85,-.2,-29); keys(87,0,87,1.6,-29); keys(90,0,'90a',-.2,-29); A('steps','90a',-.1,'90b',-.1,-13,off=4); add('pencil',s('90b',0),s('90b',2.1),-12,off=3,fi=.03); add('pencil',s('90c',.5),s('90c',1.1),-9,off=5,fi=.03); keys(93,0,94,-.2,-32)
A('tape',90,-.1,'90a',-.1,-14,off=2); A('library',91,-.2,93,-.1,-11,off=2); add('thud',s(91,.8),s(91,1.4),-24,fi=.01); A('tape',93,-.1,94,-.1,-15,off=4); A('watch',94,-.1,95,-.2,-13,off=0); A('steam',95,-.2,97,-.1,-18,off=3); A('watch',95,-.2,97,-.1,-18,off=2)
for i in range(12): tap(s(97,-.1+i*.11),-27,360)
A('wind',98,-.2,99,0,-14,off=5); A('steps',98,.3,98,2.0,-16,off=4); add('pencil',s(99,0),s(99,.8),-11,off=2,fi=.03); add('pencil',s(99,1.4),s(99,2.3),-11,off=5,fi=.03); A('watch',100,-.2,102,-.1,-18,off=1); A('steps',102,-.1,103,-.1,-13,off=6); A('classr',103,-.1,104,0,-13,off=2)
A('palm',107,-.3,108,-.1,-18,fi=.8); A('under',108,-.2,109,-.1,-24,off=2); 
for i in range(4): tap(s(108,.35+i*1.05),-25,620+40*i,1)
tap(s(110,.2),-24,660,1); A('birds',108,-.2,109,-.1,-19,off=4); A('wind',109,-.2,110,-.1,-16,off=2); A('steps',109,.1,110,-.1,-18,off=2); A('birds',111,-.1,113,-.1,-16,off=1)
A('birds',114,-.3,117,-.1,-16,off=7); A('soil',116,0,117,-.2,-15,off=1); add('gush',s(117,-.1),s(117,1.6),-9,off=.2,fi=.03,fo=.6); A('pour',117,.5,118,-.2,-12,off=2,fi=.4); add('pour',s(118,0),s(118,2.0),-26,off=5); A('birds',118,-.1,120,-.2,-15,off=3); A('soil',119,0,119,1.8,-19,off=2); A('pour',120,-.2,121,.1,-13,off=6); A('pour',121,-.1,122,-.2,-8,off=1,fi=.2,fo=1.2); add('paperwind',s(121,0),s(122,-.3),-13,off=2)
A('wind',122,-.3,123,.2,-17,off=6); A('steps',122,.1,123,-.1,-19,off=2); A('heat',123,-.1,124,2.1,-22,off=1) if 1 else None; A('wind',124,1.8,126,-.1,-13,off=9); A('steps',124,1.9,126,-.1,-14,off=5); A('steps',126,1.35,128,-.2,-12,off=1); A('wind',126,1.35,128,-.2,-18,off=3); A('street',127,-.2,129,-.2,-22,off=4); A('palm',127,-.2,130,-.1,-16,off=3); A('palm',129,-.2,134,-.3,-19,off=8); A('heat',134,-.2,139,-.2,-22,off=2)
A('watch',139,-.2,141,-.1,-14,off=0); add('rub',s(140,.1),s(140,1.6),-17,off=.5) ; add('paperwind',s(140,1.7),s(140,2.8),-18,off=1); A('library',141,-.2,142,-.1,-13,off=3); A('watch',142,-.1,144,-.1,-16,off=2); add('paperwind',s(142,0),s(142,1.2),-17,off=3); add('thud',s(143,.2),s(143,1.0),-14,fi=.01)
A('palm',144,-.2,148,-.2,-17,off=1); A('birds',147,2.3,148,-.1,-18,off=8); 
for i in range(10): tap(s(146,.55+i*.12),-28,300)
for i in range(6): tap(s(148,2.25+i*.32),-26,260+30*i)
A('palm',149,-.2,155,1.1,-18,off=4); A('birds',150,-.1,153,-.1,-19,off=2); A('tape',155,1.1,155,2.4,-16,off=1); add('pencil',s(156,0),s(157,-.2),-12,off=3); A('steam',157,-.2,158,-.1,-16,off=2); A('birds',157,-.2,158,-.1,-19,off=5)
A('watch',158,-.1,159,-.1,-12,off=0); add('whoosh',s(160,.5),s(160,1.9),-17,off=.6); 
for i in range(6): tap(s(160,1.15+i*.13),-24,240+25*i)
A('birds',161,-.2,165,-.1,-17,off=4); add('pencil',s(162,1.5),s(162,2.4),-12,off=2,fi=.03); add('pencil',s(162,2.9),s(162,3.4),-12,off=4,fi=.03); add('pencil',s(162,3.9),s(162,4.7),-12,off=6,fi=.03); add('pencil',s(165,0),s(165,1.0),-11,off=3,fi=.03); A('birds',166,-.1,167,-.1,-17,off=9)
A('steam',167,-.2,168,-.1,-17,off=1); add('thud',s(168,.3),s(168,1.0),-15,fi=.01); A('watch',169,-.1,170,-.1,-17,off=0); A('under',170,-.2,171,-.1,-19,off=4); add('thud',s(171,1.0),s(171,1.7),-17,fi=.01); A('wind',172,-.1,173,-.1,-17,off=4); A('watch',173,-.1,174,-.1,-13,off=0); add('pencil',s(173,.1),s(174,-.2),-15,off=5); A('steps',174,2.6,175,-.2,-10,off=3,fi=.05); A('birds',174,2.4,175,2.1,-15,off=1)
add('paperwind',s(175,-.2),s(175,2.0),-18,off=2); A('classr',175,2.0,177,-.1,-12,off=2); A('classr',177,-.1,178,-.2,-17,off=8); A('wind',178,-.3,181,-.2,-18,off=2,fi=.8); A('steps',178,0,178,3.6,-19,off=1); A('palm',178,-.2,185,-.2,-18,off=5); A('tape',182,-.1,183,-.1,-18,off=1); A('tape',185,-.1,185,2.5,-15,off=2); A('under',185,2.3,186,-.2,-18,off=2)
A('palm',186,-.3,193,-.1,-15,off=2,fi=.8); A('birds',186,-.3,189,0,-17,off=6); A('birds',190,0,193,-.2,-20,off=1); A('rain',193,-.2,196,-.1,-24,off=3); A('watch',193,-.2,196,-.1,-17,off=0)
add('vib',s(195,1.36),s(195,1.9),-22,off=.1,fi=.03); A('birds',196,-.1,197,0,-17,off=4); A('watch',197,-.1,198,-.1,-11,off=1); add('thud',s(198,1.6),s(198,2.3),-15,fi=.01); A('watch',199,-.1,200,.2,-17,off=0); A('wind',200,.1,201,0,-18,off=4,fi=.8,fo=2.0) if 0 else add('wind',s(200,.1),T,-18,off=4,fi=.8,fo=2.0)
# ---- a very quiet air tone under everything: no dead silence between phrases ----
w=src('wind'); F=np.fft.rfft(w,axis=0); fr=np.fft.rfftfreq(len(w),1/SR)[:,None]; w=np.fft.irfft(F/np.sqrt(1+(fr/420)**4)*(fr>60),len(w),axis=0).astype(np.float32); k=SR//4; e=smooth((w**2).mean(1),k)**.5; _r['air']=w/np.maximum(e,np.percentile(e,20))[:,None]*10**((V-23)/20); add('air',0,T,-23,off=1,fi=.4,fo=1.5)
def hbed(n): x=src(n)[int(3*SR):int(26*SR)]; k=int(1.5*SR); e=smooth((x**2).mean(1),k)**.5; return x/np.maximum(e,np.percentile(e,15))[:,None]
HB={n:hbed(n) for n in ('hum','hum2','hum3','hum4')}
def hum_(n,t0,t1,db=0,fi=1.8,fo=1.8):
    b0=HB[n]; N_=int((t1-t0)*SR); x=b0[:N_]; k=int(2.5*SR); u=np.linspace(0,np.pi/2,k)[:,None]
    while len(x)<N_: x=np.concatenate([x[:-k],x[-k:]*np.cos(u)+b0[:k]*np.sin(u),b0[k:]])[:N_]
    x=x*10**((V-10+db)/20); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None]**2; x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None]**2; p=int(t0*SR); m=min(len(x),N-p); hm[p:p+m]+=x[:m].astype(np.float32)
for n,a,b,db in (('hum',.2,s(9,-.3),0),('hum2',s(23,-.3),s(33,.6),0),('hum4',s(45,-.1),s(54,.6),-1),('hum3',s(53,-.9),s(65,.9),-.5),('hum',s(65,-.9),s(78,.9),0),('hum2',s(78,-.9),s(91,.9),-.5),('hum4',s(91,-.9),s(100,.9),0),('hum3',s(100,-.9),s(107,-.3),0),('hum4',s(110,-.1),s(122,-.1),.5),('hum',s(139,-.3),s(145,-.1),0),('hum2',s(148,-.1),s(155,-.1),-.5),('hum3',s(155,1.6),s(167,.9),0),('hum4',s(167,-.9),s(178,-.4),0),('hum2',s(181,-.1),s(186,.2),-.5),('hum',s(192,-.3),T,1)): hum_(n,a,b,db)
e=np.sqrt(np.maximum(smooth(v**2,4800),0)); act=smooth(smooth((e>10**(-42/20)).astype(np.float32),12000),12000)[:,None]; fx*=1-.28*act; hm*=1-.25*act; out=v[:,None].repeat(2,1)+fx+hm
for n,x in (('voice',v),('fx',fx),('hum',hm)): print(n,round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1),'peak',round(20*np.log10(np.abs(x).max()+1e-9),1))
for a,b in ((s(9),s(23,-.4)),(s(107),s(110,-.2)),(s(122),s(139,-.4)),(s(178),s(181,-.2))): print('humming under the hadith',np.abs(hm[int(a*SR):int(b*SR)]).max())
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',f'build/mix_{L}.wav'],input=out.astype(np.float32).tobytes(),check=True)
