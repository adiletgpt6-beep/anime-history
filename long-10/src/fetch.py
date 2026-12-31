"""usage: fetch.py png|mp4 HHMMSS WAIT 'index:job ...'   downloads finished jobs to GEN and writes config/jobs.json. The file name holds the second in which the job was created, so nearby seconds are tried."""
import sys,os,json,time,datetime as dt,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as TP
H=os.path.dirname(os.path.abspath(__file__))+'/..'; sys.path.insert(0,H+'/src'); import art
k,t0,wait,jobs=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4].split(); G=os.environ['GEN']; B=os.environ['CDN']; d0=dt.datetime.strptime(os.environ.get('DAY',dt.datetime.utcnow().strftime('%Y%m%d'))+t0,'%Y%m%d%H%M%S')
def get(url):
    try: return u.urlopen(u.Request(url,headers={'User-Agent':'curl/8'}),timeout=25).read()
    except Exception: return None
def head(url):
    try: return u.urlopen(u.Request(url,method='HEAD',headers={'User-Agent':'curl/8'}),timeout=15).status==200
    except Exception: return False
P=dict((art.OR[int(a)],b) for a,b in (x.split(':') for x in jobs)); end=time.time()+wait; ok={}
while P and time.time()<end:
    for n,j in list(P.items()):
        C=[f'{B}/hf_{(d0+dt.timedelta(seconds=s)).strftime("%Y%m%d_%H%M%S")}_{j}.{k}' for s in range(-3,int(os.environ.get("RG","60")))]
        with TP(40) as ex: r=[c for c,o in zip(C,ex.map(head,C)) if o]
        if r:
            b=get(r[0])
            if b: open(f'{G}/{n}.{k}','wb').write(b); ok[n]=j; del P[n]
    if P: time.sleep(4)
F=art.JF; J=json.load(open(F)) if os.path.exists(F) else {}
for n,j in ok.items(): J.setdefault(n,{})[k]=j
json.dump(J,open(F,'w'),indent=0,sort_keys=True); print('got',len(ok),'missing',P)
