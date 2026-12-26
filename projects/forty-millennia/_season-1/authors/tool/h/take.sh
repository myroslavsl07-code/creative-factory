#!/bin/bash
# take.sh K N [N ..]: takes finished episodes from out/, checks them, packs them as ship/pictures_K.json
K=$1; shift; O=/mnt/project-files/season-1/authors/out; S=/home/user/season; cd $S
for n in "$@"; do i=s1e$(printf %02d $n); ( cp $O/$i/$i.yaml ep/; [ -f $O/$i/$i.js ] && cp $O/$i/$i.js scenes/eps/; { echo "== $i"; ls $O/$i | tr '\n' ' '; echo; s2 check ep/$i.yaml 2>/dev/null; python3 h/sfxcheck.py ep/$i.yaml | tail -2; /home/user/venv/bin/python h/imgcheck.py $n; python3 h/platecheck.py ep/$i.yaml; [ -f $O/$i/$i.js ] && node --check $O/$i/$i.js; } > /tmp/take_$i.txt 2>&1 ) & done; wait
for n in "$@"; do cat /tmp/take_s1e$(printf %02d $n).txt; done
/home/user/venv/bin/python h/pics.py $K "$@"
