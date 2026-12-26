"""names of sounds with a comma must be in quotes: sfxcheck.py file.yaml .. ; prints strange keys of sfx"""
import sys, yaml
OK = {"sound", "at", "level", "dur", "loop", "music_stop", "fade", "file", "gain", "pitch", "fade_in", "fade_out"}
bad = 0
for f in sys.argv[1:]:
    s = yaml.safe_load(open(f, encoding="utf-8"))
    for i, x in enumerate(s["scenes"], 1):
        for e in x.get("sfx") or []:
            k = set(e) - OK
            if k: bad += 1; print(f, "scene", i, e)
print("strange:", bad)
