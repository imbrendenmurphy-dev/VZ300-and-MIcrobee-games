# XIBALBA - sprite art.  '.' = transparent, G green, Y yellow, B blue, R red
# (VZ mode 1, colour set 0).  Pixels show 2 wide x 3 tall, so art looks taller here
# than on screen by 1.5x: use tools/gfx.py --preview to see it at the right aspect.
# Every sprite faces RIGHT; left-facing copies are mirrored by gfx.py.

HERO = {
'stand': """
..YYY..
.RRRRRR
..RYYY.
...YY..
..RRRR.
..RRRY.
..RRY..
..YYY..
..Y.Y..
..R.RR.
""",
'run0': """
..YYY..
.RRRRRR
..RYYY.
...YY..
..RRRR.
.YRRRRY
..RRR..
..YYY..
.Y...Y.
RR....R
""",
'run1': """
..YYY..
.RRRRRR
..RYYY.
...YY..
..RRRR.
..RRRY.
..RRR..
..YYY..
...YY..
...RR..
""",
'run2': """
..YYY..
.RRRRRR
..RYYY.
...YY..
..RRRR.
.YRRRR.
..RRRY.
..YYY..
..Y..Y.
.RR..RR
""",
'run3': """
..YYY..
.RRRRRR
..RYYY.
...YY..
..RRRR.
..RRRY.
..RRR..
..YYY..
..YY...
..RR...
""",
'jump': """
..YYY..
.YYYYYY
..RYYY.
...YY.Y
.YRRRRY
..RRRR.
..RRR..
.YYYYY.
.Y...YR
RR.....
""",
'swing': """
...YY..
..YYY..
..YYY..
.YYYYYY
..RYYY.
..RRRR.
..RRRR.
..YYY..
..Y.Y..
..R.R..
""",
'fall': """
Y.YYY.Y
YYYYYYY
..RYYY.
...YY..
..RRRR.
..RRRR.
..RRR..
..YYY..
.Y...Y.
.R...R.
""",
'hurt': """
.......
.......
..YYY..
.YYYYYY
..RYYY.
.YRRRRY
..RRRR.
..YYYY.
.YY..YY
RR....R
""",
'keel': """
....YYY
..RRRRR
...RYYY
..YYY..
.RRRRY.
Y.RRR..
..RRR..
..YYYY.
.YY..Y.
RR...RR
""",
'fall1': """
..YYY..
.RRRRRR
..RYYY.
Y..YY.Y
YRRRRRY
..RRRR.
..RRR..
..YYY..
.Y..Y..
R...RR.
""",
'land': """
.......
..YYY..
.RRRRRR
..RYYY.
...YY..
.YRRRRY
..RRRR.
..YYY..
.YY.YY.
RR...RR
""",
'teeter': """
Y..YYY.
.YRRRRR
...RYYY
...YY..
..RRRR.
.RRRR..
Y.RRR..
..YYY..
..Y.Y..
..R.RR.
""",
'watch': """
..YYY..
.RRRRRR
..RYYY.
...YY..
..RRYYR
..RRR..
..RRR..
..YYY..
..Y.Y..
..R.RR.
""",
'tap': """
..YYY..
.RRRRRR
..RYYY.
...YY..
..RRRR.
..YYYY.
..RRR..
..YYY..
..Y..Y.
..R..RR
""",
}

# rolling log (seen end-on it 'rolls': the bark marks move)
# seen from behind (climbing) or lying flat: one copy does for both directions
HERO_BACK = {
'climb0': """
Y.YYY..
Y.YYYY.
.RRRRR.
.RRRRR.
..RRRR.
..RRRRY
..RRR.Y
..YYY..
..Y.YY.
..R..R.
""",
'climb1': """
..YYY.Y
.YYYY.Y
.RRRRR.
.RRRRR.
.RRRR..
YRRRR..
Y.RRR..
..YYY..
.YY.Y..
.R..R..
""",
'climbm': """
..YYY..
.YYYYY.
YRRRRRY
YRRRRRY
..RRRR.
..RRRR.
..RRR..
..YYY..
..Y.Y..
..R.R..
""",
'flat': """
.......
.......
.......
.......
.......
.......
...RRR..
.RRRRRRR
YYRRRRYY
RR.YY.RR
""",
'cheer': """
Y.YYY.Y
.YRRRY.
..RYY..
...Y...
..RRR..
..RRR..
..RRR..
..YYY..
.Y...Y.
RR...RR
""",
'dead0': """
.......
.......
.......
.......
.......
.......
..YYY..
.YYYYYY
YYRRRRYY
RRYYYYRR
""",
}

LOG = {
'log0': """
.RRRRRR.
RYRRRRYR
RRRRRRRR
.RRRYRR.
""",
'log1': """
.RRRRRR.
RRRYRRRR
RYRRRRYR
.RRRRRR.
""",
}

FIRE = {
'fire0': """
...Y....
..YR..Y.
.YRY.YR.
.YRRYRY.
YRRYRRRY
.RRRRRR.
""",
'fire2': """
..Y.....
.YR..Y..
.YRYYR..
YRRYRRY.
YRRRYRRY
.RRRRRR.
""",
'fire1': """
....Y...
.Y.YR...
.RYRRY..
YRRYRRY.
YRRRYRRY
.RRRRRR.
""",
}

