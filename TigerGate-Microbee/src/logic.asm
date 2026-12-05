; logic.asm - the rules of the game: the VZ300 version's, 25 ticks a second.  " : " separates statements.
; Only what touches the screen, the sound or the wider view is different.
; ---- game logic ------------------------------------------------------------
gametick:
    ld a,(hitstop) : or a : jr z,.go
    dec a : ld (hitstop),a : ret
.go: ld hl,tick : inc (hl)
    call partupd
    ld a,(demo) : or a : jr z,.pl
    call anykey : jr z,.dm
.dq: ld a,2 : ld (stagedone),a : ret
.dm: ld hl,(democnt) : inc hl : ld (democnt),hl : ld a,h : cp 6 : jr z,.dq
.auto: call calcthreat
    ld c,2 : ld b,1
    ld a,(threat) : or a : jr z,.dset
    ld ix,hero : ld iy,enemy : call ai
.dset: ld a,c : ld (cmd),a : ld a,b : ld (cmdh),a : jr .in
.pl: ld a,(autop) : or a : jr nz,.auto
    call readin
.in: call calcthreat
    ld a,(hero+FST) : cp ST_DEAD : jr nz,.alive
    ld hl,deadcnt : inc (hl) : ld a,(hl) : cp 30 : jr nz,.alive
    ld a,(demo) : or a : jr nz,.dq
    call defeat
    ld a,(stagedone) : or a : ret nz
.alive:
    ld ix,hero : ld iy,enemy
    ld a,(cmd) : ld c,a : ld a,(cmdh) : ld b,a
    call fupdate
    call herorun
    call enemyupd
    call rocks
    call script
    ld a,(bossend) : or a : ret z
    dec a : ld (bossend),a : ret nz
    ld a,1 : ld (stagedone),a : ret

calcthreat:
    xor a : ld (threat),a
    ld a,(epresent) : or a : ret z
    ld a,(enemy+FST)
    cp ST_FALL : ret z
    cp ST_DEAD : ret z
    cp ST_WAIT : ret z
    ld a,1 : ld (threat),a : ret

defeat:                         ; the hero is down: instant retry of this duel, or quit
    ld hl,defeat_txt : call hud_msg
    ld hl,mus_lose : call jingle
    call wait_up
    ld a,(autop) : or a : jr nz,.retry
.w: call idle_field : call read_keys : ld a,(k_new) : and KN_FIRE : jr nz,.retry
    ld a,K_Q : call key : jr z,.w
    ld a,2 : ld (stagedone),a : ret
.retry: ld hl,retries : inc (hl) : ld hl,sretry : inc (hl)
    xor a : ld (deadcnt),a : ld (rockst),a
    ld ix,hero
    ld a,(ix+FMAX) : ld (ix+FHP),a : ld (ix+FST),ST_STANCE : ld (ix+FX),HRUNX-2
    ld a,1 : ld (huddirty),a
    ld a,(epresent) : or a : ret z
    ld a,(enemy+FST) : cp ST_FALL : ret z
    cp ST_DEAD : ret z
    ld a,(curlvl) : ld c,a : call spawn
    ld a,1 : ld (duelhit),a : ret

herorun:
    ld a,(hero+FST) : cp ST_RUN : ret nz
    ld a,(tick) : and 1 : ret nz
    ld a,(tick) : and 7 : jr nz,.ns
    ld a,SFX_STEP : call sfx
.ns: ld a,(hfacing) : or a : jr nz,.left
    ld a,(hero+FX) : cp HRUNX : jr c,.walk
    ld a,(scrollpos) : cp SCROLLMAX : jr nc,.walk
    inc a : ld (scrollpos),a
    ld a,(epresent) : or a : ret z
    ld hl,enemy+FX : dec (hl) : ret nz
    xor a : ld (epresent),a : inc a : ld (huddirty),a : ret
.walk: ld hl,hero+FX : inc (hl) : ld a,(hl) : cp 49 : ret c
    xor a : ld (herovis),a : inc a : ld (stagedone),a : ret
.left: ld a,(hero+FX) : cp 14 : jr nc,.wl
    ld a,(scrollpos) : or a : jr z,.edge
    ld a,(epresent) : or a : jr z,.sb
    ld a,(enemy+FX) : cp 50 : jr c,.sb
    ld a,(enemy+FST) : cp ST_DEAD : ret nz
    xor a : ld (epresent),a : inc a : ld (huddirty),a
