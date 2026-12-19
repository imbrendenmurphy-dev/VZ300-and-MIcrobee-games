; =====================================================================
;  game.asm - the ship, shots, enemies, collisions, the HUD
; =====================================================================

; ---------------------------------------------------------------------
; add_score: DE = BCD points (D = thousands/hundreds, E = tens/units)
add_score:
            ld a,(demo)
            or a
            ret nz
            ld hl,score+2
            ld a,(hl)
            add a,e
            daa
            ld (hl),a
            dec hl
            ld a,(hl)
            adc a,d
            daa
            ld (hl),a
            dec hl
            ld a,(hl)
            adc a,0
            daa
            ld (hl),a
            ld a,1
            ld (hud_dirty),a
            ld a,(next_life)
            ld b,a
            ld a,(score)
            cp b
            ret c
            ld a,b
            add a,1
            daa
            ld (next_life),a
            ld a,(lives)
            cp 6
            jr nc,.f
            inc a
            ld (lives),a
.f:         ld hl,sfx_life
            ld a,5
            jp play_sfx

; ---------------------------------------------------------------------
; the ship
ship_update:
            ld a,(s_dead)
            or a
            ret nz
            ld a,(s_inv)
            or a
            jr z,.ni
            dec a
            ld (s_inv),a
.ni:        ld a,(in_now)
            ld c,a
            ld a,(s_lx)
            bit 2,c
            jr z,.nl
            sub 2
            cp 4
            jr nc,.nl
            ld a,4
.nl:        bit 3,c
            jr z,.nr
            add a,2
            cp DECKW-3
            jr c,.nr
            ld a,DECKW-4
.nr:        ld (s_lx),a
            ld a,(s_h)
            bit 0,c
            jr z,.nu
            inc a
            cp TOPH+1
            jr c,.nu
            ld a,TOPH
.nu:        bit 1,c
            jr z,.nd
            or a
            jr z,.nd
            dec a
.nd:        ld (s_h),a
            ; fire
            ld a,(s_cool)
            or a
            jr z,.cf
            dec a
            ld (s_cool),a
            jr .nf
.cf:        bit 4,c
            jr z,.nf
            ld ix,shots
            ld b,MAXSHOT
            ld de,SHOTSZ
.fs:        ld a,(ix+3)
            or a
            jr z,.got
            add ix,de
            djnz .fs
            jr .nf
.got:       ld hl,(scroll)
            ld de,SHIP_AR+3
            add hl,de
            ld (ix+0),l
            ld (ix+1),h
            ld a,(s_lx)
            ld (ix+2),a
            ld a,(s_h)
            inc a
            ld (ix+3),a             ; h (never 0 here: life is +4)
            ld (ix+4),14            ; life
            ld a,5
            ld (s_cool),a
            ld hl,sfx_laser
            ld a,2
            call play_sfx
.nf:        ; the ship against the walls
            ld hl,(scroll)
            ld de,SHIP_AR-1
            add hl,de
            ld (tb_a0),hl
            inc hl
            inc hl
            inc hl
            ld (tb_a1),hl
            ld a,(s_lx)
            sub 3
            ld (tb_x0),a
            add a,7
            ld (tb_x1),a
            ld a,(s_h)
            ld (tb_h0),a
            add a,2
            ld (tb_h1),a
            call hit_solid
            jp c,ship_hit
            call ship_clip
            ; fuel
            ld a,(demo)
            or a
            ret nz
            ld hl,fuel_t
            dec (hl)
            ret nz
            ld a,(fuel_rl)
            ld (hl),a
            ld a,(s_deck)
            or a
            jr nz,.fd
            sla (hl)                ; slower in open space
.fd:        ld a,(fuel)
            or a
            jp z,ship_hit
            dec a
            ld (fuel),a
            ld a,1
            ld (hud_dirty),a
            ld a,(fuel)
            cp 16
            ret nc
            and 3
            ret nz
            ld hl,sfx_low
            ld a,3
            jp play_sfx

; ship_hit: blow up (unless invulnerable)
ship_hit:
            ld a,(demo)
            or a
            ret nz
            ld a,(s_inv)
            or a
            ret nz
            ld a,(s_dead)
            or a
            ret nz
            ld a,60
            ld (s_dead),a
            xor a
            ld (scroll_on),a
            ld hl,(scroll)
            ld de,SHIP_AR
            add hl,de
            ld a,(s_lx)
            ld b,a
            ld a,(s_h)
            ld c,a
            call spawn_boom
            ld hl,sfx_bigboom
            ld a,9
            jp play_sfx

; spawn_boom: HL = along, B = lateral, C = height
spawn_boom:
            push hl
            push bc
            call free_obj
            pop bc
            pop hl
            ret nc
            ld (ix+OB_TYPE),OT_BOOM
            ld (ix+OB_A),l
            ld (ix+OB_A+1),h
            ld (ix+OB_LX),b
            ld (ix+OB_H),c
            ld (ix+OB_T),0
            ret

; free_obj: IX = a free slot, carry; NC = none
free_obj:
            ld ix,objs
            ld b,MAXOBJ
            ld de,OBJSZ
.l:         ld a,(ix+OB_TYPE)
            or a
            jr z,.y
            add ix,de
            djnz .l
            or a
            ret
.y:         push ix
            pop hl
            ld d,h
            ld e,l
            inc de
            ld (hl),0
            ld bc,OBJSZ-1
            ldir
            scf
            ret

; ---------------------------------------------------------------------
; hit_solid: is the box tb_* inside any solid?  Carry = yes
hit_solid:
            ld hl,(lv_solid)
