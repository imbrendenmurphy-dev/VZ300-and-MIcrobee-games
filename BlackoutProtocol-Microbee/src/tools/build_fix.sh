#!/bin/bash
# build.ps1, turning out-of-range JR / DJNZ into JP as sjasmplus reports them
cd "$(dirname "$0")/.."
for k in $(seq 1 25); do
  o=$(powershell -NoProfile -ExecutionPolicy Bypass -File build.ps1 2>&1 | tr -d '\r')
  l=$(echo "$o" | grep -oE '[a-z0-9]+\.asm\([0-9]+\): error: \[(JR|DJNZ)\]' | head -1)
  [ -z "$l" ] && break
  f=src/${l%%(*}; n=${l#*(}; n=${n%%)*}
  if [[ $l == *JR* ]]; then sed -i "${n}s/\bjr\b/jp/" $f; else sed -i -E "${n}s/djnz +([^ ;]+)/dec b\n        jp nz,\1/" $f; fi
  echo "far branch: $f:$n"
done
echo "$o" | grep -iE 'error|COM:|assert|Traceback|unreach' ; grep -E '^(code_end|vars_end|ovl_run_end|ovl2_run_end|ovl3_run_end):' build/game.sym