.sb: ld hl,scrollpos : dec (hl)
    ld a,(epresent) : or a : ret z
    ld hl,enemy+FX : inc (hl) : ret
.edge: ld a,(hero+FX) : cp HXMIN+1 : ret c
.wl: ld hl,hero+FX : dec (hl) : ret

enemyupd:
    ld a,(epresent) : or a : ret z
    ld ix,enemy : ld iy,hero
    ld a,(ix+FST)
    cp ST_RUN : jr z,.run
    cp ST_LEAP : jr z,.leap
    cp ST_WAIT : jr z,.wait
    cp ST_DEAD : jr z,.dead
    cp ST_FALL : jr z,.upd0
    call ai : jp fupdate
.upd0: ld bc,0 : jp fupdate
.run: ld a,(entr) : cp 3 : jr nz,.r1
    ld a,(tick) : and 4 : ld a,F_STEP : jr z,.hf
    ld a,F_FIGHT1
.hf: ld (ix+FFR),a
    ld a,(tick) : and 3 : jr nz,.rchk
    dec (ix+FX) : ld a,SFX_THUD : call sfx : jr .rchk
.r1: dec (ix+FX)
    ld a,(tick) : rra : and 3 : add a,F_RUN1 : ld (ix+FFR),a
.rchk: call getsep : cp 8 : ret nc
    ld (ix+FST),ST_STANCE : ret
.leap: dec (ix+FX) : dec (ix+FX) : ld (ix+FFR),F_KH
    call getsep : cp 7 : ret nc
    ld (ix+FST),ST_STANCE : ld a,SFX_THUD : jp sfx
.wait: ld (ix+FFR),F_BOW
    call getsep : cp 14 : ret nc
    ld (ix+FST),ST_STANCE : ld (ix+FCOOL),12 : ld a,1 : ld (huddirty),a
    ld a,SFX_GONG : jp sfx
.dead: ld (ix+FFR),F_FALL2
    ld a,(vicflag) : or a : jr z,.fade
    xor a : ld (vicflag),a
    ld a,(hero+FST) : cp ST_HIT : jr nc,.nb
    ld a,ST_BOW : ld (hero+FST),a : ld a,20 : ld (hero+FTM),a
.nb: ld a,SFX_WIN : call sfx
    ld a,(aiflags) : and FL_BOSS : jr z,.f1
    ld a,90 : ld (bossend),a : ret
.f1: ld a,60 : ld (fadecnt),a : ret
.fade: ld a,(fadecnt) : or a : ret z
    dec a : ld (fadecnt),a : ret nz
    xor a : ld (epresent),a : inc a : ld (huddirty),a
    ld a,(demo) : or a : ret z
    ld a,2 : ld (stagedone),a : ret

getsep:
    ld a,(enemy+FX) : ld hl,hero+FX : sub (hl) : ret

script:                         ; stage events: scroll position, kind, parameter
    ld a,(threat) : or a : ret nz
    ld hl,(evptr) : ld a,(hl) : cp $FF : ret z
    ld b,a : ld a,(scrollpos) : cp b : ret c
    inc hl : ld a,(hl) : inc hl : ld c,(hl) : inc hl
    or a : jr nz,.haz
    ld a,(epresent) : or a : ret nz
    ld (evptr),hl
    ld a,c : ld (curlvl),a
    jp spawn
.haz: ld (evptr),hl
    dec a : ld (hazard),a
    jr z,.on
    xor a : ld (hazard),a : ret
.on: ld a,1 : ld (hazard),a : ret

spawn:                          ; C = opponent level in the pack
    ld a,c : add a,a : add a,a : add a,a : ld e,a : ld d,0
    ld hl,(levels) : add hl,de
    ld a,(hl) : ld (enemy+FHP),a : ld (enemy+FMAX),a : inc hl
    push hl
    ld a,(diff) : ld e,a : ld d,0 : ld hl,dif_cool : add hl,de : ld a,(hl)
    pop hl
    add a,(hl) : ld (aibase),a : inc hl
    ld a,(hl) : ld (evadep),a : inc hl
    ld a,(hl) : ld (guardp),a : inc hl
    ld a,(hl) : or a : ld a,0 : jr z,.t0
    inc a
