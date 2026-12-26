# take.sh FILE SHA NN...: unpack a pictures pack, show what the graft changes besides the pictures, graft, check
S="C:/Users/Asus/AppData/Local/Temp/claude/s/621530201585/scratchpad"; A="$S/claude-0/a/00000000-0000-0000-0000-000000000000/scratchpad/artifact-files/7b78e27c-6af8-42dd-8efb-7883c9816a0d"; f=$1; h=$2; shift 2
cd $S; python -I -X utf8 unpack2.py $A $f $f $h && python -I -X utf8 unpack2.py $A $f $f $h --go | tail -1 || exit 1
cd /d/creative-factory/creative-factory; P=projects/forty-millennia
for n in $@; do e=s1e$n; o=$P/episodes/$e/storyboard.yaml; .venv/Scripts/python.exe -X utf8 -m factory.stage2 graft $P/stage2/pictures/$e.yaml $o $S/w/$e.yaml && .venv/Scripts/python.exe -X utf8 $S/gdiff.py $o $S/w/$e.yaml | cut -c1-420; cp $S/w/$e.yaml $o; .venv/Scripts/python.exe -X utf8 -m factory.stage2 check $o; done
