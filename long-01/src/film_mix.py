"""usage: film_mix.py LANG -> build/film_LANG_hum.wav, build/film_LANG_nohum.wav : the whole film (chapters 1-9) as one continuous sound. Voice first; natural sounds under it; wordless humming (optional) is silent under the words about the Prophet and the hadith."""
import sys,os,subprocess as sp,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); os.chdir(H+'/..'); from ch23_times import S as P,T as T3; import json; Z=json.load(open('config/times_ch49.json')); Q,T=Z['S'],Z['T']; L=sys.argv[1]; SR=48000; N=int(round(T*SR)); D=os.environ.get('SND','snd')
def rd(f,ch=2): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).copy()
def lev(x): k=SR//10; e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,max(1,len(x)-k),k)]); return 20*np.log10(np.percentile(e,80)+1e-9)
def smooth(x,k):
    c=np.cumsum(np.r_[0,x.astype(np.float64)]); n=len(x); i=np.arange(n); a=np.clip(i-k//2,0,n); b=np.clip(i+k-k//2,0,n); return ((c[b]-c[a])/k).astype(np.float32)
V=-19; v=np.zeros(N,np.float32)
W=rd(f'build/film_voice_{L}.wav',1)[:,0] if os.path.exists(f'build/film_voice_{L}.wav') else None      # film_voice.py: one file for the whole film
JB=[min(N,int(t*SR)) for t in json.load(open(f'config/words_film_{L}.json'))['parts']] if W is not None else []      # its recordings: chapters 1-3, 4-5, 6-7, 8-9
def part(i): y=np.zeros_like(W); y[JB[i]:JB[i+1]]=W[JB[i]:JB[i+1]]; return y
for c in (range(4) if W is not None else ('ch1','ch23','ch49')):
    x=part(c) if W is not None else rd(f'build/{c}_voice_{L}.wav',1)[:,0]; k=SR//10; e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,len(x)-k,k)]); a=20*np.log10(np.percentile(e[e>10**(-45/20)],70)); print(c,'voice level',round(a,1)); x=x*10**((V+1.2-a)/20); m=min(N,len(x)); v[:m]+=x[:m]      # both chapters speak equally loud
fx=np.zeros((N,2),np.float32); hm=np.zeros((N,2),np.float32); _r={}
def add(bus,name,t0,t1,db,off=0,fi=.15,fo=.3):
    if name not in _r: _r[name]=rd(f'{D}/{name}.mp3')
    s=_r[name]; n=int((t1-t0)*SR); x=s[int(off*SR):][:n]
    while len(x)<n: k=int(min(.5,len(s)/SR/6)*SR); r=np.linspace(0,1,k)[:,None].astype(np.float32); y=s[int(.3*SR):]; x=np.concatenate([x[:-k],x[-k:]*(1-r)+y[:k]*r,y[k:]])[:n]
    x=x*10**((db-lev(x))/20); c=10**((db+9)/20); x=np.where(abs(x)>c*.6,np.sign(x)*(c*.6+c*.4*np.tanh((abs(x)-c*.6)/(c*.4))),x); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a)[:,None]**2; x[-b:]*=np.linspace(1,0,b)[:,None]**2; p=int(t0*SR); m=min(len(x),N-p); bus[p:p+m]+=x[:m]
