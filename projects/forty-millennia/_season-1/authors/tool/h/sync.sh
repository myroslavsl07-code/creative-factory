#!/bin/bash
# takes the newest places and heroes of the threads, rebuilds the manifest, looks for names declared twice
set -e; S=/home/user/season/scenes; P=/mnt/project-files/season-1/places; H=/mnt/project-files/season-1/heroes
cp /home/user/season/places/bg/*.webp $S/bg/ 2>/dev/null || true; cp -u $P/bg/*.webp $S/bg/ 2>/dev/null || true
for g in a b c; do [ -f $P/_pl_$g.js ] && cp $P/_pl_$g.js $S/_pl_$g.js; done
for g in a b; do [ -f $H/_he_$g.js ] && cp $H/_he_$g.js $S/_he_$g.js; done
node /home/user/season/h/mkman.mjs
node /home/user/season/h/dup.mjs
/home/user/venv/bin/python /home/user/season/h/fill.py
