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
# ---- a finger or a pencil on wood, made here: a short dull knock ----
def knock(t,db,f0=210):
    t=at(t); n=int(.16*SR); u=np.arange(n)/SR; r=np.random.default_rng(int(t*100)); x=np.sin(2*np.pi*f0*u)*np.exp(-u*46)+.5*np.sin(2*np.pi*f0*2.7*u)*np.exp(-u*80)+.35*r.normal(0,1,n)*np.exp(-u*260); x=(x/np.abs(x).max()*10**(db/20)).astype(np.float32)[:,None]; p=int(t*SR); m=min(n,n_-p); fx[p:p+m]+=x[:m]
if N=='1':
    add('palm',0,('thu',1.6),-13,off=2,fi=.05); add('birds',0,('thu',1.6),-19,off=4); add('pencil',('thu',1.55),('thu',2.4),-10,off=3,fi=.03); add('palm',('lazy',-.2),('lab',0),-14,off=6,fi=.3,fo=.6)
    add('library',('lab',-.2),('lab',1.5),-13,off=3); add('pencil',('lab',1.35),('gap',-.2),-10,off=5,fi=.03); [knock(('gap',.28*i),-24) for i in range(3)]; add('pencil',('gap',1.7),('gap',2.4),-9,off=2,fi=.03); add('pour',('drop',-.1),('pail',-.1),-27,off=3); add('birds',('drop',-.2),('pail',0),-15,off=7); add('gush',('pail',-.15),('pail',1.4),-7,off=.2,fi=.02,fo=.5); add('pour',('pail',.4),T,-9,off=4,fi=.3,fo=.8); add('paperwind',('you',-.2),T,-12,off=1,fi=.3,fo=.8)
    hum('hum',0,('thu',.6),.5,.3,1.0); hum('hum3',('lab',.1),('drop',.4),-1,1.0,1.0); hum('hum4',('drop',-.6),T,.5,1.0,1.2)
if N=='2':
    add('pencil',0,('many',1.7),-8,off=4,fi=.03); add('watch',('out',-.1),('hund',-.1),-12,off=0); add('library',('hund',-.2),('cmp',0),-12,off=5); add('pencil',('cmp',.75),('cmp',1.45),-8,off=2,fi=.03); [knock(('cmp',1.75+.28*i),-22) for i in range(3)]; add('pencil',('win',.05),('win',.5),-6,off=3,fi=.03); add('pencil',('same',.8),('same',2.5),-9,off=6,fi=.03); add('pencil',('hour',0),('hour',.6),-10,off=1,fi=.03); [knock(('hour',2.3+.12*i),-23) for i in range(6)]
    add('palm',('mas',-.2),('cut',0),-13,off=3,fi=.3); add('birds',('mas',-.2),('cut',0),-18,off=9,fi=.3); add('rumble',('cut',-.2),('cut',1.7),-14,off=2.6,fi=.3); [knock(('cut',2.35+.09*i),-20) for i in range(6)]
    hum('hum2',0,('cmp',.5),0,.4); hum('hum4',('cmp',-.6),('mas',.5),-1); hum('hum3',('mas',-.6),T,.5,1.2,1.2)
if N=='3':
    add('watch',0,('do',-.1),-11,off=0,fi=.05); add('pencil',0,('twenty',-.2),-15,off=2); add('birds',('do',-.2),('ten',0),-14,off=2); add('watch',('ten',-.1),('five',-.2),-8,off=1); [knock(('timer',.12+.11*i),-19,1150) for i in range(6)]; add('steps',('five',-.1),('five',2.0),-9,off=2,fi=.05); add('thud',('five',.9),('five',1.6),-13,fi=.01); add('pour',('five',2.05),('five',2.6),-19,off=2); add('birds',('five',2.0),('again',0),-12,off=6,fi=.2); add('watch',('again',-.1),('tom',-.2),-9,off=2)
    add('birds',('tom',-.2),('lying',-.1),-17,off=10,fi=.4); add('thud',('stop',.35),('stop',1.0),-15,fi=.01); add('watch',('lying',-.1),('back',-.1),-13,off=0); add('steps',('back',-.1),('you',-.2),-9,off=5,fi=.05); add('steam',('you',-.2),T,-17,off=2,fo=.8)
    hum('hum4',0,('ten',.6),0,.4); hum('hum2',('ten',-.6),('tom',.6),-1); hum('hum3',('tom',-.6),T,.5,1.2,1.2)
w=rd(f'{D}/wind.mp3'); F=np.fft.rfft(w,axis=0); fr=np.fft.rfftfreq(len(w),1/SR)[:,None]; w=np.fft.irfft(F/np.sqrt(1+(fr/420)**4)*(fr>60),len(w),axis=0).astype(np.float32); e=smooth((w**2).mean(1),SR//4)**.5; R['air']=w/np.maximum(e,np.percentile(e,20))[:,None]*10**((V-23)/20); add('air',0,T,-23,off=1,fi=.2,fo=.8)
for v_ in (sys.argv[2:] or ('alex',)):
    x=rd(f'build/voice_{N}_{v_}.wav',1)[:n_,0]; k=SR//10; e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,len(x)-k,k)]); a=20*np.log10(np.percentile(e[e>10**(-45/20)],70)); v=np.zeros(n_,np.float32); v[:len(x)]=x*10**((V+1.2-a)/20); act=smooth(smooth((np.sqrt(np.maximum(smooth(v**2,4800),0))>10**(-42/20)).astype(np.float32),12000),12000)[:,None]; o=v[:,None]+fx*(1-.28*act)+hm*(1-.25*act)
    sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',f'build/mix_{N}_{v_}.wav'],input=o.astype(np.float32).tobytes(),check=True)
if N=='1': print('humming under the hadith',np.abs(hm[int((S['thu']+.75)*SR):int(S['lab']*SR)]).max())
