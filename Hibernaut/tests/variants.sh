#!/bin/sh
# sh tests/variants.sh NAME: the whole quest on one kind of machine and card
cd "$(dirname "$0")/.."; S="sdspc 64"; N="sdlat 6000 500"
case $1 in
slow) set -- "sdlat 12000 900" "sdfrag 4" "fieldt 71364" "$S";;
vz200) set -- "machine vz200" "fieldt 70650" "$N" "$S";;
fat16) set -- "sdfat 16" "$N" "sdspc 64";;
sc) set -- "sdtype sc" "sdspc 8" "$N";;
joy) export JOY=1; set -- "joyif split" "$N" "$S";;
off|bus|noise|zeros) set -- "joyif $1" "$N" "$S";;
esac
WAY=${WAY:-full} timeout ${LIMIT:-112} py tests/quest.py "$@"
