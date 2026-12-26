"""web.py NN[:sec] ...: the copy for the page, 1080x1920, 30 fps, two passes, slow, not over 13 MB -> season1/page/web/s1eNN.mp4"""
import subprocess,sys,re
from pathlib import Path
from imageio_ffmpeg import get_ffmpeg_exe
F=get_ffmpeg_exe(); G=Path("D:/creative-factory/_season-1/gotovo"); O=Path("D:/creative-factory/_proba-li-yao/publish_approved/season1/page/web"); O.mkdir(exist_ok=True); T=Path(__file__).parent/"enc"
def make(n,size="",out=None,mb=12.8):
    s=G/f"s1e{n}.mp4"; o=out or O/f"s1e{n}.mp4"
    h,m,x=re.search(r"Duration: (\d+):(\d+):([\d.]+)",subprocess.run([F,"-i",str(s)],capture_output=True,text=True,errors="replace").stderr).groups(); d=int(h)*3600+int(m)*60+float(x)
    v=int((mb*1e6*8/d-130e3)*.99); vf=["-vf",f"scale={size}:flags=lanczos"] if size else []
    base=[F,"-y","-v","error","-i",str(s),*vf,"-r","30","-c:v","libx264","-preset","slow","-b:v",str(v),"-maxrate",str(v*3),"-bufsize",str(v*6),"-pix_fmt","yuv420p","-passlogfile",str(T/f"p{n}{size.replace(':','x')}")]
    subprocess.run(base+["-pass","1","-an","-f","null","NUL"],check=True); subprocess.run(base+["-pass","2","-c:a","aac","-b:a","128k","-movflags","+faststart",str(o)],check=True)
    b=o.stat().st_size; print(n,round(d,1),"s",round(b/1e6,2),"MB",v//1000,"kbit",flush=True)
    if b>13e6 and mb>11: return make(n,size,out,mb*12.8e6/b)      # the encoder overshot: once more, a little lower
    assert b<=13e6; return o
if __name__=="__main__":
    for n in sys.argv[1:]: make(n)
