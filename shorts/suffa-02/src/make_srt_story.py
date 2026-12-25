"""words_story.json -> full synchronous Kyrgyz SRT (max ~5 words per cue)."""
import json,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); W=json.load(open(R+'/config/words_story.json'))['words']
cues=[];cur=[]
for i,x in enumerate(W):
    cur.append(x); n=sum(q[0]!='—' for q in cur); nxt=W[i+1][0] if i+1<len(W) else ''
    rest=0
    for q in W[i+1:]:
        rest+=q[0]!='—'
        if q[0][-1] in '.?!…»': break
    brk=x[0]in('саллам,','отуруп,','чыгарып,','атасы.','бергендер','окугандар')
    hold=any(q[0]=='саллаллаху' for q in cur) and not brk          # the blessing is never split
    if x[0][-1] in '.?!…»' or brk or not hold and (n>=4 and rest>1 and nxt!='—' and x[0]!='—') or not hold and n>=6 and nxt!='—': cues.append(cur);cur=[]
f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,int(t%60),round(t%1*1000)%1000)
o=''
for i,c in enumerate(cues):
    e=max(c[-1][2],c[0][1]+.9); e=min(e+.12,cues[i+1][0][1]-.01) if i+1<len(cues) else c[-1][2]+.3
    o+=f"{i+1}\n{f(c[0][1])} --> {f(e)}\n{' '.join(q[0] for q in c)}\n\n"
open(R+'/out/Suffa-02-KG-story.srt','w',encoding='utf-8').write(o); print(o)
