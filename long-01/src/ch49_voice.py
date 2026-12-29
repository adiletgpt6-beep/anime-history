"""usage: ch49_voice.py LANG DIR [--times]   DIR holds LANG45.mp3 LANG67.mp3 LANG89.mp3. config/phrases_ch49_LANG.txt gives file, key, pause and text of every phrase, config/raw_chNN_LANG.json the word times.
--times (Russian only) writes the common picture times config/times_ch49.json; every other language is laid on those times, speech speed never changes.
-> build/ch49_voice_LANG.wav (film time), config/words_ch49_LANG.json. Cuts lie inside real silences."""
import sys,os,json,re,subprocess as sp,numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); L,D=sys.argv[1:3]; SR=48000; P=[l.strip().split(' ',3) for l in open(f'config/phrases_ch49_{L}.txt') if l.strip()]
A={};R={};G={}
for n in ('45','67','89'):
    a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f'{D}/{L}{n}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32); A[n]=a; R[n]=json.load(open(f'config/raw_ch{n}_{L}.json')); K=480; e=np.array([np.sqrt((a[i:i+K]**2).mean()) for i in range(0,len(a)-K,K)]); th=max(10**(-42/20),np.percentile(e,8)*3); q=np.r_[e<th,False]; s=None; g=[]
    for i,v in enumerate(q):
        if v: s=i if s is None else s
        elif s is not None:
            if i-s>=6: g.append((s/100,i/100))
            s=None
    G[n]=g
B=[]; c={}                                                                    # key, file, first word, last word, raw start, raw end
for n,k,g,t in P:
    m=len([w for w in t.split() if re.search(r'\w',w)]); i=c.get(n,0); c[n]=i+m; W=R[n][i:i+m]; assert re.sub(r'\W','',W[0][0]).lower()==re.sub(r'\W','',t.split()[0]).lower(),(k,W[0],t); B.append([k,n,i,i+m,W[0][1],W[-1][2],float(g)])
for n in c: assert c[n]==len(R[n]),(n,c[n],len(R[n]))
cut={}
for n in c:
    X=[b for b in B if b[1]==n]
    for p,q in zip(X,X[1:]):
        m=(p[5]+q[4])/2; z=[g for g in G[n] if g[0]-.40<m<g[1]+.40]
        if z: g=max(z,key=lambda g:min(g[1]-g[0],.4)-abs((g[0]+g[1])/2-m)*.6); p[5],q[4]=g
        else: e=A[n][int((m-.12)*SR):int((m+.12)*SR)]; h=np.convolve(e**2,np.ones(480)/480,'same'); x=m-.12+int(h.argmin())/SR; p[5]=q[4]=x; g=(x,x)
        cut[q[0]]=g
    X[0][4]=max(0,X[0][4]); z=[g for g in G[n] if g[0]>X[-1][5]-.12]; X[-1][5]=z[0][0] if z else X[-1][5]
if '--times' in sys.argv:
    t=170.15; S={}
    for k,n,i,j,a,b,g in B: S[k]=round(t,2); t+=b-a+g
    json.dump({'S':S,'T':round(t*24)/24},open('config/times_ch49.json','w'))
C=json.load(open('config/times_ch49.json')); S,T=C['S'],C['T']; out=np.zeros(int(T*SR)+1,np.float32); O=[]
for x,b in enumerate(B):
    k,n,i,j,a,e,g=b; nx=B[x+1] if x+1<len(B) and B[x+1][1]==n else None; g0=cut.get(k,(max(0,a-.05),a)); g1=cut[nx[0]] if nx else (e,min(len(A[n])/SR,e+.3)); c0=(g0[0]+g0[1])/2; c1=(g1[0]+g1[1])/2; f0=min(.07,max(.012,(g0[1]-g0[0])/2)); f1=min(.07,max(.012,(g1[1]-g1[0])/2)); F0,F1=int(f0*SR),int(f1*SR); s0=max(0,int(c0*SR)-F0//2); s1=min(len(A[n]),int(c1*SR)+F1//2); y=A[n][s0:s1].copy(); y[:F0]*=np.sin(np.linspace(0,np.pi/2,F0))**2; y[-F1:]*=np.cos(np.linspace(0,np.pi/2,F1))**2
    d=S[k]-a; p=int(round((s0/SR+d)*SR)); m=min(len(y),len(out)-p); out[p:p+m]+=y[:m]; O+=[[w[0],round(w[1]+d,2),round(w[2]+d,2)] for w in R[n][i:j]]; end=S[B[x+1][0]] if x+1<len(B) else T
    print(k,'%.2f-%.2f'%(S[k],S[k]+e-a),'cut %.2f'%(g0[1]-g0[0]),'' if S[k]+e-a<=end-.05 else 'TOO LONG',end=' | ')
json.dump({'end':T,'words':O},open(f'config/words_ch49_{L}.json','w'),ensure_ascii=False); print('\nT',T)
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_f32le',f'build/ch49_voice_{L}.wav'],input=out.tobytes(),check=True)
