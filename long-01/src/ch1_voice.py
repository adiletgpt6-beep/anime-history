"""usage: ch1_voice.py LANG raw.mp3 [ch1|ch23] -> build/CH_voice_LANG.wav + config/words_CH_LANG.json. Joins sit in the middle of quiet gaps, 70 ms fades, one constant room tone."""
import sys,os,json,importlib,subprocess as sp,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); os.chdir(H+'/..'); CH=sys.argv[3] if len(sys.argv)>3 else 'ch1'; M=importlib.import_module(CH+'_times'); T,SEC,FIRST=M.T,M.SEC,M.FIRST
L,RAW=sys.argv[1:3]; SR=48000; W=[]; tag=False
for w in json.load(open(f'config/raw_{CH}_{L}.json')):
    tag=tag or w[0][0]=='['
    if not tag: W.append(w)
    if w[0][-1]==']': tag=False
a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',RAW,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
K=480; env=np.array([np.sqrt((a[i:i+K]**2).mean()) for i in range(0,len(a)-K,K)]); idx=[[i for i,w in enumerate(W) if w[0]==x][n] for x,n in FIRST[L]]; assert idx==sorted(idx),idx
def gap(i):
    if i==0: return 0,0
    lo,hi=int((W[i-1][2]-.30)*100),int((W[i][1]+.12)*100); th=max(np.sort(env)[int(len(env)*.02)]*4,10**(-43/20)); q=env[lo:hi]<th; best=(0,0); s=None
    for k in range(len(q)+1):
        if k<len(q) and q[k]: s=k if s is None else s
        elif s is not None:
            if k-s>best[1]-best[0]: best=(s,k)
            s=None
    if best[1]-best[0]<3: m=lo+int(np.argmin(env[lo:hi])); return m/100,m/100
    return (lo+best[0])/100,(lo+best[1])/100
out=np.zeros(int(T*SR),np.float32); O=[]
for n,i in enumerate(idx):
    j=idx[n+1] if n+1<len(idx) else len(W); g0=gap(i); c0=sum(g0)/2 if i else 0; c1=sum(gap(j))/2 if j<len(W) else min(len(a)/SR,W[-1][2]+.25); d=SEC[n][1]-W[i][1]
    F=int(min(.07,max(.02,(g0[1]-g0[0])/2 if i else .07))*SR); s0,s1=max(0,int(c0*SR)-F//2),min(len(a),int(c1*SR)+F//2); x=a[s0:s1].copy(); r=np.sin(np.linspace(0,np.pi/2,F))**2; x[:F]*=r; x[-F:]*=r[::-1]; p=int((s0/SR+d)*SR); q=max(0,-p); x=x[q:]; p=max(0,p); x=x[:len(out)-p]; out[p:p+len(x)]+=x
    O+=[[w[0],round(w[1]+d,3),round(w[2]+d,3)] for w in W[i:j]]; print(SEC[n][0],W[i][0],'%.2f-%.2f'%(SEC[n][1],O[-1][2]),'gap %.2f'%(g0[1]-g0[0]))
json.dump({'end':T,'words':O},open(f'config/words_{CH}_{L}.json','w'),ensure_ascii=False)
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_f32le',f'build/{CH}_voice_{L}.wav'],input=out.tobytes(),check=True)
