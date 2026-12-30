#!/bin/sh
# Handy: remembers what a Claude Code session is doing. Reads nothing, prints nothing.
[ -n "$CLAUDE_CODE_SESSION_ID" ] || exit 0
dir="$(dirname "$0")/sessions"
file="$dir/$CLAUDE_CODE_SESSION_ID"
state="$1"
# every helper takes a numbered folder: making and removing one is safe when several start at once
slots="1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20"
dismiss() { for n in $slots; do [ -d "$file.$n" ] && rmdir "$file.$n" 2>/dev/null; done; }
if [ "$1" = end ]; then
  rm -f "$file" "$file.stop" 2>/dev/null
  dismiss
  exit 0
fi
mkdir -p "$dir" 2>/dev/null
case "$1" in
  helper)
    for n in $slots; do mkdir "$file.$n" 2>/dev/null && exit 0; done
    exit 0 ;;
  helper-done)
    for n in $slots; do rmdir "$file.$n" 2>/dev/null && exit 0; done
    exit 0 ;;
  after) # a tool that reports after the user pressed Stop must not wake Handy up
    [ -e "$file.stop" ] && exit 0
    state=working ;;
  stopped)
    { : > "$file.stop"; } 2>/dev/null
    dismiss
    state=idle ;;
  *) rm -f "$file.stop" 2>/dev/null ;;
esac
{ printf '%s "%s"\n' "$state" "$CLAUDE_PROJECT_DIR" > "$file"; } 2>/dev/null
exit 0