# ---- chapter 1 (as approved) ----
for a,b in ((2.55,3.10),(3.14,3.72),(3.76,4.34),(4.38,4.95),(6.25,8.85)): add(fx,'pencil',a,b,V-9,off=2+a%3,fi=.03,fo=.07)
add(fx,'whoosh',8.7,12.6,V-10,off=.6,fi=.3,fo=1.2); add(fx,'wind',9.2,11.6,V-14,fi=.3,fo=.4); add(fx,'steps',13.65,15.95,V-13,off=5,fi=.1,fo=.25); add(fx,'rumble',15.6,19.9,V-9,off=2.6,fi=.8,fo=1.2)
add(fx,'sandfx',19.4,22.3,V-14,off=3,fi=.4,fo=.5); add(fx,'palm',19.8,35.6,V-19,fi=1.2,fo=.5); add(fx,'sandfx',27.2,28.7,V-13,off=5,fi=.1,fo=.2); add(fx,'watch',35.5,38.3,V-13,fi=.02,fo=.3)
# ---- the join: one wind goes from the end of chapter 1 into Medina ----
add(fx,'wind',38.1,P['heat']+.3,V-14,off=6,fi=.5,fo=1.0)
# ---- chapter 2 ----
add(fx,'heat',P['heat']-.6,P['shade']+.5,V-13,off=4,fi=.5,fo=.7); add(fx,'palm',P['shade']-.4,P['howlong'],V-15,off=3,fi=.6,fo=.8); add(fx,'wind',P['howlong']-.3,P['manage']+.2,V-17,off=2,fi=.4,fo=.4); add(fx,'soil',P['manage']-.1,P['lose']+.05,V-11,off=1,fi=.1,fo=.25)
add(fx,'sandfx',P['lose']-.1,P['speech']-.2,V-12,off=2,fi=.15,fo=.6); add(fx,'wind',P['lose'],P['speech']+.6,V-13,off=9,fi=.4,fo=.8); add(fx,'palm',P['speech']-.4,P['inner'],V-19,off=1,fi=.8,fo=.8)
add(fx,'sandfx',P['draw']+.6,P['square']+.1,V-13,off=4,fi=.2,fo=.2); q0,q1=P['square']-.05,P['even']+.45; d=(q1-q0)/4
for i in range(4): add(fx,'sandfx',q0+i*d,q0+(i+1)*d,V-12,off=1+i*1.3,fi=.05,fo=.09)
add(fx,'sandfx',P['line']+.35,P['edge']+1.0,V-13,off=2.5,fi=.1,fo=.12); add(fx,'sandfx',P['nostop']+.12,P['out']+1.9,V-11,off=5,fi=.08,fo=.6); add(fx,'whoosh',P['out']+.2,P['out']+2.6,V-13,off=.6,fi=.4,fo=1.0)
for i,k in enumerate(('one','two','three')): add(fx,'sandfx',P[k]-.1,P[k]+.32,V-9,off=1+i,fi=.03,fo=.2)
add(fx,'watch',P['pause']+3.7,P['inner']-.2,V-14,off=1,fi=.2,fo=.4)
# ---- chapter 3 ----
add(fx,'wind',P['human']-.3,P['term'],V-16,off=3,fi=.5,fo=.5); add(fx,'wind',P['term']-.2,P['form'],V-15,off=12,fi=.5,fo=.8); add(fx,'whoosh',P['road']-.1,P['frame']+.1,V-13,off=.6,fi=.3,fo=.3); add(fx,'rumble',P['frame']+.25,P['sides']+.6,V-7,off=3.4,fi=.05,fo=.8); add(fx,'wind',P['sides']-.2,P['near'],V-15,off=5,fi=.6,fo=.6); add(fx,'rumble',P['near']-.1,P['count']-.3,V-12,off=2.6,fi=.8,fo=.8)
add(fx,'pencil',P['eighty']+.32,P['eighty']+1.0,V-10,off=2,fi=.03,fo=.07); add(fx,'birds',P['good']-.3,P['times']+.1,V-13,off=3,fi=.4,fo=.5)
for a,b in ((P['times']+.05,P['times']+.35),(P['times']+.42,P['times']+.85),(P['result']+.25,P['result']+.6),(P['result']+.75,P['result']+1.75),(P['cell']+.15,P['cell']+1.25)): add(fx,'pencil',a,b,V-10,off=2+a%3,fi=.03,fo=.07)
add(fx,'whoosh',P['only']-.1,P['only']+2.2,V-13,off=.6,fi=.5,fo=.8); add(fx,'pencil',P['cell']+1.35,P['sheet']+1.0,V-14,off=4,fi=.4,fo=.5); add(fx,'pencil',P['thirty']+1.45,P['thirty']+3.4,V-9,off=5,fi=.08,fo=.15); add(fx,'rub',P['noerase']-.05,P['noerase']+2.7,V-9,off=.1,fi=.08,fo=.3); add(fx,'rumble',P['scary']-.4,P['wait']+.1,V-10,off=2.6,fi=.4,fo=.5)
add(fx,'birds',P['wait'],P['notfear']+.2,V-15,off=12,fi=.4,fo=.5); add(fx,'pencil',P['size']+1.45,P['size']+2.35,V-14,off=1,fi=.1,fo=.2); add(fx,'birds',P['arch']-.6,P['fog']-.1,V-13,off=8,fi=.7,fo=.6); add(fx,'pencil',P['begin']+.2,P['begin']+2.2,V-11,off=3,fi=.05,fo=.2); add(fx,'wind',P['fog']-.4,P['appear']+.5,V-12,off=9,fi=.5,fo=.8); add(fx,'birds',P['appear']+.1,T3+.3,V-12,off=1,fi=.9,fo=1.8); add(fx,'soil',P['metre'],P['metre']+2.0,V-13,off=2,fi=.1,fo=.6)
for i in range(4): add(fx,'pencil',P['form']+.2+i*.375,P['form']+.55+i*.375,V-15,off=1+i,fi=.03,fo=.06)
# ---- a very quiet air tone under everything: no dead silence between phrases ----
w=rd(f'{D}/wind.mp3'); F=np.fft.rfft(w,axis=0); fr=np.fft.rfftfreq(len(w),1/SR)[:,None]; w=np.fft.irfft(F/np.sqrt(1+(fr/420)**4)*(fr>60),len(w),axis=0).astype(np.float32); k=SR//4; e=smooth((w**2).mean(1),k)**.5; w=w/np.maximum(e,np.percentile(e,20))[:,None]*10**((V-23)/20); _r['air']=w; add(fx,'air',0,T,V-23,off=1,fi=.4,fo=1.5)
# ---- chapters 4-9 ----
q=lambda k,d=0: Q[k]+d
def A(name,k0,d0,k1,d1,db,**k): add(fx,name,q(k0,d0),q(k1,d1),V+db,**k)
for i in range(4): add(fx,'sandfx',q('a1',.70+i*.28),q('a1',1.05+i*.28),V-13,off=1+i,fi=.03,fo=.2)
A('rain','a2',-.3,'a3',0,-10,off=6,fi=.4,fo=.4); A('rumble','a2',.2,'a3',.1,-8,off=2.6,fi=.1,fo=.6); A('watch','a3',-.1,'a4',0,-18,off=1,fi=.2,fo=.2); A('rain','a5',-.2,'a6',0,-12,off=9,fi=.3,fo=.4); A('vib','a6',-.1,'a7',-.2,-8,off=.1,fi=.03,fo=.3)
A('palm','a7',-.3,'a9',0,-18,off=2,fi=.8,fo=.6); add(fx,'whoosh',q('a8',1.7),q('a8',2.6),V-12,off=1.0,fi=.1,fo=.4); add(fx,'thud',q('a8',3.36),q('a8',4.6),V-6,fi=.01,fo=.5)
add(fx,'pencil',q('a9',1.25),q('a9',1.6),V-9,off=2,fi=.02,fo=.06); A('sandfx','a10',.7,'a11',-.1,-14,off=2,fi=.1,fo=.3); A('rain','a11',-.2,'a12',0,-12,off=12,fi=.3,fo=.4); A('birds','a12',-.1,'a13',-.1,-20,off=10,fi=.3,fo=.4)
add(fx,'steam',q('a13',-.2),q('a13',2.9),V-10,off=1,fi=.3,fo=.3); add(fx,'watch',q('a13',2.8),q('a14',0),V-19,off=2,fi=.2,fo=.2)
for i in range(3): add(fx,'thud',q('a14',.14+i*.24),q('a14',.7+i*.24),V-10,fi=.01,fo=.3)
A('rain','a15',-.2,'a17',0,-9,off=3,fi=.4,fo=.7); A('palm','a17',-.3,'a24',0,-19,off=5,fi=.8,fo=.6); add(fx,'sandfx',q('a18',.1),q('a18',1.1),V-13,off=3,fi=.1,fo=.3)
for i in range(4): add(fx,'sandfx',q('a21',.52+i*.16),q('a21',.9+i*.16),V-11,off=1+i,fi=.02,fo=.15)
add(fx,'sandfx',q('a21',1.95),q('a21',3.5),V-12,off=5,fi=.1,fo=.4); add(fx,'sandfx',q('a23',0),q('a23',3.3),V-12,off=2,fi=.2,fo=.6); add(fx,'whoosh',q('a23',.8),q('a23',3.8),V-13,off=.6,fi=.5,fo=1.2)
A('rain','a24',-.3,'a25',.6,-13,off=2,fi=.4,fo=.9); A('birds','a25',-.2,'a26',-.1,-13,off=6,fi=.6,fo=.6); A('wind','a26',-.3,'a28',0,-15,off=5,fi=.6,fo=.6); A('rumble','a27',0,'a28',.2,-9,off=2.6,fi=.6,fo=.7); A('sandfx','a28',.1,'a29',-.2,-13,off=1,fi=.2,fo=.5); A('birds','a29',-.3,'a30',.1,-11,off=14,fi=.5,fo=.6); A('steps','a29',-.1,'a30',-.1,-13,off=5,fi=.1,fo=.3)
for i in range(12): add(fx,'sandfx',q('a31',-.12+i*.085),q('a31',.08+i*.085),V-13,off=1+i*.4,fi=.01,fo=.1)
add(fx,'rumble',q('a32',-.2),q('a32',2.4),V-10,off=2.6,fi=.4,fo=.8); add(fx,'whoosh',q('a33',-.1),q('b1',.6),V-9,off=.6,fi=.4,fo=1.0)
A('rumble','b1',-.2,'b3',0,-9,off=2.4,fi=.7,fo=.8); A('wind','b3',-.4,'b4',0,-14,off=7,fi=.5,fo=.5)
for i in range(4): add(fx,'pencil',q('b4',.05+i*.52),q('b4',.50+i*.52),V-10,off=2+i,fi=.03,fo=.07)
A('wind','b5',-.1,'b6',0,-19,off=1,fi=.3,fo=.3); add(fx,'birds',q('b6',1.3),q('b7',-.1),V-19,off=3,fi=.3,fo=.3); A('watch','b8',0,'b10',-.2,-17,off=0,fi=.3,fo=.5)
A('wind','b10',-.2,'b11',0,-11,off=9,fi=.5,fo=.6); A('sandfx','b10',-.1,'b11',0,-13,off=2,fi=.4,fo=.5); A('heat','b11',-.2,'b12',0,-20,off=8,fi=.5,fo=.5); A('palm','b12',-.2,'b13',0,-18,off=2,fi=.4,fo=.4)
A('brick','b13',-.1,'b14',-.1,-9,off=.1,fi=.1,fo=.4); A('birds','b14',-.2,'b15',.1,-12,off=2,fi=.4,fo=.5); A('soil','b14',.2,'b14',2.4,-14,off=1,fi=.2,fo=.5); A('wind','b15',-.2,'b16',0,-13,off=3,fi=.5,fo=.6); add(fx,'whoosh',q('b17',1.7),q('b17',3.3),V-13,off=.7,fi=.4,fo=.6)
A('palm','b18',-.3,'b19',0,-18,off=6,fi=.5,fo=.5); A('wind','b19',-.4,'b23',0,-16,off=2,fi=.6,fo=.6)
for d in (-.37,.56): add(fx,'whoosh',q('b20',d),q('b20',d+.75),V-13,off=1.1,fi=.1,fo=.3)
add(fx,'thud',q('b20',.20),q('b20',1.5),V-9,fi=.01,fo=.6); add(fx,'thud',q('b20',1.14),q('b20',2.0),V-13,fi=.01,fo=.4); A('rumble','b22',.2,'b23',-.1,-9,off=2.6,fi=.7,fo=.8)
A('steps','b23',-.2,'b25',-.05,-11,off=4,fi=.2,fo=.05); add(fx,'thud',q('b25',.18),q('b25',1.6),V-8,fi=.01,fo=.6); add(fx,'sandfx',q('b25',.15),q('b25',1.4),V-8,off=3,fi=.02,fo=.6)
A('wind','c1',-.5,'c2',.1,-13,off=11,fi=.6,fo=.6); A('library','c2',-.2,'c5',.1,-15,off=3,fi=.5,fo=.6); A('birds','c5',-.2,'c7',0,-20,off=5,fi=.4,fo=.4)
A('pencil','c7',.1,'c7',1.45,-9,off=4,fi=.05,fo=.1); A('pencil','c8',-.05,'c8',1.05,-8,off=2,fi=.05,fo=.1); A('watch','c9',-.2,'c10',0,-13,off=0,fi=.1,fo=.3); A('library','c10',-.1,'c11',0,-18,off=12,fi=.3,fo=.3); A('steam','c11',.0,'c12',-.1,-22,off=3,fi=.2,fo=.3); A('pencil','c12',.75,'c12',1.9,-10,off=3,fi=.03,fo=.08)
A('watch','c13',-.2,'c14',0,-16,off=2,fi=.2,fo=.3); A('pencil','c14',.2,'c14',1.9,-9,off=5,fi=.05,fo=.1); A('rumble','c14',1.4,'c15',-.2,-9,off=2.6,fi=.4,fo=.6); A('paperwind','c15',-.3,'c16',.1,-9,off=1,fi=.3,fo=.5); A('train','c16',-.2,'c17',.1,-8,off=1,fi=.2,fo=.4); A('train','c17',-.1,'c18',-.1,-13,off=5,fi=.3,fo=.6); A('birds','c17',-.1,'c18',-.1,-17,off=1,fi=.3,fo=.4)
A('pencil','c18',0,'c18',1.7,-9,off=2,fi=.03,fo=.1); A('sandfx','c19',0,'c20',1.3,-12,off=3,fi=.1,fo=.5); A('wind','c21',-.3,'c22',0,-13,off=8,fi=.5,fo=.4); A('watch','c22',-.1,'c24',-.2,-17,off=0,fi=.3,fo=.4); A('sandfx','c24',1.6,'c24',2.8,-16,off=1,fi=.2,fo=.4)
add(fx,'steam',q('c25',1.4),q('c25',2.8),V-14,off=2,fi=.1,fo=.4); add(fx,'vib',q('c25',2.85),q('c26',-.2),V-12,off=.1,fi=.03,fo=.4); A('pencil','c26',.45,'c26',1.45,-9,off=4,fi=.03,fo=.08)
for i in range(8): add(fx,'thud',q('c26',2.85+i*.13),q('c26',3.35+i*.13),V-13,fi=.01,fo=.25)
A('palm','c27',-.2,'c28',1.9,-17,off=3,fi=.4,fo=.4); A('library','c28',1.9,'c29',0,-17,off=8,fi=.2,fo=.3); A('watch','c29',-.1,'c30',0,-12,off=0,fi=.1,fo=.3); A('pencil','c30',.2,'c30',2.05,-9,off=1,fi=.05,fo=.1)
A('palm','d2',-.2,'d3',0,-17,off=4,fi=.4,fo=.5); A('library','d3',-.3,'d4',0,-15,off=1,fi=.4,fo=.4)
for i in range(3): add(fx,'pencil',q('d4',.05+i*.62),q('d4',.58+i*.62),V-9,off=2+i,fi=.03,fo=.06)
A('pencil','d5',0,'d5',1.75,-9,off=1,fi=.03,fo=.1); A('library','d6',-.2,'d7',0,-16,off=15,fi=.3,fo=.4); A('pencil','d8',0,'d8',2.4,-11,off=4,fi=.05,fo=.2); A('train','d10',-.2,'d11',0,-14,off=8,fi=.3,fo=.4); A('pencil','d11',.35,'d11',1.9,-8,off=3,fi=.03,fo=.1); A('watch','d13',-.1,'d14',0,-13,off=0,fi=.1,fo=.3); A('sandfx','d14',.3,'d15',.7,-17,off=2,fi=.3,fo=.4)
add(fx,'thud',q('d17',.92),q('d17',2.1),V-10,fi=.01,fo=.5); A('palm','d17',-.2,'d22',0,-19,off=2,fi=.6,fo=.6)
for i in range(3): add(fx,'sandfx',q('d18',.7+i*.77),q('d18',1.42+i*.77),V-12,off=1+i,fi=.05,fo=.08)
add(fx,'sandfx',q('d19',1.3),q('d19',1.8),V-11,off=4,fi=.03,fo=.1)
for d,l in ((.1,.4),(1.1,.6),(2.2,.7),(3.25,.3),(3.67,.3),(4.09,.3),(4.51,.35)): add(fx,'sandfx',q('d21',d),q('d21',d+l),V-12,off=1+d,fi=.03,fo=.15)
A('birds','d22',-.2,'d25',-.1,-17,off=9,fi=.5,fo=.7); A('wind','d25',-.4,'e1',-.2,-13,off=4,fi=.8,fo=1.2); A('sandfx','d26',.5,'e1',-.6,-17,off=1,fi=.8,fo=1.2)
A('birds','e1',-.6,'e2',0,-18,off=3,fi=.6,fo=.4); A('pencil','e3',0,'e3',2.2,-9,off=2,fi=.03,fo=.08); A('pencil','e4',.55,'e4',1.55,-9,off=5,fi=.03,fo=.08); A('pencil','e6',1.15,'e6',1.6,-8,off=3,fi=.02,fo=.06); A('rain','e7',-.15,'e8',-.1,-11,off=4,fi=.2,fo=.4); A('pencil','e8',.1,'e8',1.35,-9,off=6,fi=.03,fo=.08)
for i in range(3): add(fx,'pencil',q('e10',.35+i*1.15),q('e10',1.25+i*1.15),V-9,off=1+i,fi=.03,fo=.08)
A('watch','e13',-.2,'e14',-.1,-15,off=1,fi=.3,fo=.5); A('whoosh','e14',.3,'e14',1.9,-12,off=.7,fi=.3,fo=.6); A('pencil','e15',.15,'e15',.85,-7,off=2,fi=.02,fo=.06); A('pencil','e15',1.75,'e15',3.1,-9,off=4,fi=.03,fo=.08); A('pencil','e16',.65,'e16',1.7,-9,off=5,fi=.03,fo=.08); A('wind','e17',-.1,'e18',0,-13,off=2,fi=.2,fo=.3)
A('vib','f1',.6,'f2',-.1,-16,off=.1,fi=.05,fo=.3); A('watch','f2',-.1,'f3',0,-12,off=0,fi=.1,fo=.2); A('wind','f3',-.1,'f4',-.1,-11,off=6,fi=.2,fo=.5); A('wind','f5',-.1,'f6',.1,-18,off=3,fi=.3,fo=.4); A('whoosh','f6',1.2,'f6',2.9,-13,off=.7,fi=.4,fo=.6); A('watch','f8',-.1,'f9',0,-16,off=1,fi=.2,fo=.3); A('birds','f10',-.2,'f11',0,-13,off=11,fi=.3,fo=.5); A('steps','f10',-.1,'f11',0,-15,off=5,fi=.2,fo=.4)
A('palm','g1',-.6,'g2',0,-16,off=5,fi=.8,fo=.6); A('sandfx','g1',2.75,'g1',4.4,-13,off=2,fi=.1,fo=.3); A('wind','g2',-.3,'g4',.4,-13,off=1,fi=.6,fo=1.0); A('sandfx','g4',.1,'g4',1.3,-14,off=4,fi=.3,fo=.5); A('birds','g8',-.3,'g10',0,-15,off=5,fi=.5,fo=.6)
A('sandfx','g14',1.0,'g14',3.9,-13,off=2,fi=.4,fo=.6); A('birds','g15',-.3,'g16',0,-14,off=2,fi=.5,fo=.6); A('wind','g15',-.2,'g16',0,-15,off=8,fi=.4,fo=.5); A('shipcreak','g16',-.4,'g17',.1,-8,off=2,fi=.6,fo=.3); add(fx,'gush',q('g17',-.12),T,V-5,off=.5,fi=.05,fo=1.8); add(fx,'shipcreak',q('g17',0),T,V-10,off=8,fi=.1,fo=1.6)
# ---- humming: steady middle of each file, long soft joins; silent under the words about the Prophet and the hadith ----
def hbed(n):
    x=rd(f'{D}/{n}.mp3')[int(3*SR):int(26*SR)]; k=int(1.5*SR); e=smooth((x**2).mean(1),k)**.5; return x/np.maximum(e,np.percentile(e,15))[:,None]
