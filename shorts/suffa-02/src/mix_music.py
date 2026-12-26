"""usage: python3 src/mix_music.py music.mp3 -> out/Suffa-02-KG-story-music.mp4
Picture and voice come untouched from out/Suffa-02-KG-story.mp4; music only from the drumless parts of the track,
silent from "Мединада" to the end of the hadith scene. Track is not committed (licence: no separate redistribution)."""
import sys,json,subprocess as sp,numpy as np,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
SR,T=48000,60.5; N=int(SR*T); SRC='out/Suffa-02-KG-story.mp4'; OUT='out/Suffa-02-KG-story-music.mp4'
rd=lambda p:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
def lufs(x):
    s=sp.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=print_format=json','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode()
    return float(json.loads(s[s.rindex('{'):s.rindex('}')+1])['input_i'])
m=rd(sys.argv[1]); v=np.zeros((N,2),np.float32); r=rd(SRC)[:N]; v[:len(r)]=r
W=json.load(open('config/words_story.json')); W=W if isinstance(W,list) else W['words']; LV=lufs(v); mus=np.zeros((N,2),np.float32)
END=len(m)/SR
# (video start, video end, track start, fade in, fade out)
for a,b,s,fi,fo in [(0,23.95,END-26.0,.25,1.6),(36.6,47.5,0.0,1.2,1.0),(46.9,60.5,END-14.6,1.0,1.4)]:
    n=int((b-a)*SR); x=m[int(s*SR):int(s*SR)+n].copy(); n=len(x); t=np.arange(n)/SR
    x*=10**((LV-lufs(x))/20)                      # same loudness as voice, lowered by the envelope below
    g=np.clip(t/fi,0,1)*np.clip((n/SR-t)/fo,0,1); mus[int(a*SR):int(a*SR)+n]+=x*np.sin(g*np.pi/2)[:,None]**2
t=np.arange(N)/SR; db=np.full(N,-15.0); e=[0]+[w[2] for w in W]; s=[w[1] for w in W]+[T]
for x,y in zip(e,s):
    if y-x>.85: db[(t>x+.1)&(t<y-.2)]=-10.0          # breathe in the pauses
k=int(.35*SR); c=np.cumsum(np.r_[np.full(k,db[0]),db]); db=(c[k:]-c[:-k])/k; db=np.roll(db,-k//2); db[-k:]=db[-k-1]
mus*=(10**(db/20))[:,None]; y=v+mus; pk=np.abs(y).max(); y*=min(1,10**(-1.6/20)/pk)
print('voice LUFS',LV,'mix LUFS',lufs(y),'peak',round(20*np.log10(np.abs(y).max()),2),'music rms in hadith',float(np.abs(mus[int(24*SR):int(36.55*SR)]).max()))
for q in range(0,60,5): print(q,'music',round(20*np.log10(np.sqrt((mus[q*SR:(q+5)*SR]**2).mean())+1e-6),1),'voice',round(20*np.log10(np.sqrt((v[q*SR:(q+5)*SR]**2).mean())+1e-6),1))
sp.run(['ffmpeg','-v','error','-y','-i',SRC,'-f','f32le','-ar',str(SR),'-ac','2','-i','-','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],input=y.astype(np.float32).tobytes(),check=True)
