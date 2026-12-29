"""usage: align.py raw.mp3 text.txt out.json [lang]   word times of a narration: whisper finds the words, the script text gives their spelling, silence gives exact edges."""
import sys,json,re,difflib,subprocess as sp,numpy as np
from faster_whisper import WhisperModel
A,TX,O=sys.argv[1:4]; LG=sys.argv[4] if len(sys.argv)>4 else 'ru'; txt=re.sub(r'\[[^\]]*\]','',open(TX).read()); S=[w for w in txt.split() if re.search(r'\w',w)]
m=WhisperModel('small',compute_type='int8'); hear=lambda **k:[(w.word.strip(),w.start,w.end) for s in m.transcribe(A,language=LG,word_timestamps=True,**k)[0] for w in s.words]; H=hear(initial_prompt=txt[:400],condition_on_previous_text=True)
n=lambda w:re.sub(r'[^\w]','',w.lower()).replace('ё','е'); a=[n(w) for w in S]; same=lambda H:difflib.SequenceMatcher(None,a,[n(w[0]) for w in H],autojunk=False).ratio()
if same(H)<.985: H=max(H,hear(condition_on_previous_text=False),key=same)      # whisper sometimes skips a passage that it was shown as a prompt
b=[n(w[0]) for w in H]; R=[None]*len(S); bad=[]
for t,i0,i1,j0,j1 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
    if t=='equal':
        for k in range(i1-i0): R[i0+k]=[H[j0+k][1],H[j0+k][2]]
    elif i1>i0:
        bad.append((' '.join(S[i0:i1]),' '.join(w[0] for w in H[j0:j1]))); s=H[j0][1] if j1>j0 else (R[i0-1][1] if i0 else 0); e=H[j1-1][2] if j1>j0 else (H[j1][1] if j1<len(H) else s+.3); L=np.cumsum([0]+[len(x)+1 for x in a[i0:i1]]); L=L/L[-1]
        for k in range(i1-i0): R[i0+k]=[s+(e-s)*L[k],s+(e-s)*L[k+1]]
x=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',A,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32); K=160; e=np.array([np.sqrt((x[i:i+K]**2).mean()) for i in range(0,len(x)-K,K)]); th=max(10**(-42/20),np.percentile(e,8)*3); q=e<th
# silences >= 0.18 s: snap the words around them to the real sound edges
s=None; G=[]
for i in range(len(q)+1):
    if i<len(q) and q[i]: s=i if s is None else s
    elif s is not None:
        if i-s>=18: G.append((s/100,i/100))
        s=None
for g0,g1 in G:
    c=[k for k in range(1,len(S)) if R[k-1][0]<g0 and R[k][1]>g1 and R[k][0]<g1+.35 and R[k][0]>g0-.45]
    if c: k=min(c,key=lambda k:abs((R[k-1][1]+R[k][0])/2-(g0+g1)/2)); R[k-1][1]=g0; R[k][0]=g1
json.dump([[w,round(r[0],3),round(r[1],3)] for w,r in zip(S,R)],open(O,'w'),ensure_ascii=False); print(len(S),len(H),'differences:',bad); print('silences',[(round(p,2),round(q_,2)) for p,q_ in G]); print(' '.join(f'{r[0]:.2f}:{w}' for w,r in zip(S,R)))
