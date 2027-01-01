; =====================================================================
;  REDBACK: an isometric helicopter game.   VZ300/VZ200 + BennVenn SD loader with 128K
;
;  The world is one painting, 2048 x 1024 dots.  On the card it is cut into ribbons 128 dots wide, one for every dot across, each
;  twice (from row 0 and from row 8), so that the view from any place is 4 sectors in a row: one read, always the same time.
;  Each picture: read the ground, draw what moves on it, show it.  25 a second.
;
;  boot.asm loads this at $4000.  card.asm, load.asm: the card (V-MAX, PLUMMET).  build.py makes the tables.
;  Places: 24 bits, a dot or a row is 256.  Headings: 0 north, clockwise, 32 to a turn ((hd8): 256).
; =====================================================================
            include "../build/const.inc"
VRAM        equ $7000
LATCH       equ $6800
SPI         equ $39
SPICS       equ $38
VARS        equ $7B88
r_lba       equ VARS+52
r_odd       equ VARS+57
r_last      equ VARS+58
STACK       equ $7FF0
POSE        equ $6600               ; the helicopter's picture, HELC x HELR bytes, out of its own bank (after the program)
SHBUF       equ $6700               ; the same moved to its dot, a cell wider
VIS         equ $7A00               ; what can be hit in this picture: entity, x, y
VISMAX      equ 12
SHOTS       equ $7A40
NSHOTS      equ 9
SHOTSZ      equ 13
BOOMS       equ $7AC0
NEAR        equ $7B00               ; a mark for each entity (from the start of a page)
NBOOMS      equ 6
ENTS        equ $7C00
FXS         equ $7900               ; particles (extra.asm)
XTRA        equ $E800               ; extra.asm: the map, the particles
X_PAUSE     equ XTRA
X_MENU      equ XTRA+3
X_FX        equ XTRA+6
X_HIT       equ XTRA+9
X_DUST      equ XTRA+12
X_BOOM      equ XTRA+15
X_TRAIL     equ XTRA+18
X_WRECK     equ XTRA+21
CRASH       equ $F800               ; crash.asm: we are shot down
C_BEGIN     equ CRASH
C_STEP      equ CRASH+3
C_POSE      equ CRASH+6
C_WET       equ CRASH+9
C_DRONE     equ CRASH+12
ENTSZ       equ 16
GENBLIT     equ $8000
GENREAD     equ $9000
BUF         equ $9800               ; 64 rows of ground, of which 56 show
DATA        equ $A000
SPRITES     equ $B800
EXTS        equ $F000
ROWS        equ 56
ALT         equ 12                  ; how high it flies, rows
T_TANK      equ 1
T_TRUCK     equ 2
T_GUN       equ 3
T_BOAT      equ 4
T_RADAR     equ 5
T_DRUM      equ 6
T_FIRE      equ 7
T_WRECK     equ 8
T_MAN       equ 10
T_BOSS      equ 11
T_AMMO      equ 12
WIND        equ 110                 ; 256ths of a dot a picture
ROCKMAX     equ 12                  ; rockets on board at most
MENDS       equ 24                  ; armour the pad has for us in a flight on HARD

            org $4000
            dw IDENT
r_sdhc:     db 0
joyok:      db 0
            di
            im 1
            ld sp,STACK
            call snd_reset
            call gen_blit
            ld a,2                  ; the fastest read loop that works
            ld (rmode),a
            call gen_read
            call check_pattern
            jp nz,dead
            xor a
.try:       ld (rmode),a
            call gen_read
            ld b,12
.again:     push bc
            call check_pattern
            pop bc
            jr nz,.bad
            djnz .again
            jr .found
.bad:       ld a,(rmode)
            inc a
            cp 2
            jr c,.try
            ld (rmode),a
            call gen_read
.found:     call load_up
            ld hl,HELU              ; the helicopter goes to the other upper bank
            ld de,SPRITES
            ld b,HELN
            call to_bank7
            ld hl,BROKU             ; and its pictures without a tail, in that bank's last 1K (the heights come over the first half of this)
            ld de,BROKEN-1024
            ld b,1
            call to_bank7
            xor a                   ; what is saved
            call ovl
            call frame_page
            jp title

; ================================================================ left alone it flies itself; fire starts a game
new_demo:   ld a,1
            jr new
new_game:   xor a
new:        ld (demo),a
            ld sp,STACK
            ld hl,SPRITES
            ld (hf_base+1),hl
            call joytest
            ld hl,vars
            ld de,vars+1
            ld bc,varsend-vars-1
            ld (hl),0
            ldir
            ld hl,FXS
            ld de,FXS+1
            ld bc,BOOMS+NBOOMS*6-FXS-1
            ld (hl),0
            ldir
            ld hl,MH_ENT
            ld de,ENTS
            ld bc,48*ENTSZ
            ldir
            ld hl,ENTS+2*ENTSZ      ; the command unit: 50, 85 or 120 hits
            ld a,(hl)
            cp T_BOSS
            jr nz,.nb
            inc hl
            ld a,(level)
            add a,a
            add a,a
            ld c,a
            add a,a
            add a,a
            add a,a
            add a,c                 ; x 36
            add a,50
            ld (hl),a
.nb:        ld a,(rotoff)
            ld (quietly),a
            ld a,MENDS
            ld (spares),a
            call all_near
            ld a,$FF
            ld (held),a
            ld (todo),a
            call at_home
            ld a,(demo)
            or a
            jr z,.p
            ld a,ALT
            ld (alt),a
            jr .q
.p:         ld a,M_GO
            call say
.q:         call plan
            call ask
.frame:     call read_end
            jr nc,.good
            ld hl,errors
            inc (hl)
            call ask                ; a bad read: ask again
            jr .frame
.good:      ld hl,(ncamx)
            ld (camx),hl
            ld hl,(ncamy)
            ld (camy),hl
            ld a,l                  ; the view begins 0 to 7 rows down
            and 7
            rrca
            rrca
            rrca
            ld l,a
            ld h,HIGH(BUF)
            ld (buftop),hl
            call ents
            call shots
            call booms
            call X_FX
            call heli
            call words
            call update
            call plan
            call pollfs             ; (see PRESENT)
            call ask
            call present
            ld hl,(idle)            ; (no time for that if the picture came late)
            ld a,h
            or l
            call nz,panel
            ld a,(leave)
            or a
            jp z,.frame
            cp 4                    ; 1 it is done, 2 to the map, 3 to the title, 4 pause, 5 the map of this flight
            call nc,X_PAUSE
            or a
            jr nz,.gone
            call ask
            jp .frame
.gone:      push af
            ld a,1
            ld (quietly),a
            call quiet
            pop af
            dec a
            jp z,done
            dec a
            jp z,menu
            jp title

; ================================================================ the view -> which sectors
ask:        call quiet              ; (nothing may be left asked for: a new game begins in mid-picture)
            ld hl,(ncamx)           ; block = first + x * 16 + 8 (the ribbon from row 8) + eighths of the ribbon
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld b,8
            ld a,(MH_TALL)
            or a
            jr z,.t
            add hl,hl
            ld b,16
.t:         ld de,(ncamy)
            srl d
            rr e
            srl d
            rr e
            srl d
            rr e
            ld a,e                  ; 0-121, or 0-249
            srl a
            jr nc,.a
            ld c,a
            ld a,l
            or b
            ld l,a
            ld a,c
.a:         ld c,a                  ; the first of its four sectors, 0-60 or 0-124
            rrca
            rrca
            rrca
            and 15
            or l
            ld l,a
            ld de,(MH_BASE)
            add hl,de
            ld a,c
            and 7
            ld (r_odd),a
            ld (first),a
            ex de,hl
            push de
            call r_blk
            pop de
            ld a,4
            ld (r_n1),a
            xor a
            ld (r_n2),a
            ld a,(first)
            sub 4
            jr z,.go
            jr c,.go
            ; ---- over the end of a 4K block: does the file go on right there?
            ld c,a                  ; so many sectors in the next one
            inc de
            ld hl,(r_last)
            push bc
            ld bc,6
            add hl,bc
            pop bc
            ld a,(hl)
            cp e
            jr nz,.go
            inc hl
            ld a,(hl)
            cp d
            jr nz,.go
            ld a,c
            ld (r_n2),a
            ld a,4
            sub c
            ld (r_n1),a
            push de
            xor a
            ld (r_odd),a
            call r_blk
            ld hl,(r_lba)
            ld (r_lba2),hl
            ld hl,(r_lba+2)
            ld (r_lba2+2),hl
            pop de
            dec de
            ld a,(first)
            ld (r_odd),a
            call r_blk
.go:        jp r_ask

; Where to look from: the helicopter stands (ofx, ofy) from the corner, further back the way it is pointing
plan:       call heading
            ld e,a
            ld d,0
            ld hl,LOOKX
            add hl,de
            ld h,(hl)
            ld l,d
            push de
            ld de,(ofx)
            call ease
            ld (ofx),hl
            pop de
            ld hl,LOOKY
            add hl,de
            ld h,(hl)
            ld l,d
            ld de,(ofy)
            call ease
            ld (ofy),hl
            ld a,(ofx+1)
            ld e,a
            ld d,0
            ld hl,(px)
            or a
            sbc hl,de
            jr nc,.x0
            ld hl,0
.x0:        ld de,(MH_CAMX)
            call atmost
            ld (ncamx),hl
            ld a,(alt)              ; over high ground the view goes up with us
            sub ALT
            jr nc,.up
            xor a
