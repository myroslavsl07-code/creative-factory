"""listen.py NN...: recognise the speech in the finished film (all sounds on) and in the clean voice, compare with the subtitles. Local only."""
import sys,json,subprocess,re,difflib,os,glob
import numpy as np
from pathlib import Path
R=Path('D:/creative-factory/creative-factory'); P=R/'projects/forty-millennia'; G=Path('D:/creative-factory/_season-1/gotovo'); O=Path(__file__).parent/'listen'
for d in glob.glob(str(R/'.venv*/Lib/site-packages/torch/lib'))+glob.glob(str(R/'.venv*/Lib/site-packages/nvidia/*/bin')):
    os.add_dll_directory(d); os.environ['PATH']=d+os.pathsep+os.environ['PATH']
os.environ['HF_HUB_OFFLINE']='1'
from faster_whisper import WhisperModel
M=WhisperModel('large-v3',device='cuda',compute_type='int8_float16')
def load(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',str(f),'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,'f4').copy()
def hear(x,off=0):
    s,_=M.transcribe(x,language='ru',beam_size=5,condition_on_previous_text=False,word_timestamps=True,vad_filter=False,temperature=0)
    return [(w.word.strip(),round(w.start+off,2),round(w.end+off,2),round(w.probability,2)) for g in s for w in (g.words or [])]
norm=lambda w: re.sub(r'[^а-яa-z0-9]','',w.lower().replace('ё','е'))
def match(want,got):
    """for each wanted word the best thing heard at its place, and how alike"""
    a=[norm(w) for w in want]; b=[norm(g) for g in got]; out=[None]*len(a)
    sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
    for op,i1,i2,j1,j2 in sm.get_opcodes():
        for i in range(i1,i2):
            if op=='equal': out[i]=(1.0,b[j1+i-i1]); continue
            c=b[j1:j2]; best=(0.0,' '.join(c))
            for n in range(len(c)):
                for m in range(n+1,min(len(c),n+3)+1):
                    t=''.join(c[n:m]); r=difflib.SequenceMatcher(None,a[i],t).ratio()
                    if r>best[0]: best=(r,' '.join(c[n:m]))
            j=''.join(c); k=''.join(a[i1:i2])
            if j==k: best=(1.0,j)
            out[i]=(round(best[0],2),best[1])
    return out
for n in sys.argv[1:]:
    e=f's1e{n}'; T=json.load(open(P/f'episodes/{e}/voice/timeline.json',encoding='utf-8')); mp=G/f'{e}.mp4'
    mix=load(mp); vo=load(P/f'episodes/{e}/voice/voice.wav'); W=[w for w in T['words'] if norm(w['text'])]; txt=[w['text'] for w in W]
    fm=hear(mix); fv=hear(vo); am=match(txt,[g[0] for g in fm]); av=match(txt,[g[0] for g in fv]); rows=[]
    for s in T['voice_spans']:
        ix=[i for i,w in enumerate(W) if s['start']-.05<=(w['start']+w['end'])/2<=s['end']+.05]
        bad=[i for i in ix if am[i][0]<.8]
        if not bad: continue
        a,b=max(0,s['start']-.35),s['end']+.4; cut=lambda x:x[int(a*16000):int(b*16000)]
        sm_=hear(np.concatenate([np.zeros(4800,'f4'),cut(mix),np.zeros(8000,'f4')])); sv=hear(np.concatenate([np.zeros(4800,'f4'),cut(vo),np.zeros(8000,'f4')]))
        t=[txt[i] for i in ix]; cm=match(t,[g[0] for g in sm_]); cv=match(t,[g[0] for g in sv])
        for i in bad:
            k=ix.index(i); 
            rows.append(dict(ep=int(n),t=W[i]['start'],word=txt[i],line=s['text'],mix_full=am[i],mix_cut=cm[k],voice_full=av[i],voice_cut=cv[k],heard_mix=' '.join(g[0] for g in sm_),heard_voice=' '.join(g[0] for g in sv)))
    json.dump(dict(rows=rows,film=mp.stat().st_mtime,words=len(W),full=fm,full_voice=fv),open(O/f'{e}.json','w',encoding='utf-8'),ensure_ascii=False)
    hard=[r for r in rows if max(r['mix_full'][0],r['mix_cut'][0])<.8]
    print(f'== {n}: words {len(W)}, unsure {len(rows)}, not heard in either pass {len(hard)}',flush=True)
    for r in hard: print(f"  {r['t']:.2f} «{r['word']}» in «{r['line']}» | film: {r['heard_mix']} | voice: {r['heard_voice']} | voice ok {max(r['voice_full'][0],r['voice_cut'][0])}",flush=True)
