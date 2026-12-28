"""The rules: who says and does what, and when.  Every place (tools/areas.py) has lists of them.
A rule: (conditions, words, deeds).  Conditions: flags by name, ! before one: if it is not up; NIGHT, HIGH (the tide), P20 (that many pearls), BAG (a soupfish), CLEAR (no creature left); '' always.
Words: pages of up to three lines of 30 letters, as lists, or one string that is broken into lines here (| a new page), or the name of one in SAID.  Deeds: see DEEDS.  The first rule that fits is carried out."""
import textwrap
FLAGS = 'CONCH SWORD LENS LIT GULL _5 _6 _7 ROD ASKED HOB NOB PEN LETTER TOM STAMP'.split() + 'HOME SUN STILL HOOK SAIL LANTERN ANCHOR M1 M2 M3 M4 M5 EBB'.split()          # tools/areas.py adds more with flag()
def flag(n):
    if n not in FLAGS: FLAGS.append(n); assert len(FLAGS) <= 119
    return FLAGS.index(n)
PLACEN = 18; at = lambda x, y: y << 8 | x
SEA = dict(m_start=' SPACE SAILS IN. CATCH THE CURLS', m_dark='  HOME IS WHERE IT IS DARKEST', m_calm='     THE WIND LIES DOWN', m_none='', m_pearl='  THREE PEARLS! THAT MAKES 00', m_bird='  TUPPENCE FLIES AHEAD: FOLLOW!', m_light=' TWO FLASHES AND A REST. HOME.', m_clean='       SAIL IN! CLEAN LANDING', m_edge='  NOTHING OUT HERE BUT MORE SEA', m_dusk='  THE SUN GOES DOWN. NO HURRY.', m_dawn='  THE SUN COMES UP. IT CAN SWIM', m_norod='  A FISH! IF ONE HAD A ROD ...')
PANEL = dict(ti_new='          SPACE: BEGIN', ti_go=' SPACE: SAIL ON   N: START ANEW', t_ebb='     THE SEA GOES OUT TO LOOK', t_flow='    THE SEA REMEMBERS THE WAY', t_dusk='     THE SUN GOES TO BED', t_dawn='  MORNING, AND THE SEA IS AWAKE', t_still='    EVERYTHING HOLDS ITS BREATH', t_deaf='    NOTHING HERE MINDS A CONCH', t_vent=' A WIND, BUT NOTHING TO CATCH IT')
PROMPTS = ['SPACE: SAIL', 'SPACE: FISH', 'SPACE: HOOK']
FISHING = dict(p_all='   ALL FOUND HERE', p_dark=' SOUPFISH ONLY BITE AFTER DARK', p_idle='MOVE THE LURE.      RETURN: HOME', p_bite='         STRIKE! SPACE!', p_soon='  TOO SOON. IT LEAVES, OFFENDED', p_late='   IT LETS GO. IT WAS ONLY FOOD', p_slack='    THE LINE HANGS. SO DOES IT', p_snap='      THE LINE SNAPS. PING.', p_got='                   SPACE: ONWARD', p_reel=' HOLD SPACE     LINE ', p_run=' IT PULLS!      LINE ', p_course='  ? ? ?       SPACE: SET COURSE', p_nomap='  NO MAP YET, ONLY THE FISH BOOK', p_book=' FISH 0 OF 8        SPACE: BACK')
SAID = dict(
    t_begin=[['MORNING ON CALLOW.', 'NO LAMP LAST NIGHT. NAN IS UP', 'ALREADY, AND HAS OPINIONS.'], ['TUPPENCE IS UP, TOO: YOUR', 'KINGFISHER. SHE IS DOWN BY THE', 'BOAT, BEING IMPORTANT.']],
    t_nan1=[['MERRIN! A GULL HAS HAD THE', "GLASS OUT OF YOUR LAMP. I SAID", "SHOO. IT DIDN'T CARE FOR IT."], ['IT WENT EAST, TO GULL ROCK.', 'WHERE ELSE WOULD IT GO?'], ["TAKE YOUR GRANDAD'S CONCH.", 'BLOW IT, AND THE SEA GOES OUT.', 'BLOW AGAIN, AND IT IS SORRY.']],
    t_conch=[['THE CONCH! RETURN BLOWS IT.', 'IT SMELLS OF GRANDAD AND FISH.']],
    t_nan2=[['HE LEFT HIS SWORD ON THE REEF,', 'SOUTH OF US, UNDER THE WATER.', 'SO NOBODY WOULD TRIP ON IT.'], ['YOU WILL WANT THE SEA OUT OF', 'THE WAY FOR THAT.']],
    t_nan3=[['THAT IS HIS SWORD. MIND THE', 'CRABS ON GULL ROCK: TURN THEM', 'OVER FIRST, HE ALWAYS SAID.'], ['AND STAND STILL BEHIND THE', 'SHIELD. HE NEVER SAID THAT.', 'THAT WAS RATHER THE TROUBLE.']],
    t_nan4=[['YOU ARE LATE. I KEPT THE STOVE', 'IN, AND LOOKED AT THE DARK.', 'THERE IS SUCH A LOT OF IT.'], ['GO ON UP. LIGHT IT.']],
    t_nan5=[['THERE. NOW HE CAN SEE US.', ' ', 'WHOEVER IS OUT THERE, I MEAN.'], ['PELL HAS A LETTER FOR YOU, AT', 'THE LAST POST. NORTH AND EAST,', 'PAST OLD TOM. SEE BRANN FIRST.']],
    t_nan5m=[['THERE. NOW HE CAN SEE US.', ' ', 'WHOEVER IS OUT THERE, I MEAN.'], ['PELL HAS A LETTER FOR YOU, AT', 'THE LAST POST. NORTH AND EAST,', 'PAST OLD TOM. SEE BRANN FIRST.'], ['AND TAKE HIS MAP. IT WAS UNDER', 'THE PIE DISH. HE FOLDED IT', 'WRONG, AS HE DID EVERYTHING.']],
    t_map=[["GRANDAD'S MAP! C OPENS IT, ON", 'LAND OR AT SEA. NORTH IS UP,', 'AND THE LITTLE SAIL IS YOU.'], ['THE LITTLE BIRD IS WHERE', 'TUPPENCE WANTS TO GO. PRESS', 'SPACE ON A PLACE YOU KNOW, AND'], ['SHE WILL LEAD YOU THERE.', 'HE DREW CLOUDS WHERE HE HAD', 'NEVER BEEN. IT IS MOST OF IT.'], ['AND A TICK WHERE THERE WAS', 'NOTHING LEFT TO FIND. HE LIKED', 'A THING TO BE FINISHED.']],
    t_nan7=[['IS THAT HIS HAND? LET ME ...', 'NO. NO, YOU KEEP IT.'], ['OLD TOM, HE SAYS? HE TOOK ME', 'DANCING THERE ONCE. ON A', 'TURTLE. I TOOK IT FOR A HILL.']], t_nan8=[['FIVE MOORINGS. AND TAMBER.', 'YOU WILL WANT A WARM JUMPER.', 'I HAVE STARTED ON THE SLEEVES.']],
    t_br1=[['SHE FLOATS. THERE IS A HOLE,', 'BUT IT IS OVER THE WATER IF', 'YOU SIT ON THE LEFT.'], ['LET THE SAIL GO TO TURN. HAUL', 'IT IN TO FLY. CATCH THE CURLS', 'IN THE AIR, ONE AFTER ANOTHER.'], ['THE ROUND THING IS A COMPASS.', 'WHERE THE N IS, IS NORTH. THE', 'ARROW BELOW IS THE WIND.'], ['ARROW DOWN? IT IS AGAINST YOU.', 'GO SLANTWISE, LEFT THEN RIGHT.', 'THE CURLS SHOW THE WAY.']],
    t_br2=[["SEA'S OUT. SO IS THE BOAT.", 'PUT IT BACK WHEN YOU HAVE', 'FINISHED WITH IT, WILL YOU?']],
    t_br3=[['I SAW A WHALE ONCE, BIG AS A', 'BAD WINTER. TOLD EVERYBODY.'], ['YOU SAW IT TOO?', '...', 'SIT DOWN A MINUTE, WILL YOU.']],
    t_br4=[['LOOK AT THAT. FORTY YEARS I', 'HAVE ROWED HOME BY THAT LAMP.', 'I NEVER THANKED ANYBODY.'], ['HERE. I AM TOO OLD FOR THIS,', 'BUT IT IS NOT TOO OLD FOR YOU.']],
    t_rod=[["BRANN'S ROD! FISH FROM ANY", 'JETTY, OR FROM THE BOAT:', 'AT SEA, RETURN CASTS THE LINE.']], t_br5=[['KEEP THE LURE MOVING TILL ONE', 'LOOKS. WHEN IT GOES UNDER,', 'STRIKE! THEN HOLD TO REEL.'], ['BUT LET GO WHILE IT PULLS. I', 'LOST A FINGER OF RUM THAT WAY.']], t_norod=[['GOOD WATER FOR FISH, THIS.', 'IF ONE HAD A ROD.']],
    t_pell1=[['THE LAST POST. ONE LETTER,', 'ONE CUSTOMER. THAT IS YOU.'], ['YOU MUST SIGN FOR IT, WITH', 'THE PEN. HOB HAS THE PEN. HE', 'BORROWED IT NINETEEN YEARS AGO'], ['HE AND HIS BROTHER LIVE NORTH', 'WEST OF HERE, ON EITHER SIDE', 'OF A WALL. DO GIVE MY REGARDS.']],
    t_pell2=[['NO PEN, NO LETTER. I DO NOT', 'MAKE THE RULES. WELL, I DO.']], t_pell3=[['THE PEN! IT SMELLS OF SOUP.', 'SIGN HERE. AND HERE. NOW THE', 'CAT SIGNS. THANK YOU.']],
    t_letter=[['MERRIN. IF THIS HAS COME,', 'EITHER THE LAMP WENT OUT,', 'OR I DID.'], ['THE MOON IS TIED TO THE SEA.', 'SOMEBODY IS UNTYING IT.'], ['OLD TOM KNOWS THE KNOTS. BLOW', 'THE CONCH ON HIS BACK, AFTER', 'DARK. HE SLEEPS LATE.'], ['P.S. IT WAS I WHO ATE THE PIE.', 'TELL NAN. NO, DO NOT.', '              GRANDAD']],
    t_pell4=[['WE SELL ONE STAMP. IT IS IN', 'THE SHAPE OF A HEART, AND IT', 'COSTS TWENTY PEARLS.']], t_poor=[['YOU HAVE NOT GOT TWENTY. IT', 'WILL WAIT. IT IS A STAMP.']], t_stamp=[['IT DOES NOT STICK TO PAPER.', 'IT STICKS TO YOU. ONE MORE', 'HEART!']],
    t_pell5=[['NO MORE POST. LISTEN TO THAT.', 'NOTHING. NINETEEN YEARS I HAVE', 'WAITED FOR NOTHING.']], t_cat=[['MRRP.', ' ', 'THE CAT IS THE POSTMASTER.']],
    t_hob1=[['MIND THE WALL. THIS SIDE OF IT', 'IS MINE. THE OTHER SIDE CAN', 'PLEASE ITSELF.']], t_hob2=[['THE PEN? MY BROTHER HAS IT. I', 'WOULD ASK HIM, BUT WE HAVE NOT', 'SPOKEN SINCE THE SOUP.'], ['HE IS BEHIND THE WALL. ONLY', 'THE SEA GOES ROUND THE END OF', 'IT. IF THE SEA WERE OUT ...']], t_hob3=[['HE PUTS IN TOO MUCH SALT.', 'IT IS EXACTLY AS I REMEMBER.', 'DO NOT TELL HIM I AM CRYING.']],
    t_nob1=[['YOU CAME ROUND THE WALL?', 'NOBODY COMES ROUND THE WALL.', 'I KEEP A CHAIR OUT, IN CASE.']], t_nob2=[['THE PEN? I STIR WITH IT.', 'NOBODY EVER BRINGS A SPOON.'], ['CATCH ME A SOUPFISH AND YOU', 'CAN HAVE IT. THEY BITE AFTER', 'DARK, OFF ANY SHORE.'], ['THEY GLOW A BIT. THEY ARE', 'EMBARRASSED ABOUT IT.']],
    t_nob3=[['A SOUPFISH! NOW THEN. ONION.', 'SALT. MORE SALT.'], ['...', 'SOMEBODY IS CLIMBING THE WALL.'], ['HE HAS BROUGHT A SPOON.', 'NINETEEN YEARS, AND HE HAD A', 'SPOON.']], t_pen=[["PELL'S PEN! IT IS MOSTLY SOUP."]], t_nob4=[['IT WAS ONLY EVER THE SALT.', 'YOU WOULD THINK ONE OF US', 'MIGHT HAVE SAID.']],
    t_tom1=[['OLD TOM IS ASLEEP. HE WAS', 'ASLEEP BEFORE THERE WAS A YOU.', 'HE SNORES ABOUT ONCE A WEEK.']], t_tom2=[['MMMM. STILL HERE? SO AM I.', 'IT IS WHAT WE DO BEST.']],
    t_tomwake=[['MMMMM. THE BOY WITH THE SHELL.', 'NO. YOU ARE SMALLER. AND NICER'], ['FIVE KNOTS HOLD THE MOON. ONE', 'HAS COME LOOSE, UNDER TAMBER.', 'I FELT IT IN MY FEET.'], ['TIE IT UP, CHILD. OR ASK IT', 'WHAT IT WANTS. NOBODY HAS.'], ['TAMBER IS EAST OF GULL ROCK.', 'ALL ROOFS AND NO MANNERS. ASK', 'THEM ABOUT THEIR STAIRS.']],
    t_pearls=[['TEN PEARLS, AND A NOTE.', 'IT SAYS: SORRY ABOUT THE CHEST']], t_nap=[['YOU SLEEP TILL THE STARS ARE', 'OUT. NAN HAS PUT A BLANKET', 'OVER YOU, AND SAID NOTHING.']],
    t_sword=[["GRANDAD'S SWORD AND SHIELD!", 'SPACE SWINGS THE ONE. STAND', 'STILL, AND THE OTHER IS UP.']],
    t_glass=[["THE LAMP'S GLASS! THERE IS A", 'NEST IN IT, WITH NOBODY HOME.', 'YOU LEAVE THE NEST.'], ['IT HAS GROWN LATE.']],
    t_empty=[['EMPTY, BUT FOR SOME SAND', 'WITH A HIGH OPINION OF ITSELF.']],
    t_nogo=[['NAN WANTS A WORD FIRST.', 'NAN ALWAYS WANTS A WORD FIRST.']], t_aground=[['THE BOAT SITS ON THE SAND.', 'IT WOULD LIKE SOME SEA.']],
    t_nosleep=[['IT IS THE MIDDLE OF THE DAY,', 'AND NAN WOULD NOTICE.']], t_lampfirst=[['NOT WITH THE LAMP OUT.']], t_sleep=[['YOU SLEEP. THE LIGHT GOES', 'ROUND AND ROUND, OVER ALL.']],
    t_noglass=[['THE LAMP HAS NO GLASS. IT', 'LOOKS SURPRISED ABOUT IT.']], t_burns=[['IT BURNS. LEAVE IT TO IT.']],
    t_lit=[['CALLOW LIGHT IS LIT. FAR OUT,', 'SOMETHING LARGE TURNS OVER,', 'AND GOES BACK TO SLEEP.'], ['FROM UP BY THE LAMP ONE SEES', 'THE WHOLE SEA. COME BACK UP', 'ANY TIME, AND HAVE A LOOK.'], ['AT SEA BY NIGHT, LOOK FOR IT:', 'TWO FLASHES AND A REST. THAT', 'IS HOME.'], ['NAN IS UP. SO IS BRANN, WHO', 'HAS SOMETHING BEHIND HIS BACK.']],
    t_washed=[['THE SEA PUTS YOU BACK ON DRY', 'LAND. NO HARD FEELINGS.']], t_out=[['YOU WAKE WITH A BUMP ON YOUR', 'HEAD. LUCKILY NOBODY SAW IT.']])