.l:         push hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,d
            and e
            inc a
            jr z,.no                ; $FFFF: the end
            push hl
            ld hl,(tb_a1)
            or a
            sbc hl,de
            pop hl
            jr c,.no                ; this one (and the rest) start after the box
            jr z,.no
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            push hl
            ld hl,(tb_a0)
            or a
            sbc hl,de
            pop hl
            jr nc,.next             ; it ends before the box
            ld a,(tb_x1)
            cp (hl)
            jr c,.next
            jr z,.next
            inc hl
            ld a,(tb_x0)
            cp (hl)
            jr nc,.next
            inc hl
            ld a,(tb_h1)
            cp (hl)
            jr c,.next
            jr z,.next
            inc hl
            ld a,(tb_h0)
            cp (hl)
            jr nc,.next
            pop hl
            scf
            ret
.next:      pop hl
            ld de,8
            add hl,de
            jr .l
.no:        pop hl
            or a
            ret

; ship_clip: what hides the ship.  A solid that is over the ship (higher than
; its bottom, across its line) and not beyond its nose covers the band of
; screen rows from the lower edge of its front face up to the far edge of its
; top.  While the ship is in the opening that band reaches above the ship and
; hides its upper part (s_clip: rows above it hidden); once the ship is out
; behind, the band covers its lower part until it climbs clear (s_clipb: rows
; from it down hidden).  Solids it flies beside or over don't count.
ship_clip:
            ld a,TOPROW
            ld (s_clip),a
            ld a,64
            ld (s_clipb),a
            ld a,63-SHIP_AR-3       ; the middle row of the ship
            ld hl,s_h
            sub (hl)
            ld (.mid+1),a
            push ix
            ld ix,(lv_solid)
            ld de,(scroll)
.l:         ld l,(ix+0)
            ld h,(ix+1)
            ld a,h
            and l
            inc a
            jr z,.x                 ; the end
            or a
            sbc hl,de               ; a0 from the bottom row
            ld a,h
            or a
            jr z,.pos
            inc a
            jr nz,.x                ; far ahead: this one and the rest
            ld a,l                  ; behind: no further than 64 back
            cp $C0
            jr nc,.k
            ld l,$C0
            jr .k
.pos:       ld a,l
            cp SHIP_AR+2
            jr nc,.x                ; starts beyond the ship's nose
.k:         ld c,l                  ; C = a0
            ld a,(s_lx)
            cp (ix+4)
            jr c,.n
            cp (ix+5)
            jr nc,.n                ; not across the ship's line
            ld a,(s_h)
            cp (ix+7)
            jr nc,.n                ; all below the ship
            ld l,(ix+2)
            ld h,(ix+3)
            or a
            sbc hl,de               ; a1 from the bottom row
            ld a,h
            or a
            jr z,.a1
            inc a
            ld a,l
            ld l,127                ; (a very long one)
            jr nz,.a1
            ld l,a                  ; behind: as it is, if no more than 64 back
            cp $C0
            jr nc,.a1
            ld l,$C0
.a1:        ld a,64
            sub l
            sub (ix+7)              ; the band's top: 64 - a1 - h1
.mid:       cp 0
            jr z,.top
            jp p,.bot               ; it starts below the middle: hide the bottom
.top:       ld a,64                 ; the band reaches above: hide the top
            sub c
            sub (ix+6)              ; 64 - a0 - h0: the row under the face
            ld b,a
            ld a,(s_clip)
            cp b
            jr nc,.n
            ld a,b
            ld (s_clip),a
            jr .n
.bot:       ld b,a
            ld a,(s_clipb)
            cp b
            jr c,.n
            ld a,b
            ld (s_clipb),a
.n:         ld bc,8
            add ix,bc
            jp .l
.x:         pop ix
            ret

; solid_advance: forget solids well behind
solid_advance:
            ld hl,(lv_solid)
            push hl
            inc hl
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)               ; a1
            pop hl
            ld a,(hl)
            inc hl
            and (hl)
            dec hl
            inc a
            ret z
            ex de,hl
            ld bc,8
            add hl,bc
            ld bc,(scroll)
            or a
            sbc hl,bc               ; a1 + 8 - scroll
            ret nc
            ex de,hl
            ld de,8
            add hl,de
            ld (lv_solid),hl
            ret

; on_deck: is there deck under the ship?  -> s_deck
; deck table: a0 (2), a1 (2), x0, x1 ... $FFFF
on_deck:
            ld hl,(scroll)
            ld de,SHIP_AR
            add hl,de
            ex de,hl                ; DE = the ship's along
            ld hl,(lv_decks)
.l:         ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld a,b
            and c
            inc a
            jr z,.no
            ; a0 <= ship < a1 ?
            push hl
            ld h,d
            ld l,e
            or a
            sbc hl,bc
            pop hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl                  ; (inc hl keeps the carry)
            jr c,.n2
            push hl
            ld h,d
            ld l,e
            or a
            sbc hl,bc
            pop hl
            jr nc,.n2
            ; x0 <= s_lx < x1 ?
            ld a,(s_lx)
            cp (hl)
            jr c,.n2
            inc hl
            cp (hl)
            jr nc,.n1
            ld a,1
            ld (s_deck),a
            ret
.n2:        inc hl
.n1:        inc hl
            jr .l
.no:        xor a
            ld (s_deck),a
            ret