.up:        ld e,a
            ld a,(ofy+1)
            add a,e
            ld e,a
            ld d,0
            ld hl,(py)
            or a
            sbc hl,de
            jr nc,.y0
            ld hl,0
.y0:        ld de,(MH_CAMY)
            call atmost
            ld (ncamy),hl
            ret
atmost:     or a
            sbc hl,de
            jr nc,.m
            add hl,de
            ret
.m:         ex de,hl
            ret
; DE goes a 32nd of the way to HL -> HL;  ease4: a 16th
ease:       ld b,5
            jr eas
ease4:      ld b,4
eas:        or a
            sbc hl,de
            ld a,h                  ; near enough: there
            or a
            jr z,.pos
            inc a
            jr nz,.go
            ld a,l
            cp 256-31
            jr nc,.there
            jr .go
.pos:       ld a,l
            cp 32
            jr c,.there
.go:        sra h
            rr l
            djnz .go
.there:     add hl,de
            ret

heading:    ld a,(hd8)              ; -> A = 0-31
            add a,4
            rrca
            rrca
            rrca
            and 31
            ret

; HL, DE = how far across and down -> A = heading there, 0-31
aim:        ld c,0
            bit 7,h
            jr z,.xp
            call neghl
            set 0,c
.xp:        ex de,hl
            bit 7,h
            jr z,.yp
            call neghl
            set 1,c
.yp:        add hl,hl               ; a row is twice as far as a dot
.n:         ld a,h
            or d
            jr nz,.s
            ld a,l
            or e
            cp 16
            jr c,.ok
.s:         srl h
            rr l
            srl d
            rr e
            jr .n
.ok:        ld a,e
            add a,a
            add a,a
            add a,a
            add a,a
            or l
            ld l,a
            ld h,HIGH(AIMT)
            ld b,(hl)
            bit 1,c
            jr nz,.up
            ld a,16
            bit 0,c
            jr nz,.add
            sub b
            ret
.add:       add a,b
            ret
.up:        ld a,b
            bit 0,c
            ret z
            ld a,32
            sub b
            and 31
            ret
slow:       ld hl,(vx)              ; C = we hardly move
            call absh
            ld a,h
            or a
            jr nz,.no
            ld hl,(vy)
            call absh
            ld a,l
            cp 110
            ld a,h
            jr nc,.no
            or a
            jr nz,.no
            scf
            ret
.no:        or a
            ret
neghl:      xor a
            sub l
            ld l,a
            sbc a,a
            sub h
            ld h,a
            ret

; ================================================================ flying
update:     ld hl,ticks
            inc (hl)
            call controls
            call keys
            ld a,(robot)            ; (tests only)
            or a
            call nz,pilot
            ld a,(demo)
            or a
            jr z,.ours
            ld hl,(dtime)
            inc hl
            ld (dtime),hl
            ld a,h
            cp 7                    ; 70 seconds of it, then the title again
            ld a,3
            jr nc,.leave
            ld a,(pressed)
            and 16
            jr z,.auto
            ld a,2
.leave:     ld (leave),a
            ret
.auto:      call pilot
.ours:      ld hl,dhead             ; where the stick points, if that is how one steers:  $FF nowhere
            ld (hl),$FF
            ld a,(held)
            ld c,a
            ld a,(MH_STAGE)
            or a
            jr z,.nbr
            ld a,c                  ; a flying stage: stick back: slower
            and 2
.nbr:       ld (brake),a
            ld a,(demo)
            or a
            jr nz,.steer
            ld a,(smode)
            or a
            jr z,.steer
            ld a,c
            and 15
            ld e,a
            ld d,0
            ld hl,dirs
            add hl,de
            ld b,(hl)
            ld a,c
            and $F0
            bit 7,b
            jr nz,.nd
            inc a                   ; any way at all: on
.nd:        ld (held),a
            ld a,(MH_STAGE)
            or a
            jr z,.ds
            ld b,0                  ; there only left and right count, and it straightens by itself
            bit 3,c
            jr z,.d1
            ld b,5
.d1:        bit 2,c
            jr z,.ds
            ld b,27
.ds:        ld a,b
            ld (dhead),a
.steer:     ld a,(MH_STAGE)
            or a
            jr z,.open
            ld hl,held              ; always on
            set 0,(hl)
            res 1,(hl)
            call ways               ; what we have passed: we come back there if shot down
            inc hl
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            ld hl,(py)
            or a
            sbc hl,bc
            jr nc,.open
            ld hl,wayn
            ld a,(MH_NWAY)
            dec a
            cp (hl)
            jr z,.open
            inc (hl)
.open:      ld a,(dead_t)
            or a
            jr z,.alive
            call C_STEP             ; shot down: a while later there is another one on the ship
            ret nz
            ld hl,lives
            dec (hl)
            ld a,2
            jp z,.leave
            push hl
            call at_home
            pop hl
            ld a,(hl)
            dec a
            ld a,M_LAST
            jp z,say
            ld a,M_GO
            jp say
.alive:     ld a,(over)
            or a
            jr z,.fly
            ld hl,over
            dec (hl)
            jr nz,.fly
            ld a,1
            ld (leave),a
.fly:       ; ---- turning: it takes a moment to begin and to stop
            ld a,(held)
            ld c,a
            ld a,(turn)
            ld b,a
            ld a,(alt)
            cp ALT/2
            jr c,.tstop
            ld a,(dhead)
            inc a
            jr z,.hand
            dec a                   ; the nose goes round to where the stick points, the short way
            add a,a
            add a,a
            add a,a
            ld e,a
            ld hl,hd8
            sub (hl)
            ld d,a
            add a,4
            cp 9
            jr nc,.far
            ld (hl),e               ; there
            xor a
            jr .t
.far:       ld a,d
            sra a
            sra a
            bit 7,a
            jr nz,.fl
            cp 8
            jr c,.fb
            ld a,8
            jr .fb
.fl:        cp -8 & 255
            jr nc,.fb
            ld a,-8 & 255
.fb:        add a,b
            sra a
            jr .t
.hand:      bit 2,c
            jr nz,.tl
            bit 3,c
            jr nz,.tr
.tstop:     ld a,b
            or a
            jr z,.t
            jp m,.tm
            srl a
            jr .t
.tm:        neg
            srl a
            neg
            jr .t
.tl:        ld a,b
            dec a
            cp -TURNMAX-1 & 255
            jr nz,.t
            inc a
            jr .t
.tr:        ld a,b
            inc a
            cp TURNMAX+1
            jr nz,.t
            dec a
.t:         ld (turn),a
            ld b,a
            ld a,(hd8)
            add a,b
            ld b,a
            ld a,(MH_STAGE)         ; in a flying stage: never further round than 56 degrees from north
            or a
            ld a,b
            jr z,.hd
            add a,40
            cp 81
            ld a,b
            jr c,.hd
            rla
            ld a,40
            jr nc,.hd0
            ld a,-40 & 255
.hd0:       push af
            xor a
            ld (turn),a
            pop af
.hd:        ld (hd8),a
            ; ---- up and down: off the deck with the stick up, on to it by hovering there
            call over_deck
            ld a,(alt)
            jr nc,.rise             ; not over the ship
            ld b,a
            ld a,(held)
            and 31
            ld a,b
            jr nz,.rise
            ld hl,(vx)              ; let go: when it has all but stopped it settles
            call absh
            ld a,h
            or a
            jr nz,.up1
            ld a,b
            or a
            jr z,.landed
            ld a,(ticks)
            rra
            jp c,.altd
            ld a,b
            dec a
            ld (alt),a
            jp nz,.altd
            call home_again
            jp .altd
.landed:    ld a,(fuel)             ; filling up
            cp 96
            jr nc,.f1
            inc a
            ld (fuel),a
.f1:        ld a,(ticks)
            and 3
            jp nz,.altd
            ld hl,rockets
            ld a,(hl)
            cp ROCKMAX
            jr nc,.f2
            inc (hl)
.f2:        ld hl,armour
            ld a,(hl)
            cp 24
            jp nc,.altd
            ld a,(level)            ; on HARD there are only so many spares
            cp 2
            jr nz,.f3
            ld a,(spares)
            or a
            jp z,.altd
            dec a
            ld (spares),a
.f3:        inc (hl)
            jp .altd
.up1:       ld a,b
.rise:      cp ALT
            jr nc,.over
            ld b,a
            or a
            jr nz,.r1
            ld a,(held)
            and 1
            jr z,.altd
.r1:        ld a,(ticks)
            rra
            jr c,.altd
            ld a,b
            inc a
            ld (alt),a
            jr .altd
.over:      ld a,(gha)              ; over high ground it climbs
            add a,5
            cp ALT
            jr nc,.w
            ld a,ALT
.w:         ld c,a
            ld hl,(py)              ; but it stays in the picture at the world's top edge
            inc h
            dec h
            jr nz,.cap
            ld a,l
            sub 11
            ld b,a
            cp c
            jr nc,.c2
            ld c,a
.c2:        ld a,(alt)
            cp b
            jr c,.cap
            ld a,b                  ; (however it came to be so high)
            ld (alt),a
.cap:       ld a,c
            ld hl,alt
            cp (hl)
            jr c,.sink
            ld a,25                 ; (it will stay up for a second after this)
            ld (settle),a
            ld a,c
            cp (hl)
            jr z,.altd
            inc (hl)
            cp (hl)
            jr z,.altd
            inc (hl)
            jr .altd
.sink:      ld a,(settle)           ; past the high ground: wait, then drift down, six rows a second
            or a
            jr z,.drift
            dec a
            ld (settle),a
            jr .altd
