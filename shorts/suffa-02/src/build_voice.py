"""usage: build_voice.py LANG raw.mp3 -> build/voice_LANG.wav + config/words_v3_LANG.json
Puts every section of the narration on the common start times below (only pauses are added, speech speed is never changed),
so one picture track fits all languages. New language: add its section-start words to SEC."""
import sys,os,json,subprocess as sp,numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); L,RAW=sys.argv[1:3]; SR=48000
CUT={'en':[.30,7.55,14.30,21.65,27.65,34.95,44.65,48.50]}.get(L,[.30,7.60,14.00,21.60,27.30,33.95,44.05,48.35]); T=57.25   # longer languages get their own cuts
SEC={'kg':[0,'Чоң','Биринчисинде','«Мединада','Пайгамбарыбыз,','Окшош','Жылдар','Бирок'],'ru':[0,'Рядом','В','«Так','Пророк,','Похожий','Прошли','Но'],'en':[0,('His',0),('The',0),'“This',('The',2),'Scientists','Years',('But',1)]}[L]
# extra breath before these words: (word, occurrence, seconds)
ADD={'kg':[('Үчүнчүсүндө…',0,.15),('баарын',0,.35),('«Эми',1,.45)],'ru':[('А',1,.15),('рассказал',0,.35),('«А',1,.45)],'en':[('“Now',1,.35)]}[L]
W=[]; tag=False
for w in json.load(open(f'config/raw_words_{L}.json')):   # drop [voice direction] words
    tag=tag or w[0][0]=='['
    if not tag: W.append(w)
    if w[0][-1]==']': tag=False
a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',RAW,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
def idx(x,n=0): return x if isinstance(x,int) else [i for i,w in enumerate(W) if w[0]==x][n]
sec=[idx(*s) if isinstance(s,tuple) else idx(s) for s in SEC]; add={idx(x,n):d for x,n,d in ADD}; assert sec==sorted(sec),sec
def cut(i):
    """quietest point in the gap before word i"""
    if i==0: return 0
    p,q=W[i-1][2],W[i][1]; lo,hi=int((p-.02)*SR),int((q+.02)*SR); k=int(.01*SR); e=[np.abs(a[j:j+k]).mean() for j in range(lo,max(lo+1,hi-k),k//4)]; return (lo+int(np.argmin(e))*(k//4)+k//2)/SR
out=np.zeros(int(T*SR),np.float32); O=[]; pts=sorted(set(sec)|set(add)); shift=0
for n,i in enumerate(pts):
    c0=cut(i); j=pts[n+1] if n+1<len(pts) else len(W); c1=cut(j) if j<len(W) else len(a)/SR
    shift=CUT[sec.index(i)]-W[i][1] if i in sec else shift+add[i]
    if O: c0=max(min(c0,W[i][1]-.05),O[-1][2]+.03-shift); assert c0<=W[i][1]-.04,('section too long before',W[i],O[-1])
    x=a[int(c0*SR):int(c1*SR)].copy(); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); s=int((c0+shift)*SR)
    if s<0: x=x[-s:]; s=0
    out[s:s+len(x)]+=x[:len(out)-s]; O+=[[w[0],round(w[1]+shift,3),round(w[2]+shift,3)] for w in W[i:j]]
    if i in sec and i: print(W[i][0],'pause before',round(O[-(j-i)][1]-O[-(j-i)-1][2],2))
print('ends',O[-1]); json.dump({'cut':CUT,'end':T,'words':O},open(f'config/words_v3_{L}.json','w'),ensure_ascii=False)
os.makedirs('build',exist_ok=True); sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-',f'build/voice_{L}.wav'],input=out.tobytes(),check=True)