; ---------------------------------------------------------------------
; spawn: objects coming into view
spawn:
            ld hl,(lv_objs)
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld a,d
            and e
            inc a
            ret z
            push de
            ld hl,(scroll)
            ld bc,63
            add hl,bc
            or a
            sbc hl,de
            pop de
            ret c                   ; not yet
            call free_obj
            ret nc                  ; full: try again next frame
            ld hl,(lv_objs)
            ld a,(hl)
            ld (ix+OB_A),a
            inc hl
            ld a,(hl)
            ld (ix+OB_A+1),a
            inc hl
            ld a,(hl)
            ld (ix+OB_TYPE),a
            inc hl
            ld a,(hl)
            ld (ix+OB_LX),a
            inc hl
            ld a,(hl)
            ld (ix+OB_H),a
            inc hl
            ld a,(hl)
            ld (ix+OB_E),a
            inc hl
            ld (lv_objs),hl
            call random
            and 31
            add a,10
            ld (ix+OB_T),a
            ld (ix+OB_D),1
            ld a,(ix+OB_TYPE)
            ld e,a
            ld d,0
            ld hl,hp_tab
            add hl,de
            ld a,(hl)
            ld (ix+OB_HP),a
            ld a,e
            cp OT_WARDEN
            jr nz,.n2
            ld a,(loop_n)
            add a,a
            add a,a
            add a,10
            ld (ix+OB_HP),a
            ld (boss_slot),ix
.n2:        cp OT_HEART
            jr nz,.n3
            ld a,(loop_n)
            add a,a
            add a,a
            add a,(ix+OB_HP)
            ld (ix+OB_HP),a
            ld (boss_slot),ix
            jp spawn
.n3:        cp OT_FIGHTER
            jp nz,spawn
            ; fighters start well along and fly in
            ld a,(ix+OB_E)
            and 1
            jp z,spawn
            ld (ix+OB_D),$FF
            jp spawn

; ---------------------------------------------------------------------
; objects
objs_update:
            ld ix,objs
            ld b,MAXOBJ
.l:         push bc
            ld a,(ix+OB_TYPE)
            or a
            call nz,obj_update
            ld de,OBJSZ
            add ix,de
            pop bc
            djnz .l
            ret

obj_update:
            ld l,(ix+OB_A)
            ld h,(ix+OB_A+1)
            call rel_a
            jr c,.on
            ld (ix+OB_TYPE),0       ; gone by
            ret
.on:        ld (o_ar),a
            ld a,(ix+OB_TYPE)
            add a,a
            ld e,a
            ld d,0
            ld hl,upd_tab-2
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            jp (hl)
o_ar:       db 0

upd_tab:    dw upd_gun, upd_none, upd_none, upd_silo, upd_fighter, upd_zap, upd_warden
            dw upd_mine, upd_sat, upd_boom, upd_none, upd_none
            dw upd_tank, upd_hunter, upd_vent, upd_orb, upd_cannon, upd_pzap, upd_sweep
            dw upd_layer, upd_none, upd_heart, upd_shield

upd_none:   jp touch_ship

upd_gun:
            dec (ix+OB_T)
            jp nz,touch_ship
            ld a,(loop_n)
            add a,a
            add a,a
            add a,a
            neg
            add a,50
            ld (ix+OB_T),a
            ld a,(o_ar)
            cp 18
            jp c,touch_ship
            cp 54
            jp nc,touch_ship
            ld c,4
            xor a
            call fire_shell
            jp touch_ship

upd_silo:
            ld a,(ix+OB_ST)
            or a
            jr nz,.fly
            ld a,(o_ar)
            cp 44
            jp nc,touch_ship
            ld (ix+OB_ST),1
            ld hl,sfx_launch
            ld a,3
            call play_sfx
            jp touch_ship
.fly:       ld a,(ix+OB_H)
            inc a
            ld (ix+OB_H),a
            cp 40
            jp c,touch_ship
            ld (ix+OB_TYPE),0
            ret

upd_fighter:
            ; in faster than the scroll
            ld l,(ix+OB_A)
            ld h,(ix+OB_A+1)
            dec hl
            ld (ix+OB_A),l
            ld (ix+OB_A+1),h
            ld a,(ix+OB_LX)
            add a,(ix+OB_D)
            ld (ix+OB_LX),a
            cp 6
            jr c,.flip
            cp DECKW-6
            jr c,.nf
.flip:      ld a,(ix+OB_D)
            neg
            ld (ix+OB_D),a
.nf:        ; climb or dive a little, now and then
            ld a,(frames)
            and 7
            jr nz,.nh
            ld a,(ix+OB_E)
            and 2
            jr z,.nh
            ld a,(s_h)
            cp (ix+OB_H)
            jr z,.nh
            jr c,.dn
            inc (ix+OB_H)
            jr .nh
.dn:        dec (ix+OB_H)
.nh:        dec (ix+OB_T)
            jp nz,touch_ship
            ld (ix+OB_T),40
            ld a,(o_ar)
            cp 24
            jp c,touch_ship
            cp 60
            jp nc,touch_ship
            ld c,1
            xor a
            call fire_shell
            jp touch_ship

upd_zap:
            ld a,(o_ar)
            cp SHIP_AR-1
            ret c
            cp SHIP_AR+2
            ret nc
            ld a,(s_h)
            add a,2
            cp (ix+OB_H)
            ret c
            ld a,(ix+OB_E)
            ld b,a
            ld a,(s_h)
            cp b
            ret z
            ret nc
            jp ship_hit

upd_mine:
            inc (ix+OB_T)
            ld a,(ix+OB_T)
            add a,a
            and 63
            ld e,a
            ld d,0
            ld hl,sin_tab
            add hl,de
            ld a,(hl)
            sra a
            sra a
            sra a                   ; -8..8
            add a,9
            ld (ix+OB_H),a
            jp touch_ship

upd_sat:
            ld a,(frames)
            and 3
            jp nz,touch_ship
            ld a,(ix+OB_LX)
            add a,(ix+OB_D)
            ld (ix+OB_LX),a
            cp 12
            jr c,.f
            cp DECKW-12
            jp c,touch_ship
.f:         ld a,(ix+OB_D)
            neg
            ld (ix+OB_D),a
            jp touch_ship

upd_boom:
            inc (ix+OB_T)
            ld a,(ix+OB_T)
            cp 12
            ret c
            ld (ix+OB_TYPE),0
            ret

