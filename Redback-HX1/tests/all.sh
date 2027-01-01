#!/bin/bash
# bash tests/all.sh   builds, then runs every test side by side (about 10 s).  A failed build stops it.
set -e -o pipefail; cd "$(dirname "$0")/.."
py build.py nozip | grep "program\|drawings"
bash tests/go.sh play demo1 demo2 bot pieces | grep -v histogram | cut -c1-150