.t0: ld (enemy+FGFX),a : inc hl
    ld a,(hl) : ld (aiflags),a : inc hl
    ld a,(hl) : ld (entr),a : inc hl
    ld a,(hl) : ld (enemy+FDMG),a
    ld ix,enemy
    ld (ix+FX),50 : ld (ix+FFR),F_RUN1 : ld (ix+FDIR),$FF
    ld (ix+FBLIM),EXMAX : ld (ix+FRRATE),240 : ld (ix+FREG),0 : ld (ix+FCOOL),8
    ld (ix+FWC),0 : ld (ix+FFEINT),0
    ld a,(entr) : ld e,a : ld d,0 : ld hl,enttab : add hl,de : ld a,(hl) : ld (ix+FST),a
    ld a,(entr) : cp 4 : jr nz,.e1
    ld a,(hero+FX) : add a,12 : ld (ix+FX),a : ld a,4 : call flashit
.e1: call enemy_at
    ld a,1 : ld (epresent),a : ld (huddirty),a
    xor a : ld (bowed),a : ld (duelhit),a : ld (vicflag),a : ld (retreat),a
    ld (riposte),a : ld (reacted),a : ld (fadecnt),a : ld (manual),a
    ld a,(hero+FST) : cp ST_STANCE : jr nc,.s
    ld a,ST_STANCE : ld (hero+FST),a
.s: ld a,SFX_GONG : jp sfx
enttab: db ST_RUN,ST_WAIT,ST_LEAP,ST_RUN,ST_STANCE

rocks:                          ; the cliff path: boulders drop where Ren is heading
    ld a,(rockst) : or a : jr nz,.act
    ld a,(hazard) : or a : ret z
    ld a,(threat) : or a : ret nz
    ld hl,rockt : ld a,(hl) : or a : jr z,.spawn
    dec (hl) : ret
.spawn: ld a,(hero+FX) : add a,9 : ld b,a
    call rnd : and 3 : add a,b
    ld hl,scrollpos : add a,(hl) : ld (rockx),a
    ld a,1 : ld (rockst),a : ld a,14 : ld (rockt),a
    ld a,SFX_RUMBLE : jp sfx
.act: cp 1 : jr nz,.a2
    ld hl,rockt : dec (hl) : ret nz
    ld a,2 : ld (rockst),a : xor a : ld (rocky),a : ret
.a2: cp 2 : jr nz,.a3
    ld a,(rocky) : add a,3 : ld (rocky),a : cp 16 : ret c
    ld a,3 : ld (rockst),a : ld a,8 : ld (rockt),a
    ld a,SFX_THUD : call sfx
    ld a,(rockx) : ld hl,scrollpos : sub (hl) : ld b,a
    ld a,(hero+FX) : add a,3 : sub b : add a,2 : cp 5 : ret nc
    ld a,(hero+FST) : cp ST_HIT : ret nc
    ld hl,hero+FHP : ld a,(hl) : sub 2 : jr nc,.hp
    xor a
.hp: ld (hl),a
    ld a,1 : ld (huddirty),a : ld (duelhit),a : call flashit
    ld a,(hero+FX) : sub 2 : cp HXMIN : jr nc,.hx
    ld a,HXMIN
.hx: ld (hero+FX),a
    ld a,(hero+FHP) : or a : jr z,.dead
    ld a,ST_HIT : ld (hero+FST),a : ld a,6 : ld (hero+FTM),a
    ld a,SFX_HIT : jp sfx
.dead: ld a,ST_FALL : ld (hero+FST),a : ld a,8 : ld (hero+FTM),a
    ld a,SFX_KO : jp sfx
.a3: ld hl,rockt : dec (hl) : ret nz
    xor a : ld (rockst),a
    call rnd : and 15 : add a,6 : ld (rockt),a : ret

; ---------------------------------------------------------------------------
;  Fighters.  IX = fighter, IY = opponent, C = command bits, B = height
;  command: 0 back, 1 forward, 2 punch, 3 kick, 4 stance, 5 bow, 6 guard
; ---------------------------------------------------------------------------
fupdate:
    ld a,(ix+FST) : cp ST_HIT : jr nc,.noreg
    inc (ix+FREG) : ld a,(ix+FREG) : cp (ix+FRRATE) : jr c,.noreg
    ld (ix+FREG),0
    ld a,(ix+FHP) : cp (ix+FMAX) : jr nc,.noreg
    inc (ix+FHP) : ld a,1 : ld (huddirty),a