upd_warden:
            ; it holds its distance and weaves
            ld hl,(scroll)
            ld de,SHIP_AR+14
            add hl,de
            ld a,(ix+OB_T)
            and 63
            ld e,a
            ld d,0
            push hl
            ld hl,sin_tab
            add hl,de
            ld a,(hl)
            pop hl
            sra a
            sra a
            sra a
            sra a
            sra a
            ld e,a
            add a,a
            sbc a,a
            ld d,a
            add hl,de
            ld (ix+OB_A),l
            ld (ix+OB_A+1),h
            inc (ix+OB_T)
            ld a,(ix+OB_T)
            add a,a
            and 63
            ld e,a
            ld d,0
            ld hl,sin_tab
            add hl,de
            ld a,(hl)
            sra a                   ; -32..32
            add a,DECKW/2
            ld (ix+OB_LX),a
            ld a,(ix+OB_T)
            add a,16
            and 63
            ld e,a
            ld hl,sin_tab
            add hl,de
            ld a,(hl)
            sra a
            sra a
            sra a
            sra a                   ; -4..4
            add a,8
            ld (ix+OB_H),a
            ld a,(ix+OB_F)
            or a
            jr z,.nfl
            dec (ix+OB_F)
.nfl:       ld a,(ix+OB_T)
            and 31
            ret nz
            ld c,9
            ld a,1
            call fire_shell
            ld a,(loop_n)
            or a
            ret z
            ld c,3
            ld a,1
            jp fire_shell

; ---------------------------------------------------------------------
; the newer hands

; the crawler: patrols E either side of where it started, firing like a gun
upd_tank:
            ld a,(ix+OB_ST)
            or a
            jr nz,.go
            inc (ix+OB_ST)
            ld a,(ix+OB_LX)
            ld (ix+OB_F),a          ; its post
.go:        ld a,(frames)
            and 1
            jp nz,upd_gun
            ld a,(ix+OB_LX)
            add a,(ix+OB_D)
            ld (ix+OB_LX),a
            sub (ix+OB_F)
            jp p,.p
            neg
.p:         cp (ix+OB_E)
            jp c,upd_gun
            ld a,(ix+OB_D)
            neg
            ld (ix+OB_D),a
            jp upd_gun

; the hunter: wakes when near, then turns and dives at the ship
upd_hunter:
            ld a,(o_ar)
            bit 7,a
            jr nz,.mv               ; gone past: keep going
            cp 50
            jp nc,touch_ship
.mv:
            ld l,(ix+OB_A)
            ld h,(ix+OB_A+1)
            dec hl
            ld (ix+OB_A),l
            ld (ix+OB_A+1),h
            ld a,(o_ar)
            cp SHIP_AR+5
            jp c,touch_ship         ; committed
            ld a,(s_lx)
            cp (ix+OB_LX)
            jr z,.h
            jr c,.l
            inc (ix+OB_LX)
            jr .h
.l:         dec (ix+OB_LX)
.h:         ld a,(frames)
            and 1
            jp nz,touch_ship
            ld a,(s_h)
            cp (ix+OB_H)
            jp z,touch_ship
            jr c,.d
            inc (ix+OB_H)
            jp touch_ship
.d:         dec (ix+OB_H)
            jp touch_ship

; the vent: quiet, then a plume up to E high, then quiet.  OB_D = its height now
upd_vent:
            inc (ix+OB_T)
            ld a,(ix+OB_T)
            and 63
            sub 28                  ; 0-27 quiet
            jr c,.off
            cp 8
            jr c,.up                ; 28-35 rising
            sub 8
            cp 16
            jr c,.full              ; 36-51 full
            sub 16
            cp 8
            jr nc,.off              ; 52-59 falling, then quiet
            neg
            add a,8
            jr .up2
.up:        inc a
.up2:       add a,a
            add a,a
            cp (ix+OB_E)
            jr c,.set
.full:      ld a,(ix+OB_E)
            jr .set
.off:       xor a
.set:       ld (ix+OB_D),a
            or a
            ret z
            ld b,a
            ld a,(o_ar)
            sub SHIP_AR-2
            cp 5
            ret nc
            ld a,(ix+OB_LX)
            ld c,a
            ld a,(s_lx)
            sub c
            jr nc,.p
            neg
.p:         cp 5
            ret nc
            ld a,(s_h)
            cp b
            ret nc                  ; over the plume
            jp ship_hit

; the sentry: circles its post (lateral +-16, height E +-8), firing now and then
upd_orb:
            ld a,(ix+OB_ST)
            or a
            jr nz,.go
            inc (ix+OB_ST)
            ld a,(ix+OB_LX)
            ld (ix+OB_F),a
.go:        inc (ix+OB_T)
            ld a,(ix+OB_T)
            and 63
            ld e,a
            ld d,0
            ld hl,sin_tab
            add hl,de
            ld a,(hl)
            sra a
            sra a
            add a,(ix+OB_F)
            ld (ix+OB_LX),a
            ld a,e
            add a,16
            and 63
            ld e,a
            ld hl,sin_tab
            add hl,de
            ld a,(hl)
            sra a
            sra a
            sra a
            add a,(ix+OB_E)
            ld (ix+OB_H),a
            ld a,(ix+OB_T)
            and 63
            jp nz,touch_ship
            ld a,(o_ar)
            cp 24
            jp c,touch_ship
            ld c,2
            ld a,1
            call fire_shell
            jp touch_ship

; the twin cannon: bursts of three
upd_cannon:
            dec (ix+OB_T)
            jp nz,touch_ship
            ld a,(o_ar)
            cp 18
            jr c,.idle
            cp 58
            jr nc,.idle
            ld c,5
            xor a
            call fire_shell
            inc (ix+OB_ST)
            ld a,(ix+OB_ST)
            cp 3
            ld (ix+OB_T),5
            jp c,touch_ship
            ld (ix+OB_ST),0
