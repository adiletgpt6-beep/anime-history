"""usage: voice.py DIR [--times]   DIR holds NAME.mp3 + NAME.json (long-01/src/align.py) for every voice (alex = ru, en later: add it to V).
--times writes config/times.json: one start time for every phrase, the same for all voices (the longest voice decides), so one picture serves every language. Speech speed never changes.
-> build/voice_SHORT_NAME.wav, config/words_NAME.json"""
import sys,os,json,re,subprocess as sp,numpy as np
D=sys.argv[1]; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); os.makedirs('build',exist_ok=True); SR=48000; V=(('alex','ru'),('alexen','en')); nm=lambda w:re.sub(r'\W','',w).lower()
BIG={k:float(v) for k,v in (x.split(':') for x in '1back:.45 1thirst:.55 1dog:.45 1same:.5 1fill:.55 1drink:.45 1forgive:.55 1ask:.5 1every:.45 1once:.7 1second:.4 1you:.7 2share:.35 2chic:.65 2learn:.45 2both:.55 2argue:.6 2know:.45 2you:.65 3sat:.35 3help:.5 3second:.6 3first:.5 3world:.65 3shoe:.6 3you:.65 4stones:.4 4hang:.5 4teeth:.45 4water:.35 4jaw:.45 4top:.7 4alive:.35 4drunk:.35 4free:.35 4back:.6 4who:.55 4none:.6 4did:.7 4we:.65'.split())}      # pause before a phrase; the others .24
TAIL=1.5; X={}
for N,l in V:
    P=[x.rstrip('\n').split(' ',2) for x in open(f'config/phrases_{l}.txt')]; a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f'{D}/{N}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32); W=json.load(open(f'{D}/{N}.json')); K=480; e=np.array([np.sqrt((a[i:i+K]**2).mean()) for i in range(0,len(a)-K,K)]); th=max(10**(-42/20),np.percentile(e,8)*3); q=np.r_[e<th,False]; s=None; G=[]
    for i,v in enumerate(q):
        if v: s=i if s is None else s
        elif s is not None:
            if i-s>=5: G.append((s/100,i/100))
            s=None
    B=[]; i=0
    for n,k,t in P: w=[x for x in t.split() if re.search(r'\w',x)]; j=i+len(w); assert nm(W[i][0])==nm(w[0]) and nm(W[j-1][0])==nm(w[-1]),(k,W[i:j]); B.append(dict(n=n,k=k,i=i,j=j,a=W[i][1],b=W[j-1][2])); i=j
    for p,r in zip(B,B[1:]):
        m=(p['b']+r['a'])/2; z=[g for g in G if g[0]-.4<m<g[1]+.4]
        if z: g=max(z,key=lambda g:min(g[1]-g[0],.4)-abs((g[0]+g[1])/2-m)*.6)
        else: g=(m,m); print(N,'no pause before',r['k'])
        p['b'],r['a']=g
    z=[g for g in G if g[0]>B[-1]['b']-.12]; B[-1]['b']=z[0][0] if z else B[-1]['b']; z=[g for g in G if g[1]<B[0]['a']+.25]; B[0]['a']=z[-1][1] if z else B[0]['a']; X[N]=(a,W,B)
if '--times' in sys.argv:
    C={}; b0=[X[N][2] for N,_ in V]
    for x in range(len(b0[0])):
        n,k=b0[0][x]['n'],b0[0][x]['k']; d=[b[x]['b']-b[x]['a'] for b in b0]; c=C.setdefault(n,{'S':{},'t':.45}); c['t']+=BIG.get(n+k,.24) if c['S'] else 0; c['S'][k]=round(c['t'],2); c['t']+=max(d); print(n,k,'at',c['S'][k],[round(v,2) for v in d])
    json.dump({n:{'S':c['S'],'T':round((c['t']+TAIL)*24)/24} for n,c in C.items()},open('config/times.json','w'),indent=1)
Z=json.load(open('config/times.json'))
for N,_ in V:
    a,W,B=X[N]; O={}; w_={}
    for b in B:
        z=Z[b['n']]; o=O.setdefault(b['n'],np.zeros(int(z['T']*SR)+1,np.float32)); c0=max(0,b['a']-.07); c1=min(len(a)/SR,b['b']+.12); y=a[int(c0*SR):int(c1*SR)].copy(); f0,f1=int(.05*SR),int(.08*SR); y[:f0]*=np.sin(np.linspace(0,np.pi/2,f0))**2; y[-f1:]*=np.cos(np.linspace(0,np.pi/2,f1))**2; d=z['S'][b['k']]-b['a']; p=max(0,int((c0+d)*SR)); m=min(len(y),len(o)-p); o[p:p+m]+=y[:m]; w_.setdefault(b['n'],[]).extend([[w[0],round(w[1]+d,2),round(w[2]+d,2)] for w in W[b['i']:b['j']]])
    for n,o in O.items(): sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_f32le',f'build/voice_{n}_{N}.wav'],input=o.tobytes(),check=True)
    json.dump(w_,open(f'config/words_{N}.json','w'),ensure_ascii=False)
print({n:z['T'] for n,z in Z.items()})
