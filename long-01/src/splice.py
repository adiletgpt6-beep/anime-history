"""usage: splice.py rec.mp3 rec.json START_WORD COUNT take.mp3 A B MAXPAUSE   replaces COUNT words of a recording (index START_WORD) by the piece A..B (s) of a new take of the same voice; every cut lies in silence, pauses inside the piece longer than MAXPAUSE are shortened."""
import sys,json,subprocess as sp,numpy as np
R,J,i,c,K,a,b,mp=sys.argv[1:]; i,c=int(i),int(c); a,b,mp=map(float,(a,b,mp)); SR=48000; rd=lambda f:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy(); x=rd(R); W=json.load(open(J)); y=rd(K)[int((a-.05)*SR):int((b+.05)*SR)]
def quiet(z): k=480; e=np.array([np.sqrt((z[q:q+k]**2).mean()) for q in range(0,len(z)-k,k)]); return e<10**(-42/20)
q=quiet(y); g=[]; s=None
for k,v in enumerate(np.r_[q,False]):
    if v: s=k if s is None else s
    elif s is not None:
        if s>8 and k<len(q)-8 and (k-s)/100>mp: g.append((s,k))
        s=None
fa=int(.02*SR); fade=np.linspace(0,1,fa)
for s,k in reversed(g): h=mp/2*SR; p,r=int(s*480+h),int(k*480-h); y=np.r_[y[:p-fa],y[p-fa:p]*fade[::-1]+y[r-fa:r]*fade,y[r:]]
l=lambda z:np.percentile(np.abs(z),90); o0,o1=int(W[i][1]*SR),int(W[i+c-1][2]*SR); y*=l(x[o0:o1])/l(y); y[:fa]*=fade; y[-fa:]*=fade[::-1]
p0=int((W[i-1][2]+W[i][1])/2*SR); p1=int((W[i+c-1][2]+W[i+c][1])/2*SR); L=int(max(0,W[i][1]-.05)*SR)-p0; Q=p1-int((W[i+c-1][2]+.05)*SR); u=x.copy(); z=np.r_[u[:p0],u[p0:p0+max(0,L)],y,u[p1-max(0,Q):]]; d=(len(z)-len(x))/SR
s0=(p0+max(0,L))/SR+.05; e0=s0+len(y)/SR-.10; ls=[len(w[0]) for w in W[i:i+c]]; t=s0
for k in range(c): n=(e0-s0)*ls[k]/sum(ls); W[i+k][1:]=[round(t,3),round(t+n,3)]; t+=n
for w in W[i+c:]: w[1]=round(w[1]+d,3); w[2]=round(w[2]+d,3)
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','320k',R],input=z.astype(np.float32).tobytes(),check=True); json.dump(W,open(J,'w'),ensure_ascii=False); print('new piece',round(len(y)/SR,2),'s, recording longer by',round(d,2),W[i-1:i+c+1])