.idle:      ld a,(loop_n)
            add a,a
            add a,a
            add a,a
            neg
            add a,70
            ld (ix+OB_T),a
            jp touch_ship

; the pulse barrier: on for 36 frames in 64 (OB_ST = on)
upd_pzap:
            inc (ix+OB_T)
            ld a,(ix+OB_T)
            and 63
            cp 36
            ld a,0
            jr nc,.s
            inc a
.s:         ld (ix+OB_ST),a
            or a
            ret z
            jp upd_zap

; the sweeper: a band six high riding up and down
upd_sweep:
            inc (ix+OB_T)
            ld a,(ix+OB_T)
            and 63
            ld e,a
            ld d,0
            ld hl,sin_tab
            add hl,de
            ld a,(hl)
            sra a
            sra a
            sra a                   ; -8..8
            add a,10
            ld (ix+OB_H),a
            add a,6
            ld (ix+OB_E),a
            jp upd_zap

; the layer: comes in, keeps its distance, weaves and sows six mines, then goes
upd_layer:
            ld l,(ix+OB_A)
            ld h,(ix+OB_A+1)
            ld de,0
            ld a,(o_ar)
            cp 46
            jr nc,.k                ; coming in
            inc e
            ld a,(ix+OB_ST)
            cp 6
            jr c,.k
            ld e,3                  ; done: away
.k:         add hl,de
            ld (ix+OB_A),l
            ld (ix+OB_A+1),h
            inc (ix+OB_T)
            ld a,(ix+OB_T)
            add a,a
            and 63
            ld e,a
            ld d,0
            ld hl,sin_tab
            add hl,de
            ld a,(hl)
            sra a                   ; -32..32
            add a,DECKW/2
            ld (ix+OB_LX),a
            ld a,(o_ar)
            cp 46
            jp nc,touch_ship
            ld a,(ix+OB_ST)
            cp 6
            jp nc,touch_ship
            dec (ix+OB_F)
            jp p,touch_ship
            ld (ix+OB_F),20
            inc (ix+OB_ST)
            ld l,(ix+OB_A)
            ld h,(ix+OB_A+1)
            ld b,(ix+OB_LX)
            push ix
            push hl
            push bc
            call free_obj
            pop bc
            pop hl
            jr nc,.nf
            ld (ix+OB_TYPE),OT_MINE
            ld (ix+OB_A),l
            ld (ix+OB_A+1),h
            ld (ix+OB_LX),b
            ld (ix+OB_HP),1
            ld (ix+OB_D),1
.nf:        pop ix
            jp touch_ship

; ---------------------------------------------------------------------
; the Heart: Zone 5's boss.  It comes up to SHIP_AR+18 and holds there (the scroll has
; stopped), drifting across and up and down, spinning a cage of four plates (OB_T is the
; spin).  OB_ST = a plate was in front of its glow last frame (the plates set OB_D).
upd_heart:
            ld a,(o_ar)
            cp SHIP_AR+19
            jr nc,.far              ; still coming in with the deck
            ld hl,(scroll)
            ld de,SHIP_AR+18
            add hl,de
            ld (ix+OB_A),l
            ld (ix+OB_A+1),h
.far:       inc (ix+OB_T)
            ld a,(ix+OB_HP)
            cp 7
            jr nc,.sp
            inc (ix+OB_T)           ; hurt: it spins faster
.sp:        ld a,(ix+OB_D)
            ld (ix+OB_ST),a
            ld (ix+OB_D),0
            ld a,(ix+OB_F)
            or a
            jr z,.nf
            dec (ix+OB_F)
.nf:        ; across: 80 +- 28, slowly
            ld a,(frames)
            rrca
            and 63
            ld e,a
            ld d,0
            ld hl,sin_tab
            add hl,de
            ld a,(hl)
            sra a
            ld b,a
            sra a
            sra a
            sra a
            neg
            add a,b                 ; *7/16
            add a,DECKW/2
            ld (ix+OB_LX),a
            ; up and down: 5 +- 4
            ld a,(frames)
            rrca
            rrca
            add a,16
            and 63
            ld e,a
            ld hl,sin_tab
            add hl,de
            ld a,(hl)
            sra a
            sra a
            sra a
            sra a
            add a,5
            ld (ix+OB_H),a
            ; shells, and now and then a hunter
            ld a,(o_ar)
            cp SHIP_AR+19
            ret nc
            ld a,(frames)
            and 31
            jr nz,.nh
            ld c,7
            ld a,1
            call fire_shell
            ld a,(loop_n)
            or a
            ret z
            ld c,3
            ld a,1
            jp fire_shell
.nh:        cp 16
            ret nz
            ld a,(frames)
            and 64
            ret z
            ld l,(ix+OB_A)
            ld h,(ix+OB_A+1)
            ld b,(ix+OB_LX)
            ld c,(ix+OB_H)
            push ix
            push hl
            push bc
            call free_obj
            pop bc
            pop hl
            jr nc,.nf2
            ld (ix+OB_TYPE),OT_HUNTER
            ld (ix+OB_A),l
            ld (ix+OB_A+1),h
            ld (ix+OB_LX),b
            ld a,c
            add a,6
            ld (ix+OB_H),a
            ld (ix+OB_HP),1
            ld (ix+OB_D),1
            ld (ix+OB_T),0
.nf2:       pop ix
            ret

; a plate of the cage: plate E of four, a quarter turn apart, 24 across and 8 along
; from the Heart.  OB_ST = on the near side (drawn in front)
upd_shield:
            ld iy,(boss_slot)
            ld a,(iy+OB_TYPE)
            cp OT_HEART
            jr z,.on
            ld (ix+OB_TYPE),OT_BOOM ; the Heart is gone
            ld (ix+OB_T),0
            ret
