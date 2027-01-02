; ================================================================ what must be nought when a game starts
vars:
px:         db 0
py:         db 0                    ; (right after px)
tilt:       db 0
inv:        db 0                    ; pictures yet in which nothing hurts
gone:       db 0                    ; pictures yet until the next ship
overt:      db 0
ships:      db 0
shield:     db 0
cool:       db 0
quake:      db 0
blink:      db 0
dirty:      db 0
hits:       db 0
boss:       db 0                    ; 0 not yet, 1 to 3 its forms, 255 dying
bosshp:     db 0
goclip:     db 0
hpsh:       db 0
mile:       db 0
cleared:    db 0
savenow:    db 0
bhit:       db 0                    ; pictures yet of the lit film of the one at the end
rapid:      db 0
drone:      db 0
dturn:      db 0
bubble:     db 0
screw:      db 0
trail:      ds 32                   ; where we were: x, y, 16 pictures
jump:       dw 0                    ; the next picture, if it is not simply the next
zone:       dw 0                    ; in the dark: how far on the lit film is
lit:        db 0                    ; so many pictures of it yet
wantlit:    db 0
wpn:        db 0                    ; the gun, 1 to 3; its shot's reach up and down; what it does
wext:       db 0
dmg:        db 0
pings:      db 0
ping:       db 0                    ; the ring, 1 to 10
pingx:      db 0
pingy:      db 0
blast:      db 0
extra:      db 0
pod:        ds 4
pody:       db 0
rayhp:      db 0
alive:      dw 0                    ; is there a darter, a jelly?
score:      ds 3
tally:      db 0                    ; the end of a mile: pictures yet
came:       db 0                    ; how many enemies there were in this mile, and how many were hit
sunk:       db 0
cam:        db 0                    ; the row at the top of the screen, of this picture; of the one that has been asked for; where the camera is going
cnext:      db 0
ctgt:       db 0
tallq:      db 0                    ; is the one asked for two screens high?  this one?
talln:      db 0
bonus:      dw 0                    ; in tens
podn:       db 0
hid:        ds 3                    ; what is hidden here (0 nothing, 1 to 7 as pods, 8 the whales' road), x in 2 dots, y
whale:      db 0                    ; on their road
again:      db 0                    ; another three boats: 1 until they are there
shots:      ds 2*NSHOTS
foes:       ds NFOES*FSIZE
bulls:      ds NBULLS*BSIZE
booms:      ds NBOOMS*4
varsend:
best:       ds 3                    ; the best stretch of this flight on three boats: that goes into the log
lnew:       db 0                    ; a lantern has yet to be written down
shown:      db 0
firing:     db 0
nfoes:      db 0                    ; how many enemies there are, at most
nbulls:     db 0
left:       db 0
bullart:    dw 0
shoty:      db 0
shy:        db 0
tpage:      db 0
tleft:      db 0
tdest:      db 0
ringx:      db 0
ringy:      db 0
podcss:     db 0
podbuf:     ds 176
cu:         dw 0                    ; the picture
cn:         dw 0                    ; how many yet in this clip
tcount:     db 0
ex_:        db 0
ey_:        db 0
wb:         dw 0
blen:       db 0