.noreg:
    ld a,(ix+FST) : add a,a : ld e,a : ld d,0 : ld hl,.jt : add hl,de
    ld a,(hl) : inc hl : ld h,(hl) : ld l,a : jp (hl)
.jt: dw s_up,s_run,s_stance,s_step,s_punch,s_kick,s_hit,s_fall,s_dead,s_bow,s_guard,s_wait,s_leap

s_wait:
s_leap:
    ret
s_up:
    ld (ix+FFR),F_STAND
    bit 5,c : jr nz,gobow
    bit 4,c : jr nz,.man
    bit 1,c : jr nz,.fw
    bit 0,c : ret z
    bit 7,(ix+FDIR) : ret nz
    ld a,(threat) : or a : jr nz,gostance
    ld a,1 : ld (hfacing),a
    ld (ix+FST),ST_RUN : ret
.fw: xor a : ld (hfacing),a
    ld a,(threat) : or a : jr nz,gostance
    ld (ix+FST),ST_RUN : ret
.man: ld a,1 : ld (manual),a
gostance:
    xor a : ld (hfacing),a
    ld (ix+FST),ST_STANCE : ret
gobow:
    ld (ix+FST),ST_BOW : ld (ix+FTM),14
    ld a,SFX_BOW : jp sfx
s_run:
    ld a,(tick) : rra : and 3 : add a,F_RUN1 : ld (ix+FFR),a
    ld a,(threat) : or a : jr nz,gostance
    ld a,(hfacing) : or a : jr nz,.l
    bit 1,c : ret nz
    ld (ix+FST),ST_UP : ret
.l: bit 0,c : ret nz
    ld (ix+FST),ST_UP : ret
s_stance:
    ld a,(tick) : rra : rra : rra : and 1 : add a,F_FIGHT1 : ld (ix+FFR),a
    bit 6,c : jr nz,.guard
    bit 2,c : jr nz,.punch
    bit 3,c : jr nz,.kick
    bit 1,c : jr nz,.fwd
    bit 0,c : jr nz,.back
    bit 5,c : jr nz,gobow
    bit 4,c : ret z
    xor a : ld (manual),a
    ld (ix+FST),ST_UP : ret
.guard: ld (ix+FST),ST_GUARD : ld (ix+FTM),6 : ld (ix+FFR),F_GUARD : ret
.punch: ld (ix+FST),ST_PUNCH : ld (ix+FTM),7 : ld (ix+FFR),F_PWIND : jr .atk
.kick: ld (ix+FST),ST_KICK : ld (ix+FTM),10 : ld (ix+FFR),F_KWIND
.atk: ld (ix+FHG),b
    xor a
    bit 7,(ix+FDIR) : jr z,.wc
    ld a,(aiflags) : and FL_HEAVY : jr z,.wc
    ld a,3
.wc: bit 0,(ix+FFEINT) : jr z,.wc2
    add a,4
.wc2: ld (ix+FWC),a
    ld a,SFX_SWISH : jp sfx
.fwd: bit 7,(ix+FDIR) : jr nz,.fstep
    ld a,(threat) : or a : jr nz,.fstep
    ld a,(manual) : or a : jr nz,.free
    ld (ix+FST),ST_RUN : ret
.fstep: call getsep : cp MINSEP+1 : ret c
    jr .dostep
.free: ld a,(ix+FX) : cp 38 : ret nc
.dostep: ld a,(ix+FX) : add a,(ix+FDIR) : ld (ix+FX),a
.stp: ld (ix+FST),ST_STEP : ld (ix+FTM),3 : ld (ix+FFR),F_STEP : ret
.back: ld a,(ix+FX) : cp (ix+FBLIM) : ret z
    sub (ix+FDIR) : ld (ix+FX),a : jr .stp
s_step:
    dec (ix+FTM) : ret nz
tostance:
    ld (ix+FST),ST_STANCE : ret
atkend:
    ld (ix+FST),ST_STANCE
    bit 7,(ix+FDIR) : ret z
    ld a,(aiflags) : and FL_RETREAT : ret z
    ld a,2 : ld (retreat),a : ret
