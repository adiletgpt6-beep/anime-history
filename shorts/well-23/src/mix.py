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
def drops(p0,p1,db=-22,step=.7):
    t=at(p0); r=np.random.default_rng(int(at(p0)*10)+3)
    while t<at(p1): knock(t,db+r.uniform(-4,1),r.uniform(560,820)); t+=step*r.uniform(.6,1.5)
if N=='1':
    add('wind',0,('thirst',0),-15,off=2,fi=.05); add('soil',('back',.2),('back',1.4),-13,off=1); add('heat',('thirst',-.1),('thirst',1.7),-17,off=1); add('steps',('thirst',0),('thirst',1.7),-13,off=3); add('pour',('thirst',1.7),('dog',-.2),-18,off=3); drops(('thirst',1.8),('dog',-.2)); add('wind',('dog',-.2),('fill',-.2),-16,off=6)
    add('under',('fill',-.2),('drink',-.2),-14,off=1); add('pour',('fill',0),('teeth',-.1),-14,off=2); drops(('teeth',0),('drink',-.2)); add('wind',('drink',-.2),('ask',0),-16,off=4); add('pour',('drink',0),('forgive',0),-20,off=5); add('palm',('ask',-.3),('every',0),-16,off=3); add('birds',('every',0),('once',-.1),-13,off=5); add('pencil',('once',-.1),('once',1.6),-9,off=3,fi=.03); add('pencil',('second',-.1),('second',1.6),-8,off=6,fi=.03); add('rain',('you',-.2),T,-20,off=3,fi=.4,fo=.8)
    hum('hum',0,('forgive',-.1),.5,.3,1.0); hum('hum3',('you',-.5),T,1,.8,1.2)
if N=='2':
    add('tape',0,('learn',0),-14,off=1,fi=.05); add('rub',('open',0),('open',1.6),-18,off=.3); add('rub',('free',.2),('free',1.6),-20,off=.5); strokes('pencil',('learn',-.05),7,.17,-9,.15,2); add('tape',('learn',1.6),('know',0),-14,off=2); add('rub',('learn',1.7),('learn',3.0),-18,off=.2); add('rub',('both',1.8),('both',3.4),-18,off=.4); add('watch',('know',-.1),('you',-.1),-15,off=0); add('rain',('you',-.2),T,-9,off=2,fi=.3,fo=.8)
    hum('hum4',0,('learn',.5),0,.4); hum('hum2',('learn',-.7),T,.3,1.0,1.2)
if N=='3':
    add('watch',0,('help',-.1),-12,off=0,fi=.05); add('thud',.35,1.0,-15,fi=.01); add('rain',('help',-.2),('second',-.1),-9,off=2,fi=.2); add('wind',('second',-.2),('first',0),-15,off=3); add('soil',('second',.3),('second',2.0),-14,off=1); add('pour',('first',0),('feat',-.1),-18,off=3); drops(('first',0),('feat',0)); add('wind',('feat',-.1),('world',-.1),-17,off=6); add('rain',('world',-.2),('bowl',-.1),-12,off=5); add('street',('world',-.2),('bowl',-.1),-16,off=2)
    add('birds',('bowl',-.2),('lift',-.1),-12,off=3); add('pour',('bowl',0),('lift',0),-22,off=5); add('rain',('lift',-.2),('msg',-.1),-11,off=1); add('vib',('msg',0),('msg',.55),-15,off=.1,fi=.02); add('watch',('msg',.4),('shoe',-.1),-16,off=1); add('wind',('shoe',-.2),('hand',0),-16,off=5); add('birds',('hand',-.2),('you',0),-13,off=8); add('pour',('hand',.2),('you',0),-20,off=2); add('rain',('you',-.2),T,-19,off=4,fi=.4,fo=.8)
    hum('hum2',0,('second',.6),0,.4); hum('hum4',('second',-.6),T,.3,1.2,1.2)
if N=='4':
    add('under',0,('top',0),-12,off=1,fi=.4); drops(.3,('top',-.2),-20,.8); add('soil',('hang',.2),('hang',1.6),-17,off=2); add('wind',('top',-.2),('drunk',0),-14,off=3); add('pour',('drunk',0),('free',0),-18,off=3); add('wind',('free',-.1),('did',0),-14,off=6); add('soil',('back',.2),('back',1.5),-14,off=1); add('steam',('did',-.1),('told',0),-13,off=2); [knock(('told',.15+.11*i),-20,230+14*i) for i in range(14)]; add('under',('we',-.3),T,-12,off=3,fi=.4,fo=.8); drops(('we',.2),T-.6)
    hum('hum3',0,('top',.5),0,.8); hum('hum',('top',-.6),T,.5,1.0,1.2)
w=rd(f'{D}/wind.mp3'); F=np.fft.rfft(w,axis=0); fr=np.fft.rfftfreq(len(w),1/SR)[:,None]; w=np.fft.irfft(F/np.sqrt(1+(fr/420)**4)*(fr>60),len(w),axis=0).astype(np.float32); e=smooth((w**2).mean(1),SR//4)**.5; R['air']=w/np.maximum(e,np.percentile(e,20))[:,None]*10**((V-23)/20); add('air',0,T,-23,off=1,fi=.2,fo=.8)
for v_ in (sys.argv[2:] or ('alex',)):
    x=rd(f'build/voice_{N}_{v_}.wav',1)[:n_,0]; k=SR//10; e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,len(x)-k,k)]); a=20*np.log10(np.percentile(e[e>10**(-45/20)],70)); v=np.zeros(n_,np.float32); v[:len(x)]=x*10**((V+1.2-a)/20); act=smooth(smooth((np.sqrt(np.maximum(smooth(v**2,4800),0))>10**(-42/20)).astype(np.float32),12000),12000)[:,None]; o=v[:,None]+fx*(1-.28*act)+hm*(1-.25*act)
    sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',f'build/mix_{N}_{v_}.wav'],input=o.astype(np.float32).tobytes(),check=True)
if N=='1': print('humming under the hadith',np.abs(hm[int(S['forgive']*SR):int((S['you']-.5)*SR)]).max())
