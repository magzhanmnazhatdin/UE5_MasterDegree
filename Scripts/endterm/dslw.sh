#!/bin/bash
export MSYS_NO_PATHCONV=1
# usage: dslw.sh <assetPath> <dslfile>  -> writes DSL then compiles (errors listed) and saves
A="$1"; F="$2"
cat > C:/Users/magzh/AppData/Local/Temp/claude/s/642034234548/scratchpad/_w.py <<PY
A="$A"
CALLS=[("DSL","Write",{"assetPath":A,"dsl":"@file:$F"}),
       ("BT","CompileBlueprint",{"blueprint":{"refPath":A+"."+A.split("/")[-1]}}),
       ("ASSET","SaveAsset",{"assetPath":A})]
PY
timeout 600 python -I mcp_batch.py C:/Users/magzh/AppData/Local/Temp/claude/s/642034234548/scratchpad/_w.py
