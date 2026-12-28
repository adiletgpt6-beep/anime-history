"""usage: make_cues6.py LANG -> config/cues_v6.json (picture cues taken from the master language)"""
import json,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); L=sys.argv[1]; D=json.load(open(f'{R}/config/words_v6_{L}.json'))
def w(x,n=0,end=False): return [q for q in D['words'] if q[0].strip('.,?!:—…«»“”').lower()==x.lower()][n][2 if end else 1]
def ru():
    d0=w('десять',1); d1=w('дня',1,True); return dict(h1=w('полчаса'),h2=w('по'),w20=w('двадцать'),one=w('одни'),r1=(w('учили')-.1,w('подряд',1,True)+.35),others=w('другие'),d3=[d0-.1,d0+.55,d0+1.2],
    four=(w('через')-.05,w('изменилось',0,True)),j1=(w('вспомнили')-.05,w('одиннадцать',0,True)+.1),j2=(w('вторые'),w('пятнадцать',0,True)-.2),
    forget=(w('начинаем')-.4,w('забывать',0,True)+.5),walk=[(w('вспоминаем')-.25,w('потрудиться',0,True)+.2),(w('усилие')-.35,w('память',0,True)+.1)],const=w('постоянные'),
    no30=(w('полчаса',2)-.1,w('десять',2)-.05),lamps=[w('сегодня',1)-.05,w('завтра')-.05,w('послезавтра')-.05],
    small=[w('по'),w('три'),w('дня')],same=w('одинаковое'),no=w('нет')-.05,tie=w('почти'),first=w('первые'),second=w('вторые'),
    fewer=w('даже')-.06,deeds=w('делах'),tests=w('а',1)-.05,alike=w('похоже')-.1,little=w('понемногу')-.05,once=w('а',2)-.05)
M={'ru':ru}
json.dump({'cut':D['cut'],'end':D['end'],'from':L,**M[L]()},open(f'{R}/config/cues_v6.json','w'),indent=1); print(open(f'{R}/config/cues_v6.json').read())
