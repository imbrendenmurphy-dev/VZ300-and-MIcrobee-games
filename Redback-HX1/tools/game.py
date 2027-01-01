"""The campaign: eleven flights, what stands in each, and its words.  Places are dots and rows on the ground of that world (roofs: build.py lifts them)"""
import numpy as np
TANK, TRUCK, GUN, BOAT, RADAR, DRUM, FIRE, WRECK, _, MAN, BOSS, AMMO = range(1, 13); ASLEEP = 128
# name -> kind, drawing, how many hits, how long it takes to load (pictures; up to 31 more by chance), does its drawing turn with the way it goes
KINDS = dict(tank=(TANK, 'tank0', 3, 40, 1), truck=(TRUCK, 'truck0', 2, 0, 1), gun=(GUN, 'gun0', 2, 40, 0), boat=(BOAT, 'boat0', 3, 40, 1), drone=(BOAT, 'drone0', 2, 46, 1), radar=(RADAR, 'radar', 12, 0, 0), bunker=(RADAR, 'bunker', 18, 0, 0), mast=(RADAR, 'mast', 10, 0, 0), core=(RADAR, 'core', 16, 0, 0),
             drum=(DRUM, 'drum', 0, 0, 0), crate=(AMMO, 'crate', 0, 0, 0), fire=(FIRE, 'fire0', 0, 0, 0), man=(MAN, 'man0', 0, 0, 0), fort=(BOSS, 'fort', 50, 20, 0))
