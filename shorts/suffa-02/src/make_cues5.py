"""usage: make_cues5.py LANG -> config/cues_v5.json (picture cues taken from the master language)"""
import json,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); L=sys.argv[1]; D=json.load(open(f'{R}/config/words_v5_{L}.json'))
def w(x,n=0,end=False): return [q for q in D['words'] if q[0].strip('.,?!—…«»“”').lower()==x.lower()][n][2 if end else 1]
M={'ru':lambda:dict(m1=(w('десять')-.3,w('книгу',1)+.1),stum=w('запнулся'),m2=(w('десять',1)-.3,w('минут',1,True)+.5),half=w('половину'),joy=w('рассказал'),const=w('постоянные'),l1=w('полчаса')-.1,j1=(w('вспомнил',1)-.05,w('одиннадцать',0,True)),l2=w('десять',2)-.1,j2=(w('дня')-.1,w('пятнадцать',0,True)),say2=w('А',-1))}
json.dump({'cut':D['cut'],'end':D['end'],'from':L,**M[L]()},open(f'{R}/config/cues_v5.json','w'),indent=1); print(open(f'{R}/config/cues_v5.json').read())
