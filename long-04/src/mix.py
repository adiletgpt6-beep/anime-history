"""usage: SND=dir mix.py NAME   build/voice_NAME.wav (voice.py lay) -> build/mix_NAME.wav
Voice first; natural sounds under it; the axe is heard under the words from the first minute until "the knocking stops"; the wordless humming is silent while the hadith is told (17.9-65.6, 195.3-254.4)."""
import sys,os,json,subprocess as sp,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H+'/..'); Z=json.load(open('config/times.json')); S,E_,T=Z['S'],Z['E'],Z['T']; L=sys.argv[1]; SR=48000; N=int(round(T*SR)); D=os.environ.get('SND','snd'); s=lambda k,d=0:S['s%03d'%k]+d; V=-19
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
def A(name,k0,d0,k1,d1,db,**k): add(name,s(k0,d0),s(k1,d1) if k1<192 else T,db,**k)
# ---- the knocking: single blows cut out of the recording; far = heard through the deck ----
c=src('chop').mean(1); e=smooth(c**2,480)**.5; on=[]; i=0; th=np.percentile(e,99)*.33
while i<len(e):
    if e[i]>th: on.append(max(0,i-600)); i+=int(.45*SR)
    else: i+=48
BL=[]
for p,q in zip(on,on[1:]+[len(c)]): x=src('chop')[p:min(q,p+int(.85*SR))].copy(); x[-2400:]*=np.linspace(1,0,min(2400,len(x)))[:,None] if len(x)>=2400 else 1; BL.append(x/np.abs(x).max())
print('blows in the recording',len(BL))
def lowp(x,f): F=np.fft.rfft(x,axis=0); fr=np.fft.rfftfreq(len(x),1/SR)[:,None]; return np.fft.irfft(F/np.sqrt(1+(fr/f)**6),len(x),axis=0).astype(np.float32)
FA=[lowp(np.pad(x,((0,SR//2),(0,0))),620) for x in BL]; FA=[(x+np.roll(x,int(.043*SR),0)*.4+np.roll(x,int(.097*SR),0)*.22) for x in FA]; FA=[x/np.abs(x).max() for x in FA]; _k=[0]
def blow(t,db,far=False): x=(FA if far else BL)[_k[0]%len(BL)]*10**(db/20); _k[0]+=1; p=int(t*SR); m=min(len(x),N-p); fx[p:p+m]+=x[:m]
def knock(k0,d0,k1,d1,db,far=True,st=1.32):
    t=s(k0,d0)
    while t<s(k1,d1): blow(t,db,far); t+=st+.07*np.sin(t*3)
def axe(a,b,off=2,end=70,hit=16,db=-13): r=min(1,(end-off)/24/(b-a+.45)); blow(a-.12+(hit-off)/24/r-.02,db)
knock(4,1.2,6,-.3,-25); axe(s(6,-.12),s(7,-.2)); blow(s(6,2.6),-17); knock(7,.4,9,-.5,-22)
axe(s(44,-.25),s(45,-.2),end=62,hit=42,db=-12); blow(s(44,.55),-15); knock(45,.3,48,-.2,-27); knock(65,.3,67,-.6,-21); axe(s(68,1.6),s(68,3.3)); axe(s(77,-.15),s(78,-.2)); knock(78,.2,79,-.1,-23); blow(s(81,.6),-15); knock(88,.1,90,-.7,-22); knock(105,.2,108,-.6,-22); knock(166,.1,166,1.6,-22); axe(s(174,2.55),s(175,-.3)); axe(s(181,-.2),s(182,-.12)); blow(s(181,1.5),-17); knock(182,.2,186,.8,-20); axe(s(6,-.12)+999,0) if 0 else None
# ---- places ----
A('seaw',1,-1,5,.2,-11,fi=1.2,fo=.8); A('under',4,-.2,5,-.1,-13); A('shipcreak',5,-.3,9,-.2,-16,off=3); A('seaw',7,-.2,9,-.2,-17)
A('palm',9,-.4,12,0,-19,fi=.8); add('steam',s(10,3.0),s(10,3.0)+.01,-60) if 0 else None; A('sandfx',11,.7,11,2.4,-12,off=2)
A('seaw',12,-.2,17,-.1,-14); A('shipcreak',12,-.2,17,0,-19,off=5); A('steps',12,0,12,2.4,-15,off=4); add('pour',s(16,.1),s(17,-.2),-15,off=1); A('shipcreak',17,-.2,29,-.2,-15,off=1); A('steps',17,1.9,18,2.2,-14,off=2); A('seaw',17,3.4,18,-.2,-15); A('seaw',19,-.2,20,-.3,-14); A('under',21,-.1,22,-.1,-14); A('under',26,0,29,-.2,-13); A('seaw',28,-.1,29,-.1,-13)
A('birds',29,-.2,30,.2,-17,off=3); add('gush',s(30,.75),s(30,2.3),-12,off=.3,fi=.02,fo=.7); A('birds',30,2.3,31,-.4,-18,off=8); A('train',31,-.4,32,-.3,-17,off=2); A('street',31,2.6,34,-.2,-15)
A('shipcreak',34,-.2,35,0,-16,off=6); A('pour',34,0,35,-.1,-24)
for a,k0,k1 in ((35,.15,1.0),(37,.05,.6),(38,.5,1.6)): add('pencil',s(a,k0),s(a,k1),-9,off=2+a%3,fi=.03,fo=.08)
A('pour',39,-.2,39,4.5,-9,off=1,fi=.1); A('wind',39,4.35,40,-.1,-11,off=4,fi=.1); add('pour',s(40,1.1),s(40,3.8),-13,off=6); A('pour',41,-.2,42,-.05,-14,off=3); A('shipcreak',41,-.2,42,0,-14,off=8); A('watch',42,-.1,43,-.1,-14); A('seaw',43,-.1,44,-.2,-13); A('pour',45,-.2,46,-.1,-9,off=5,fi=.05); A('watch',46,-.1,48,.1,-13,off=1); add('pencil',s(48,.05),s(48,.35),-6,off=3,fi=.02,fo=.05)
add('pencil',s(49,.45),s(49,1.45),-9,off=2,fi=.03,fo=.08); add('pencil',s(49,1.95),s(49,3.05),-9,off=4,fi=.03,fo=.08)
for i in range(4): add('thud',s(50,1.95+i*.3),s(50,2.5+i*.3),-15,fi=.01,fo=.25)
A('pour',51,.5,52,-.1,-11,off=2); A('watch',52,-.1,53,-.2,-10,off=2); A('rumble',52,.2,53,-.2,-11,off=2.6); A('pour',53,-.2,54,0,-15,off=7); A('pour',55,-.15,56,-.3,-8,off=3,fi=.1)
A('wind',56,-.3,58,0,-15,off=6); A('seaw',56,-.3,58,0,-13,off=5); A('rumble',57,0,58,.5,-12,off=2.6); A('under',58,-.2,60,.2,-9); A('shipcreak',58,.6,59,-.2,-13,off=2)
for i in range(6): add('pencil',s(59,4.15+i*.17),s(59,4.36+i*.17),-11,off=1+i,fi=.02,fo=.05)
add('whoosh',s(60,.1),s(60,1.9),-14,off=.6); A('seaw',62,-.3,63,-.2,-11,off=9); A('rumble',62,-.2,63,-.3,-9,off=2.6,fo=1.2); A('shipcreak',62,2.5,63,-.3,-12,off=7)
A('pour',63,-.2,65,-.1,-10,off=4,fo=.8); A('seaw',65,-.1,67,-.2,-15); A('palm',67,-.3,68,0,-18,fi=.8); A('wind',68,-.3,68,1.7,-15,off=3); A('seaw',68,3.2,69,-.1,-9,off=3); A('rumble',68,3.3,69,0,-9,off=2.6,fo=.8); A('shipcreak',69,-.2,71,0,-15,off=4); A('seaw',69,2.5,71,-.1,-13,off=8); A('shipcreak',71,-.1,72,0,-16,off=1); A('seaw',72,-.1,73,0,-13,off=2)
A('palm',73,-.2,74,.2,-18); A('under',74,-.2,75,0,-14); A('seaw',75,-.2,77,0,-13,off=11); A('soil',76,.3,77,-.3,-19); A('wind',78,-.2,79,0,-14,off=8); A('pour',79,-.2,80,-.2,-9,off=2,fo=.8); A('seaw',79,.5,80,-.2,-11,off=6); A('palm',80,-.3,81,0,-18); A('shipcreak',81,-.2,88,0,-16,off=2); A('seaw',83,1.0,84,-.1,-15); A('steps',87,.2,88,-.4,-14,off=2); A('seaw',88,-.3,90,-.3,-14,off=4)
A('street',90,-.3,91,-.1,-19,off=2); A('tape',91,-.2,95,0,-17); A('rumble',93,-.2,95,-.2,-10,off=2.6,fi=.1); A('tape',95,-.25,97,-.1,-9,off=1,fi=.05); A('steps',97,2.7,98,-.1,-9,off=5,fi=.05); A('tape',97,-.1,97,2.8,-19); add('pencil',s(98,.05),s(98,.95),-10,off=4,fi=.03,fo=.1); A('tape',99,-.1,99,2.4,-18,off=3); add('pencil',s(99,2.6),s(99,3.7),-10,off=2,fi=.03,fo=.1); A('watch',100,-.2,101,.1,-11,off=0); A('tape',101,-.1,105,-.2,-17,off=2); A('watch',104,0,105,-.2,-13,off=2)
A('seaw',105,-.2,108,-.2,-14,off=1); A('shipcreak',105,-.2,108,-.2,-18,off=9); A('tape',108,-.2,110,-.2,-20,off=4); A('street',110,-.3,114,-.1,-10,off=1); A('steps',114,0,115,0,-12,off=3); A('seaw',114,-.2,119,-1.4,-13,off=7,fo=1.5); add('whoosh',s(117,1.7),s(117,3.6),-14,off=.6,fi=.5,fo=1)
A('under',117,2.0,121,-.2,-16,off=4,fi=1); add('whoosh',s(119,-.2),s(119,1.6),-13,off=.6,fi=.4,fo=.8); A('pencil',121,.2,121,2.3,-18,off=5); add('spray',s(121,2.6),s(121,4.9),-11,fi=.03); A('wind',121,4.5,122,-.2,-14,off=5); A('spray',122,-.2,123,0,-11,off=1.5,fi=.05); A('wind',123,-.1,125,0,-15,off=9); add('spray',s(123,.1),s(123,1.0),-18,off=.5); A('shipcreak',125,-.1,126,-.2,-17,off=3); A('wind',126,-.3,126,3.2,-9,off=2,fo=.8); A('under',126,2.9,128,0,-13,off=2); add('rumble',s(127,-.2),s(128,.1),-9,off=2.6,fi=.5,fo=.4); A('pour',128,-.1,129,-.2,-11,off=6,fi=.05)
A('library',129,-.3,131,-.1,-13,off=3); A('train',131,-.1,132,-.3,-20,off=6); A('birds',131,.2,132,-.2,-17,off=6); A('under',132,-.3,135,-.2,-17,off=1,fi=.8); add('whoosh',s(132,-.3),s(132,1.6),-15,off=.6,fi=.6,fo=.8); A('pour',135,-.3,136,-.1,-16,off=4,fo=1.0); A('shipcreak',135,-.2,138,-.2,-15,off=6); A('steps',136,0,137,-.1,-15,off=2)
A('rain',138,-.3,139,0,-19,off=6); A('birds',138,-.2,143,-.1,-16,off=1); A('classr',143,-.2,146,-.05,-11,off=1); A('shipcreak',146,-.1,147,0,-15,off=4); A('classr',147,-.1,150,-.1,-15,off=6); A('wind',150,-.2,151,-.2,-12,off=7); A('birds',150,0,151,-.2,-20,off=9); A('classr',151,-.2,154,-.3,-14,off=3)
A('steam',154,-.3,155,0,-20,off=2); A('watch',155,-.1,161,-.2,-16,off=0); A('rain',161,-.3,162,-.1,-12,off=9); A('rain',162,-.1,163,0,-17,off=3); add('pencil',s(163,.05),s(163,.6),-14,off=3); A('shipcreak',164,-.1,165,0,-15,off=2); A('pour',165,-.1,166,-.2,-10,off=1,fo=.7)
A('seaw',166,-.2,166,1.9,-14,off=5); A('wind',166,1.7,168,-.1,-15,off=4); A('shipcreak',168,-.2,170,-.1,-15,off=7); A('steps',169,0,170,0,-14,off=4); A('rain',170,-.1,171,-.1,-13,off=5); A('steps',170,.1,171,-.1,-11,off=6); A('birds',171,-.1,172,-.2,-14,off=4); A('shipcreak',172,-.2,175,-.2,-16,off=1); add('pour',s(173,.3),s(174,-.4),-22,off=3)
A('street',175,-.3,176,-.1,-12,off=5); A('watch',175,2.6,176,0,-14); A('tape',176,-.1,177,-.1,-15,off=1); A('street',177,-.1,179,-.2,-12,off=2); A('vib',177,2.75,178,-.2,-14,off=.1,fi=.03); A('seaw',179,-.3,185,-.1,-12,off=10,fi=.8); A('shipcreak',181,-.2,188,-.6,-17,off=5,fo=1.4); A('steps',184,1.2,186,.9,-12,off=3); A('seaw',188,-.6,192,0,-11,off=2,fi=1.4,fo=2.2); A('birds',188,0,192,0,-18,off=7,fi=1,fo=2)
# ---- a very quiet air tone under everything: no dead silence between phrases ----
w=src('wind'); F=np.fft.rfft(w,axis=0); fr=np.fft.rfftfreq(len(w),1/SR)[:,None]; w=np.fft.irfft(F/np.sqrt(1+(fr/420)**4)*(fr>60),len(w),axis=0).astype(np.float32); k=SR//4; e=smooth((w**2).mean(1),k)**.5; _r['air']=w/np.maximum(e,np.percentile(e,20))[:,None]*10**((V-23)/20); add('air',0,T,-23,off=1,fi=.4,fo=1.5)
def hbed(n): x=src(n)[int(3*SR):int(26*SR)]; k=int(1.5*SR); e=smooth((x**2).mean(1),k)**.5; return x/np.maximum(e,np.percentile(e,15))[:,None]
HB={n:hbed(n) for n in ('hum','hum2','hum3','hum4')}
def hum_(n,t0,t1,db=0,fi=1.8,fo=1.8):
    b0=HB[n]; N_=int((t1-t0)*SR); x=b0[:N_]; k=int(2.5*SR); u=np.linspace(0,np.pi/2,k)[:,None]
    while len(x)<N_: x=np.concatenate([x[:-k],x[-k:]*np.cos(u)+b0[:k]*np.sin(u),b0[k:]])[:N_]
    x=x*10**((V-10+db)/20); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None]**2; x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None]**2; p=int(t0*SR); m=min(len(x),N-p); hm[p:p+m]+=x[:m].astype(np.float32)
for n,a,b,db in (('hum',.2,s(9,-.3),0),('hum2',s(23,-.4),s(34,.9),0),('hum3',s(34,-.9),s(44,.9),-.5),('hum4',s(44,-.9),s(56,.9),0),('hum3',s(56,-.9),s(63,.9),.5),('hum',s(63,-.9),s(67,-.2),0),('hum2',s(85,-.2),s(90,.9),0),('hum3',s(90,-.9),s(100,.9),-.5),('hum4',s(100,-.9),s(108,.9),0),('hum2',s(108,-.9),s(117,.9),0),('hum',s(117,-.9),s(126,.9),0),('hum3',s(126,-.9),s(132,.9),.5),('hum4',s(132,-.9),s(143,.9),.5),('hum2',s(143,-.9),s(154,.9),-.5),('hum',s(154,-.9),s(166,.9),0),('hum4',s(166,-.9),s(172,.9),0),('hum2',s(172,-.9),s(181,.6),0),('hum4',s(188,-1.0),T,1)): hum_(n,a,b,db)
e=np.sqrt(np.maximum(smooth(v**2,4800),0)); act=smooth(smooth((e>10**(-42/20)).astype(np.float32),12000),12000)[:,None]; fx*=1-.28*act; hm*=1-.25*act; out=v[:,None].repeat(2,1)+fx+hm
for n,x in (('voice',v),('fx',fx),('hum',hm)): print(n,round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1),'peak',round(20*np.log10(np.abs(x).max()+1e-9),1))
for a,b in ((s(9),s(23,-.6)),(s(67),s(85,-.4))): print('humming under the hadith',np.abs(hm[int(a*SR):int(b*SR)]).max())
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',f'build/mix_{L}.wav'],input=out.astype(np.float32).tobytes(),check=True)
