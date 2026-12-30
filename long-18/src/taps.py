"""usage: taps.py LANG NAME   when the narrator says the counting words (config/words_NAME.json from voice.py lay) -> config/taps_LANG.json; after "while I stay silent" the taps go on alone, faster and faster."""
import sys,json,re,os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); G,L=sys.argv[1:3]; Z=json.load(open('config/times.json')); W=json.load(open(f'config/words_{L}.json'))['words']; C={'ru':('четыре','один','три','два','четыре'),'en':('four','one','three','two','four')}[G]; n=lambda w:re.sub(r'\W','',w).lower(); i=0; O={}
for l in open(f'config/phrases_{G}.txt'):
    _,k,t=l.rstrip('\n').split(' ',2); m=len([x for x in t.split() if re.search(r'\w',x)]); w=W[i:i+m]; i+=m
    if k in ('s039','s040','s058'): q=[x for x in w][-5:]; assert tuple(n(x[0]) for x in q)==C,q; O[k]=[round(x[1]+.03,2) for x in q]
    if k=='s041': e=w[-1][2]
def run(t,end,steps):
    o=[]
    for s in steps:
        if t+4*s>end: break
        o+=[round(t+j*s,2) for j in range(5)]; t+=5*s+.30
    return o
O['s041']=run(e+.35,Z['S']['s042']-.12,(.34,.27,.22,.19)); O['s058x']=run(O['s058'][-1]+.75,Z['S']['s059']-.1,(.24,.2)); json.dump(O,open(f'config/taps_{G}.json','w'),indent=0); print(O)