.drift:     ld a,(ticks)
            and 3
            jr nz,.altd
            dec (hl)
.altd:      ; ---- the speed goes a 16th of the way to what the stick wants
            ld a,(MH_STAGE)
            or a
            jr nz,.nose
            ld a,(dhead)
            cp 32
            jr c,.hv
.nose:      call heading
.hv:        add a,a
            ld e,a
            ld d,0
            ld a,(alt)
            cp ALT/2
            jr c,.coast
            ld a,(held)
            rra
            ld hl,FWDT
            jr c,.want
            rra
            ld hl,REVT
            jr c,.want
.coast:     ld hl,0
            push hl
            jr .have
.want:      add hl,de
            ld c,(hl)
            inc hl
            ld b,(hl)
            ld de,63
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            push de
            ld h,b
            ld l,c
.have:      ld a,(brake)
            or a
            jr z,.nobr
            sra h
            rr l
            ex (sp),hl
            sra h
            rr l
            ex (sp),hl
.nobr:      ld a,(MH_STAGE)         ; a flying stage: the wind, five seconds from the left, five from the right
            or a
            jr z,.nowind
            ld de,WIND
            ld a,(ticks)
            rla
            jr c,.gust
            ld de,-WIND & $FFFF
.gust:      add hl,de
.nowind:    ld de,(vx)
            call ease4
            ld (vx),hl
            pop hl
            ld de,(vy)
            call ease4
            ld (vy),hl
            ; ---- and it goes there
            ld hl,(px)
            ld (oldx),hl
            ld hl,(py)
            ld (oldy),hl
            ld hl,(vx)
            ld de,px_f
            call go_on
            ld hl,(vy)
            ld de,py_f
            call go_on
            ld hl,(px)
            ld bc,20
            ld de,(MH_PX)
            call between
            ld (px),hl
            ld hl,(py)
            ld bc,26
            ld de,(MH_PY)
            call between
            ld (py),hl
            ld a,(ticks)            ; every other picture: how high it is where we shall be in 16
            rra
            jr c,.half
            ld hl,(vx)
            call .ahead
            ld de,(px)
            add hl,de
            push hl
            ld hl,(vy)
            call .ahead
            ld de,(py)
            add hl,de
            ex de,hl
            pop hl
            call gh_at
            ld (ghn),a
.half:      call getgh
            ld b,a
            ld hl,ghn
            cp (hl)
            jr nc,.hi0
            ld a,(hl)
.hi0:       ld (gha),a
            ld a,b
.hi:        ld a,(MH_STAGE)
            or a
            jr z,.free
            ld a,b                  ; a wall: slide along it, and it hurts
            cp 20
            jr c,.top
            ld hl,(oldx)
            ld (px),hl
            call getgh
            cp 20
            jr c,.scr
            ld hl,(oldy)
            ld (py),hl
            call getgh
.scr:       ld hl,(px)              ; it throws us back, to the side where there is room
            ld bc,13
            add hl,bc
            ld de,(py)
            push de
            call gh_at
            pop de
            push af
            ld hl,(px)
            ld bc,-13
            add hl,bc
            call gh_at
            pop bc
            cp b                    ; C = the left is lower
            ld hl,90
            jr nc,.side
            ld hl,-90 & $FFFF
.side:      ld (vx),hl
            ld hl,$00C0
            ld (vy),hl
            ld a,(blink)
            or a
            jr nz,.top
            ld b,3                  ; as much as three shots
.smash:     push bc
            call hurt
            pop bc
            djnz .smash
            ld a,24
            ld (blink),a
.top:       ld hl,(py)              ; out at the far end?
            ld de,90
            or a
            sbc hl,de
            call c,home_again
.free:      ; ---- fuel
            ld a,(demo)
            or a
            jr nz,.guns
            ld a,(alt)
            or a
            jr z,.guns
            ld c,63                 ; (EASY: it lasts twice as long)
            ld a,(level)
            or a
            jr nz,.burn
            ld c,127
.burn:      ld a,(ticks)
            and c
            jr nz,.guns
            ld hl,fuel
            ld a,(hl)
            or a
            jr z,.dry
            dec (hl)
            ld a,(hl)
            cp 24
            ld a,M_FUEL
            call z,say
            jr .guns
.dry:       ld a,(alt)              ; (not while it settles, or over the ring)
            cp ALT
            jr c,.guns
            call over_deck
            call nc,lost
.guns:      ld hl,reload
            ld a,(hl)
            or a
            jr z,.r0
            dec (hl)
.r0:        ld hl,rload2
            ld a,(hl)
            or a
            jr z,.r2
            dec (hl)
.r2:        ld a,(alt)
            cp ALT
            ret c
            ld a,(held)
            bit 5,a
            jr z,.gun
            ld a,(rload2)
            or a
            jr nz,.gun
            ld hl,rockets
            ld a,(hl)
            or a
            jr z,.gun
            dec (hl)
            ld a,24
            ld (rload2),a
            ld a,2
            call shoot
            ld a,S_ROCKET
            jp sfx
.gun:       ld a,(held)
            bit 4,a
            ret z
            ld a,(reload)
            or a
            ret nz
            ld a,4
            ld (reload),a
            xor a
            call shoot
            ld a,S_GUN
            jp sfx

update.ahead:
            ld b,4
.l:         sra h
            rr l
            djnz .l
            ret
; the 24 bits at DE, plus HL; leaves DE at the last byte
go_on:      ld a,h
            rla
            sbc a,a
            ld b,a
            ld a,(de)
            add a,l
            ld (de),a
            inc de
            ld a,(de)
            adc a,h
            ld (de),a
            inc de
            ld a,(de)
            adc a,b
            ld (de),a
            ret
between:    or a
            sbc hl,bc
            jr c,.low
            add hl,bc
            jp atmost
.low:       ld h,b
            ld l,c
            ret
absh:       bit 7,h
            ret z
            jp neghl

ways:       ld a,(wayn)             ; -> HL = the way point we are after
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,MH_WAYS
            add hl,de
            ret
at_home:    ld hl,(MH_SX)
            ld de,(MH_SY)
            ld a,(MH_STAGE)
            or a
            jr z,.h
            ld a,(wayn)
            or a
            jr z,.h
            call ways               ; the last one passed
            dec hl
            ld d,(hl)
            dec hl
            ld e,(hl)
            dec hl
            ld a,(hl)
            dec hl
            ld l,(hl)
            ld h,a
.h:         ld (px),hl
            ld (py),de
            ld hl,0
            ld (vx),hl
            ld (vy),hl
            ld a,(MH_SH)
            ld (hd8),a
            ld a,(MH_SA)
            ld (alt),a
            xor a
            ld (gh),a
            ld hl,64*256
            ld (ofx),hl
            ld hl,34*256
            ld (ofy),hl
            ld a,96
            ld (fuel),a
            ld a,24
            ld (armour),a
            ld a,ROCKMAX
            ld (rockets),a
            ret
; a new game: look at all of them at once
all_near:   ld hl,NEAR
            ld b,48
.l:         ld (hl),1
            inc l
            djnz .l
            ret
; C = over the landing ring
over_deck:  ld hl,(px)
            ld de,(MH_HX)
            or a
            sbc hl,de
            ld de,16
            add hl,de
            ld a,h
            or a
            ret nz
            ld a,l
            cp 32
            ret nc
            ld hl,(py)
            ld de,(MH_HY)
            or a
            sbc hl,de
            ld de,9
            add hl,de
            ld a,h
            or a
            ret nz
            ld a,l
            cp 18
            ret
home_again: ld a,(todo)
            or a
            ret nz
            ld a,(over)
            or a
            ret nz
            ld a,150
            ld (over),a
            ld a,S_HOME
            call sfx
            ld a,M_DONE
            jp say

; NZ = nothing can happen to us: nobody plays, it is all done, or we are down already
safe:       ld a,(demo)
            ld hl,over
            or (hl)
            ld hl,dead_t
            or (hl)
            ret
hurt:       call safe               ; A shot has met us
            ret nz
            ld a,S_HURT
            call sfx
            ld a,6
            ld (blink),a
            ld hl,armour
            ld a,(level)            ; on EASY it takes half
            or a
            jr z,.one
            dec (hl)
            jr z,lost
.one:       dec (hl)
            ret nz
lost:       call safe
            ret nz
            jp C_BEGIN

; The machine's own stick, while nobody plays: from place to place, and at whatever is in the way
pilot:      xor a
            ld (held),a
            ld a,(visn)
            or a
            jr z,.way
            ld hl,(VIS+2)           ; the first thing in sight: L = x, H = y
            ld a,(hsx)
            ld e,a
            ld a,l
            sub e
            ld l,a
            sbc a,a
            ld c,h
            ld h,a
            ld a,(hsy)
            ld e,a
            ld a,c
            sub e
            ld e,a
            sbc a,a
            ld d,a
            call aim
            ld hl,held
            call .off               ; only if it is nearly ahead
            add a,24
            cp 48
            jr nc,.way
            sub 24
            add a,8
            cp 17
            jp nc,.st
            set 4,(hl)
            ld a,(ticks)
            and 31
            jp nz,.st
            set 5,(hl)
            jp .st
.way:       call ways
            ld a,(robot)
            ld d,a
            ld a,(MH_STAGE)
            or a
            jr nz,.wy
            ld a,d
            or a
            jr z,.wy
            ld hl,goalx
