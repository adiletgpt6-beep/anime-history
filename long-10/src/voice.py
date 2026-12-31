"""Voice of film 5. usage: voice.py plan DIR            natural phrase times of the first narrator -> config/times.json (picture time of every phrase)
                          voice.py lay NAME LANG DIR   one narrator on the finished picture -> build/voice_NAME.wav, config/words_NAME.json
DIR holds 1.mp3 .. 5.mp3 and word times 1.json .. 5.json (long-01/src/align.py). Speech speed never changes; a phrase longer than its place pushes the next one, the pauses win the time back."""
import sys,os,json,re,subprocess as sp,numpy as np
MODE=sys.argv[1]; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); SR=48000; NP='12345'; nm=lambda w:re.sub(r'[\W_]','',w).lower()
L,G_,D=(sys.argv[2:5] if MODE=='lay' else ('plan','ru',sys.argv[2])); F=[l.rstrip('\n').split(' ',2) for l in open(f'config/phrases_{G_}.txt') if l.strip()]
A={};R={};G={}
for n in NP:
    a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f'{D}/{n}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32); A[n]=a; R[n]=json.load(open(f'{D}/{n}.json')); K=480; e=np.array([np.sqrt((a[i:i+K]**2).mean()) for i in range(0,len(a)-K,K)]); th=max(10**(-42/20),np.percentile(e,8)*3); q=np.r_[e<th,False]; s=None; g=[]
    for i,v in enumerate(q):
        if v: s=i if s is None else s
        elif s is not None:
            if i-s>=5: g.append((s/100,i/100))
            s=None
    G[n]=g
B=[]; p=0; i=0; PA={}
for pa,k,t in F:
    w=[x for x in t.split() if re.search(r'\w',x)]; n=NP[p]
    if i>=len(R[n]): p+=1; i=0; n=NP[p]
    W=R[n][i:i+len(w)]; assert nm(W[0][0])==nm(w[0]) and nm(W[-1][0])==nm(w[-1]),(k,W,t); B.append([k,n,i,i+len(w),W[0][1],W[-1][2]]); i+=len(w); PA[k]=int(pa)
assert p==len(NP)-1 and i==len(R[n]),(p,i,len(R[n]))
cut={}
for n in NP:
    X=[b for b in B if b[1]==n]
    for p,q in zip(X,X[1:]):
        m=(p[5]+q[4])/2; z=[g for g in G[n] if g[0]-.40<m<g[1]+.40 and g[0]<q[5]-.08 and g[1]>p[4]+.08]
        if z: g=max(z,key=lambda g:min(g[1]-g[0],.4)-abs((g[0]+g[1])/2-m)*.6); p[5],q[4]=g
        else: e=A[n][int((m-.12)*SR):int((m+.12)*SR)]; h=np.convolve(e**2,np.ones(480)/480,'same'); x=m-.12+int(h.argmin())/SR; p[5]=q[4]=x; g=(x,x)
        cut[q[0]]=g
    z=[g for g in G[n] if g[0]>X[-1][5]-.12]; X[-1][5]=z[-1][0] if z else X[-1][5]      # the last silence of the recording: a soft ending like -сь may stand behind a tiny pause
    z=[g for g in G[n] if g[1]<X[0][4]+.25]; X[0][4]=z[-1][1] if z else X[0][4]
