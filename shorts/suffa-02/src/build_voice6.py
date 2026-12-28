"""usage: build_voice6.py LANG raw.mp3 -> build/voice6_LANG.wav, config/words_v6_LANG.json
Phrases are laid on common scene times (pauses only, speech speed never changes). Joins are inaudible: cuts sit in the middle of
quiet gaps, 70 ms cosine crossfades, and every pause is filled with the recording's own room tone instead of digital silence."""
import sys,os,json,subprocess as sp,numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); L,RAW=sys.argv[1:3]; SR=48000; T=63.4
CUT=[.30,7.40,15.20,18.20,25.80,37.70,47.30,55.10]
SEC={'ru':[0,('Школьникам',0),('Сразу',0),('Но',0),('Почему?',0),('Пророк,',0),('Он',0),('Проверьте',0)]}[L]
ADD={'ru':[('Одни',0,.15),('Учёные',0,.25),('А',1,.25),('завтра…',0,.30),('и',0,.30)]}[L]
W=[]; tag=False
for w in json.load(open(f'config/raw_words6_{L}.json')):
    tag=tag or w[0][0]=='['
    if not tag: W.append(w)
    if w[0][-1]==']': tag=False
a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',RAW,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
K=int(.01*SR); env=np.array([np.sqrt((a[i:i+K]**2).mean()) for i in range(0,len(a)-K,K)])   # 10 ms loudness
idx=lambda s:0 if s==0 else [i for i,w in enumerate(W) if w[0]==s[0]][s[1]]
sec=[idx(s) for s in SEC]; add={idx((x,n)):d for x,n,d in ADD}; assert sec==sorted(sec),sec
def gap(i):
    """quiet zone (s) before word i: longest run under the threshold around the marked boundary"""
    if i==0: return 0,0
    lo,hi=int((W[i-1][2]-.45)*100),int((W[i][1]+.30)*100); th=max(env.min()*4,10**(-44/20)); q=env[lo:hi]<th; best=(0,0); s=None
    for k in range(len(q)+1):
        if k<len(q) and q[k]: s=k if s is None else s
        elif s is not None:
            if k-s>best[1]-best[0]: best=(s,k)
            s=None
    assert best[1]-best[0]>=6,('no quiet gap before',W[i],best); return (lo+best[0])/100,(lo+best[1])/100
# room tone: quietest 0.2 s windows, looped with overlaps and random order
win=20; r=np.array([env[i:i+win].max() for i in range(len(env)-win)]); r[:20]=9; r[env[:len(r)]<1e-6]=9; order=np.argsort(r); pick=[]
for i in order:
    if all(abs(i-j)>win for j in pick): pick.append(int(i))
    if len(pick)==8: break
fl=int(.2*SR); h=fl//2; hann=np.sin(np.linspace(0,np.pi,fl))**2; tone=np.zeros(int(T*SR)+fl,np.float32); rg=np.random.default_rng(5)
for p in range(0,int(T*SR),h): g=a[pick[rg.integers(len(pick))]*K:][:fl]; tone[p:p+len(g)]+=g*hann[:len(g)]
tone=tone[:int(T*SR)]; voice=np.zeros_like(tone); mask=np.zeros_like(tone); pts=sorted(set(sec)|set(add)); O=[]; shift=0; F=int(.07*SR); ramp=np.sin(np.linspace(0,np.pi/2,F))**2
for n,i in enumerate(pts):
    j=pts[n+1] if n+1<len(pts) else len(W); g0=gap(i); c0=(g0[0]+g0[1])/2 if i else 0; c1=sum(gap(j))/2 if j<len(W) else min(len(a)/SR,W[-1][2]+.20)
    shift=CUT[sec.index(i)]-W[i][1] if i in sec else shift+add[i]
    s0,s1=max(0,int(c0*SR)-F//2),min(len(a),int(c1*SR)+F//2); x=a[s0:s1]; m=np.ones(len(x),np.float32); m[:F]=ramp; m[-F:]=ramp[::-1]; p=int(round((s0/SR+shift)*SR))
    if p<0: x,m=x[-p:],m[-p:]; p=0
    voice[p:p+len(x)]+=x*m; mask[p:p+len(x)]=np.maximum(mask[p:p+len(x)],m); O+=[[w[0],round(w[1]+shift,3),round(w[2]+shift,3)] for w in W[i:j]]
    print(W[i][0],'join at',round(c0+shift,2),'quiet gap',[round(v,2) for v in g0],'pause',round(O[-(j-i)][1]-O[-(j-i)-1][2],2) if i else '')
out=voice+tone*(1-mask)
# soft constant "air" under everything (about -66 dB) so pauses and phrases share one background
wn=np.random.default_rng(9).normal(0,1,len(out)); X=np.fft.rfft(wn); fr=np.fft.rfftfreq(len(out),1/SR); X*=1/np.sqrt(np.maximum(fr,60))*(fr<6000)*(fr>40); air=np.fft.irfft(X,len(out)); out=out+(air/np.sqrt((air**2).mean())*10**(-66/20)).astype(np.float32)
# isolated short ticks inside pauses (mouth clicks) are faded out
k=int(.005*SR); e=np.array([np.abs(out[i:i+k]).max() for i in range(0,len(out)-k,k)]); sp_=np.ones(len(e),bool)
for q in O: sp_[max(0,int((q[1]-.28)*200)):int((q[2]+.28)*200)]=False   # never touch word onsets, tails and breaths next to words
bad=np.where(sp_&(e>10**(-50/20)))[0]; print('ticks in pauses (s):',sorted({round(b*.005,2) for b in bad})[:40])
for b in bad:
    x0,x1=max(0,b*k-k),min(len(out),(b+2)*k); out[x0:x1]*=1-.92*np.hanning(x1-x0)
fo=int(.5*SR); out[-fo:]*=np.linspace(1,0,fo); print('room tone dB',round(float(20*np.log10(np.sqrt((tone**2).mean())+1e-9)),1),'ends',O[-1])
json.dump({'cut':CUT,'end':T,'words':O},open(f'config/words_v6_{L}.json','w'),ensure_ascii=False)
os.makedirs('build',exist_ok=True); sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_f32le',f'build/voice6_{L}.wav'],input=out.astype(np.float32).tobytes(),check=True)
