; ================================================================ what both programs share (it outlives a film and a change of program)
S           equ $7A00
warm        equ S                   ; 0: just switched on
rmode       equ S+1                 ; the read loop that works
fclip       equ S+2                 ; the film that runs or ran
fret        equ S+3                 ; 1 it has ended   2 fire ended it, 3 the key N
muson       equ S+4                 ; 0: no tunes
s_go        equ S+5                 ; how the land program begins: 0 the title, 1 at (s_x), (s_y), 2 at the area's own place; at sea 9: as we were
s_show      equ S+6                 ; how far the show at the title has got (title.asm)
s_out       equ S+7                 ; where sounds go, as bits of the latch: $21 the speaker, $06 the cassette socket, $27 both (title.asm)
sv0         equ S+8                 ; ---- from here on it is saved
s_area      equ S+8                 ; which of L.AREAS (tools/land.py): 0 Callow, 1 Gull Rock, 2 the cave ...
s_tide      equ S+9                 ; 1 high water
s_night     equ S+10
s_flags     equ S+11
s_hearts    equ S+12
pearls      equ S+13
s_x         equ S+14
s_y         equ S+15
s_flags2    equ S+16
s_fish      equ S+17                ; the kinds we have caught, a bit each (tools/fish.py)
s_time      equ S+18                ; seconds of this day or night gone by (they only pass once the lamp is lit)
s_most      equ S+20                ; how many hearts we can have
s_bag       equ S+21                ; bit 0: a soupfish
s_chests    equ S+22                ; bit 0 Old Tom's, 1 the Last Post's
s_more      equ S+24                ; flags 16 to 119 (0 to 7 are s_flags, 8 to 15 s_flags2): tools/story.py names them
s_seen      equ S+37                ; the places on the chart, a bit each: 4 bytes
s_otide     equ S+41                ; the tide outside, while we are in
s_course    equ S+42                ; where the bird shall lead: a place, 255 where the story goes on
s_isle      equ S+43                ; the place (0 to 24) we last put in at
s_tries     equ S+44                ; how often a guardian has had the better of us since the last one fell
s_wound     equ S+45                ; which guardian that was (times 4), and what was left of it: it does not heal
sv1         equ S+48
s_mode      equ S+48                ; ---- not saved.  What the third program (extra.asm) is to do: 0 fishing from the shore, 1 from the boat, 2 the chart, 3 the world from the lamp
s_back      equ S+49                ; and where it goes back to: 0 the sea, 1 the land
s_boat      equ S+50                ; the boat as it was: x (3), y (3), heading (2), then the wind (2)
s_say       equ S+60                ; what is said when a film is over; $FFFF nothing
s_dev       equ S+62                ; the DEV menu (dev.asm): bit 0 we came by it (nothing is saved), 1 nothing hurts, 2 its islands by night, 3 at low water
s_devp      equ S+63                ; its page, then its line
F_CONCH     equ 0                   ; bits of s_flags
F_SWORD     equ 1
F_LENS      equ 2
F_LIT       equ 3
F_GULL      equ 4                   ; we have been to Gull Rock
F2_ROD      equ 0                   ; bits of s_flags2: Brann's rod
F2_ASKED    equ 1                   ; Pell wants her pen
F2_HOB      equ 2                   ; Hob has told us about his brother
F2_NOB      equ 3                   ; Nob wants a soupfish
F2_PEN      equ 4                   ; he had it, and we have the pen
F2_LETTER   equ 5
F2_TOM      equ 6                   ; Old Tom is awake
F2_STAMP    equ 7
