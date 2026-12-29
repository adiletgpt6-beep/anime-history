"""usage: film_mix.py LANG -> build/film_LANG_hum.wav, build/film_LANG_nohum.wav : chapters 1-3 as one continuous sound. Voice first; natural sounds under it; wordless humming (optional) is silent under the words about the Prophet and the hadith."""
import sys,os,subprocess as sp,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); os.chdir(H+'/..'); from ch23_times import S as P,T; L=sys.argv[1]; SR=48000; N=int(round(T*SR)); D=os.environ.get('SND','snd')
def rd(f,ch=2): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).copy()
def lev(x): k=SR//10; e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,max(1,len(x)-k),k)]); return 20*np.log10(np.percentile(e,80)+1e-9)
def smooth(x,k):
    c=np.cumsum(np.r_[0,x.astype(np.float64)]); n=len(x); i=np.arange(n); a=np.clip(i-k//2,0,n); b=np.clip(i+k-k//2,0,n); return ((c[b]-c[a])/k).astype(np.float32)
V=-19; v=np.zeros(N,np.float32)
for c in ('ch1','ch23'):
    x=rd(f'build/{c}_voice_{L}.wav',1)[:,0]; k=SR//10; e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,len(x)-k,k)]); a=20*np.log10(np.percentile(e[e>10**(-45/20)],70)); print(c,'voice level',round(a,1)); x=x*10**((V+1.2-a)/20); m=min(N,len(x)); v[:m]+=x[:m]      # both chapters speak equally loud
fx=np.zeros((N,2),np.float32); hm=np.zeros((N,2),np.float32); _r={}
def add(bus,name,t0,t1,db,off=0,fi=.15,fo=.3):
    if name not in _r: _r[name]=rd(f'{D}/{name}.mp3')
    s=_r[name]; n=int((t1-t0)*SR); x=s[int(off*SR):][:n]
    while len(x)<n: k=int(min(.5,len(s)/SR/6)*SR); r=np.linspace(0,1,k)[:,None].astype(np.float32); y=s[int(.3*SR):]; x=np.concatenate([x[:-k],x[-k:]*(1-r)+y[:k]*r,y[k:]])[:n]
    x=x*10**((db-lev(x))/20); c=10**((db+9)/20); x=np.where(abs(x)>c*.6,np.sign(x)*(c*.6+c*.4*np.tanh((abs(x)-c*.6)/(c*.4))),x); a,b=int(fi*SR)   # knocks and clicks in effects are rounded off,int(fo*SR); x[:a]*=np.linspace(0,1,a)[:,None]**2; x[-b:]*=np.linspace(1,0,b)[:,None]**2; p=int(t0*SR); m=min(len(x),N-p); bus[p:p+m]+=x[:m]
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
add(fx,'birds',P['wait'],P['notfear']+.2,V-15,off=12,fi=.4,fo=.5); add(fx,'pencil',P['size']+1.45,P['size']+2.35,V-14,off=1,fi=.1,fo=.2); add(fx,'birds',P['arch']-.6,P['fog']-.1,V-13,off=8,fi=.7,fo=.6); add(fx,'pencil',P['begin']+.2,P['begin']+2.2,V-11,off=3,fi=.05,fo=.2); add(fx,'wind',P['fog']-.4,P['appear']+.5,V-12,off=9,fi=.5,fo=.8); add(fx,'birds',P['appear']+.1,T,V-12,off=1,fi=.9,fo=1.8); add(fx,'soil',P['metre'],P['metre']+2.0,V-13,off=2,fi=.1,fo=.6)
for i in range(4): add(fx,'pencil',P['form']+.2+i*.375,P['form']+.55+i*.375,V-15,off=1+i,fi=.03,fo=.06)
# ---- a very quiet air tone under everything: no dead silence between phrases ----
w=rd(f'{D}/wind.mp3'); F=np.fft.rfft(w,axis=0); fr=np.fft.rfftfreq(len(w),1/SR)[:,None]; w=np.fft.irfft(F/np.sqrt(1+(fr/420)**4)*(fr>60),len(w),axis=0).astype(np.float32); k=SR//4; e=smooth((w**2).mean(1),k)**.5; w=w/np.maximum(e,np.percentile(e,20))[:,None]*10**((V-23)/20); _r['air']=w; add(fx,'air',0,T,V-23,off=1,fi=.4,fo=1.5)
# ---- humming ----
G=V-10
add(hm,'hum',0,22.3,G,off=2.2,fi=2.0,fo=1.8); add(hm,'hum',31.0,P['speech']+.2,G,off=5.5,fi=2.0,fo=2.0); add(hm,'hum2',P['pause']-.8,P['hadith']+.2,G,off=1.5,fi=1.8,fo=1.6); add(hm,'hum',P['form']-.3,P['count']+.6,G,off=3.0,fi=1.6,fo=1.8); add(hm,'hum2',P['count']-1.0,P['noerase']+.3,G-1,off=1.5,fi=1.8,fo=1.6); add(hm,'hum2',P['wait']-.4,T,G+.5,off=3.0,fi=1.8,fo=2.2)
e=np.sqrt(np.maximum(smooth(v**2,4800),0)); act=smooth(smooth((e>10**(-42/20)).astype(np.float32),12000),12000)[:,None]; fx*=1-.28*act; hm*=1-.25*act; v2=v[:,None].repeat(2,1)
for n,x in (('hum',v2+fx+hm),('nohum',v2+fx)):
    sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',f'build/film_{L}_{n}.wav'],input=x.astype(np.float32).tobytes(),check=True)
