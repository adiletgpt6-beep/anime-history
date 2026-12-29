"""usage: ch1_mix.py LANG -> build/ch1_{LANG}_hum.wav, build/ch1_{LANG}_nohum.wav. Voice first; natural sounds under it; wordless humming (optional) leaves the hadith to the wind alone."""
import sys,os,subprocess as sp,numpy as np,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); os.chdir(H+'/..'); from ch1_times import T; L=sys.argv[1]; SR=48000; N=int(T*SR); S=os.environ.get('SND','snd')
def rd(f,ch=2): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).copy()
def lev(x): k=SR//10; e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,max(1,len(x)-k),k)]); return 20*np.log10(np.percentile(e,80)+1e-9)
v=rd(f'build/ch1_voice_{L}.wav',1)[:,0]; vl=lev(v); v=v*10**((-19-vl)/20); fx=np.zeros((N,2),np.float32); hm=np.zeros((N,2),np.float32)
def add(bus,name,t0,t1,db,off=0,fi=.15,fo=.3):
    x=rd(f'{S}/{name}.mp3'); n=int((t1-t0)*SR); x=x[int(off*SR):][:n]
    while len(x)<n: k=int(.5*SR); r=np.linspace(0,1,k)[:,None].astype(np.float32); y=rd(f'{S}/{name}.mp3')[int(.3*SR):]; x=np.concatenate([x[:-k],x[-k:]*(1-r)+y[:k]*r,y[k:]])[:n]
    x=x*10**((db-lev(x))/20); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a)[:,None]**2; x[-b:]*=np.linspace(1,0,b)[:,None]**2; p=int(t0*SR); m=min(len(x),N-p); bus[p:p+m]+=x[:m]
D=-19                                                                     # all levels below are relative to the voice
for a,b in ((2.55,3.10),(3.14,3.72),(3.76,4.34),(4.38,4.95),(6.25,8.85)): add(fx,'pencil',a,b,D-9,off=2+a%3,fi=.03,fo=.07)
add(fx,'whoosh',8.7,12.6,D-10,off=.6,fi=.3,fo=1.2); add(fx,'wind',9.2,11.6,D-14,fi=.3,fo=.4); add(fx,'steps',13.65,15.95,D-13,off=5,fi=.1,fo=.25); add(fx,'rumble',15.6,19.9,D-9,off=2.6,fi=.8,fo=1.2)
add(fx,'sandfx',19.4,22.3,D-14,off=3,fi=.4,fo=.5); add(fx,'palm',19.8,35.6,D-19,fi=1.2,fo=.5); add(fx,'sandfx',27.2,28.7,D-13,off=5,fi=.1,fo=.2); add(fx,'watch',35.5,38.3,D-13,fi=.02,fo=.3); add(fx,'wind',38.1,T,D-14,off=6,fi=.5,fo=1.2)
if os.path.exists(f'{S}/hum.mp3'): add(hm,'hum',0,22.3,D-10,off=2.2,fi=2.0,fo=1.8); add(hm,'hum',31.0,T,D-10,off=11.5,fi=2.0,fo=1.6)
e=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,'same')); act=np.convolve((e>10**(-42/20)).astype(np.float32),np.hanning(24000)/np.hanning(24000).sum(),'same')[:N,None]; act=np.pad(act,((0,N-len(act)),(0,0))); fx*=1-.28*act; hm*=1-.25*act
v2=np.pad(v,(0,max(0,N-len(v))))[:N,None].repeat(2,1)
for n,x in (('hum',v2+fx+hm),('nohum',v2+fx)):
    sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',f'build/ch1_{L}_{n}.wav'],input=x.astype(np.float32).tobytes(),check=True)
