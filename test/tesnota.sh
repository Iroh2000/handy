#!/bin/bash
# Замер тесноты на 24 панелях: доля времени с наложением (overlap) и с задетыми подписями (labels).
# Запуск после karkas.sh: bash test/tesnota.sh   → цифры на снимке %TEMP%/handy_test/tesnota.png
EDGE="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="${HANDY_OUT:-$HOME/AppData/Local/Temp/handy_test}"
rm -f "$OUT/tesnota.png"
python -X utf8 "$HERE/tesnota.py" "$(cygpath -m "$OUT")" || exit 1
"$EDGE" --headless=new --disable-gpu --no-first-run --allow-file-access-from-files \
  "--user-data-dir=$(cygpath -w "$OUT/profil2")" --window-size=900,440 --virtual-time-budget=60000 \
  "--screenshot=$(cygpath -w "$OUT/tesnota.png")" "file:///$(cygpath -m "$OUT")/tesnota.html" >/dev/null 2>&1 &
for i in $(seq 90); do [ -s "$OUT/tesnota.png" ] && break; sleep 1; done
sleep 1
ls "$OUT/tesnota.png"
