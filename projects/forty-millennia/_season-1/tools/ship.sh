# ship.sh NN sec: page files + local commit of a checked episode
S="C:/Users/Asus/AppData/Local/Temp/claude/s/621530201585/scratchpad"; D=D:/creative-factory/_proba-li-yao/publish_approved/season1/page; e=s1e$1
cp /d/creative-factory/_season-1/gotovo/view/$e.* $D/; cp $D/episodes.json $S/ep_prev.json; python -I -X utf8 $S/page.py $S/ep_prev.json $D/episodes.json $((10#$1))=$2; ls -l $D/$e* | cut -c25-
cd /d/creative-factory/creative-factory/projects/forty-millennia; for f in episodes/$e/storyboard.yaml scenes/eps/$e.js stage2/pictures/$e.yaml; do [ -f $f ] && git add $f; done; git commit -q -m "Episode $((10#$1)): pictures" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; git log --oneline | head -1
