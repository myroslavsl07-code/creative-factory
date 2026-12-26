"""page.py IN OUT n=sec ...: marks episodes ready"""
import json,sys
d=json.load(open(sys.argv[1],encoding='utf-8'))
for a in sys.argv[3:]:
    n,s=a.split('='); e=next(x for x in d if x['n']==int(n)); e['ready']=True; e['sec']=float(s)
open(sys.argv[2],'w',encoding='utf-8',newline='\n').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in d)+'\n]\n'); print([ (x['n'],x['sec']) for x in d if x['ready']])
