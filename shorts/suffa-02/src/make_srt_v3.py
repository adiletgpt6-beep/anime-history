"""usage: make_srt_v3.py LANG -> out/Suffa-02-LANG.srt (spoken text, synchronous)"""
import json,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); L=sys.argv[1]; V=sys.argv[2] if len(sys.argv)>2 else 'v3'; W=json.load(open(f'{R}/config/words_{V}_{L}.json'))['words']
BL={'саллаллаху','алейхи','ва','салляллаху','peace','blessings','be','upon'}; cues=[]; cur=[]
for i,x in enumerate(W):
    cur.append(x); n=sum(q[0]!='—' for q in cur); e=x[0][-1]; rest=next((k for k,q in enumerate(W[i+1:],1) if q[0][-1] in '.?!…»”'),0)
    if e in '.?!…»”' or (x[0] not in BL and (e==',' and n>=4 and rest>1 or n>=7 and rest>2 and x[0]!='—' and len(x[0])>3)): cues.append(cur); cur=[]
if cur: cues.append(cur)
i=0                                              # very short sentences join the next one
while i<len(cues)-1:
    if len(cues[i])<=2 and len(cues[i])+len(cues[i+1])<=6 and cues[i+1][0][1]-cues[i][-1][2]<.5: cues[i]+=cues.pop(i+1)
    else: i+=1
f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,int(t%60),round(t%1*1000)%1000); o=''
for i,c in enumerate(cues):
    e=max(c[-1][2]+.15,c[0][1]+1); e=min(e,cues[i+1][0][1]-.01) if i+1<len(cues) else e
    o+=f"{i+1}\n{f(c[0][1])} --> {f(e)}\n{' '.join(q[0] for q in c)}\n\n"
os.makedirs(R+'/out',exist_ok=True); open(f'{R}/out/Suffa-02{"-"+V if V!="v3" else ""}-{L.upper()}.srt','w',encoding='utf-8').write(o); print(o)
