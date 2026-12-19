#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8
exec python3 -m unittest discover -s tests -v