.wy:            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            ld hl,(px)
            ex de,hl
            or a
            sbc hl,de
            push hl
            ld a,(gh)               ; (on high ground: where our shadow shows)
            ld e,a
            ld d,0
            ld hl,(py)
            or a
            sbc hl,de
            ex de,hl
            ld h,b
            ld l,c
            or a
            sbc hl,de
            ex de,hl
            pop hl
            push hl
            push de
            call aim
            pop de
            pop hl
            ld c,a
            call absh
            ld a,h
            or a
            jp nz,.on
            ld a,l
            cp 34
            jp nc,.on
            ex de,hl
            call absh
            ld a,h
            or a
            jr nz,.on
            ld a,l
            cp 18
            jr nc,.on
            ld a,(robot)
            or a
            jr z,.nx
            ld a,(MH_STAGE)
            or a
            jr nz,.on
            push bc
            call slow               ; near what it has come for: coast, and then creep
            pop bc
            ret nc
            push bc
            ld a,(goalt)            ; home: over the ring let it settle
            or a
            jr nz,.nh
            call over_deck
            pop bc
            ret c
            push bc
.nh:        ld hl,(px)              ; near enough to somebody: hold still
            ld de,(goalx)
            or a
            sbc hl,de
            call absh
            ld a,l
            cp 13
            jr nc,.nm
            ld a,(gh)
            ld e,a
            ld d,0
            ld hl,(py)
            or a
            sbc hl,de
            ld de,(goaly)
            sbc hl,de
            call absh
            ld a,l
            cp 9
            jr nc,.nm
            ld a,(goalt)
            cp T_MAN
            jr nz,.nm
            pop bc
            ret
.nm:        pop bc
            ld a,(goalt)            ; somebody to lift, or home: closer;  a target: away, and at it again
            cp T_MAN
            jr z,.on
            or a
            jr z,.on
            ld a,(ticks)
            rrca
            rrca
            rrca
            and 24
            ld c,a
.nx:        ld hl,wayn              ; there: the next
            inc (hl)
            ld a,(MH_NWAY)
            cp (hl)
            jr nz,.on
            ld (hl),0
.on:        ld a,c
.st:        call .off
            ld hl,held
            ld b,a
            add a,72                ; go when it is somewhere ahead
            cp 144
            jr nc,.s
            set 0,(hl)
.s:         ld a,b
            add a,6
            cp 13
            ret c
            bit 7,b
            jr nz,.l
            set 3,(hl)
            ret
.l:         set 2,(hl)
            ret
.off:       add a,a                 ; heading A -> how far round from ours, signed, 256 to a turn
            add a,a
            add a,a
            ld e,a
            ld a,(hd8)
            neg
            add a,e
            ret

; ================================================================ shots.  A = kind: 0 gun, 1 the enemy's, 2 a rocket
; an entry: life, kind, xf x x, yf y y, vx vx, vy vy, height
free_shot:  ld hl,SHOTS             ; -> HL, or C = none free
            ld b,NSHOTS
            ld de,SHOTSZ
.l:         ld a,(hl)
            or a
            ret z
            add hl,de
            djnz .l
            scf
            ret
shoot:      ld c,a
            call free_shot
            ret c
            push hl
            pop ix
            ld (ix+1),c
            ld a,14
            bit 1,c
            jr z,.a
            ld a,13
.a:         ld (ix+0),a
            ld hl,(px)
            ld (ix+3),l
            ld (ix+4),h
            ld hl,(py)
            ld (ix+6),l
            ld (ix+7),h
            ld a,(alt)
            dec a
            ld (ix+12),a
            call heading
            call fly                ; five dots a picture (a rocket six) and our own speed
            ld de,(vx)
            ld l,(ix+8)
            ld h,(ix+9)
            add hl,de
            ld (ix+8),l
            ld (ix+9),h
            ld de,(vy)
            ld l,(ix+10)
            ld h,(ix+11)
            add hl,de
            ld (ix+10),l
            ld (ix+11),h
            ret
; the speed of shot IX, heading A
fly:        add a,a
            ld e,a
            ld d,0
            ld hl,SHOTT             ; five dots
            bit 0,(ix+1)
            jr z,.t
            ld hl,FOET
            ld a,(level)
            cp 2
            jr nz,.t
            ld hl,FOETH             ; half as fast again
.t:         add hl,de
            ld a,(hl)
            ld (ix+8),a
            inc hl
            ld a,(hl)
            ld (ix+9),a
            ld de,63
            add hl,de
            ld a,(hl)
            ld (ix+10),a
            inc hl
            ld a,(hl)
            ld (ix+11),a
            ret

shots:      ld ix,SHOTS
            ld b,NSHOTS
.l:         push bc
            ld a,(ix+0)
            or a
            call nz,.one
            ld de,SHOTSZ
            add ix,de
            pop bc
            djnz .l
            ret
.one:       dec (ix+0)
            push ix
            pop hl
            inc hl
            inc hl
            ex de,hl                ; DE = its place
            ld l,(ix+8)
            ld h,(ix+9)
            call go_on
            inc de
            ld l,(ix+10)
            ld h,(ix+11)
            call go_on
            ld l,(ix+3)             ; on the screen?
            ld h,(ix+4)
            ld de,(camx)
            or a
            sbc hl,de
            ld a,h
            or a
            jp nz,.gone
            ld a,l
            cp 126
            jp nc,.gone
            ld c,a
            ld l,(ix+6)
            ld h,(ix+7)
            ld de,(camy)
            or a
            sbc hl,de
            ld a,h
            or a
            jp nz,.gone
            ld a,l
            cp ROWS+8
            jp nc,.gone
            ld b,a
            bit 0,(ix+1)
            jr nz,.foe
            ; ---- ours: comes down as it goes
            ld a,(ix+12)
            or a
            jr z,.h
            dec (ix+12)
            cp 14                   ; from high up it has further to come
            jr c,.h
            dec (ix+12)
            dec (ix+12)
.h:         ld hl,visn
            ld a,(hl)
            or a
            jr z,.draw
            ld e,a
            ld hl,VIS
.v:         push hl
            inc hl
            inc hl
            ld a,(hl)
            sub c
            add a,8
            cp 17
            jr nc,.nv
            inc hl
            ld a,(hl)
            sub b
            add a,6
            cp 12
            jr nc,.nv
            pop hl
            jp .hit
.nv:        pop hl
            inc hl
            inc hl
            inc hl
            inc hl
            dec e
            jr nz,.v
            ld a,(ix+0)             ; a rocket bursts where it ends
            or a
            jr nz,.draw
            bit 1,(ix+1)
            jr nz,.burst
            jp X_DUST
.foe:       ld a,(alt)              ; theirs: goes up to us
            dec a
            dec a
            cp (ix+12)
            jr c,.hh
            jr z,.hh
            inc (ix+12)
.hh:        ld a,(alt)
            cp ALT/2
            jr c,.draw
            ld a,(hsx)
            sub c
            add a,HITX
            cp 2*HITX+1
            jr nc,.draw
            ld a,(hsy)
            sub b
            add a,HITY
            cp 2*HITY+1
            jr nc,.draw
            ld (ix+0),0
            push ix
            call hurt
            pop ix
            ret
.draw:      bit 1,(ix+1)
            call nz,X_TRAIL
            ld a,b
            sub (ix+12)
            ld b,a
            ld a,(ix+1)
            add a,SPR_SHOT
            push ix
            call spr
            pop ix
            ret
.gone:      ld (ix+0),0
            ret
.burst:     ld l,(ix+3)
            ld h,(ix+4)
            ld e,(ix+6)
            ld d,(ix+7)
            ld a,S_BOOM
            call sfx
            jp boom_at
.hit:       ld (ix+0),0             ; HL = the place in the list
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld a,1
            bit 1,(ix+1)
            jr z,.d
            ld a,6
.d:         ld c,a
            push de
            pop iy                  ; IY = who
            ld a,(iy+0)
            cp T_BOSS
            jr nz,.soft
            ld a,(todo)             ; the command unit has a shield as long as a bunker stands
            cp 2
            jr c,.soft
            ld a,M_SHIELD
            call say
            ld a,S_FOE
            jp sfx
.soft:      ld a,(iy+1)
            or a
            ret z
            sub c
            jp z,.kill
            jp c,.kill
            ld (iy+1),a
            ld a,(iy+0)
            cp T_BOSS
            jr nz,.nocall
            ld a,(iy+1)
            cp 45
            jr nc,.nocall
            ld hl,called            ; near its end it calls for help
            inc (hl)
            dec (hl)
            jr nz,.nocall
            inc (hl)
            ld hl,ENTS
            ld de,ENTSZ
            ld b,48
.wake:      res 7,(hl)
            add hl,de
            djnz .wake
            ld a,M_CALLS
            call say
.nocall:
            ld a,6
            ld (iy+14),a
            jp X_HIT
.kill:      ld (iy+1),0
            ld l,(iy+2)
            ld h,(iy+3)
            ld e,(iy+4)
            ld d,(iy+5)
            push hl
            push de
            call boom_at
            ld a,S_BOOM
            call sfx
            pop de
            pop hl
            ld (iy+0),T_WRECK
            push hl
            push de
            push iy
            pop hl
            ld a,h                  ; one of the first NT?
            sub HIGH(ENTS)
            ld h,a
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,(MH_NT)
            dec a
            cp h
            pop de
            pop hl
            ret c
            ld a,(MH_NT)
            or a
            ret z
            ld bc,-7                ; a target goes up in three places
            add hl,bc
            dec de
            dec de
            push hl
            push de
            ld a,27
            call boom_in
            pop de
            pop hl
            ld bc,13
            add hl,bc
            inc de
            ld a,36
            call boom_in
            ld a,M_HITIT
            jp say