.on:        ld a,(ix+OB_E)          ; where draw_heart finds plate E
            add a,a
            ld e,a
            ld d,0
            ld hl,cage
            add hl,de
            push ix
            pop de
            ld (hl),e
            inc hl
            ld (hl),d
            ld a,(ix+OB_E)
            rrca
            rrca
            rrca
            rrca
            and $30                 ; E*16
            add a,(iy+OB_T)
            and 63
            ld (.th+1),a
            ld e,a
            ld d,0
            ld hl,sin_tab
            add hl,de
            ld a,(hl)               ; across: sin
            ld c,a
            sra a
            sra a
            ld b,a
            sra a
            add a,b                 ; *3/8
            add a,(iy+OB_LX)
            ld (ix+OB_LX),a
            ld a,(iy+OB_H)
            add a,3
            ld (ix+OB_H),a
.th:        ld a,0
            add a,16
            and 63
            ld e,a
            ld hl,sin_tab
            add hl,de
            ld a,(hl)               ; along: cos
            ld b,0
            or a
            jp p,.bk
            inc b                   ; the near side
.bk:        ld (ix+OB_ST),b
            sra a
            sra a
            sra a
            ld e,a
            add a,a
            sbc a,a
            ld d,a
            ld l,(iy+OB_A)
            ld h,(iy+OB_A+1)
            add hl,de
            ld (ix+OB_A),l
            ld (ix+OB_A+1),h
            ; in front of the glow?
            ld a,b
            or a
            ret z
            ld a,c
            or a
            jp p,.ab
            neg
.ab:        cp 24
            ret nc
            ld (iy+OB_D),1
            ret


; touch_ship: the object at IX against the ship
touch_ship:
            ld a,(o_ar)
            sub SHIP_AR-2
            cp 5
            ret nc
            ld a,(ix+OB_LX)
            ld b,a
            ld a,(s_lx)
            sub b
            jr nc,.p
            neg
.p:         cp 6
            ret nc
            ld a,(ix+OB_TYPE)
            ld e,a
            ld d,0
            ld hl,hgt_tab
            add hl,de
            ld a,(ix+OB_H)
            add a,(hl)              ; top
            ld b,a
            ld a,(s_h)
            cp b
            ret nc                  ; above it
            add a,3
            cp (ix+OB_H)
            ret c                   ; under it
            ret z
            call kill_obj
            jp ship_hit

hgt_tab:    db 0,5,6,6,6,3,0,4,5,4,0,0,0
            db 6,5,0,5,6,0,0,5,6,12,7
hp_tab:     db 0,1,1,1,1,1,1,0,1,3,1,1,1
            db 2,1,1,2,2,1,1,3,1,16,1

; fire_shell: from IX, C = height above it, A = kind
fire_shell:
            ld b,a
            ld a,(s_dead)
            or a
            ret nz
            ld a,(fire_gap)
            or a
            ret nz
            push ix
            pop hl
            ld iy,shells
            ld de,SHELLSZ
            ld a,MAXSHELL
.l:         push af
            ld a,(iy+3)
            or a
            jr z,.y
            pop af
            add iy,de
            dec a
            jr nz,.l
            ret
.y:         pop af
            ld a,(ix+OB_A)
            ld (iy+0),a
            ld a,(ix+OB_A+1)
            ld (iy+1),a
            ld a,(ix+OB_LX)
            ld (iy+2),a
            ld a,(ix+OB_H)
            add a,c
            ld (iy+4),a
            ld (iy+3),48            ; life
            ld (iy+5),0
            ld (iy+6),0
            ld (iy+7),b
            ld a,(ease)             ; the gap before the next one
            ld b,a
            add a,a
            add a,a
            add a,a
            sub b
            add a,a                 ; ease * 14
            ld (fire_gap),a
            ld hl,sfx_shell
            ld a,1
            jp play_sfx

; kill_obj: IX destroyed: points, a bang, fuel for an energy cell
kill_obj:
            ld a,(ix+OB_TYPE)
            call no_hit
            ret z
            push af
            add a,a
            ld e,a
            ld d,0
            ld hl,pts_tab
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            call add_score
            pop af
            cp OT_FUEL
            jr nz,.nf
            ld a,(fuel)
            add a,20
            cp FUELMAX
            jr c,.fo
            ld a,FUELMAX
.fo:        ld (fuel),a
            ld a,1
            ld (hud_dirty),a
            ld hl,sfx_fuel
            ld a,4
            call play_sfx
            jr .b
.nf:        ld hl,sfx_boom
            ld a,4
            call play_sfx
.b:         ld (ix+OB_TYPE),OT_BOOM
            ld (ix+OB_T),0
            ret

pts_tab:    dw 0, $0100, $0150, $0500, $0200, $0200, 0, $5000, $0100, $1000, 0, 0, 0
            dw $0300, $0300, 0, $0250, $0400, 0, 0, $1000, $0050, 0, $0100