s_punch:                        ; (held wind-up) 2 ticks wind-up, 3 out (hits on the first), 2 back
    ld a,(ix+FWC) : or a : jr z,.go
    dec a : ld (ix+FWC),a
    ld (ix+FFR),F_PWIND
    ret nz
    ld a,(ix+FFEINT) : or a : ret z
    ld (ix+FFEINT),0 : jr tostance
.go: dec (ix+FTM) : ld a,(ix+FTM) : jr z,atkend
    cp 5 : jr nc,.wind
    cp 2 : jr c,.wind
    push af : ld a,(ix+FHG) : add a,F_PH : ld (ix+FFR),a : pop af
    cp 4 : ret nz
    ld d,PREACH : ld e,1 : jp hitchk
.wind: ld (ix+FFR),F_PWIND : ret
s_kick:                         ; (held wind-up) 3 ticks wind-up, 4 out, 3 back
    ld a,(ix+FWC) : or a : jr z,.go
    dec a : ld (ix+FWC),a
    ld (ix+FFR),F_KWIND
    ret nz
    ld a,(ix+FFEINT) : or a : ret z
    ld (ix+FFEINT),0 : jr tostance
.go: dec (ix+FTM) : ld a,(ix+FTM) : jr z,atkend
    cp 7 : jr nc,.wind
    cp 3 : jr c,.wind
    push af : ld a,(ix+FHG) : add a,F_KH : ld (ix+FFR),a : pop af
    cp 6 : ret nz
    ld d,KREACH : ld e,2 : jp hitchk
.wind: ld (ix+FFR),F_KWIND : ret
s_hit:
    ld (ix+FFR),F_HIT
    dec (ix+FTM) : ret nz
    jp tostance
s_fall:
    ld (ix+FFR),F_FALL1
    dec (ix+FTM) : ret nz
    ld (ix+FST),ST_DEAD
s_dead:
    ld (ix+FFR),F_FALL2 : ret
s_bow:
    ld (ix+FFR),F_BOW
    dec (ix+FTM) : ret nz
    ld (ix+FST),ST_UP : ret
s_guard:
    ld (ix+FFR),F_GUARD
    bit 6,c : ret nz
    dec (ix+FTM) : ret nz
    jp tostance

hitchk:                         ; D = reach, E = damage
    ld a,(epresent) : or a : ret z
    ld a,(iy+FST) : cp ST_GUARD : jr z,.rng
    cp ST_HIT : jr c,.rng
    cp ST_BOW : ret nz
.rng: push de : call getsep : pop de
    cp d : jr z,.in
    ret nc
.in: ld a,e : add a,(ix+FDMG) : ld e,a
    ld a,(iy+FST) : cp ST_GUARD : jr nz,.land
    ld a,d : cp KREACH : call z,pushback
    bit 7,(iy+FDIR) : jr z,.bs
    ld a,(aiflags) : and FL_COUNTER : jr z,.bs
    ld a,1 : ld (riposte),a : ld (iy+FCOOL),0
.bs: ld a,SFX_BLOCK : jp sfx
.land: cp ST_STANCE : jr c,.dbl
    cp ST_BOW : jr z,.dbl
    cp ST_PUNCH : jr z,.ctr
    cp ST_KICK : jr nz,dohit
.ctr: inc e : ld a,1 : ld (ctrflag),a : jr dohit
.dbl: sla e
dohit:
    ld a,(iy+FHP) : sub e : jr nc,.hp
    xor a
.hp: ld (iy+FHP),a
    ld (iy+FREG),0 : ld (iy+FWC),0 : ld (iy+FFEINT),0
    ld a,1 : ld (huddirty),a
    call spark
    call pushback
    bit 7,(iy+FDIR) : jr nz,.onenemy
    ld a,1 : ld (duelhit),a
.onenemy:
    ld a,(iy+FHP) : or a : jr z,.ko
    ld (iy+FST),ST_HIT : ld (iy+FTM),5 : ld (iy+FFR),F_HIT
    ld a,2 : ld (hitstop),a
    ld a,(ctrflag) : or a : ld a,SFX_HIT : jr z,.s
    xor a : ld (ctrflag),a : inc a : call flashit
    ld a,SFX_CTR
.s: jp sfx
.ko: ld (iy+FST),ST_FALL : ld (iy+FTM),8 : ld (iy+FFR),F_FALL1
    ld a,(iy+FX) : sub (iy+FDIR) : sub (iy+FDIR) : ld (iy+FX),a
    xor a : ld (ctrflag),a
    ld a,3 : call flashit : ld a,4 : ld (hitstop),a
    bit 7,(iy+FDIR) : jr z,.kos
    ld hl,kos : inc (hl) : ld hl,skos : inc (hl)
    ld a,(stage) : ld b,a : ld hl,(score) : ld de,100
