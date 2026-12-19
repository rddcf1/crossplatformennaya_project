#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "$#" -eq 0 ]; then echo 'Usage: sh run.sh TASK [arguments]'; exit 1; fi
case "$1" in
  10) [ -x build/task10 ] || sh build.sh; exec ./build/task10 ;;
  11) echo 'Run: python3 -m http.server 8000 --directory web'; echo 'Then open http://localhost:8000 and press the task 11 button.' ;;
  *) [ -x build/pract4 ] || sh build.sh; exec ./build/pract4 "$@" ;;
esac
