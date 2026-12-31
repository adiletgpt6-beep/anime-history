"""Pictures of film 5. usage: art.py req OUT.json name...   -> request file for the image batch (prompts in config/art.txt, references by name; F: = film 1, S: = film 2, T: = film 3, W: = film 4)
                             art.py vid OUT.json name...   -> request file for the 480p clips (config/motion.txt)"""
import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__))+'/..'; JF=os.environ.get('JOBS',H+'/config/jobs.json'); J=json.load(open(JF)) if os.path.exists(JF) else {}
JO=lambda f:dict(re.findall(r'"file": "([\w.]+)\.png", "job": "([\w-]+)"',json.dumps(json.load(open(H+f))))); F1=JO('/../long-01/config/costs.json'); F2=json.load(open(H+'/../long-04/config/jobs.json')); F3=json.load(open(H+'/../long-18/config/jobs.json')); F_4=json.load(open(H+'/../long-23/config/jobs.json'))
A={}; OR=[]
for l in open(H+'/config/art.txt'):
    if l[0]!='#' and l.strip(): n,r,p=[x.strip() for x in l.split('|',2)]; A[n]=(r,p); OR.append(n)
ST='Finished 16:9 frame of a modern hand-drawn 2D anime feature film: bold clean dark ink outlines, crisp two-tone cel shading with deep shadows, painterly detailed background, cinematic light. '
RE='The reference pictures show the drawing style and, where the same person, ship or place is named, its look; make a completely new composition. '
NO=' Everybody is modestly dressed, natural correct hands and faces. The picture fills the whole frame. No text, no letters, no numbers, no signs, no speech bubbles, no logo, no frame, no black bars.'
ref=lambda x:F1[x[2:]] if x[:2]=='F:' else F2[x[2:]]['png'] if x[:2]=='S:' else F3[x[2:]]['png'] if x[:2]=='T:' else F_4[x[2:]]['png'] if x[:2]=='W:' else J[x]['png']
if __name__=='__main__':
    m,o,N=sys.argv[1],sys.argv[2],sys.argv[3:]; R=[]
    if m=='req':
        for n in N:
            r,p=A[n]; rs=[] if r=='-' else r.split(','); rs=rs or ['F:walkkid']; med=[{'role':'image','value':ref(x)} for x in rs]
            R.append({'index':OR.index(n),'params':{'model':'nano_banana_2','use_case':'film_story','prompt':ST+RE+p+NO,'aspect_ratio':'16:9','resolution':'2k','count':1,'medias':med}})
    else:
        V=dict([x.strip() for x in l.split('|',1)] for l in open(H+'/config/motion.txt') if l[0]!='#' and l.strip())
        for n in N: R.append({'index':OR.index(n),'params':{'model':'wan3_0','prompt':V[n]+' Hand-drawn anime, the drawing style and faces stay the same, gentle natural motion, static camera, no new objects, no text.','aspect_ratio':'16:9','resolution':'480p','duration':3,'generate_audio':False,'count':1,'medias':[{'role':'start_image','value':J[n]['png']}]}})
    json.dump({'requests':R},open(o,'w'),ensure_ascii=False); print(o,[(x['index'],n) for x,n in zip(R,N)])
