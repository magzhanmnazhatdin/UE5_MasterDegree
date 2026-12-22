#!/bin/bash
# usage: tidy.sh            clean and lay out every game Blueprint
#        tidy.sh check      only count overlaps
#        tidy.sh NAME ...   limit to these assets
cd "$(dirname "$0")"
F="exec(open('D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm/tidy_graphs.py',encoding='utf-8').read(),{**globals(),"
if [ "$1" = check ]; then A="'TIDY_CHECK':True"; elif [ -n "$1" ]; then A="'TIDY_ONLY':'$*'.split()"; else A=""; fi
timeout 100 python -I ue.py -c "$F$A})
s=open('D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json').read()
s"
