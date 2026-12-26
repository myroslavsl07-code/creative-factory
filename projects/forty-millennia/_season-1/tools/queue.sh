# queue.sh NN...: build, sheets, page copy, one episode after another; a line per episode in done.txt
S="C:/Users/Asus/AppData/Local/Temp/claude/s/621530201585/scratchpad"; cd /d/creative-factory/creative-factory
for n in $@; do bash $S/go.sh $n > $S/q_$n.log 2>&1; grep -q "READY" $S/q_$n.log && .venv/Scripts/python.exe -X utf8 $S/web.py $n >> $S/q_$n.log 2>&1; grep -E "READY|HUNG|QA NOT|NO VIDEO|FAILED|MB [0-9]+ kbit" $S/q_$n.log; echo "$n finished $(date +%H:%M)" | tee -a $S/done.txt; done
