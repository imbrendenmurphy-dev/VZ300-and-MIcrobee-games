; =====================================================================
;  vars.asm - RAM layout (not part of the saved binary)
; =====================================================================

        org VARBASE
vars_start:
seed            ds 2
fieldcnt        ds 1
lastframe       ds 1
drops           ds 1
turbo           ds 1                ; test harness: no frame waits, a tick every frame
mode            ds 1                ; the latch's video bits (speaker at rest)
; sound
snd_mode        ds 1                ; 0 silent, 1 tone, 2 noise
snd_step        ds 2                ; oscillator step (tone) or rate (noise)
snd_phase       ds 2
nz_ptr          ds 2                ; noise: the next "random" byte
snd_mute        ds 1
snd_heard       ds 1                ; how much the wait loops have sounded this step
sfxptr          ds 2
sfxpri          ds 1
mus_on          ds 1
mus_song        ds 2
mus_ord         ds 2
mus_row         ds 2
mus_tick        ds 1
mus_speed       ds 1
mus_fx          ds 1
mus_arp         ds 1
lead_note       ds 1
lead_age        ds 1
bass_note       ds 1
bass_age        ds 1
drum_kind       ds 1
drum_age        ds 1

key_pause       ds 1
key_quit        ds 1
key_extra       ds 1                ; bit 0 SPACE, 1 R, 2 T, 4 Y, 5 N
fe_prev         ds 1
fe_rep          ds 1
keys            ds 1
latch           ds 1
pref            ds 1
xprev           ds 1

demo            ds 1
demo_abort      ds 1
replay_ptr      ds 2                ; input stream (demo / tests), 0 = keyboard
replay_cnt      ds 1
replay_dir      ds 1
quit            ds 1
won             ds 1
replay_done     ds 1
msg_ptr         ds 2
lfsr            ds 2
upk_end         ds 2
fx_region       ds 1
mx              ds 1
my              ds 1
mdx             ds 1
mdy             ds 1
mhor            ds 1
mver            ds 1
sdir            ds 1
anim_fe         ds 1
page_len        ds 1
page_fx         ds 2
rec_pct         ds 1
mos_n           ds 1
mos_base        ds 2
txt_x           ds 1

; per tick
frame_ctr       ds 1
tick_dir        ds 1                ; 0 none, 1 left, 2 up, 3 right, 4 down
pl_addr         ds 2
pl_off          ds 2
pl_face         ds 1
pl_moved        ds 1
pl_dead         ds 1
pl_trans        ds 2                ; transporter stepped on (cell address) or 0
pl_switch       ds 2
pl_gate         ds 1
scan_ptr        ds 2
anim            ds 1
hud_dirty       ds 1
msg_time        ds 1
rbase           ds 2                ; WORLD + region * RSZ
theme           ds 1
cam_x           ds 1
cam_y           ds 1
cam_ptr         ds 2
cam_px          ds 1        ; the view's top-left: pixel column ...
cam_py          ds 1        ; ... and pixel row of the region
view_s          ds 1        ; cam_px & 3: the canvas shown
tg_fx           ds 1        ; the player's place (pixels) after the tick
tg_fy           ds 1
ip_fx           ds 1        ; ... and before it (the glide starts here)
ip_fy           ds 1
ip_k            ds 1        ; frames into the glide (3 = there)
pl_fx           ds 1        ; where the player is drawn this frame
pl_fy           ds 1
pl_look         ds 1
mv_k            ds 1        ; frames into this tick's moves (3 = done)
mv_ptr          ds 2        ; the end of MOVES
ring_top        ds 1        ; the region row the canvas rings start at
cv_k            ds 1        ; cv_draw: pixel shift 0-3
cv_wrap         ds 1        ; ... rows before the ring wraps (0 = never)
cv_s1           ds 2        ; ... row stride - 1
cv_s2           ds 2        ; ... row stride - 2
cv_mask         ds 2        ; cv_tile: masks for the edge bytes
cv_kc           ds 1        ; ... and the shift they are for
cv_psh          ds 2        ; ... the shifted looks for cv_k
d_cv            ds 2        ; diff: the canvas row
ov_look         ds 1        ; ovl_draw
ov_x            ds 1
ov_y0           ds 1
ov_n            ds 1
ov_r0           ds 1
mv_way          ds 1
mv_look         ds 1
d_row           ds 1        ; diff
d_map           ds 2
d_nc            ds 1
d_s             ds 1        ; ... the canvas
bg_row          ds 1        ; bg_diff: the next rows
bg_i            ds 1        ; ... of which of the two canvases
lay_px          ds 1        ; the view the blit was last pointed at
lay_py          ds 1
lay_wrap        ds 1        ; ... the rows before its canvas ring wraps
lay_w2          ds 2        ; ... and where to
shake           ds 1        ; frames of shaking left
lay_sh          ds 1        ; ... how far the view is off: 0, 1 or -1 rows
dig_n           ds 1        ; the next of DIGS to use
DIGS            ds NDIG*4   ; crumbling earth: cell (2; high 0 = none), age, what the cell holds
FALLC           ds RW       ; by column: how far the rock falling there has come
digs_end:
done_flag       ds 1                ; every requirement met (the gate is open)
gems_left       ds 2
pieces_left     ds 1
crowns_left     ds 1
mons_left       ds 1
sec_frames      ds 1

; front end
scroll_ptr      ds 2
scroll_col      ds 1
scroll_pos      ds 1        ; pixels scrolled (0-127)
scroll_bits     ds 10
pblit           ds 1        ; 1: wait_field copies only the DIRTY rows
lay_ox          ds 1        ; the blit's view layout: 0FFh flat, 0FEh to set, 0 set
bpatch_at       ds 2
bpatch_save     ds 3
logo_phase      ds 1
trial           ds 1        ; 1: in the time trials
tr_sel          ds 1        ; ... the cavern
TRBEST          ds NREG*2   ; ... the best times, in ticks (0 none)
rec_ptr         ds 2
rec_pos         ds 1
rec_i           ds 1
st_sel          ds 1
guide_pg        ds 1
PBUF            ds 48
RECORDS         ds 8*8              ; name[3], percent, time h, m, s, deaths
vars_end:

; ---------------------------------------------------------------- game state
        org SAVEVARS
save_start:
region          ds 1
pl_pos          ds 2                ; player cell within the region
entry_pos       ds 2                ; where the player came in (death / reset return here)
sw_flags        ds 2                ; switches thrown
tick            ds 2
score           ds 3
deaths          ds 2
ptime           ds 3                ; play time: hours, minutes, seconds
visited         ds 3                ; bit per region
save_end:
