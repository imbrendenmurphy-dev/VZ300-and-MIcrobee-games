#!/bin/bash
# bash tests/go.sh SCRIPT ...   runs vzemu scripts side by side (junk in memory at power-on), each one's output in turn
cd "$(dirname "$0")/.."; mkdir -p build/t
for t in "$@"; do (RANDRAM=3 ../VZonPC/vzemu.exe tests/$t.txt > build/t/$t.log 2>&1; echo "exit $?" >> build/t/$t.log) & done; wait
for t in "$@"; do echo "== $t"; grep -av "loaded\|DOS open\|SD card:" build/t/$t.log; done
