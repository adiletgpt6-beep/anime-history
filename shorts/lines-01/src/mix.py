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
if N=='1':
    add('wind',0,('one',-.1),-12,off=3,fi=.05,fo=.4); add('steps',.1,('one',-.3),-13,off=5); add('whoosh',0,1.6,-10,off=.8,fi=.02,fo=.5)
    strokes('pencil',('one',-.12),4,.24,-8,.22); add('pencil',('one',1.12),('one',2.2),-8,off=4,fi=.03,fo=.1); add('sandfx',('cent',0),('cent',1.0),-10,off=2,fo=.5); add('wind',('cent',.2),('span',.3),-15,off=8,fi=.6,fo=.6); add('palm',('cent',.6),('line',0),-19,off=2,fi=.6,fo=.6)
    add('sandfx',('cent',3.4),('cent',4.3),-14,off=5,fo=.4); add('sandfx',('span',0),('span',1.2),-13,off=3,fo=.3); add('wind',('round',-.1),('line',.1),-15,off=12,fi=.4,fo=.4); add('sandfx',('line',0),('line',.95),-12,off=1); add('watch',('line',1.1),('ticks',0),-15,off=1)
    strokes('sandfx',('ticks',.05),4,.30,-9,.28); add('rain',('ticks',1.2),('hit',0),-9,off=6,fi=.15); add('rumble',('ticks',1.2),('hit',.3),-7,off=2.6,fi=.05,fo=.6); add('whoosh',('hit',.25),('hit',1.0),-10,off=1.0,fi=.05); add('whoosh',('hit',1.0),('hit',1.6),-12,off=1.1,fi=.05); add('thud',('hit',1.57),('hit',2.6),-4,fi=.01,fo=.5)
    add('sandfx',('look',.1),('edge',0),-12,off=4,fo=.3); add('wind',('look',0),('hope',0),-14,off=5,fi=.4,fo=.4); add('whoosh',('edge',-.05),('edge',1.2),-10,off=.7,fi=.05,fo=.5); add('wind',('hope',-.2),('later',0),-15,off=1,fi=.4,fo=.5); add('whoosh',('longer',.0),('later',.1),-14,off=.6,fi=.5,fo=.6)
    add('watch',('later',-.1),('later',.95),-14,off=0); add('birds',('later',.8),('move',0),-13,off=2,fi=.2); add('steps',('later',.9),('move',0),-14,off=5); add('whoosh',('move',.2),('move',1.6),-13,off=.6,fi=.3,fo=.3); add('thud',('move',1.52),('move',2.2),-12,fi=.01); add('birds',('today',-.1),T,-14,off=8,fi=.3,fo=.8)
    hum('hum',0,('cent',.3),0,.3,.9); hum('hum3',('line',-.1),('hit',.0),0,.8,.9); hum('hum4',('look',-.2),('later',.6),.5); hum('hum2',('later',-.6),T,.5,1.2,1.2)
if N=='2':
    add('train',0,('even',.1),-5,off=1,fi=.02,fo=.5); add('steps',.1,('even',0),-10,off=5,fi=.03); add('birds',('even',-.1),('even',1.5),-14,off=2,fi=.2); add('rain',('even',1.4),('stud',0),-9,off=6,fi=.15,fo=.4); add('rumble',('even',1.4),('stud',.2),-7,off=2.6,fi=.05,fo=.7)
    add('library',('stud',-.1),('n34',0),-14,off=3,fi=.3,fo=.4); add('pencil',('n34',.05),('n34',1.4),-9,off=4,fi=.05); add('pencil',('n34',1.45),('n34',1.8),-9,off=2,fi=.03); add('thud',('bad',-.1),('bad',.8),-8,fi=.01); add('paperwind',('bad',0),('n49',0),-11,off=1,fi=.1); add('pencil',('n49',.05),('n49',1.0),-9,off=3,fi=.03)
    add('pencil',('n55',.35),('n55',1.0),-8,off=5,fi=.03); add('thud',('n55',1.0),('n55',2.0),-4,fi=.01,fo=.5); add('rumble',('n55',.9),('worse',.6),-9,off=2.6,fi=.05,fo=.7); add('watch',('worse',0),('fall',0),-14,off=0,fi=.2); add('library',('fall',-.1),('forget',0),-15,off=12,fi=.3); add('pencil',('forget',.0),('forget',1.05),-9,off=2,fi=.03)
    [add('thud',at(('forget',1.47+i*.27)),at(('forget',2.0+i*.27)),-8,fi=.01,fo=.3) for i in range(5)]; [add('whoosh',at(('forget',1.25+i*.27)),at(('forget',1.55+i*.27)),-15,off=1.1,fi=.03,fo=.1) for i in range(5)]; add('pencil',('half',.75),('half',1.55),-8,off=6,fi=.03); add('pencil',('half',1.6),('half',2.0),-9,off=1,fi=.03); add('birds',('what',-.1),T,-16,off=11,fi=.4,fo=.8); add('sandfx',('what',1.9),('what',2.6),-17,off=2)
    hum('hum2',0,('stud',.6),-.5,.4); hum('hum4',('stud',-.6),('n55',.1),-1,1.2,.7); hum('hum3',('worse',-.2),('forget',.6),0); hum('hum',('forget',-.6),T,-.5,1.2,1.2)
