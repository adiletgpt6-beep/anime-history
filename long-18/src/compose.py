"""usage: compose.py LANG OLDDIR TAKEDIR OUTDIR   the text was corrected after the recording: unchanged phrases stay from OLDDIR (1..6), changed ones come from the new takes TAKEDIR/A, B (config/takes.txt).
Cuts are made in the silence between phrases, takes are brought to the loudness of the part around them. -> OUTDIR/1..6.mp3 + .json"""
import sys,os,json,re,subprocess as sp,numpy as np
G_,OD,TD,OUT=sys.argv[1:5]; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); os.makedirs(OUT,exist_ok=True); SR=44100; cnt=lambda t:len([x for x in t.split() if re.search(r'\w',x)]); rows=lambda f:[l.rstrip('\n').split(' ',2) for l in open(f) if l.strip()]; PT={0:1,11:2,20:3,32:4,42:5,52:6}
rd=lambda f:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
def load(d,n): a=rd(f'{d}/{n}.mp3'); K=441; e=np.array([np.sqrt((a[i:i+K]**2).mean()) for i in range(0,len(a)-K,K)]); return a,json.load(open(f'{d}/{n}.json')),e,max(10**(-42/20),np.percentile(e,8)*3),np.percentile(e[e>10**(-40/20)],70)
A={**{str(i):load(OD,i) for i in range(1,7)},**{t:load(TD,t) for t in 'AB'}}; src=dict(l.split() for l in open('config/takes.txt')); W={}      # key -> (recording, first word, last word)
g=1; i={}
for p,k,t in rows(f'config/v1/phrases_{G_}.txt'): g=PT.get(int(p),g); n=str(g); a=i.get(n,0); i[n]=a+cnt(t); W[('old',k)]=(n,a,i[n])
N=rows(f'config/phrases_{G_}.txt'); i={}
for p,k,t in N:
    if src[k]!='old': n=src[k]; a=i.get(n,0); i[n]=a+cnt(t); W[('new',k)]=(n,a,i[n])
for n in 'AB': assert i[n]==len(A[n][1]),(n,i[n],len(A[n][1]))
def edge(n,t,side):          # how much of the silence at time t can be kept
    e,th=A[n][2],A[n][3]; j=int(t*100); m=0; s=1 if side>0 else -1
    while m<45 and 0<=j+s*(m+3)<len(e) and e[j+s*(m+3)]<th: m+=1
    return min(m+3,45)/100
def endt(n,b):               # true end of word b-1: a soft last sound (-сь, -ce) may stand behind a tiny pause
    w,e,th=A[n][1],A[n][2],A[n][3]; t=w[b-1][2]; lim=min((w[b][1]-.06) if b<len(w) else len(e)/100,t+.6); j=last=int(t*100)
    while j<int(lim*100) and j-last<=30:
        if e[j]>=th: last=j
        j+=1
    return max(t,(last+1)/100) if last>int(t*100) else t
g=1; P={}
for p,k,t in N: g=PT.get(int(p),g); P.setdefault(g,[]).append((k,)+W[('old' if src[k]=='old' else 'new',k)])
for g,L in P.items():
    R=[]
    for k,n,a,b in L:
        if R and R[-1][0]==n and R[-1][2]==a: R[-1][2]=b
        else: R.append([n,a,b])
    o=[]; J=[]; pos=0; ref=A[str(g)][4]
    for x,(n,a,b) in enumerate(R):
        s,w=A[n][0],A[n][1]; t0,t1=w[a][1],endt(n,b); l=edge(n,t0,-1) if x else min(t0,.5); r=edge(n,t1,1); l,r=max(.03,min(l,.30)),max(.05,min(r,.30)); y=s[max(0,int((t0-l)*SR)):int((t1+r)*SR)]*(1 if n==str(g) else ref/A[n][4]); f=int(.025*SR); y=y.copy(); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f)
        pad=max(0,.5-l-(0 if not x else rr)) if x else 0; o+=[np.zeros(int(pad*SR),np.float32),y]; pos+=pad; J+=[[q[0],round(q[1]-t0+l+pos,3),round(q[2]-t0+l+pos,3)] for q in w[a:b]]; pos+=len(y)/SR; rr=r
    y=np.concatenate(o+[np.zeros(SR//3,np.float32)]); sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','192k',f'{OUT}/{g}.mp3'],input=y.astype(np.float32).tobytes(),check=True); json.dump(J,open(f'{OUT}/{g}.json','w'),ensure_ascii=False); print(g,round(len(y)/SR,1),R)