; An explosion at HL, DE:  timer, then the place
boom_at:    ld a,18
boom_in:    ld (boomt),a            ; later, if A is more
            push ix
            push hl
            ld hl,(boomn)           ; the oldest gives way
            ld a,l
            inc a
            cp NBOOMS
            jr c,.n
            xor a
.n:         ld (boomn),a
            add a,a                 ; x 6
            ld c,a
            add a,a
            add a,c
            ld c,a
            ld b,0
            ld ix,BOOMS
            add ix,bc
            pop hl
            ld a,(boomt)
            ld (ix+0),a
            ld (ix+1),l
            ld (ix+2),h
            ld (ix+3),e
            ld (ix+4),d
            pop ix
            ret
booms:      ld ix,BOOMS
            ld b,NBOOMS
.l:         push bc
            ld a,(ix+0)
            or a
            jr z,.no
            dec (ix+0)
            cp 19                   ; (not yet)
            jr nc,.no
            ld e,(ix+1)
            ld d,(ix+2)
            ld l,(ix+3)
            ld h,(ix+4)
            call X_BOOM
            call where
            jr c,.no
            ld a,17
            sub (ix+0)
            ld e,SPR_BOOM-1
.d:         inc e                   ; three pictures each
            sub 3
            jr nc,.d
            ld a,b
            sub 3
            ld b,a
            ld a,e
            push ix
            call spr
            pop ix
.no:        ld de,6
            add ix,de
            pop bc
            djnz .l
            ret

; A place DE, HL -> C = x, B = y on the screen (signed);  C flag = nowhere near it
where:      push hl
            ex de,hl
            ld de,(camx)
            or a
            sbc hl,de
            ld de,24
            add hl,de
            ld a,h
            or a
            jr nz,.far
            ld a,l
            cp 128+48
            jr nc,.far
            sub 24
            ld c,a                  ; -24 to 151: more than 127 cannot be a signed byte
            pop hl
            ld de,(camy)
            or a
            sbc hl,de
            ld de,16
            add hl,de
            ld a,h
            or a
            jr nz,.farr
            ld a,l
            cp ROWS+16+24
            jr nc,.farr
            sub 16
            ld b,a
            ld a,c                  ; so those a sprite of 24 dots cannot reach are left out
            cp 140
            ccf
            ret nc
            cp 232
            ccf
            ret nc
            scf
            ret
.far:       pop hl
.farr:      scf
            ret

; ================================================================ who is on the ground
ents:       xor a
            ld (visn),a
            ; ---- an eighth of them in turn: is it anywhere near?
            ld a,(ticks)
            and 7
            ld c,a                  ; its number
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,ENTS
            add hl,de
            push hl
            pop ix
            ld b,6
.q:         ld l,(ix+2)
            ld h,(ix+3)
            ld de,(camx)
            or a
            sbc hl,de
            ld de,60
            add hl,de
            ld a,h
            or a
            jr nz,.away
            ld l,(ix+4)
            ld h,(ix+5)
            ld de,(camy)
            or a
            sbc hl,de
            ld de,40
            add hl,de
            ld a,h
            or a
            jr nz,.away
            ld a,l
            cp ROWS+80
            jr nc,.away
            ld a,1
            jr .set
.away:      xor a
.set:       ld h,HIGH(NEAR)
            ld l,c
            ld (hl),a
            ld a,c
            add a,8
            ld c,a
            ld de,ENTSZ*8
            add ix,de
            djnz .q
            ld hl,NEAR
            ld b,48
.l:         ld a,(hl)
            or a
            jr nz,.near
.on:        inc l
            djnz .l
            ret
.near:      push hl
            push bc
            ld a,l
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,ENTS
            add hl,de
            push hl
            pop ix
            ld e,(ix+2)
            ld d,(ix+3)
            ld l,(ix+4)
            ld h,(ix+5)
            call where
            call nc,.one
            pop bc
            pop hl
            jr .on
.one:       ld (ex_),bc
            ld a,(ix+0)
            or a
            ret z
            ret m                   ; (it waits to be called)
            cp T_AMMO
            jp z,.drum
            cp T_FIRE
            jp z,.fire
            cp T_WRECK
            jp z,.wreck
            cp T_MAN
            jp z,.man
            cp T_DRUM
            jp z,.drum
            ; ---- it can be hit: put it on the list, if it is really in sight
            ld a,c
            cp 128
            jr nc,.nl
            ld a,b
            cp ROWS
            jr nc,.nl
            call in_sight
            ld a,(ix+0)
            cp T_BOSS
            jr nz,.nl
            ld a,c                  ; so large that it is hit in three places
            sub 14
            ld c,a
            ld a,b
            sub 7
            ld b,a
            call in_sight
            ld a,c
            add a,28
            ld c,a
            ld a,b
            add a,14
            ld b,a
            call in_sight
            ld bc,(ex_)
.nl:        ld a,(ix+0)
            cp T_RADAR
            jr z,.still
            call .drive
            call .fight
.still:     ld a,(ix+14)            ; just hit: it blinks
            or a
            jr z,.hull
            dec (ix+14)
            rra
            ret c
.hull:      ld bc,(ex_)
            ld a,(ix+13)            ; a drone is in the air
            cp SPR_DRONE
            ld a,(ix+11)
            call z,C_DRONE
            push ix
            call spr
            pop ix
            ld a,(ix+0)
            cp T_TANK
            jr z,.tur
            cp T_GUN
            ret nz
.tur:       ld bc,(ex_)
            ld a,(ix+12)
            inc a
            rrca
            rrca
            and 7
            add a,SPR_TURRET
            push ix
            call spr
            pop ix
            ret
; ---- to and fro along its beat
.drive:     ld a,(ix+9)
            or a
            ret z
            ld a,(ticks)
            rra
            ret c
            ld e,(ix+6)
            ld a,e
            rla
            sbc a,a
            ld d,a
            ld l,(ix+2)
            ld h,(ix+3)
            add hl,de
            ld (ix+2),l
            ld (ix+3),h
            ld a,(ticks)
            and 2
            jr z,.dy
            ld e,(ix+7)
            ld a,e
            rla
            sbc a,a
            ld d,a
            ld l,(ix+4)
            ld h,(ix+5)
            add hl,de
            ld (ix+4),l
            ld (ix+5),h
.dy:        dec (ix+8)
            ret nz
            ld a,(ix+9)
            ld (ix+8),a
            xor a
            sub (ix+6)
            ld (ix+6),a
            xor a
            sub (ix+7)
            ld (ix+7),a
            ld a,(ix+11)            ; the other way round
            sub (ix+13)
            xor 2
            add a,(ix+13)
            ld (ix+11),a
            ret
; ---- it follows us with its gun, and fires
.fight:     ld a,(ix+0)
            cp T_TRUCK
            ret z
            ld bc,(ex_)
            ld a,c                  ; only from inside the picture
            cp 124
            ret nc
            ld a,b
            cp ROWS-2
            ret nc
            ld a,(hsx)
            sub c
            ld l,a
            sbc a,a
            ld h,a
            ld a,(hsy)
            sub b
            ld e,a
            sbc a,a
            ld d,a
            ld a,(level)            ; on HARD they aim at where we shall be
            cp 2
            jr nz,.at
            push de
            push hl
            ld hl,(vx)
            call update.ahead
            pop de
            add hl,de
            ex (sp),hl
            push hl
            ld hl,(vy)
            call update.ahead
            pop de
            add hl,de
            ex de,hl
            pop hl
.at:        call aim
            ld (ix+12),a
            ld a,(alt)
            cp ALT
            ret c
            ld a,(dead_t)
            or a
            ret nz
            dec (ix+10)
            ret nz
            ld b,(ix+15)            ; how long this one takes to load
            ld a,(level)
            dec a
            jr z,.ld
            jp m,.ez
            srl b
            jr .ld
.ez:        ld a,b                  ; EASY: half as long again
            srl a
            add a,b
            ld b,a
.ld:        ld a,r
            and 31
            add a,b
            ld (ix+10),a
            call free_shot
            ret c
            push ix
            pop iy
            push ix
            push hl
            pop ix
            ld (ix+0),50
            ld (ix+1),1
            ld a,(iy+2)
            ld (ix+3),a
            ld a,(iy+3)
            ld (ix+4),a
            ld a,(iy+4)
            ld (ix+6),a
            ld a,(iy+5)
            ld (ix+7),a
            ld (ix+12),2
            ld a,(iy+13)
            cp SPR_DRONE
            jr nz,.low
            ld (ix+12),7
.low:       ld a,(iy+0)
            cp T_BOSS
            ld a,(iy+12)
            jr nz,.aimed
            ld b,a                  ; the command unit sprays
            ld a,r
            and 7
            sub 3
            add a,b
            and 31
.aimed:     call fly
            pop ix
            ld a,S_FOE
            jp sfx
.fire:      ld a,(ticks)
            rrca
            rrca
            rrca
            and 3
            add a,SPR_FIRE
            jr .put
.wreck:     call X_WRECK
.put:       push ix
            call spr
            pop ix
            ret