KINDS.update({'+' + n: (KINDS[n][0] | ASLEEP,) + KINDS[n][1:] for n in ('drone', 'tank')})      # not there until the command unit calls them
CAR1, PAD1, CAR2, PAD2 = (150, 560), (1452, 846), (168, 880), (800, 452)
def d(*p): return [('drum', x, y) for x, y in p]
# a thing: name, x, y, how it drives (1 up the right, 2 down the right, 3 down the left, 4 up the left; 0 stands), how far
def c(*p): return [('crate', x, y) for x, y in p]
WELLS = [('fire', 1090, 414), ('fire', 1130, 439)]
M = [
 dict(name='RED COAST', world='w1', start=CAR1, home=CAR1, go='SMASH THE THREE RADARS', all='ALL DOWN. FLY HOME',
      targets=[('radar', 560, 300), ('radar', 820, 420), ('radar', 1010, 760)], people=[],
      rest=[('gun', 512, 318), ('gun', 606, 292), ('tank', 566, 330, 2, 30), ('truck', 640, 385, 2, 40), ('gun', 972, 772), ('gun', 1050, 748), ('tank', 980, 742, 2, 24), ('tank', 860, 480, 2, 30), ('truck', 760, 520, 3, 30), ('tank', 740, 700, 2, 50), ('gun', 690, 800), ('truck', 780, 660, 2, 40), ('gun', 780, 440), ('boat', 236, 420, 2, 40), ('boat', 204, 690, 1, 40)] + WELLS + d((560, 720), (905, 498), (640, 836), (420, 396)) + c((700, 470), (900, 660)),
      says=['THREE RADARS WATCH THE COAST.', 'WHILE THEY TURN WE CANNOT LAND.', 'SMASH THEM AND YOU GET PAID.']),
 dict(name='BLACK WELLS', world='w1', start=CAR1, home=CAR1, go='LIFT OUT FIVE RIGGERS', all='ALL ABOARD. FLY HOME',
      targets=[('bunker', 1040, 340)], people=[(1040, 262), (1126, 282), (938, 306), (1190, 262), (1000, 400)],
      rest=[('gun', 1030, 272), ('gun', 1160, 296), ('drone', 980, 250, 2, 40), ('drone', 1090, 330, 1, 40), ('drone', 900, 320, 2, 40), ('truck', 920, 330, 1, 30), ('tank', 1060, 460, 2, 40), ('gun', 905, 292), ('tank', 700, 400, 2, 30), ('gun', 600, 350), ('tank', 1150, 330, 2, 24), ('boat', 236, 420, 2, 40)] + WELLS + d((905, 498), (1236, 366), (420, 396), (760, 300)) + c((860, 420), (1080, 480)),
      says=['VULCAN HOLDS THE OIL FIELD.', 'FIVE RIGGERS ARE HIDING THERE.', 'THE COMPANY PAYS BY THE HEAD.', 'HOVER TO LIFT. BOMB THE BUNKER.']),
 dict(name='THE CANYON', stage=1, world='s1', go='FOLLOW THE RIVER NORTH', all='', guns='gun drone tank gun drone'.split(), says=['THE SUPPLY LINE IS A CANYON.', 'GUNS ALL THE WAY TO THE TOP.', 'KEEP OFF THE WALLS.']),
 dict(name='THE CONVOY', world='w1', start=PAD1, home=PAD1, go='STOP ALL SIX TRUCKS', all='ROAD IS CLEAR. GO BACK',
      targets=[('truck', 1440, 606, 2, 90), ('truck', 1500, 745, 2, 110), ('truck', 1330, 570, 2, 60), ('truck', 1640, 862, 2, 120), ('truck', 1600, 640, 2, 60), ('truck', 1180, 330, 2, 70)], people=[],
      rest=[('tank', 1400, 600, 2, 80), ('tank', 1540, 780, 2, 80), ('drone', 1620, 820, 2, 60), ('drone', 1560, 620, 3, 60), ('tank', 1230, 590, 1, 30), ('boat', 1322, 690, 2, 12), ('boat', 1318, 440, 3, 12), ('gun', 1628, 634), ('gun', 1706, 574), ('gun', 1240, 350), ('tank', 1760, 880, 2, 40), ('gun', 1380, 700)] + d((1440, 660), (1236, 400), (1812, 824), (1700, 760)) + c((1560, 720), (1340, 620)),
      says=['SIX TRUCKS OF WARHEADS.', 'THEY MUST NOT REACH THE RIVER.', 'HIT THEM ON THE JUNGLE ROADS.']),
 dict(name='THE TEMPLE', world='w1', start=PAD1, home=PAD1, go='HIT 3 BUNKERS. LIFT 3 PEOPLE', all='THAT IS ALL. GO BACK',
      targets=[('bunker', 1560, 400), ('bunker', 1790, 360), ('bunker', 1940, 560)], people=[(1660, 640), (1812, 890), (1400, 470)],
      rest=[('gun', 1500, 372), ('gun', 1622, 364), ('tank', 1600, 430, 2, 40), ('drone', 1540, 350, 2, 50), ('drone', 1760, 400, 1, 50), ('gun', 1730, 380), ('gun', 1850, 380), ('drone', 1880, 580, 2, 50), ('gun', 1900, 600), ('gun', 1628, 654), ('tank', 1700, 660, 1, 36), ('tank', 1770, 872, 2, 30), ('drone', 1420, 440, 2, 40), ('gun', 1360, 480)] + d((1440, 660), (1700, 480), (1950, 720), (1500, 300)) + c((1580, 480), (1860, 640), (1560, 620)),
      says=['THREE BUNKERS LAUNCH THE DRONES.', 'ONE IS DUG IN BY THE OLD TEMPLE.', 'A SURVEY TEAM IS STILL THERE.', 'NO TEAM, NO MONEY.']),
 dict(name='THE STRAIT', stage=1, world='s2', go='CROSS THE STRAIT', all='', guns='boat drone gun boat drone'.split(), says=['NEW CONTRACT. TWICE THE MONEY.', 'THE SIGNAL COMES FROM THE NORTH.', 'CROSS IT LOW, BELOW THE CLIFFS.']),
 dict(name='ROOFTOPS', world='w2', start=CAR2, home=CAR2, go='SIX PEOPLE ON THE ROOFS', all='ALL ABOARD. FLY HOME',
      targets=[], roofs=6, rest=[('boat', 300, 820, 2, 40), ('boat', 260, 640, 2, 40), ('drone', 420, 700, 2, 60), ('drone', 560, 560, 1, 60), ('drone', 480, 420, 2, 60), ('drone', 640, 660, 2, 50), ('drone', 380, 560, 2, 40), ('boat', 520, 330, 2, 30), ('drone', 600, 380, 1, 40)] + d((520, 330), (420, 620), (620, 700)) + c((400, 800), (600, 480)),
      says=['THE SEA TOOK THIS CITY LONG AGO.', 'SIX PEOPLE LIVE ON ITS ROOFS.', 'WATCH YOUR SHADOW FOR THE HEIGHT', 'HOVER AND THEY WILL CLIMB UP.']),
 dict(name='DEAD AIR', world='w2', start=CAR2, home=PAD2, go='SILENCE THE FIVE MASTS', all='SILENCE. LAND ON THE SHORE',
      targets=[('mast', 420, 620), ('mast', 520, 330), ('mast', 620, 700), ('mast', 700, 250), ('mast', 560, 520)], people=[],
      rest=[('boat', 400, 640, 2, 30), ('boat', 250, 540, 2, 30), ('drone', 540, 360, 2, 40), ('drone', 660, 280, 2, 40), ('drone', 600, 680, 2, 40), ('drone', 540, 500, 1, 40), ('boat', 640, 730, 2, 30), ('drone', 440, 480, 2, 50), ('gun', 690, 270), ('tank', 860, 470, 2, 50), ('gun', 840, 430), ('boat', 300, 820, 2, 40)] + d((360, 740), (600, 420), (740, 620)) + c((460, 560), (650, 360)),
      says=['FIVE MASTS CARRY THEIR ORDERS.', 'DROP THEM AND THEY FIGHT BLIND.', 'THEN LAND ON THE FAR SHORE.']),
 dict(name='THE TRENCH', stage=1, world='s3', go='RUN THE TRENCH', all='', guns='gun gun drone tank drone'.split(), says=['A DITCH RUNS ROUND THE FOUNDRY.', 'IT IS FULL OF GUNS. STAY LOW.']),
 dict(name='THE FOUNDRY', world='w2', start=PAD2, home=PAD2, go='BREAK FIVE CORES. SAVE TWO', all='IT IS COOLING. GO BACK',
      targets=[('core', 900, 240), ('core', 1010, 760), ('core', 1130, 620), ('core', 1100, 260), ('core', 1240, 900)], people=[(860, 620), (1310, 720)],
      rest=[('gun', 870, 260), ('gun', 940, 250), ('tank', 960, 300, 2, 40), ('gun', 1060, 250), ('drone', 1140, 280, 2, 50), ('tank', 1000, 540, 1, 40), ('gun', 1160, 640), ('drone', 1080, 600, 2, 50), ('tank', 1000, 720, 1, 40), ('gun', 1050, 780), ('drone', 980, 780, 2, 40), ('gun', 1200, 910), ('gun', 1270, 880), ('tank', 1100, 890, 2, 50), ('drone', 880, 600, 2, 40), ('tank', 900, 480, 2, 40)] + d((940, 420), (1180, 520), (980, 860), (1200, 760)) + c((1000, 460), (1060, 700), (1150, 860)),
      says=['VULCAN BUILDS ITS ARMY HERE.', 'FIVE CORES KEEP THE METAL HOT.', 'TWO ENGINEERS WILL SHOW THE WAY.']),
 dict(name='IRON GENERAL', world='w2', start=PAD2, home=PAD2, go='DESTROY THE COMMAND UNIT', all='COMMAND IS DOWN. GO HOME',
      targets=[('bunker', 1130, 600), ('bunker', 1310, 600), ('fort', 1215, 640, 2, 30)], people=[],
      rest=[('drone', 1180, 680, 2, 40), ('drone', 1260, 660, 1, 40), ('gun', 1110, 560), ('gun', 1330, 560), ('tank', 1060, 520, 2, 40), ('drone', 980, 480, 2, 50), ('gun', 960, 540), ('tank', 1120, 680, 2, 40)] + [('+drone', 1100, 620, 2, 60), ('+drone', 1330, 640, 3, 60), ('+drone', 1215, 560, 2, 50), ('+drone', 1180, 740, 1, 50), ('+tank', 1150, 660, 2, 40), ('+tank', 1290, 620, 3, 40)] + d((1000, 480), (1180, 740), (1350, 680), (900, 470)) + c((1040, 540), (1260, 720), (1100, 640)),
      says=['ONE MACHINE COMMANDS THEM ALL.', 'HER SHIELD NEEDS BOTH BUNKERS.', 'FINISH IT, REDBACK, AND WE PAY.'])]
