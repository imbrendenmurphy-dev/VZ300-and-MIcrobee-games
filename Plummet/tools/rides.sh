#!/bin/bash
# films the rides given, or all (0-17): bash tools/rides.sh 2 3     seven shares at a time
cd "$(dirname "$0")/.."
R=${@:-$(seq 0 17)}
for r in $R; do for k in 0 1 2 3 4 5 6 7; do echo $r $k; done; done | xargs -P 7 -L 1 py tools/ride.py
for r in $R; do py tools/ride.py $r join; done
