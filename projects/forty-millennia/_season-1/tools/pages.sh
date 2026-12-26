# pages.sh: rebuild both page lists from the web copies that are shipped (ready in episodes.json and present in web/)
S="C:/Users/Asus/AppData/Local/Temp/claude/s/621530201585/scratchpad"; G=D:/creative-factory/_proba-li-yao/publish_approved/season1/page
n=$(python -I -X utf8 -c "import json,os;G='$G';print(*[e['n'] for e in json.load(open(G+'/episodes.json',encoding='utf-8')) if e['ready'] and os.path.exists(G+'/web/s1e%02d.mp4'%e['n'])])")
python -I -X utf8 $S/parts.py https://claude.ai/artifact/KnQBfdpebdVYYhHWVLWvfP $n