.drum:      ld a,(hsx)              ; low over it: it is ours
            sub c
            add a,9
            cp 19
            jr nc,.dr
            ld hl,gh                ; (on high ground: where our shadow is)
            ld a,(hsy)
            sub (hl)
            sub b
            add a,5
            cp 11
            jr nc,.dr
            ld a,(demo)
            or a
            jr nz,.dr
            ld a,(ix+0)
            ld (ix+0),0
            cp T_AMMO
            jr nz,.fu
            ld a,ROCKMAX
            ld (rockets),a
            ld a,S_PICK
            call sfx
            ld a,M_AMMO
            jp say
.fu:        ld a,(fuel)
            add a,48
            cp 96
            jr c,.df
            ld a,96
.df:        ld (fuel),a
            ld a,S_PICK
            call sfx
            ld a,M_PICK
            jp say
.dr:        ld a,(ix+11)
            jr .put
.man:       ld a,(alt)              ; hover over somebody, and up they come
            cp ALT
            jr c,.far
            ld a,(hsx)
            sub c
            add a,14
            cp 29
            jr nc,.far
            ld a,(gh)               ; (on a roof the place on the screen is higher up)
            ld e,a
            ld a,(hsy)
            sub e
            sub b
            add a,10
            cp 21
            jr nc,.far
            call slow
            jr nc,.far
            inc (ix+10)
            ld a,(ix+10)
            cp 28
            jr nc,.aboard
            ld bc,(ex_)
            ld a,SPR_ROPE
            push ix
            call spr
            pop ix
            jr .wave
.aboard:    ld a,(demo)
            or a
            ret nz
            ld (ix+0),0
            ld a,S_PICK
            call sfx
            ld a,M_SAVED
            jp say
.far:       ld (ix+10),0
.wave:      ld bc,(ex_)
            ld a,(ticks)
            add a,(ix+8)
            rrca
            rrca
            rrca
            and 1
            add a,SPR_MAN
            jp .put

in_sight:   ; IX at C, B goes on the list of what can be hit
            ld a,(visn)
            cp VISMAX
            ret nc
            ld e,a
            inc a
            ld (visn),a
            ld d,0
            ld hl,VIS
            add hl,de
            add hl,de
            add hl,de
            add hl,de
            push ix
            pop de
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld (hl),c
            inc hl
            ld (hl),b
            ret

; ================================================================ the helicopter
heli:       ld hl,(px)
            ld de,(camx)
            or a
            sbc hl,de
            ld a,l
            ld (hsx),a
            ld hl,(py)
            ld de,(camy)
            or a
            sbc hl,de
            ld a,l
            ld (hsy),a
            ld a,(dead_t)
            or a
            jr z,.whole
            call C_POSE
            ret c
            jr .which
.whole:     call C_WET
            ; ---- which picture: turning and going both show
            ld c,0
            ld a,(alt)
            cp ALT
            jr c,.pose
            ld a,(held)
            ld b,a
            bit 1,b
            ld c,6
            jr nz,.pose
            ld c,0
            bit 0,b
            jr z,.nf
            inc c
.nf:        ld a,(turn)
            or a
            jr z,.pose
            jp m,.lt
            cp 3
            jr c,.pose
            inc c
            inc c
            inc c
            inc c
            jr .pose
.lt:        cp -2 & 255
            jr nc,.pose
            inc c
            inc c
.pose:      ld a,c                  ; pose x 32 + heading
            rrca
            rrca
            rrca
            ld c,a
            call heading
            add a,c
.which:     ld l,a
            ld h,1                  ; (never 0: nothing drawn yet)
            ld de,(lastp)           ; the same as in the picture before?
            ld (lastp),hl
            ld a,(lasts)
            ld c,a
            ld a,(hsx)
            and 3
            ld (lasts),a
            cp c
            jr nz,.new
            or a
            sbc hl,de
            add hl,de
            jr z,.same
.new:       ld a,l
            call heli_fetch
            ; ---- move it to its dot: a row becomes a cell wider
            ld a,(h_x)
            ld b,a
            ld a,(hsx)
            add a,b
            and 3
            add a,HIGH(SHR0)
.dot:       call 0
.same:
            call tickcode
            call pollfs
            ; ---- its shadow: every other dot dark
            ld a,(h_y)
            ld b,a
            ld a,(hsy)
            add a,b
            ld hl,gh                ; on a roof or a hill it lies higher up the screen
            sub (hl)
            jp c,.shaded            ; (out of the picture)
            ld b,a
            ld a,(h_x)
            ld c,a
            ld a,(hsx)
            add a,c
            ld c,a
            ld a,(alt)
            sub (hl)
            jr c,.s0
            srl a                   ; the sun stands in the left: the higher, the further off
            srl a
            inc a
            add a,c
            ld c,a
.s0:        call .spot
            ld de,SHBUF
            ld a,ROWS               ; no further than the picture goes
            sub b
            jr c,.shaded
            ld c,a
            ld a,(h_rows)
            cp c
            jr c,.fits
            ld a,c
.fits:      srl a
            jr z,.shaded
            ld ixl,a
            ld b,HIGH(MASK)
.shade:     call 0
            call tickcode
            call pollfs
.shaded:    ; ---- itself, higher up
            ld a,(blink)
            or a
            jr z,.solid
            dec a
            ld (blink),a
            rra
            ret c
.solid:     ld a,(alt)
            ld c,a
            ld a,(h_y)
            ld b,a
            ld a,(hsy)
            add a,b
            sub c
            ld b,a
            ld a,(h_x)
            ld c,a
            ld a,(hsx)
            add a,c
            ld c,a
            call .spot
            ld de,SHBUF
            ld b,HIGH(MASK)
            ld a,(h_rows)
            ld ixl,a
.body:      call 0
            ; ---- the rotor
            ld hl,rot
            ld a,(alt)
            or a
            jr z,.slow
            inc (hl)
            ld a,(hl)
            cp 5
            jr c,.rot
            ld (hl),0
            jr .rot
.slow:      ld a,(ticks)
            and 3
            jr nz,.rot
            inc (hl)
            ld a,(hl)
            cp 5
            jr c,.rot
            ld (hl),0
.rot:       ld a,(alt)
            ld c,a
            ld a,(hsy)
            sub c
            sub ROTUP
            ld b,a
            ld a,(hsx)
            ld c,a
            ld a,(hl)
            add a,SPR_ROTOR
            jp spr
.spot:      ld l,b                  ; C = left, B = top (inside the picture) -> HL
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,c
            srl a
            srl a
            ld e,a
            ld d,0
            add hl,de
            ld de,(buftop)
            add hl,de
            ret

; ================================================================ drawings.  Green (00) is see-through.
; A = number, C = x, B = y of its middle, both signed.   db cells, rows, middle x, middle y;  dw bytes of one of the four shifts
spr:        ld hl,seen
sp1:        ld (vec+1),hl
            push bc
            push af
            call tickcode
            call pollfs
            pop af
            pop bc
            ld l,a
            ld h,0
            add hl,hl
            ld de,SPRITES
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ex de,hl
sprite:     ld a,(hl)
            ld (sp_w),a
            inc hl
            ld a,(hl)
            ld (sp_rows),a
            inc hl
            ld a,c
            sub (hl)
            ld c,a
            inc hl
            ld a,b
            sub (hl)
            ld b,a
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,c
            and 3
            jr z,.at
.sh:        add hl,de
            dec a
            jr nz,.sh
.at:        ld a,(sp_w)
            ld e,a
            ld d,0
            ; ---- top and bottom
            ld a,b
            or a
            jp p,.top
            neg
            ld b,a
            ld a,(sp_rows)
            sub b
            ret c
            ret z
            ld (sp_rows),a
.sk:        add hl,de
            djnz .sk
.top:       ld a,ROWS
            sub b
            ret c
            ret z
            ld d,a
            ld a,(sp_rows)
            cp d
            jr c,.fits
            ld a,d
            ld (sp_rows),a
.fits:      ; ---- left and right
            xor a
            ld (sp_skip),a
            ld a,c
            cp 140                  ; 140 to 255 is left of the picture
            jr nc,.neg
            srl a
            srl a
            ld c,a
            jr .left
.neg:       sra c
            sra c
            ld a,c
            neg
            ld d,a                  ; cells cut off
            ld a,(sp_w)
            sub d
            ret c
            ret z
            ld (sp_w),a
            ld a,d
            ld (sp_skip),a
            ld e,a
            ld d,0
            add hl,de
            ld c,0
.left:      ld a,32
            sub c
            ret c
            ret z
            ld d,a
            ld a,(sp_w)
            sub d
            jr c,.in
            jr z,.in
            ld (sp_skip),a
            ld a,d
            ld (sp_w),a
.in:        push hl                 ; the drawing
            ld a,(sp_w)
            ld l,a                  ; 8 bytes of program a cell
            neg
            add a,32
            ld (sp_str),a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            ex de,hl
vec:        ld hl,0
            or a
            sbc hl,de
            push hl
            pop iy
            ld l,b
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld b,0
            add hl,bc
            ld bc,(buftop)
            add hl,bc
            pop de
            ld b,HIGH(MASK)
            ld a,(sp_rows)
            ld ixl,a
            ld a,(sp_str)
            ld ixh,a
            jp (iy)
sp_next:    dec ixl
            ret z
            ld a,l
            add a,ixh
            ld l,a
            jr nc,.a
            inc h
.a:         ld a,(sp_skip)
            add a,e
            ld e,a
            jr nc,.b
            inc d
.b:         jp (iy)
            ; 27 times: LD A,(DE) / LD C,A / LD A,(BC) / AND (HL) / OR C / LD (HL),A / INC HL / INC DE
            db $1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13
            db $1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13
            db $1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13
            db $1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13
            db $1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13
            db $1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13
            db $1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13
            db $1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13
            db $1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13,$1A,$4F,$0A,$A6,$B1,$77,$23,$13
