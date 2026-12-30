"""usage: film_voice.py NAME LANG DIR   one more narrator or language for the finished film.
DIR holds 13.mp3 45.mp3 67.mp3 89.mp3 (chapters 1-3, 4-5, 6-7, 8-9) and their word times 13.json ... (align.py). config/phrases_film_LANG.txt gives file, key and text of every phrase, config/times_film.json the picture time of every phrase.
Speech speed never changes. A phrase that is longer than its place pushes the next one a little later (LAG says how much); the pauses win the time back. -> build/film_voice_NAME.wav, config/words_film_NAME.json"""
import sys,os,json,re,subprocess as sp,numpy as np
L,G_,D=sys.argv[1:4]; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); SR=48000; P=[l.rstrip('\n').split(' ',2) for l in open(f'config/phrases_film_{G_}.txt')]; Z=json.load(open('config/times_film.json')); S,T=Z['S'],Z['T']; nm=lambda w:re.sub(r'\W','',w).lower()
A={};R={};G={}
for n in ('13','45','67','89'):
    a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f'{D}/{n}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32); A[n]=a; R[n]=json.load(open(f'{D}/{n}.json')); K=480; e=np.array([np.sqrt((a[i:i+K]**2).mean()) for i in range(0,len(a)-K,K)]); th=max(10**(-42/20),np.percentile(e,8)*3); q=np.r_[e<th,False]; s=None; g=[]
    for i,v in enumerate(q):
        if v: s=i if s is None else s
        elif s is not None:
            if i-s>=5: g.append((s/100,i/100))
            s=None
    G[n]=g
B=[]; c={}
for n,k,t in P:
    w=[x for x in t.split() if re.search(r'\w',x)]; i=c.get(n,0); c[n]=i+len(w); W=R[n][i:i+len(w)]; assert nm(W[0][0])==nm(w[0]) and nm(W[-1][0])==nm(w[-1]),(k,W,t); B.append([k,n,i,i+len(w),W[0][1],W[-1][2]])
for n in c: assert c[n]==len(R[n]),(n,c[n],len(R[n]))
cut={}
for n in c:
    X=[b for b in B if b[1]==n]
    for p,q in zip(X,X[1:]):
        m=(p[5]+q[4])/2; z=[g for g in G[n] if g[0]-.40<m<g[1]+.40 and g[0]<q[5]-.08 and g[1]>p[4]+.08]
        if z: g=max(z,key=lambda g:min(g[1]-g[0],.4)-abs((g[0]+g[1])/2-m)*.6); p[5],q[4]=g
        else: e=A[n][int((m-.12)*SR):int((m+.12)*SR)]; h=np.convolve(e**2,np.ones(480)/480,'same'); x=m-.12+int(h.argmin())/SR; p[5]=q[4]=x; g=(x,x)
        cut[q[0]]=g
    z=[g for g in G[n] if g[0]>X[-1][5]-.12]; X[-1][5]=z[0][0] if z else X[-1][5]; z=[g for g in G[n] if g[1]<X[0][4]+.25]; X[0][4]=z[-1][1] if z else X[0][4]
JO=[k for k,g in cut.items() if g[1]-g[0]<.02]      # spoken in one breath: such a phrase stays with the one before it
for k in JO: i=[b[0] for b in B].index(k); B[i-1][3]=B[i][3]; B[i-1][5]=B[i][5]; del B[i]
out=np.zeros(int(T*SR)+1,np.float32); O=[]; end=0; J=[]; Y=[0]
for x,b in enumerate(B):
    k,n,i,j,a,e=b; nx=B[x+1] if x+1<len(B) and B[x+1][1]==n else None; g0=cut.get(k,(max(0,a-.05),a)); g1=cut[nx[0]] if nx else (e,min(len(A[n])/SR,e+.3))
    t=max(S[k],end+min(.13,max(.06,g0[1]-g0[0]))); c0=max((g0[0]+g0[1])/2,a-.12); c1=min((g1[0]+g1[1])/2,e+.16); f0=min(.07,max(.012,a-c0)); f1=min(.09,max(.012,c1-e)); F0,F1=int(f0*SR),int(f1*SR); s0=max(0,int(c0*SR)); s1=min(len(A[n]),int(c1*SR)); y=A[n][s0:s1].copy(); y[:F0]*=np.sin(np.linspace(0,np.pi/2,F0))**2; y[-F1:]*=np.cos(np.linspace(0,np.pi/2,F1))**2
    if x and B[x-1][1]!=n: Y.append(round((end+t)/2,3))
    d=t-a; p=max(0,int(round((s0/SR+d)*SR))); m=min(len(y),len(out)-p); out[p:p+m]+=y[:m]; O+=[[w[0],round(w[1]+d,2),round(w[2]+d,2)] for w in R[n][i:j]]; end=t+e-a; nxt=S[B[x+1][0]] if x+1<len(B) else T
    J.append((k,round(e-a,2),round(nxt-S[k],2),round(t-S[k],2),round(end-nxt,2)))
print('phrase, length, place, LAG'); print([q[:4] for q in J if q[3]>.3]); print('largest lag',max(q[3] for q in J),'last word ends',round(end,2),'film',T); print('said in one breath with the phrase before:',JO)
json.dump({'end':T,'parts':Y+[T],'words':O},open(f'config/words_film_{L}.json','w'),ensure_ascii=False)
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_f32le',f'build/film_voice_{L}.wav'],input=out.tobytes(),check=True)