HB={n:hbed(n) for n in ('hum','hum2','hum3','hum4')}
def hum_(n,t0,t1,db=0,fi=1.8,fo=1.8,off=0):
    s=HB[n]; N_=int((t1-t0)*SR); x=s[int(off*SR):][:N_]; k=int(2.5*SR); u=np.linspace(0,np.pi/2,k)[:,None]
    while len(x)<N_: x=np.concatenate([x[:-k],x[-k:]*np.cos(u)+s[:k]*np.sin(u),s[k:]])[:N_]
    x=x*10**((V-10+db)/20); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None]**2; x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None]**2; p=int(t0*SR); m=min(len(x),N-p); hm[p:p+m]+=x[:m].astype(np.float32)
for n,t0,t1,db in (('hum',0,22.3,0),('hum',31.0,P['speech']+.2,0),('hum2',P['pause']-.8,P['hadith']+.2,0),('hum',P['form']-.3,P['count']+.9,0),('hum2',P['count']-.9,P['noerase']+.6,-.5),('hum3',P['noerase']-1.0,P['wait']+.8,0),('hum4',P['wait']-.8,q('a2',1.0),0),
('hum3',q('a2',-.8),q('a7',.2),0),('hum3',q('a9',-.3),q('a20',.9),0),('hum2',q('a20',-.9),q('a26',.9),0),('hum3',q('a26',-.9),q('a29',.7),.5),('hum4',q('a29',-1.1),q('b1',.6),0),('hum3',q('b1',-1.2),q('b3',.9),.5),('hum2',q('b3',-.9),q('b8',.9),0),('hum3',q('b8',-.9),q('b10',-.05),0),
('hum4',q('b13',-.5),q('b16',.9),0),('hum3',q('b16',-.9),q('b18',.0),0),('hum3',q('b23',-.3),q('c2',.9),.5),('hum2',q('c2',-.9),q('c13',.9),-1),('hum3',q('c13',-.9),q('c16',.9),0),('hum',q('c16',-.9),q('c27',0),-1),('hum2',q('c29',-.3),q('d2',.2),-.5),
('hum4',q('d3',-.4),q('d12',.9),-1),('hum2',q('d12',-.9),q('d22',.9),-1),('hum4',q('d22',-.9),q('d26',1.4),0),('hum2',q('e1',-.8),q('e13',.9),-.5),('hum3',q('e13',-.9),q('e14',1.0),0),('hum4',q('e14',-.8),q('f1',.9),0),('hum3',q('f1',-.9),q('f4',.9),0),('hum2',q('f4',-.9),q('f7',.9),0),('hum3',q('f7',-.9),q('g1',-.1),.5),
('hum2',q('g4',-.6),q('g8',.9),0),('hum4',q('g8',-.9),q('g16',.6),.5),('hum3',q('g16',-.9),T,.5)): hum_(n,t0,t1,db)
e=np.sqrt(np.maximum(smooth(v**2,4800),0)); act=smooth(smooth((e>10**(-42/20)).astype(np.float32),12000),12000)[:,None]; fx*=1-.28*act; hm*=1-.25*act; v2=v[:,None].repeat(2,1)
for n,x in (('hum',v2+fx+hm),('nohum',v2+fx)):   # the author chose the version with humming
    sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',f'build/film_{L}_{n}.wav'],input=x.astype(np.float32).tobytes(),check=True)