COBRA = {
'cobra0': """
..YYY...
.YRYYY..
.YYYYY.R
...RR...
..YYY...
.YR.YRY.
YRYYRYYR
""",
'cobra2': """
........
...YYYY.
..YYRYYR
..RR....
..YY....
.YRYRY..
YRYYRYYR
""",
'cobra1': """
..YYY...
.YRYYYR.
.YYYYY..
...RR...
..YYY...
.YRY.YR.
YRYYRYYR
""",
}

CROC = {
'croc_shut': """
.GG.GG....
GYGGYGGGGG
GGGGGGGGGY
.GGGGGGGG.
""",
'croc_open': """
.GG.GG.GG.
GYGGYGGY..
GGGGGG....
GGGGGGGYY.
""",
}

SCORPION = {
'scorp0': """
.YY.....
Y..Y....
...Y.YY.
..YYYYYY
.Y.Y.Y.Y
""",
'scorp2': """
...YYY..
..Y...Y.
..Y...YY
..YYYYYY
.Y.Y.Y.Y
""",
'scorp1': """
YY......
..Y.....
...Y.YY.
..YYYYYY
..Y.Y.Y.
""",
}

BAT = {
'bat0': """
R......R
RR.RR.RR
.RRYYRR.
...RR...
""",
'bat2': """
........
RRRRRRRR
.RRYYRR.
...RR...
""",
'bat1': """
...RR...
.RRYYRR.
RR.RR.RR
R......R
""",
}

SPIDER = {
'spider0': """
Y..R..Y
.YRRRY.
YRRYRRY
.Y.R.Y.
""",
'spider1': """
.Y.R.Y.
YYRRRYY
.RRYRR.
Y.....Y
""",
}

EEL = {
'eel0': """
...GGG..
GGGGYGG.
.GG..GGG
""",
'eel1': """
.GGG....
GGYGGGG.
GGG..GG.
""",
}

TREASURE = {
'gold': """
........
..YYYYY.
.YYYYYYR
YYYYYYRR
RRRRRRR.
""",
'silver': """
........
..GGGGG.
.GYGGGGR
GGGGGGRR
RRRRRRR.
""",
'ring': """
...GG...
..GYYG..
...YY...
.YY..YY.
.YY..YY.
..YYYY..
""",
'bag': """
..R.R...
...R....
.YYYYY..
YYRYRYY.
YYYRYYY.
.YYYYY..
""",
'idol': """
.YYYY...
YRYYRY..
YYYYYY..
.YRRY...
YYYYYY..
.Y..Y...
""",
'mask': """
.GGGGG..
GYGGGYG.
GGGRGGG.
GRRRRRG.
.GGGGG..
""",
'crown': """
Y..Y..Y.
YY.Y.YY.
YYYYYYY.
YRYGYRY.
YYYYYYY.
""",
'chalice': """
YYYYYY..
YRRRRY..
.YYYY...
..YY....
..YY....
.YYYY...
""",
'gem': """
..GGG...
.GYGGG..
GGGGGGG.
.GGGGG..
..GGG...
...G....
""",
'jaguar': """
Y.Y.....
YYY...Y.
YRYYYY..
.YYYYY..
.Y.R.Y..
""",
}

BOULDER = {
'boulder0': """
..RRRR..
.RRYRRR.
RRYRRRRR
RRRRRYRR
RYRRRRRR
.RRRYRR.
..RRRR..
""",
'boulder1': """
..RRRR..
.RRRRYR.
RRRRRRRR
RRYRRRRR
RRRRRRYR
.RYRRRR.
..RRRR..
""",
}

FROG = {
'frog0': """
.R...R..
YRY.YRY.
YYYYYYY.
RYRRRYR.
Y.....Y.
""",
'frog2': """
.Y...Y..
YYY.YYY.
YYYYYYY.
YRRRRRY.
Y.RRR.Y.
""",
'frog1': """
.R...R..
YRYYYRY.
.YRRRY..
Y.YYY.Y.
Y.....Y.
""",
}

DROP = {
'drop': """
RRR
RYR
RR.
.R.
.R.
.Y.
""",
}

DART = {
'dart': """
RYYYY
""",
}

# Rio's spirit leaving for the underworld proper
GHOST = {
'ghost0': """
..YYY..
.RRRRRR
.Y.YY.Y
.YYYYY.
.YY.YY.
.YYYYY.
.YYYYY.
.Y.Y.Y.
""",
'ghost1': """
..YYY..
.RRRRRR
.Y.YY.Y
.YYYYY.
.YY.YY.
.YYYYY.
.YYYYY.
..Y.Y.Y
""",
}

# dizzy stars (and the sparkle on the gold at the end)
STARS = {
'stars0': """
.Y...R.
YYY.RRR
.Y...R.
""",
'stars1': """
.R...Y.
RRR.YYY
.R...Y.
""",
}

SPLASH = {
'splash0': """
Y......Y
.Y.YY.Y.
..Y..Y..
""",
'splash1': """
.Y....Y.
Y......Y
........
""",
}

# fruit: gives a heart back
FRUIT = {
'mango': """
...GG...
..GGR...
.YYRRR..
YYYYRRR.
YYYYRRR.
YYYRRR..
.YYRR...
""",
'banana': """
....RR..
...YY...
Y..YYY..
YY.YYYY.
YYYYYYY.
.YYYYYY.
..YYYR..
""",
'papaya': """
...G....
..GRG...
.RRRRR..
RRYYYRR.
RRYGYRR.
RRYYYRR.
.RRRRR..
""",
}

ICONS = {
'life': """
.YY.
YYYY
.RR.
.YY.
""",
}
