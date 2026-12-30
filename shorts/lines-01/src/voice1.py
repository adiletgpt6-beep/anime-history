"""usage: voice1.py SHORT NAME LANG DIR   one more voice for a finished short: DIR/NAME.mp3 + DIR/NAME.json hold this short only, or all shorts of the topic one after another. The picture times stay (config/times.json); a longer phrase moves the next one a little (LAG).
-> build/voice_SHORT_NAME.wav, config/words1_SHORT_NAME.json"""
import sys,os,json,re,subprocess as sp,numpy as np
N,V,l,D=sys.argv[1:5]; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); SR=48000; nm=lambda w:re.sub(r'\W','',w).lower()
P=[p for p in (x.rstrip('\n').split(' ',2) for x in open(f'config/phrases_{l}.txt')) if p[0]==N]; z=json.load(open('config/times.json'))[N]; a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f'{D}/{V}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32); W=json.load(open(f'{D}/{V}.json')); K=480; e=np.array([np.sqrt((a[i:i+K]**2).mean()) for i in range(0,len(a)-K,K)]); th=max(10**(-42/20),np.percentile(e,8)*3); q=np.r_[e<th,False]; s=None; G=[]
for i,v in enumerate(q):
    if v: s=i if s is None else s
    elif s is not None:
        if i-s>=5: G.append((s/100,i/100))
        s=None
A_=[x.rstrip('\n').split(' ',2) for x in open(f'config/phrases_{l}.txt')]; cnt=lambda Q:sum(len([x for x in q[2].split() if re.search(r'\w',x)]) for q in Q); B=[]; i=cnt([q for q in A_ if q[0]<N]) if len(W)==cnt(A_)!=cnt(P) else 0
if i: G=[g for g in G if g[1]>W[i][1]-1.2]
if len(W)>i+cnt(P): G=[g for g in G if g[0]<W[i+cnt(P)][1]]
for n,k,t in P: w=[x for x in t.split() if re.search(r'\w',x)]; j=i+len(w); assert nm(W[i][0])==nm(w[0]) and nm(W[j-1][0])==nm(w[-1]),(k,W[i:j]); B.append([k,i,j,W[i][1],W[j-1][2]]); i=j
for p,r in zip(B,B[1:]):
    m=(p[4]+r[3])/2; c=[g for g in G if g[0]-.4<m<g[1]+.4]; g=max(c,key=lambda g:min(g[1]-g[0],.4)-abs((g[0]+g[1])/2-m)*.6) if c else (m,m); p[4],r[3]=g
c=[g for g in G if g[0]>B[-1][4]-.12]; B[-1][4]=c[0][0] if c else B[-1][4]; c=[g for g in G if g[1]<B[0][3]+.25]; B[0][3]=c[-1][1] if c else B[0][3]
o=np.zeros(int(z['T']*SR)+1,np.float32); end=0; O=[]; J=[]
for k,i,j,x,y in B:
    t=max(z['S'][k],end+.12); c0=max(0,x-.07); c1=min(len(a)/SR,y+.12); u=a[int(c0*SR):int(c1*SR)].copy(); f0,f1=int(.05*SR),int(.08*SR); u[:f0]*=np.sin(np.linspace(0,np.pi/2,f0))**2; u[-f1:]*=np.cos(np.linspace(0,np.pi/2,f1))**2; d=t-x; p=max(0,int((c0+d)*SR)); m=min(len(u),len(o)-p); o[p:p+m]+=u[:m]; O+=[[w[0],round(w[1]+d,2),round(w[2]+d,2)] for w in W[i:j]]; end=t+y-x; J.append((k,round(t-z['S'][k],2)))
print(V,'LAG',[q for q in J if q[1]>.1],'ends',round(end,2),'of',round(z['T'],2)); json.dump(O,open(f'config/words1_{N}_{V}.json','w'),ensure_ascii=False)
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_f32le',f'build/voice_{N}_{V}.wav'],input=o.tobytes(),check=True)