if MODE=='plan':
    EN={x[1]:x[2] for x in (l.rstrip('\n').split(' ',2) for l in open('config/phrases_en.txt') if l.strip())}; t=1.0; S={}; O=[]; XG={'s011':.4,'s014':.7,'s026':.5,'s031':.5,'s041':.5,'s048':.3,'s060':.9,'s075':.4,'s107':.4,'s114':.4,'s120':.8,'s124':.6,'s141':.4,'s147':.4,'s159':.3,'s164':.4,'s171':.3,'s183':.8,'s186':.5,'s191':.7}; FX={'s008':5.4,'s079':2.3,'s090':2.3,'s152':1.05,'s163':3.3,'s181':2.2}      # longer breaths; FX = whole pauses asked for in the notes of the script (time to think, one second, three seconds)
    for x,b in enumerate(B):
        k=b[0]; S[k]=round(t,2); d=b[5]-b[4]; nx=B[x+1] if x+1<len(B) else None
        if not nx: T=round(t+d+4.2,2); break
        g=(nx[4]-b[5]) if nx[1]==b[1] else .7; g=max(.16,min(g,1.1)); newp=PA[nx[0]]!=PA[k]; g=max(g,.62) if newp else g; en=len(EN[k])/16.; g=FX.get(k) or max(g,min(en-d+.12,g+.9))+XG.get(k,0); t+=d+g; O.append((k,round(d,2),round(g,2)))
    json.dump({'T':T,'S':S,'E':{b[0]:round(S[b[0]]+b[5]-b[4],2) for b in B},'P':PA},open('config/times.json','w')); print('film',T,'pauses',[o for o in O if o[2]>.9 or o[2]<.2]); print(' '.join(f'{k[1:]}:{v}' for k,v in S.items())); sys.exit()
Z=json.load(open('config/times.json')); S,T=Z['S'],Z['T']
JO=[k for k,g in cut.items() if g[1]-g[0]<.02]      # spoken in one breath: such a phrase stays with the one before it
for k in JO: i=[b[0] for b in B].index(k); B[i-1][3]=B[i][3]; B[i-1][5]=B[i][5]; del B[i]
lost=[]; lvl=lambda x:max([round(20*np.log10(np.sqrt((x[i:i+960]**2).mean())+1e-6)) for i in range(0,max(1,len(x)-960),480)]) if len(x)>960 else -99      # loudest sound that stays outside after a phrase
out=np.zeros(int(T*SR)+1,np.float32); O=[]; end=0; J=[]; Y=[0]
for x,b in enumerate(B):
    k,n,i,j,a,e=b; nx=B[x+1] if x+1<len(B) and B[x+1][1]==n else None; g0=cut.get(k,(max(0,a-.05),a)); g1=cut[nx[0]] if nx else (e,min(len(A[n])/SR,e+.3))
    t=max(S[k],end+min(.13,max(.06,g0[1]-g0[0]))); c0=max((g0[0]+g0[1])/2,a-.12); c1=min((g1[0]+g1[1])/2,e+.16); f0=min(.07,max(.012,a-c0)); f1=min(.09,max(.012,c1-e)); F0,F1=int(f0*SR),int(f1*SR); s0=max(0,int(c0*SR)); s1=min(len(A[n]),int(c1*SR)); y=A[n][s0:s1].copy(); y[:F0]*=np.sin(np.linspace(0,np.pi/2,F0))**2; y[-F1:]*=np.cos(np.linspace(0,np.pi/2,F1))**2
    if x and B[x-1][1]!=n: Y.append(round((end+t)/2,3))
    d=t-a; p=max(0,int(round((s0/SR+d)*SR))); m=min(len(y),len(out)-p); out[p:p+m]+=y[:m]; lost.append((k,round(c1,2),lvl(A[n][s1:int((min(cut[nx[0]][1] if nx else len(A[n])/SR,c1+1.2))*SR)-int(.03*SR)]))); O+=[[w[0],round(w[1]+d,2),round(w[2]+d,2)] for w in R[n][i:j]]; end=t+e-a; J.append((k,round(e-a,2),round(t-S[k],2)))
print('SOUND LEFT OUT',[q for q in lost if q[2]>-46]); print('LAG',[q for q in J if q[2]>.3]); print('largest lag',max(q[2] for q in J),'last word ends',round(end,2),'film',T,'one breath:',JO)
json.dump({'end':T,'parts':Y+[T],'words':O},open(f'config/words_{L}.json','w'),ensure_ascii=False)
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_f32le',f'build/voice_{L}.wav'],input=out.tobytes(),check=True)
