"""usage: SND=dir mix.py SHORT [NAME...]   -> build/mix_SHORT_NAME.wav for every voice: voice first, natural sounds under it, wordless humming; no humming under the words about the Prophet and the hadith."""
import sys,os,json,subprocess as sp,numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); N=sys.argv[1]; Z=json.load(open('config/times.json'))[N]; S,T=Z['S'],Z['T']; SR=48000; n_=int(round(T*SR)); D=os.environ['SND']; V=-19
def rd(f,ch=2): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).copy()
def lev(x): k=SR//10; e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,max(1,len(x)-k),k)]); return 20*np.log10(np.percentile(e,80)+1e-9)
def smooth(x,k): c=np.cumsum(np.r_[0,x.astype(np.float64)]); i=np.arange(len(x)); return ((c[np.clip(i+k-k//2,0,len(x))]-c[np.clip(i-k//2,0,len(x))])/k).astype(np.float32)
fx=np.zeros((n_,2),np.float32); hm=np.zeros((n_,2),np.float32); R={}
def at(p): return p if isinstance(p,(int,float)) else S[p[0]]+p[1]
def add(name,p0,p1,db,off=0,fi=.1,fo=.3):
    t0,t1=max(0,at(p0)),min(T,at(p1)); R.setdefault(name,rd(f'{D}/{name}.mp3')) if name not in R else 0; s=R[name]; n=int((t1-t0)*SR); x=s[int(off*SR):][:n]
    while len(x)<n: k=int(min(.5,len(s)/SR/6)*SR); r=np.linspace(0,1,k)[:,None].astype(np.float32); y=s[int(.3*SR):]; x=np.concatenate([x[:-k],x[-k:]*(1-r)+y[:k]*r,y[k:]])[:n]
    x=x*10**((V+db-lev(x))/20); c=10**((V+db+9)/20); x=np.where(abs(x)>c*.6,np.sign(x)*(c*.6+c*.4*np.tanh((abs(x)-c*.6)/(c*.4))),x); a,b=min(int(fi*SR),len(x)//2),min(int(fo*SR),len(x)//2); x[:a]*=np.linspace(0,1,a)[:,None]**2; x[-b:]*=np.linspace(1,0,b)[:,None]**2; q=int(t0*SR); m=min(len(x),n_-q); fx[q:q+m]+=x[:m]
def strokes(name,p,n,step,db,ln=.3,off=1): [add(name,at(p)+i*step,at(p)+i*step+ln,db,off=off+i*.7,fi=.02,fo=.07) for i in range(n)]
def hbed(n): x=rd(f'{D}/{n}.mp3')[int(3*SR):int(26*SR)]; k=int(1.5*SR); e=smooth((x**2).mean(1),k)**.5; return x/np.maximum(e,np.percentile(e,15))[:,None]
def hum(n,p0,p1,db=0,fi=1.2,fo=1.2):
    t0,t1=max(0,at(p0)),min(T,at(p1)); s=hbed(n); m=int((t1-t0)*SR); x=s[:m]; x=x*10**((V-10+db)/20); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None]**2; x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None]**2; q=int(t0*SR); m=min(len(x),n_-q); hm[q:q+m]+=x[:m].astype(np.float32)
# ---- single axe blows cut out of the recording; far = heard through the deck ----
c=rd(f'{D}/chop.mp3'); e=smooth(c.mean(1)**2,480)**.5; th=np.percentile(e,99)*.33; on=[]; i=0
while i<len(e):
    if e[i]>th: on.append(max(0,i-600)); i+=int(.45*SR)
    else: i+=48
BL=[c[p:min(q,p+int(.85*SR))].copy() for p,q in zip(on,on[1:]+[len(c)])]; BL=[x/np.abs(x).max()*np.r_[np.ones(len(x)-2400),np.linspace(1,0,2400)].astype(np.float32)[:,None] for x in BL if len(x)>4800]
def lowp(x,f): F=np.fft.rfft(x,axis=0); fr=np.fft.rfftfreq(len(x),1/SR)[:,None]; return np.fft.irfft(F/np.sqrt(1+(fr/f)**6),len(x),axis=0).astype(np.float32)
FA=[lowp(np.pad(x,((0,SR//2),(0,0))),620) for x in BL]; FA=[x+np.roll(x,int(.043*SR),0)*.4+np.roll(x,int(.097*SR),0)*.22 for x in FA]; FA=[x/np.abs(x).max() for x in FA]; _k=[0]
def blow(t,db,far=False): t=at(t); x=(FA if far else BL)[_k[0]%len(BL)]*10**(db/20); _k[0]+=1; p=int(t*SR); m=min(len(x),n_-p); fx[p:p+m]+=x[:m]
def knock(t0,t1,db,st=1.30):
    t=at(t0)
    while t<at(t1): blow(t,db,True); t+=st
if N=='1':
    add('seaw',0,('own',0),-9,off=3,fi=.05); add('shipcreak',0,('lots',-.1),-14,off=3); blow(('own',.55),-11); blow(('own',1.45),-15); add('seaw',('lots',-.2),('water',-.1),-13,off=8); add('shipcreak',('water',-.2),('hole',0),-14,off=6); add('steps',('water',-.1),('water',2.2),-12,off=2); add('seaw',('water',2.1),('hole',-.1),-13,off=12); add('steps',('water',2.2),('hole',-.2),-13,off=5)
    add('shipcreak',('hole',-.2),('litres',0),-15,off=1); blow(('hole',1.60),-11); add('pencil',('litres',0),('litres',.5),-8,off=2,fi=.03,fo=.06); add('pencil',('litres',1.4),('litres',2.4),-10,off=4,fi=.03); add('pour',('litres',2.8),('silent',-.1),-7,off=1,fi=.05); add('wind',('silent',-.2),('silent',1.6),-13,off=8,fi=.3); add('seaw',('silent',1.4),('stop',-.1),-8,off=6); add('rumble',('silent',1.5),('stop',0),-8,off=2.6,fi=.1,fo=.5)
    add('shipcreak',('stop',-.2),('stop',1.1),-14,off=4); add('seaw',('stop',1.0),('knock',-.1),-11,off=2); add('seaw',('knock',-.2),T,-14,off=9,fo=.8); knock(('knock',.1),T-.7,-17)
    hum('hum',0,('lots',.1),.5,.3,1.0); hum('hum3',('litres',-.3),('silent',.2),0,.9,.9); hum('hum4',('knock',-.3),T,.5,1.0,1.2)
if N=='2':
    add('shipcreak',0,('drown',0),-13,off=6,fi=.05); add('pour',0,('drown',0),-22,off=3); add('seaw',('drown',-.2),('five',-.1),-8,off=6); add('rumble',('drown',-.1),('five',0),-8,off=2.6,fi=.1,fo=.5); add('pencil',('five',-.2),('five',.4),-8,off=2,fi=.03,fo=.06); add('pencil',('five',.45),('five',.9),-9,off=5,fi=.03); add('pencil',('depth',-.1),('depth',.95),-9,off=4,fi=.03)
    add('pour',('root',-.2),('root',.8),-9,off=2); add('pencil',('root',1.05),('root',2.75),-7,off=3,fi=.03); add('pour',('six',-.15),('area',-.1),-7,off=5,fi=.05); add('pencil',('area',0),('area',1.0),-9,off=6,fi=.03); [add('steam',at(('seven',.05+i*.15)),at(('seven',.3+i*.15)),-16,off=1+i,fi=.02,fo=.08) for i in range(7)]; add('pour',('seven',.1),('seven',1.6),-13,off=7); add('pour',('ton',.2),('ton',2.7),-11,off=1,fi=.2); add('watch',('ton',0),('talk',-.1),-11,off=0)
    add('seaw',('talk',-.2),('plug',0),-13,off=3); knock(('talk',.2),('plug',-.3),-20); add('shipcreak',('plug',-.2),('lie',0),-12,off=5); add('thud',('plug',0),('plug',.9),-9,fi=.01); [add('pencil',(k,.0),(k,.4),-9,off=2+i,fi=.03) for i,k in enumerate(('lie','debt','hurt'))]; add('pour',('lie',.4),('which',-.1),-17,off=4); add('pour',('which',-.2),('which',1.2),-8,off=6,fi=.1,fo=.15); add('thud',('which',1.15),('which',2.0),-11,fi=.01); add('shipcreak',('which',1.1),T,-14,off=2,fo=.8)
    hum('hum2',0,('root',.6),0,.4); hum('hum4',('root',-.6),('talk',.6),-1); hum('hum3',('talk',-.6),T,.5,1.2,1.2)
if N=='3':
    add('street',0,('one',0),-10,off=1,fi=.05); add('rumble',0,('cry',.3),-10,off=2.6,fi=.05,fo=.6); add('tape',('one',-.2),('one',3.05),-15,off=1); add('steps',('one',2.95),('one',4.25),-8,off=5,fi=.05); add('pencil',('one',4.4),('one',5.7),-10,off=4,fi=.03); add('tape',('many',-.2),('many',2.6),-16,off=3); add('pencil',('many',3.0),('many',3.9),-10,off=2,fi=.03); add('watch',('wait',-.1),('pick',-.1),-10,off=0)
    add('street',('pick',-.2),('crowd',.6),-12,off=6,fo=.9); add('vib',('call',-.05),('call',.7),-13,off=.1,fi=.03); add('whoosh',('crowd',.1),('crowd',1.8),-13,off=.6,fi=.3,fo=.6); add('birds',('kids',-.2),('whom',.2),-13,off=4,fi=.3); add('steam',('whom',-.2),T,-17,off=2,fo=.8)
    hum('hum3',0,('one',.6),0,.4); hum('hum4',('one',-.6),('pick',.6),-1); hum('hum2',('pick',-.6),T,.5,1.2,1.2)
w=rd(f'{D}/wind.mp3'); F=np.fft.rfft(w,axis=0); fr=np.fft.rfftfreq(len(w),1/SR)[:,None]; w=np.fft.irfft(F/np.sqrt(1+(fr/420)**4)*(fr>60),len(w),axis=0).astype(np.float32); e=smooth((w**2).mean(1),SR//4)**.5; R['air']=w/np.maximum(e,np.percentile(e,20))[:,None]*10**((V-23)/20); add('air',0,T,-23,off=1,fi=.2,fo=.8)
for v_ in (sys.argv[2:] or ('alex',)):
    x=rd(f'build/voice_{N}_{v_}.wav',1)[:n_,0]; k=SR//10; e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,len(x)-k,k)]); a=20*np.log10(np.percentile(e[e>10**(-45/20)],70)); v=np.zeros(n_,np.float32); v[:len(x)]=x*10**((V+1.2-a)/20); act=smooth(smooth((np.sqrt(np.maximum(smooth(v**2,4800),0))>10**(-42/20)).astype(np.float32),12000),12000)[:,None]; o=v[:,None]+fx*(1-.28*act)+hm*(1-.25*act)
    sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',f'build/mix_{N}_{v_}.wav'],input=o.astype(np.float32).tobytes(),check=True)
if N=='1': print('humming under the hadith',np.abs(hm[int((S['lots']+.15)*SR):int((S['litres']-.35)*SR)]).max(),np.abs(hm[int((S['silent']+.25)*SR):int((S['knock']-.35)*SR)]).max())
