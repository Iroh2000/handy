#!/bin/bash
# Проверка своего расширения без VS Code: сборка, хуки, снимок панели в невидимом Edge.
# Запуск из Git Bash: bash test/karkas.sh [lichnaya]   → снимок в %TEMP%/handy_test/karkas.png
CODE="$HOME/AppData/Local/Programs/Microsoft VS Code/Code.exe"
EDGE="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${HANDY_OUT:-$HOME/AppData/Local/Temp/handy_test}"
mkdir -p "$OUT"
rm -f "$OUT/karkas.png"
python -X utf8 "$ROOT/sborka.py" $1 || exit 1
export ELECTRON_RUN_AS_NODE=1
for f in "$ROOT"/build/extension/src/*.js "$ROOT"/build/extension/media/*.js; do
  "$CODE" --check "$(cygpath -m "$f")" || exit 1
done
"$CODE" "$(cygpath -m "$ROOT/test/karkas.js")" "$(cygpath -m "$ROOT/build/extension")" "$(cygpath -m "$OUT")" $1 || exit 1
unset ELECTRON_RUN_AS_NODE
"$EDGE" --headless=new --disable-gpu --no-first-run --allow-file-access-from-files \
  "--user-data-dir=$(cygpath -w "$OUT/profil")" --window-size=1640,840 --virtual-time-budget=60000 \
  "--screenshot=$(cygpath -w "$OUT/karkas.png")" "file:///$(cygpath -m "$OUT")/karkas.html" >/dev/null 2>&1 &
for i in $(seq 90); do [ -s "$OUT/karkas.png" ] && break; sleep 1; done
sleep 1
ls "$OUT/karkas.png"