seen:       jp sp_next
; ================================================================ words over the picture
say:        ld (msg),a
            ld a,80
            ld (msgt),a
            ret
words:      ld a,(stats)
            or a
            call nz,wstats
            ld a,(demo)
            or a
            jr z,.play
.press:     ld a,(ticks)
            and 24
            ret z
            ld a,M_PRESS
            jr .put
.play:      ld a,(msgt)
            or a
            ret z
            dec a
            ld (msgt),a
            ld a,(msg)
.put:       ld hl,MSGS
            cp M_GO                 ; the last two are the mission's own
            jr c,.c
            sub M_GO
            ld hl,MH_MSG
.c:         add a,a
            add a,a
            ld e,a
            ld d,0
            add hl,de
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld h,b
            ld l,c
; A plate at HL (cells, rows, bytes) goes to place DE of the picture, whole
plate:      call pollfs
            ld c,(hl)
            inc hl
            ld a,(hl)
            ld ixl,a
            inc hl
            ld a,32
            sub c
            ld ixh,a
            push hl
            ld hl,(buftop)
            add hl,de
            ex de,hl
            ld a,32                 ; so many LDI are left out
            sub c
            add a,a
            ld c,a
            ld b,0
            ld hl,plate_ldi
            add hl,bc
            push hl
            pop iy
            pop hl
            jp (iy)
wstats:     ld hl,(buftop)
            ld de,33
            add hl,de
            ex de,hl
            ld a,(fps)
            call number
            ld hl,s_fps
            call print
            ld a,(late)
            jp number3

; ================================================================ showing it
gen_blit:   ld hl,GENBLIT
            ld de,VRAM
            ld b,ROWS
.row:       ld c,16
.word:      ld (hl),$E1             ; POP HL
            inc hl
            ld (hl),$22             ; LD (nn),HL
            inc hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            inc de
            inc de
            dec c
            jr nz,.word
            ld a,b
            and 3
            jr nz,.no
            push bc                 ; a speaker tick after every fourth row
            push de
            ex de,hl
            ld hl,tickcode
            ld bc,TICKLEN
            ldir
            ex de,hl
            pop de
            pop bc
.no:        djnz .row
            ld (hl),$C3
            inc hl
            ld (hl),LOW(blit_ret)
            inc hl
            ld (hl),HIGH(blit_ret)
            ret

; Whoever calls this has called POLLFS no more than 8,000 T before: a sync that has begun since then will still do (the copy
; takes 16,500 T, the picture begins 26,900 T after the sync).  One that began earlier is no good.
present:    call snd
            ld hl,0
.wait:      call pollfs
            jr nz,.edge
            inc hl
            ld a,l
            and 15
            jr nz,.wait
            call tickcode
            jr .wait
.edge:      ld a,(fields)
            cp 2
            jr c,.wait
            ld (nfields),a
            ld (idle),hl
            xor a
            ld (fields),a
            exx
            ld de,(stepb)
            exx
            ld (savesp),sp
            ld hl,(buftop)
            ld sp,hl
            jp GENBLIT
blit_ret:   ld sp,(savesp)
            exx
            ld de,(step_)
            exx
            ld a,(nfields)          ; how are we doing?
            ld b,a
            cp 3
            jr c,.on
            ld hl,late
            inc (hl)
.on:        ld hl,pics
            inc (hl)
            ld a,(fcount)
            add a,b
            cp 50
            jr c,.n
            sub 50
            ld c,(hl)
            ld (hl),0
            ld hl,fps
            ld (hl),c
.n:         ld (fcount),a
            ret

; ================================================================ the panel: one thing after each picture, while the blanking lasts
panel:      ld hl,pjob
            inc (hl)
            ld a,(hl)
            and 3
            jp z,.arm
            dec a
            jp z,.fuel
            dec a
            jp z,.left
            ; ---- the way to go: the next target, or home
            ld hl,(goalx)
            ld de,(goaly)
.go:        push de
            ld de,(px)
            or a
            sbc hl,de
            ex (sp),hl
            ld de,(py)
            or a
            sbc hl,de
            ex de,hl
            pop hl
            call aim
            add a,2                 ; eight of them
            rra
            rra
            and 7                   ; x 14
            ld l,a
            ld h,0
            add hl,hl
            ld e,l
            ld d,h
            add hl,hl
            add hl,hl
            add hl,hl
            or a
            sbc hl,de
            ld de,ARROWS
            add hl,de
            ld de,VRAM+57*32+30
            ld b,7
.a:         ld a,(hl)
            ld (de),a
            inc hl
            inc e
            ld a,(hl)
            ld (de),a
            inc hl
            ld a,e
            add a,31
            ld e,a
            jr nc,.an
            inc d
.an:        djnz .a
            ret
.left:      bit 2,(hl)
            jr z,.cnt0
            ld a,(rockets)          ; rockets, machines
            ld de,VRAM+58*32+23
            call number
            ld a,(lives)
            ld de,VRAM+58*32+27
            jp glyph
.cnt0:      ld a,(todo)
            ld de,VRAM+58*32+29
            cp 10
            call c,glyph
            ld a,(MH_NG)            ; what is left to do, and the nearest of it
            ld b,a
            ld c,0
            ld hl,(MH_HX)
            ld (goalx),hl
            ld hl,(MH_HY)
            ld (goaly),hl
            ld a,c
            ld (goalt),a
            ld hl,$7FFF
            ld (near_),hl
            ld a,b
            or a
            jr z,.cnt
            ld ix,ENTS
.r:         ld a,(ix+0)
            or a
            jr z,.nr
            cp T_WRECK
            jr z,.nr
            inc c
            cp T_BOSS               ; (that one last)
            jr nz,.r1
            ld a,c
            dec a
            jr nz,.nr
.r1:        ld l,(ix+2)
            ld h,(ix+3)
            ld de,(px)
            or a
            sbc hl,de
            call absh
            push hl
            ld l,(ix+4)
            ld h,(ix+5)
            ld de,(py)
            or a
            sbc hl,de
            call absh
            add hl,hl
            pop de
            add hl,de
            ld de,(near_)
            or a
            sbc hl,de
            jr nc,.nr
            add hl,de
            ld (near_),hl
            ld a,(ix+0)
            ld (goalt),a
            ld l,(ix+2)
            ld h,(ix+3)
            ld (goalx),hl
            ld l,(ix+4)
            ld h,(ix+5)
            ld (goaly),hl
.nr:        ld de,ENTSZ
            add ix,de
            djnz .r
            ld hl,todo
            ld a,c
            cp (hl)
            jr z,.cnt
            or a
            ld a,(demo)
            jr nz,.cnt
            or a
            ld a,M_ALL
            call z,say
.cnt:       ld a,c
            ld (todo),a
            ret
.arm:       ld a,(armour)
            ld de,VRAM+58*32+4
            jr .bar
.fuel:      ld a,(fuel)
            srl a
            srl a
            ld de,VRAM+58*32+15
.bar:       ld hl,BARS              ; 0-24 dots: 6 bytes
            ld c,a
            cp 7
            jr nc,.b
            ld hl,BARSR             ; low: red
.b:         ld b,6
.c:         push hl
            ld a,c
            cp 4
            jr c,.d
            ld a,4
.d:         add a,l
            ld l,a
            jr nc,.e
            inc h
.e:         ld a,(hl)
            push de
            ld h,3
.f:         ld (de),a
            ex af,af'
            ld a,e
            add a,32
            ld e,a
            jr nc,.g
            inc d
.g:         ex af,af'
            dec h
            jr nz,.f
            pop de
            inc de
            ld a,c
            sub 4
            jr nc,.h
            xor a
.h:         ld c,a
            pop hl
            djnz .c
            ret
BARS:       db $AA,$6A,$5A,$56,$55
BARSR:      db $AA,$EA,$FA,$FE,$FF

number3:    ld b,0
.h:         sub 100
            jr c,.u
            inc b
            jr .h
.u:         add a,100
            push af
            ld a,b
            call glyph
            pop af
number:     ld b,0                  ; A as two digits at DE
.t:         sub 10
            jr c,.u
            inc b
            jr .t
.u:         add a,10
            push af
            ld a,b
            call glyph
            pop af
            jp glyph

waitfs:     call pollfs
            jr z,waitfs
            ret
frame_page: call blank              ; blue, and the panel's words
            ld hl,s_panel
            ld de,VRAM+58*32
            jp print
blank:      call waitfs             ; (that one may have begun a while ago)
            call waitfs
            exx
            ld b,$09
            exx
            ld a,$09
            ld (LATCH),a
            ld hl,VRAM
            ld de,VRAM+1
            ld bc,1023
            ld (hl),$AA
            ldir
            call waitfs
            ld hl,VRAM+1024
            ld de,VRAM+1025
            ld bc,1023
            ld (hl),$AA
            ldir
            jp waitfs
dead:       ld a,$09
            ld (LATCH),a
            ld hl,VRAM              ; the card has gone, or the file is not the one this belongs to: stripes
            ld bc,2048
.l:         ld (hl),$0F
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.l
            jr $

; ================================================================ keys and joystick 1
controls:   ld e,0                  ; 0 up, 1 down, 2 left, 3 right, 4 fire, 5 the second button
            ld a,($68EF)
            bit 5,a                 ; M
            jr nz,.k1
            set 2,e
.k1:        bit 3,a                 ; ,
            jr nz,.k2
            set 3,e
