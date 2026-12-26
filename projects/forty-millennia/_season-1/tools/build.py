"""build.py s1eNN ...: one episode at a time: graft, check, make with the ready voice, checks of the video, copy + cover into gotovo"""
import sys,subprocess,re,json,shutil,time,msvcrt
from pathlib import Path
S=Path(__file__).parent; R=Path("D:/creative-factory/creative-factory"); P=R/"projects/forty-millennia"; OUT=Path("D:/creative-factory/_season-1/gotovo")
PY=str(R/".venv/Scripts/python.exe")
def main():
    import yaml
    OUT.mkdir(exist_ok=True); lock=open(S/"build.lock","a+b")
    while True:
        try: lock.seek(0); msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1); break
        except OSError: time.sleep(3)
    run=lambda *a: subprocess.run([PY,"-X","utf8",*a],cwd=R,capture_output=True,text=True,encoding="utf-8",errors="replace")
    for n in sys.argv[1:]:
        ep=P/"episodes"/n; sb=ep/"storyboard.yaml"; t0=time.monotonic()
        r=run("-m","factory.stage2","graft",str(P/f"stage2/pictures/{n}.yaml"),str(sb),str(sb)); 
        if r.returncode: print(n,"GRAFT",r.stdout[-800:],r.stderr[-500:]); continue
        b=t=sb.read_bytes().decode("utf-8")
        for x,y in (("electric shock, comic zap","electric zap, short"),("gulp, comic","man swallows loudly"),("boiler hisses and whistles in three voices, comic","steam hisses, kettle whistles")): t=t.replace(x,y)   # sounds earshot cannot build
        if t!=b: sb.write_bytes(t.encode("utf-8"))
        r=run("-m","factory.stage2","check",str(sb)); print(r.stdout.strip()[-1200:],flush=True)
        if r.returncode: print(n,"CHECK FAILED",r.stderr[-500:]); continue
        for attempt in (1,2):                        # a crashed browser leaves the build waiting for ever: stop it and try once more
            with open(S/f"build_{n}.log","w+b") as lf:
                pr=subprocess.Popen([PY,"-X","utf8",str(S/"make_voiced.py"),str(ep)],cwd=R,stdout=lf,stderr=subprocess.STDOUT)
                try: pr.wait(420); hung=False
                except subprocess.TimeoutExpired: subprocess.run(["taskkill","/T","/F","/PID",str(pr.pid)],capture_output=True); pr.wait(); hung=True
            log=(S/f"build_{n}.log").read_text(encoding="utf-8",errors="replace")
            if not hung: break
            print(n,"HUNG, stopped after 420 s, attempt",attempt,flush=True)
        (S/f"build_{n}.log").write_text(log,encoding="utf-8")
        d=re.findall(r"plan: (.*)",log); dirs=Path(d[0].strip()) if d else None
        for l in log.splitlines():
            if re.search(r"QA |ERROR|rendered:|lint issues|v01: \d",l): print("  ",l.strip()[:500])
        res=json.loads((dirs/"results.json").read_text(encoding="utf-8")).get("v01") if dirs and (dirs/"results.json").exists() else None
        if not res or "outputs" not in res: print(n,"NO VIDEO",log[-1500:]); continue
        mp4=dirs/"v01"/res["outputs"]["9x16"]; bad=[c["check"] for c in res["qa"]["checks"] if not c["ok"]]
        y=yaml.safe_load(sb.read_text(encoding="utf-8")); c=int(y["season"]["cover_scene"])
        a,b=res["shots"][c-1]["frames"]
        import importlib; st=y["scenes"][c-1].get("sheet_t"); k=min(b-2,a+int(st*30)) if isinstance(st,(int,float)) else int(a+(b-a)*0.6)
        import av
        with av.open(str(mp4)) as f:
            for i,fr in enumerate(f.decode(video=0)):
                if i==k: img=fr.to_image(); break
        name=n if not bad else n+"_QA"
        if bad: print(n,"QA NOT PASSED:",bad,"-> not copied"); img.save(S/f"{n}_cover.jpg",quality=92); continue
        for f,save in ((OUT/f"{n}.mp4",lambda p: shutil.copyfile(mp4,p)),(OUT/f"{n}.jpg",lambda p: img.save(p,quality=93))):
            save(f)
        V=OUT/"view"; V.mkdir(exist_ok=True); sys.path.insert(0,str(R)); from factory.common import ffmpeg_exe as get_ffmpeg_exe
        crf=28   # the page holds 256 MB for the whole season
        while True:                                  # the copy to look at: 720x1280, not more than 28 MB
            subprocess.run([get_ffmpeg_exe(),"-y","-v","error","-i",str(mp4),"-vf","scale=720:1280:flags=lanczos","-c:v","libx264","-preset","slow","-crf",str(crf),"-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",str(V/f"{n}.mp4")],check=True)
            if (V/f"{n}.mp4").stat().st_size<=28*2**20: break
            crf+=1
        img.resize((720,1280)).save(V/f"{n}.jpg",quality=88); print("   view",round((V/f"{n}.mp4").stat().st_size/2**20,1),"MB crf",crf)
        print(n,"READY",round(res.get("duration") or 0,2),"s of video, built in",round(time.monotonic()-t0),"s, cover scene",c,"run",dirs.name,flush=True)
if __name__=="__main__": main()
