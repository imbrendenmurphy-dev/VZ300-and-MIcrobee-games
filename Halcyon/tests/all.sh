# every test of the game itself, four emulators at a time, and the whole game in one go (tests/journey.py, NOJ=1 leaves it out) beside them; results in build/t/done.txt
j() { n=$1; shift; (timeout 3000 "$@" > build/t/r_$n.txt 2>&1; echo "$n $?" >> build/t/done.txt) & P="$P $!"; }
w() { wait $P; P=; }
[ -n "$NOJ" ] || (timeout 3000 py tests/journey.py > build/t/r_journey.txt 2>&1; echo "journey $?" >> build/t/done.txt) &
J=$!; [ -n "$NOJ" ] && J=
export MOST=1500
for g in "works tie go lamp" "stair pipes kiln hold"; do for n in $g; do j w_$n py tests/whole.py $n; done; w; done
j vo1 py tests/voyage.py good plain; j vo2 py tests/voyage.py joy ideal; w
j vo3 py tests/voyage.py slow pieces; j vo4 py tests/voyage.py vz200 fat16; w
j vo5 py tests/voyage.py sc off; j vo6 py tests/voyage.py bus noise; w
j vo7 py tests/voyage.py zeros field rand; j kept py tests/kept.py; w
j le1 py tests/letters.py good vz200; j le2 py tests/letters.py slow pieces; w
j le3 py tests/letters.py joy field; j le4 py tests/letters.py fat16 plain off; w
NAMES=perpetua j isl py tests/isles.py; j soq py tests/soak.py quick; w
j title py tests/title.py; w
j wind py tests/wind.py; j hook py tests/hook.py; j hookb py tests/hook.py bazaar; w; j waves py tests/waves.py; w; j holds py tests/holds.py; j foes py tests/foes.py; j story py tests/story.py; j prove py tools/prove.py; w
j soak py tests/soak.py; w; j pl1 py tests/soak.py 1/2; w; j pl2 py tests/soak.py 2/2; w; j th py tests/thorns.py; w
j dm1 py tests/devmenu.py 1/2; w; j dm2 py tests/devmenu.py 2/2; w; j dms py tests/devsave.py; j dmb py tests/devboss.py; w
j poL py tests/polish.py light; j poD py tests/polish.py dev; j poM py tests/polish.py map; w
for g in "lamp paper by" "on to home soup" "beams" "leave" "leap" "barrel" "pick" "pickw"; do for n in $g; do j po_$n py tests/polish.py $n; done; w; done
for w in "skilled middling" "beginner lost"; do for k in 123 456; do WHO="$w" j sk_${w%% *}_$k py tests/skill.py $k 2; done; done; w; export MOST=40000; j cl_m py tests/clumsy.py middling; j cl_b py tests/clumsy.py beginner; w; export MOST=1500
j flm py tests/films.py plain both; w; j snd py tests/sound.py; w
[ -n "$J" ] && wait $J
echo END >> build/t/done.txt
