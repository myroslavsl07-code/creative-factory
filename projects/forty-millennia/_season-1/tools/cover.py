"""cover.py s1eNN SECOND: cover of a ready episode from that second; the viewing one up to 150 KB"""
import sys,subprocess,io
from pathlib import Path
from PIL import Image
G=Path('D:/creative-factory/_season-1/gotovo'); n,t=sys.argv[1:3]
b=subprocess.run(['ffmpeg','-v','error','-ss',t,'-i',str(G/f'{n}.mp4'),'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True,check=True).stdout
im=Image.open(io.BytesIO(b)).convert('RGB'); im.save(G/f'{n}.jpg',quality=92); s=im.resize((720,1280),Image.LANCZOS)
for q in range(88,40,-4):
    s.save(G/'view'/f'{n}.jpg',quality=q,optimize=True)
    if (G/'view'/f'{n}.jpg').stat().st_size<=150*1024: break
print(n,q,(G/'view'/f'{n}.jpg').stat().st_size)
