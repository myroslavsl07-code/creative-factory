"""Takes every timelines_N.json that the artifact tool has saved to disk: new times go to script/timelines and to the authors in the cloud."""
import glob, json, shutil
from pathlib import Path
A = Path("/home/user/season/script/timelines"); B = Path("/mnt/project-files/season-1/authors/timelines"); done = []
for f in sorted(glob.glob("/tmp/claude-tool-results/*/mcp-claude-artifacts-blob-*.json"), key=lambda p: Path(p).stat().st_mtime):
    try: d = json.loads(Path(f).read_text(encoding="utf-8")).get("files", {})
    except Exception: continue
    for k, v in d.items():
        if k.startswith("timelines/") and isinstance(v, str):
            n = k.split("/")[-1]; p = A / n
            if not p.exists() or p.read_text(encoding="utf-8") != v: p.write_text(v, encoding="utf-8")
            if not (B / n).exists() or (B / n).read_text(encoding="utf-8") != v: shutil.copyfile(p, B / n); done.append(n)
print("new:", done, "| all:", sorted(q.stem for q in A.glob("*.json")))