; no_hit: A = type -> Z for the things shots go through (and can't be killed)
no_hit:
            cp OT_BOOM
            ret z
            cp OT_ZAP
            ret z
            cp OT_VENT
            ret z
            cp OT_PZAP
            ret z
            cp OT_SWEEP
            ret

; ---------------------------------------------------------------------
; shots
shots_update:
            ld ix,shots
            ld b,MAXSHOT
.l:         push bc
            ld a,(ix+3)
            or a
            call nz,shot_one
            ld de,SHOTSZ
            add ix,de
            pop bc
            djnz .l
            ret

shot_one:
            dec (ix+4)
            jr z,.die
            ; against the walls (where it is going)
            ld l,(ix+0)
            ld h,(ix+1)
            ld (tb_a0),hl
            ld de,4
            add hl,de
            ld (tb_a1),hl
            ld a,(ix+2)
            ld (tb_x0),a
            inc a
            ld (tb_x1),a
            ld a,(ix+3)
            dec a
            ld (tb_h0),a
            inc a
            inc a
            ld (tb_h1),a
            call hit_solid
            jr c,.wall
            ; against the objects
            ld iy,objs
            ld b,MAXOBJ
.o:         push bc
            ld a,(iy+OB_TYPE)
            or a
            call nz,shot_obj
            pop bc
            jr c,.die
            ld de,OBJSZ
            add iy,de
            djnz .o
            ; on
            ld l,(ix+0)
            ld h,(ix+1)
            ld de,4
            add hl,de
            ld (ix+0),l
            ld (ix+1),h
            ret
.wall:      ld l,(ix+0)
            ld h,(ix+1)
            ld b,(ix+2)
            ld c,(ix+3)
            push ix
            call spawn_boom
            pop ix
.die:       ld (ix+3),0
            ret

; shot_obj: shot IX against object IY.  Carry = hit
shot_obj:
            call no_hit
            jr z,.no
            ; along: object - shot in 0..5
            ld l,(iy+OB_A)
            ld h,(iy+OB_A+1)
            ld e,(ix+0)
            ld d,(ix+1)
            or a
            sbc hl,de
            ld a,h
            or a
            jr nz,.no
            ld a,l
            cp 6
            jr nc,.no
            ; lateral within 5
            ld a,(iy+OB_LX)
            sub (ix+2)
            jr nc,.p
            neg
.p:         cp 6
            jr nc,.no
            ; height: within the object (the Warden: its core)
            ld a,(iy+OB_TYPE)
            cp OT_WARDEN
            jr z,.wd
            cp OT_HEART
            jp z,.ht
            ld e,a
            ld d,0
            ld hl,hgt_tab
            add hl,de
            ld a,(iy+OB_H)
            add a,(hl)
            inc a
            cp (ix+3)
            jr c,.no
            ld a,(iy+OB_H)
            dec a
            dec a
            jp m,.y                 ; on the deck: anything low enough
            cp (ix+3)
            jr nc,.no
.y:         ld a,(iy+OB_TYPE)
            cp OT_SHIELD
            jr z,.hurt              ; the cage turns shots
            dec (iy+OB_HP)
            jr nz,.hurt
            push ix
            push iy
            pop ix
            call kill_obj
            pop ix
            scf
            ret
.hurt:      ld hl,sfx_ping
            ld a,3
            call play_sfx
            scf
            ret
.no:        or a
            ret
.wd:        ld a,(iy+OB_H)
            add a,9
            sub (ix+3)
            jp p,.wp
            neg
.wp:        cp 4
            jr nc,.no
            ld (iy+OB_F),4          ; flash
            dec (iy+OB_HP)
            jr nz,.hurt
            ; the Warden falls
            push ix
            push iy
            pop ix
            call warden_dies
            pop ix
            scf
            ret
.ht:        ; the Heart: its glow, unless a plate of the cage is in front
            ld a,(iy+OB_H)
            add a,5
            sub (ix+3)
            jp p,.hp
            neg
.hp:        cp 4
            jp nc,.no
            ld a,(iy+OB_ST)
            or a
            jr nz,.hurt             ; covered
            ld (iy+OB_F),4
            dec (iy+OB_HP)
            jr nz,.hurt
            push ix
            push iy
            pop ix
            ld hl,msg_heart
            call boss_dies
            pop ix
            scf
            ret

warden_dies:
            ld hl,msg_warden
boss_dies:  ld (.m+1),hl
            ld (ix+OB_TYPE),0
            ld de,$5000
            call add_score
            xor a
            ld (boss),a
            inc a
            ld (scroll_on),a
            ld l,(ix+OB_A)
            ld h,(ix+OB_A+1)
            ld b,(ix+OB_LX)
            ld c,(ix+OB_H)
            push hl
            push bc
            call spawn_boom
            pop bc
            pop hl
            push hl
            push bc
            ld a,b
            sub 8
            ld b,a
            ld a,c
            add a,8
            ld c,a
            call spawn_boom
            pop bc
            pop hl
            ld a,b
            add a,8
            ld b,a
            ld a,c
            add a,4
            ld c,a
            call spawn_boom
.m:         ld hl,0
            call show_msg
            ld hl,sfx_bigboom
            ld a,9
            jp play_sfx

; ---------------------------------------------------------------------
; shells: aimed shots from guns, fighters and the Warden
shells_update:
            ld hl,fire_gap
            ld a,(hl)
            or a
            jr z,.g
            dec (hl)
.g:         ld iy,shells
            ld b,MAXSHELL
.l:         push bc
            ld a,(iy+3)
            or a
            call nz,shell_one
            ld de,SHELLSZ
            add iy,de
            pop bc
            djnz .l
            ret

shell_one:
            dec (iy+3)
            ret z
            ld l,(iy+0)
            ld h,(iy+1)
            dec hl
            ld a,(iy+7)
            or a
            jr nz,.slow
            dec hl
.slow:      ld (iy+0),l
            ld (iy+1),h
            call rel_a
            jr nc,.gone
            ld c,a
            ; steer while still ahead of the ship
            cp SHIP_AR+8
            jr c,.ns
            ld a,(steer_m)
            ld b,a
            ld a,(frames)
            and b
            jr nz,.ns
            ld a,(s_lx)
            cp (iy+2)
            jr z,.lh
            jr c,.ll
            inc (iy+2)
            jr .lh
.ll:        dec (iy+2)
.lh:        ld a,(s_h)
            cp (iy+4)
            jr z,.ns
            jr c,.hl
            inc (iy+4)
            jr .ns
.hl:        dec (iy+4)
.ns:        ; the ship?
            ld a,c
            sub SHIP_AR-2
            cp 4
            ret nc
            ld a,(iy+2)
            ld b,a
            ld a,(s_lx)
            sub b
            jr nc,.p
            neg
.p:         cp 5
            ret nc
            ld a,(iy+4)
            ld b,a
            ld a,(s_h)
            inc a
            sub b
            jp p,.q
            neg
.q:         cp 3
            ret nc
            ld (iy+3),0
            jp ship_hit
.gone:      ld (iy+3),0
            ret

; ---------------------------------------------------------------------
; cam_update: pan to keep the ship between CAM_L and CAM_R on the screen
cam_update:
            ld a,(cam_x)
            ld b,a
            ld a,(s_lx)
            sub b                   ; the ship's screen x
            jr c,.left
            cp CAM_L
            jr c,.left
            cp CAM_R+1
            jr c,.still
            ld a,(s_lx)
            sub CAM_R
            jr .set
.left:      ld a,(s_lx)
            sub CAM_L
            jr nc,.set
            xor a
.set:       and $FE
            cp CAMMAX+1
            jr c,.ok
            ld a,CAMMAX
.ok:        ld (cam_x),a
            sub b
            ld (cam_dx),a
            ret
.still:     xor a
            ld (cam_dx),a
            ret

; ---------------------------------------------------------------------
; stars: a slow layer under everything (only on space)
stars_init:
            ld hl,stars
            ld b,NSTARS
.l:         call random
            and 127
            ld (hl),a
            inc hl
            call random
            and 63
            ld (hl),a
            inc hl
            djnz .l
            ret

stars_move:
            ld a,(cam_dx)
            or a
            jr z,.np
            sra a
            ld c,a
            ld hl,stars
            ld b,NSTARS
.pl:        ld a,(hl)
            sub c
            and 127
            ld (hl),a
            inc hl
            inc hl
            djnz .pl
.np:        ld a,(scroll_on)
            or a
            ret z
            ld a,(frames)
            and 1
            ret nz
            ld hl,stars
            ld b,NSTARS
.l:         ld a,(hl)
            sub 2
            ld (hl),a
            inc hl
            ld c,a
            ld a,(hl)
            inc a
            ld (hl),a
            cp 64
            jr nc,.new
            ld a,c
            cp 128
            jr c,.n
.new:       ; back in at the top or the right
            call random
            and 1
            jr z,.top
            dec hl
            ld (hl),126
            inc hl
            call random
            and 63
            ld (hl),a
            jr .n
.top:       call random
            and 127
            dec hl
            ld (hl),a
            inc hl
            ld (hl),TOPROW
.n:         inc hl
            djnz .l
            ret

; ---------------------------------------------------------------------
; the HUD (rows 0-5, straight to the screen)
hud_draw:
            ld a,(hud_dirty)
            or a
            ret z
            xor a
            ld (hud_dirty),a
            ; score
            ld b,C_YELLOW
            ld c,C_BLUE
            call set_txt
            ld hl,score
            ld de,txt_buf
            call bcd6
            ld hl,txt_buf
            ld de,HUDBUF+32
            call txt_vram
            ; fuel: an F and a bar
            ld b,C_GREEN
            ld c,C_BLUE
            call set_txt
            ld hl,s_fuel
            ld de,HUDBUF+32+7
            call txt_vram
            ld a,(fuel)
            cp 16
            ld c,C_YELLOW
            jr nc,.fc
            ld c,C_RED
.fc:        ld hl,HUDBUF+64+8
            ld b,16
            ld a,(fuel)
            ld e,a
.fb:        ld a,e
            sub 4
            jr c,.part
            ld e,a
            ld a,c
            jr .put
.part:      ; 0-3 pixels of colour, the rest blue
            ld a,e
            ld e,0
            push hl
            ld hl,.pm
            add a,l
            ld l,a
            jr nc,.pk
            inc h
.pk:        ld d,(hl)
            pop hl
            ld a,c
            and d
            push bc
            ld b,a
            ld a,d
            cpl
            and C_BLUE
            or b
            pop bc
.put:       ld (hl),a
            push hl
            ld de,32
            add hl,de
            ld (hl),a
            add hl,de
            ld (hl),a
            pop hl
            inc hl
            ld a,e
            ld e,a
            djnz .fb2
            jr .lives
.fb2:       jr .fb
.pm:        db $00,$C0,$F0,$FC
.lives:     ; lives: one ship each, at the right
            ld b,C_RED
            ld c,C_BLUE
            call set_txt
            ld hl,txt_buf
            ld a,(lives)
            dec a
            jp m,.l0
            cp 5
            jr c,.l1
            ld a,5
.l1:        ld b,a
            ld c,a
            ld a,6
            sub c
            ld c,a
.lc:        ld a,b
            or a
            jr z,.lsp
            ld (hl),'@'
            inc hl
            dec b
            jr .lc
.lsp:       ld b,c
.ls:        ld (hl),' '
            inc hl
            djnz .ls
            ld (hl),0
            ld hl,txt_buf
            ld de,HUDBUF+32+26
            call txt_vram
            jr .done
.l0:        ld hl,s_blank6
            ld de,HUDBUF+32+26
            call txt_vram
.done:      ld a,1
            ld (hud_ready),a
            ret

s_fuel:     db "F",0
s_blank6:   db "      ",0

; bcd6: HL = 3 BCD bytes -> DE = 6 digits, 0 end
bcd6:
            ld b,3
.l:         ld a,(hl)
            rrca
            rrca
            rrca
            rrca
            and 15
            add a,'0'
            ld (de),a
            inc de
            ld a,(hl)
            and 15
            add a,'0'
            ld (de),a
            inc de
            inc hl
            djnz .l
            xor a
            ld (de),a
            ret