WAYS = [(330, 440), (440, 330), (560, 330), (640, 200), (860, 150), (1020, 220), (1110, 420), (905, 470), (760, 560), (770, 770), (1010, 768), (1170, 860), (1290, 570), (1470, 600), (1666, 625), (1560, 330), (1312, 120), (1302, 330), (1080, 620), (620, 920), (500, 720), (330, 700), (150, 560)]
MSG = dict(M_PRESS='PRESS FIRE', M_HITIT='THAT IS ONE', M_SAVED='ONE MORE ABOARD', M_DONE='MISSION COMPLETE', M_MAYDAY='MAYDAY', M_LOST='HX-1 DOWN', M_LAST='YOUR LAST HX-1', M_FUEL='FUEL IS LOW', M_PICK='FUEL ABOARD', M_AMMO='ROCKETS ABOARD', M_SHIELD='SHIELD UP. HIT THE BUNKERS', M_CALLS='SHE CALLS FOR HELP', M_GO='', M_ALL='')
WAYS_ = {}
def way(top, n=32):
    k = top[::7].tobytes()
    if k not in WAYS_: WAYS_[k] = way_(top, n)
    return WAYS_[k]
def way_(top, n):
    """a path up a flying stage: as far from everything high as it can keep -> n places, from the start on"""
    H, W = top.shape; bad = top >= 18; d = np.zeros((H, W))
    from PIL import Image, ImageFilter
    m = Image.fromarray((bad * 255).astype(np.uint8))
    for r in (5, 11, 17, 23, 31): d += np.array(m.filter(ImageFilter.MaxFilter(r))) > 0
    cost = d ** 2 + 60. * bad; cost[:, :22] += 50; cost[:, -22:] += 50; acc = cost[-1].copy(); back = np.zeros((H, W), np.int8)
    for y in range(H - 2, -1, -1):
        c = np.stack([np.pad(acc, 1, constant_values=1e9)[i:i + W] + (.3 if i != 1 else 0) for i in range(3)]); k = c.argmin(0); back[y] = k - 1; acc = c.min(0) + cost[y]
    x = int(acc.argmin()); path = [x]
    for y in range(0, H - 1): x = int(np.clip(x + int(back[y, x]), 0, W - 1)); path.append(x)
    ys = np.linspace(H - 120, 30, n).astype(int); return [(path[y], int(y)) for y in ys], path