.k2:        bit 4,a                 ; SPACE
            jr nz,.k3
            set 4,e
.k3:        ld a,($68FE)
            bit 4,a                 ; Q
            jr nz,.k4
            set 0,e
.k4:        ld a,($68FD)
            bit 4,a                 ; A
            jr nz,.k5
            set 1,e
.k5:        bit 1,a                 ; S
            jr nz,.k5a
            set 5,e
.k5a:       ld a,($68BF)
            bit 2,a                 ; RETURN
            jr nz,.k6
            set 4,e
.k6:        ld a,(joyok)
            or a
            jr z,.k7
            in a,($2C)              ; directions from here, but never the buttons: this port shows both in one
            cpl
            and 15
            or e
            ld e,a
            in a,($2E)
            cpl
            and 16
            or e
            ld e,a
            in a,($2D)
            cpl
            and 16
            add a,a
            or e
            ld e,a
.k7:        ld a,(raw)
            cpl
            and e
            ld (pressed),a
            ld a,e
            ld (raw),a
            ld (held),a
            ret
; F how fast it runs;  T the rotor's sound;  P pause;  V the map
keys:       ld e,0
            ld a,($68FD)
            bit 5,a                 ; F
            jr nz,.a
            set 0,e
.a:         ld a,($68FE)
            bit 0,a                 ; T
            jr nz,.b
            set 1,e
.b:         ld a,($68BF)
            bit 4,a                 ; P
            jr nz,.b2
            set 2,e
.b2:        ld a,($68FB)
            bit 5,a                 ; V
            jr nz,.b3
            set 3,e
.b3:        ld a,(kheld)
            cpl
            and e
            ld d,a
            ld a,e
            ld (kheld),a
            rr d
            jr nc,.c
            ld a,(stats)
            xor 1
            ld (stats),a
            xor a
            ld (late),a
.c:         rr d
            jr nc,.e
            ld a,(rotoff)
            xor 1
            ld (rotoff),a
            ld (quietly),a
.e:         ld a,(demo)
            or a
            ret nz
            ld a,d
            and 3
            ret z
            add a,3
            ld (leave),a
            ret
outset:     ld (outp),a             ; 0 speaker, 1 cassette socket, 2 both.  The socket gets 0 or 6, never what lies between (a VZ300 has no middle there)
            ld hl,$2106
            or a
            jr z,.h
            ld h,l
            dec a
            jr z,.h
            ld h,$27
.h:         ld a,h
            ld (outmask),a
            ret
outp:       db 0
outmask:    db $21
level:      db 1                    ; 0 easy, 1 normal, 2 hard
smode:      db 0                    ; how one steers: 0 left and right turn the nose, 1 it goes where the stick points
dirs:       db $FF,0,16,$FF,24,28,20,24,8,4,12,8,$FF,0,16,$FF    ; up 1, down 2, left 4, right 8 -> heading
joytest:    ld a,(joyok)            ; an interface answers with nothing held, 256 times over
            or a
            ret nz
            ld bc,$001F
.l:         in a,($2C)
            and c
            ld c,a
            in a,($2E)
            or 15
            and c
            ld c,a
            in a,($2D)
            or 15
            and c
            ld c,a
            djnz .l
            cp $1F
            ret nz
            ld (joyok),a
            ret

; ================================================================ sound: one note a picture; the ticks in card.asm play it
snd_reset:  exx
            ld b,$09
            ld c,0
            ld de,0
            ld h,d
            ld l,e
            exx
            ret
sfx:        push hl                 ; A = number: the higher goes first
            push de
            ld e,a
            ld a,(sfxp+1)
            or a
            jr z,.go
            ld a,(sfxpri)
            cp e
            jr z,.go
            jr nc,.no
.go:        ld a,e
            ld (sfxpri),a
            add a,a
            ld e,a
            ld d,0
            ld hl,sfxtab-2
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (sfxp),de
.no:        pop de
            pop hl
            ret
snd:        ld a,(outmask)          ; which bits of the latch move: the speaker's, the cassette socket's, or both
            ld c,a
            ld hl,(sfxp)
            ld a,h
            or a
            jr z,.quiet
            ld a,(hl)
            inc hl
            ld (sfxp),hl
            or a
            jr z,.end
            cp 3
            jr nc,.tone
            dec a                   ; 1 a random note, 2 a lower one
            jr nz,.low
            ld a,r
            and 63
            add a,60
            jr .tone
.low:       ld a,r
            and 31
            add a,24
.tone:      ld h,a
            ld l,0
            srl h
            rr l
            srl h
            rr l
            jr .set
.end:       ld (sfxp+1),a
.quiet:     ld a,(quietly)          ; nothing else: the blades, a beat every other picture
            ld b,a
            ld a,(dead_t)
            or b
            jr nz,.none
            ld a,(alt)
            or a
            ld a,(ticks)
            jr nz,.b
            and 2
            jr nz,.none
.b:         rra
            jr c,.none
            ld a,r
            and 7
            add a,30
            jr .tone
.none:      ld c,0
            ld hl,0
.set:       ld (step_),hl
            ex de,hl
            ld h,d
            ld l,e
            srl h
            rr l
            srl h
            rr l
            ld a,e                  ; three quarters of it, for the copy's quicker ticks
            sub l
            ld l,a
            ld a,d
            sbc a,h
            ld h,a
            ld (stepb),hl
            ld a,c
            push de
            exx
            pop de
            ld c,a
            exx
            ret
S_GUN       equ 1
S_FOE       equ 2
S_HIT       equ 3
S_ROCKET    equ 4
S_HURT      equ 5
S_PICK      equ 6
S_BOOM      equ 7
S_HOME      equ 8
sfxtab:     dw fx_gun,fx_foe,fx_hit,fx_rocket,fx_hurt,fx_pick,fx_boom,fx_home
fx_gun:     db 190,1,0
fx_foe:     db 120,90,0
fx_hit:     db 230,210,0
fx_rocket:  db 220,180,1,150,1,120,1,100,0
fx_hurt:    db 60,1,50,2,40,0
fx_pick:    db 120,150,190,240,240,0
fx_boom:    db 210,1,160,1,1,2,1,2,2,60,2,40,2,2,30,0
fx_home:    db 80,80,100,100,120,120,160,160,160,120,120,160,160,160,160,0

            include "flow.asm"
            include "card.asm"
            include "../build/unroll.inc"
            ; (on) a plate: the next row
            ld a,e
            add a,ixh
            ld e,a
            jr nc,pl_a
            inc d
pl_a:       dec ixl
            ret z
            jp (iy)
            include "load.asm"

print:      ld a,(hl)               ; letters at HL ($FF ends) to DE, on the screen or in BUF
            inc hl
            cp $FF
            ret z
            push hl
            call glyph
            pop hl
            jr print
glyph:      ld l,a
            ld h,0
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,font
            add hl,bc
            push de
            ld b,5
.l:         ld a,(hl)
            ld (de),a
            inc hl
            ld a,e
            add a,32
            ld e,a
            jr nc,.n
            inc d
.n:         djnz .l
            pop de
            inc de
            ret
            include "../build/data.inc"

fslast:     db 0
fields:     db 0
nfields:    db 2
errors:     db 0
rmode:      db 2
pend:       db 0
r_n1:       db 4
r_n2:       db 0
r_lba2:     dw 0,0
first:      db 0
step_:      dw 0
stepb:      dw 0
idle:       dw 0
savesp:     dw 0
sfxp:       dw 0
sfxpri:     db 0
demo:       db 1
robot:      db 0
quietly:    db 1                    ; no blades just now: films, the map
rotoff:     db 0                    ; no blades wanted (T, the options)
stats:      db 0
late:       db 0
pics:       db 0
fcount:     db 0
fps:        db 0
raw:        db $FF
kheld:      db $FF
buftop:     dw BUF
sp_w:       db 0
sp_rows:    db 0
sp_skip:    db 0
sp_str:     db 0
ex_:        dw 0
            ; ---- cleared for each game
vars:
held:       db 0
pressed:    db 0
ticks:      db 0
leave:      db 0                    ; 1 to the demonstration, 2 to a game
over:       db 0
dead_t:     db 0
pjob:       db 0
px_f:       db 0
px:         dw 0
py_f:       db 0
py:         dw 0
vx:         dw 0
vy:         dw 0
hd8:        db 0
turn:       db 0
alt:        db 0
ofx:        dw 0
ofy:        dw 0
ncamx:      dw 0
ncamy:      dw 0
camx:       dw 0
camy:       dw 0
hsx:        db 0
hsy:        db 0
rot:        db 0
lastp:      dw 0
lasts:      db 0
h_rows:     db 0                    ; the helicopter's picture: rows, and its corner from the helicopter's middle
h_x:        db 0
h_y:        db 0
blink:      db 0
fuel:       db 0
armour:     db 0
reload:     db 0
rload2:     db 0
rockets:    db 0
spares:     db 0
called:     db 0
brake:      db 0
dhead:      db 0
near_:      dw 0
todo:       db 0                    ; targets and people left
gh:         db 0                    ; the ground under us, rows
ghn:        db 0
settle:     db 0
gha:        db 0                    ; and the highest there or a little further on
goalt:      db 0
oldx:       dw 0
oldy:       dw 0
goalx:      dw 0
goaly:      dw 0
dtime:      dw 0
visn:       db 0
boomn:      db 0
boomt:      db 0
wayn:       db 0
msg:        db 0
msgt:       db 0
varsend:
codeend:
            assert codeend <= $6800