def wrap(s):
    """one string -> pages of lines"""
    out = []
    for p in s.split('|'): l = textwrap.wrap(p.strip(), 30); out += [l[i:i + 3] for i in range(0, len(l), 3)]
    return out
def words(t, near=''):
    """-> the name in SAID"""
    if t is None: return None
    if isinstance(t, str) and t in SAID: return t
    p = wrap(t) if isinstance(t, str) else t; n = next((k for k, v in SAID.items() if v == p), None)
    if n is None: n = 't__%d' % len(SAID); SAID[n] = p
    return n
COND = dict(NIGHT=121, HIGH=122, BAG=124, CLEAR=125)
def cond(c):
    """-> numbers (or names of flags' numbers) for db"""
    o = []
    for q in c.split():
        no = 128 if q[0] == '!' else 0; q = q.lstrip('!')
        if q in COND: o.append(COND[q] + no)
        elif q[0] == 'P' and q[1:].isdigit(): o += [123 + no, int(q[1:])]
        else: assert q in FLAGS, q; o.append(FLAGS.index(q) + no)
    return o
def rules(name, rs):
    """-> the assembler's lines"""
    o = '%s:\n' % name
    for i, (c, t, d) in enumerate(rs):
        o += '%s_%d: db %s_%de-%s_%d,%s\n dw %s\n' % (name, i, name, i, name, i, ','.join(map(str, cond(c) + [255])), words(t) or '$FFFF')
        for q in d.split(';'):
            q = q.split()
            if not q: continue
            k, *a = q
            if k in ('set', 'clear'): flag(a[0]); o += ''.join(' db %d,%d\n' % (1 + (k == 'clear'), flag(f)) for f in a)
            elif k == 'pearls': o += ' db 3,%d\n' % (int(a[0]) & 255)
            elif k == 'gift': o += ' db 4,%d\n dw S_%s,%s\n' % (flag(a[0]), a[1], a[2]); SAID[a[2]]
            elif k == 'film': o += ' db 5,FILM_%s\n dw %s\n' % (a[0].upper(), a[1] if len(a) > 1 else '$FFFF')
            elif k == 'filmto': o += ' db 17,FILM_%s,A_%s,%d,%d,%d\n dw %s\n' % (a[0].upper(), a[1], int(a[2]), int(a[3]), int(a[4]), a[5]); SAID[a[5]]
            elif k == 'tide': o += ' db 18,%d\n' % int(a[0])
            elif k == 'warp': o += ' db 8,A_%s,%d,%d,%d\n' % (a[0], int(a[1]), int(a[2]), int(a[3]))
            elif k == 'say': o += ' db 10\n dw %s\n' % a[0]; SAID[a[0]]
            elif k == 'song': o += ' db 11,SONG_%s\n' % a[0]
            elif k == 'own': o += ' db 15\n dw %s\n' % a[0]
            else: o += ' db %d\n' % dict(heart=6, again=7, keep=9, nobag=12, sleep=13, look=14, heal=16)[k]
        o += ' db 0\n%s_%de:\n' % (name, i)
    return o + ' db 0\n'