.sc: add hl,de
    ld a,(duelhit) : or a : jr nz,.nc
    add hl,de
.nc: djnz .sc
    ld (score),hl
    ld a,(duelhit) : or a : jr nz,.vf
    ld hl,cleanw : inc (hl) : ld hl,sclean : inc (hl)
.vf: ld a,1 : ld (vicflag),a
.kos: ld a,SFX_KO : jp sfx
pushback:
    ld a,(iy+FX) : cp (iy+FBLIM) : ret z
    sub (iy+FDIR) : ld (iy+FX),a : ret

ai:                             ; IX = self (in stance), IY = opponent -> C command, B height
    ld c,0 : ld b,1
    ld a,(ix+FST) : cp ST_STANCE : ret nz
    ld a,(iy+FST)
    cp ST_FALL : ret z
    cp ST_DEAD : ret z
    cp ST_BOW : jr nz,.nb
    ld a,(bowed) : or a : ret nz
    inc a : ld (bowed),a : ld c,$20 : ret
.nb: ld a,(retreat) : or a : jr z,.nr
    dec a : ld (retreat),a : ld c,1 : ret
.nr: ld a,(riposte) : or a : jr z,.nrp
    xor a : ld (riposte),a : jp .strike
.nrp: ld a,(iy+FST) : cp ST_PUNCH : jr z,.oa
    cp ST_KICK : jr z,.oa
    xor a : ld (reacted),a : jr .norm
.oa: ld a,(aiflags) : and FL_COUNTER : jr z,.re
    ld a,(iy+FWC) : or a : jr nz,.re
    ld a,(iy+FTM) : cp 3 : jr nc,.re
    call getsep : cp PREACH+1 : jr c,.strike
.re: ld a,(reacted) : or a : jr nz,.norm
    inc a : ld (reacted),a
    call getsep : cp KREACH+2 : jr nc,.norm
    call rnd : ld hl,evadep : cp (hl) : jr nc,.g
    ld c,1 : ret
.g: sub (hl) : ld hl,guardp : cp (hl) : jr nc,.norm
    ld c,$40 : ret
.norm: ld a,(ix+FCOOL) : or a : jr z,.act
    dec (ix+FCOOL) : ret
.act: call rnd : and 7 : ld hl,aibase : add a,(hl) : ld (ix+FCOOL),a
    ld a,(aiflags) : and FL_BOSS : jr z,.nbs
    ld a,(ix+FHP) : add a,a : cp (ix+FMAX) : jr nc,.nbs
    call rnd : and 3 : ld (ix+FCOOL),a
.nbs: ld a,(aiflags) : and FL_RHYTHM : jr z,.nrh
    ld hl,aicount : inc (hl) : bit 2,(hl) : jr z,.nrh
    ld (ix+FCOOL),1
.nrh: call getsep : ld e,a
    call rnd : ld d,a
    ld a,e : cp KREACH+1 : jr nc,.fwd
    cp KREACH : jr z,.kr
    ld a,d : cp 100 : jr c,.punch
    cp 190 : jr c,.kick
    cp 225 : jr c,.back
    ret
.kr: ld a,d : cp 140 : jr c,.kick
    cp 215 : jr c,.fwd
    ret
.strike: call getsep : cp PREACH+1 : jr nc,.kick
.punch: call aiheight : call aifeint : ld c,4 : ret
.kick: call aiheight : call aifeint : ld c,8 : ret
.fwd: ld (ix+FCOOL),2 : ld c,2 : ret
.back: ld c,1 : ret
aiheight:
    call rnd : and 3 : cp 3 : jr nz,.h
    ld a,1
.h: ld b,a : ret
aifeint:
    ld a,(aiflags) : and FL_FEINT : ret z
    call rnd : cp 90 : ret nc
    ld (ix+FFEINT),1 : ret

rnd:
    ld hl,(seed)
    ld a,h : rra : ld a,l : rra : xor h : ld h,a
    ld a,l : rra : ld a,h : rra : xor l : ld l,a
    xor h : ld h,a
    ld (seed),hl : ret
