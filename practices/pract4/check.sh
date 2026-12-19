#!/bin/sh
set -eu
cd "$(dirname "$0")"
sh build.sh
python3 tests/test_pract4.py
