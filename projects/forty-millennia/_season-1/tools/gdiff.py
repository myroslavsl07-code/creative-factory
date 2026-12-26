"""gdiff.py OLD NEW: what a graft changes besides the pictures"""
import yaml,sys
a,b=[yaml.safe_load(open(p,encoding='utf-8')) for p in sys.argv[1:]]
print([(k,a.get(k),b.get(k)) if not isinstance(a.get(k),(list,dict)) else k for k in set(a)|set(b) if a.get(k)!=b.get(k) and k!='scenes'], len(a['scenes']),len(b['scenes']))
for i,(x,y) in enumerate(zip(a['scenes'],b['scenes']),1):
    for k in sorted(set(x)|set(y)):
        if k not in('visual','look') and x.get(k)!=y.get(k): print(i,k,x.get(k),'->',y.get(k))
for i,y in enumerate(b['scenes'],1):
    for s in y.get('sfx') or []:
        if set(s)-{'sound','at','level','dur','music_stop','fade','until','loop','name'}: print('ODD SOUND',i,s)