if N=='3':
    add('whoosh',0,1.6,-10,off=.7,fi=.02,fo=.5); add('pencil',('many',0),('eighty',-.1),-7,off=4,fi=.05,fo=.15); add('birds',('eighty',-.1),('eighty',1.8),-13,off=3,fi=.2); strokes('pencil',('eighty',1.62),2,.42,-9,.34); add('pencil',('eighty',2.5),('eighty',2.68),-9,off=2,fi=.02,fo=.05); add('pencil',('eighty',2.78),('eighty',3.55),-9,off=5,fi=.03)
    add('whoosh',('page',-.1),('page',1.7),-13,off=.6,fi=.2,fo=.5); strokes('pencil',('sq',.02),4,.27,-8,.24); add('pencil',('write',.1),('write',1.5),-8,off=2,fi=.03); add('vib',('write',1.9),('date',-.1),-12,off=.1,fi=.03); add('pencil',('date',.12),('date',1.0),-8,off=6,fi=.03); add('wind',('not',-.1),('not',1.5),-10,off=9,fi=.3,fo=.4); add('pencil',('not',1.6),('not',2.45),-8,off=3,fi=.03)
    add('steam',('tea',-.1),('week',.4),-11,off=1,fi=.3); add('birds',('tea',0),('week',0),-17,off=5,fi=.3); [add('watch',at(('week',i*.178)),at(('week',.16+i*.178)),-9,off=i*.5,fi=.01,fo=.04) for i in range(7)]; add('steam',('week',1.2),('still',.1),-14,off=3,fi=.2); add('watch',('still',0),('again',.2),-15,off=0)
    strokes('steps',('again',.32),7,.23,-8,.2,off=5); add('whoosh',('again',.6),('again',2.0),-13,off=.6,fi=.3,fo=.5); add('wind',('again',1.4),T,-14,off=5,fi=.4,fo=.9)
    hum('hum2',0,('eighty',.5),0,.4); hum('hum4',('eighty',-.7),('write',.3),0); hum('hum3',('write',-.9),('tea',.4),0); hum('hum',('tea',-.8),T,.5,1.2,1.2)
w=rd(f'{D}/wind.mp3'); F=np.fft.rfft(w,axis=0); fr=np.fft.rfftfreq(len(w),1/SR)[:,None]; w=np.fft.irfft(F/np.sqrt(1+(fr/420)**4)*(fr>60),len(w),axis=0).astype(np.float32); e=smooth((w**2).mean(1),SR//4)**.5; R['air']=w/np.maximum(e,np.percentile(e,20))[:,None]*10**((V-23)/20); add('air',0,T,-23,off=1,fi=.2,fo=.8)
for v_ in (sys.argv[2:] or ('serg','alex','en')):
    x=rd(f'build/voice_{N}_{v_}.wav',1)[:n_,0]; k=SR//10; e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,len(x)-k,k)]); a=20*np.log10(np.percentile(e[e>10**(-45/20)],70)); v=np.zeros(n_,np.float32); v[:len(x)]=x*10**((V+1.2-a)/20); act=smooth(smooth((np.sqrt(np.maximum(smooth(v**2,4800),0))>10**(-42/20)).astype(np.float32),12000),12000)[:,None]; o=v[:,None]+fx*(1-.28*act)+hm*(1-.25*act)
    sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',f'build/mix_{N}_{v_}.wav'],input=o.astype(np.float32).tobytes(),check=True)
q=lambda t0,t1:20*np.log10(np.sqrt((hm[int(t0*SR):int(t1*SR)]**2).mean())+1e-9)
if N=='1': print('humming level under the hadith',round(q(S['cent']+.4,S['line']-.15),1),round(q(S['hit']+.05,S['look']-.3),1))
