; =====================================================================
;  vars.asm - RAM layout (not part of the saved binary)
; =====================================================================

        org VARBASE
vars_start:
seed            ds 2
fieldcnt        ds 1
lastframe       ds 1
last_ctr        ds 2
drops           ds 1
turbo           ds 1                ; test harness: no frame waits
autoplay        ds 1                ; test harness: keys from demo_keys
demo_keys       ds 1
snd_vars:                           ; cleared by snd_init
snd_mode        ds 1                ; always 0 now (one output)
snd_mute        ds 1
noise_on        ds 1
nz_seed         ds 1
cur_div         ds 2
hw_par          ds 1
snd_clk         ds 2
snd_ph          ds 1
trk_on          ds 1
trk_rep         ds 1
trk_cur         ds 1
trk_ptr         ds 2
trk_start       ds 2
trk_ord         ds 2
trk_age         ds 1
nz_on           ds 1                ; noise: samples a step of the register
hslot0          ds HS_SIZE
hslot1          ds HS_SIZE
snd_vars_end:
fx_ph           ds 1
fx_last         ds 9
key_extra       ds 1
joy_on          ds 1                ; the MZ-1X03 joystick (joy.asm)
joy_req         ds 1
joy_skip        ds 1
joy_run         ds 1
joy_end         ds 1
joy_rel         ds 1
joy_rawend      ds 1
joy_rawrel      ds 1
joy_btn         ds 1
joy_sw2         ds 1
joy_dirs        ds 1
joy_vref        ds 2
joy_fl          ds 2
joy_len         ds 2
joy_lo          ds 2
joy_hi          ds 2
joy_sum         ds 4
fe_prev         ds 1
fe_rep          ds 1

; game
keys            ds 1
frame           ds 1
state           ds 1                ; 0 flying, 1 docked, 2 destroyed
speed           ds 1
shield          ds 1
energy          ds 1
heat            ds 1
lcd             ds 1
laser_on        ds 1
hitflash        ds 1
flash_on        ds 1
spawn_t         ds 1
msg_t           ds 1
kills           ds 1
credits         ds 3
cr_dirty        ds 1
cv              ds 3
cvt             ds 2
fuel            ds 1
cur_sys         ds 1
target_sys      ds 1
arrive          ds 1
hyper_t         ds 1
hkey            ds 1
cargo           ds NGOODS+1             ; (the last: fuel, for the market)
stock           ds NGOODS+1
price           ds 2*(NGOODS+1)
mkt_sel         ds 1
mk_row          ds 1
mk_attr         ds 1
mk_e3           ds 1
mk_i            ds 1
mk_q            ds 1
mk_base         ds 2
mk_p            ds 2
ch_x            ds 1
ch_y            ds 1
nr_best         ds 1
nr_sys          ds 1
msgbuf          ds 40
seekers         ds 1
has_jammer      ds 1                ; has_jammer..has_booster: equipment 1..4
has_twin        ds 1
has_pod         ds 1
has_booster     ds 1
has_scoop       ds 1
has_autodock    ds 1
has_fscoop      ds 1                ; (the has_* flags run on: equipment 1..7)
holdmax         ds 1
legal           ds 1
mkey            ds 1
jkey            ds 1
prevx           ds 1
title_t         ds 1
title_ship      ds 1
title_ang       ds 1
NTSTARS         equ 14
tstars          ds 2*NTSTARS
hit_obj         ds 2
hit_z           ds 2
ai_ds           ds 2
ai_dr           ds 2
ai_dn           ds 2
loc_x           ds 1
loc_y           ds 1
loc_z           ds 1
deb_r           ds 1
att_t           ds 2
demo_t          ds 2
pl_best         ds 2
pl_obj          ds 2
pl_z            ds 2
pl_x            ds 2
pl_y            ds 2
pl_thr          ds 2
gal_ptr         ds 2
gal_t           ds 1
gal_col         ds 1
autodock        ds 1
ambush          ds 1
load_req        ds 1
tape_ok         ds 1
pk_dir          ds 1
save_buf        ds SAVE_LEN
bar_last        ds 8
rp_col          ds 1
; hidden.asm
nfc             ds 1
cs_k            ds 1
cwv             ds 6
mcp             ds 2
macc            ds 2
efp             ds 2
ed0             ds 2
ef0             ds 2
hs_mode         ds 1
pl_on           ds 1
pl_r            ds 1
pl_cx           ds 2
pl_cy           ds 2
pl_len          ds 1
pl_ox           ds 2                ; (pixels)
pl_nx           ds 2                ; the centre in pixels
pl_ny           ds 2
pl_oy           ds 1
pl_mode         ds 1
pl_col          ds 1
pl_vz           ds 2                ; the body's z (occl_check)
PL_BLK          equ pl_on
BLKSZ           equ $-pl_on         ; one body's state: body_swap
pl_w            ds 1
pl_a0           ds 2
pl_a1           ds 2
pl_b0           ds 2
pl_b1           ds 2
vl_max          ds 1
sunv            ds 6
vtb_s           ds 1
oc_rs           ds 2
sun_col         ds 1
sun_var         ds 1
sun_x           ds 1
sun_y           ds 1
mf_m1           ds 1
mf_e            ds 1
f_cx            ds 1
f_cy            ds 1
f_dx            ds 1
f_dy            ds 1
f_y             ds 1
f_ady           ds 1
f_w             ds 1
f_k             ds 1
f_a0            ds 1
f_a1            ds 1
f_b0            ds 1
f_b1            ds 1
f_base          ds 2
f_rm            ds 1
f_m0            ds 1
f_m1            ds 1
f_e             ds 1
f_s             ds 1
pz_mute         ds 1
hull            ds 1                ; ships.asm: the hull we fly
max_fuel        ds 1                ; its figures (apply_hull):
max_speed       ds 1
seek_max        ds 1
armour          ds 1
sh_step         ds 1
hull_rank       ds 1
fuel_price      ds 1
fuel_stock      ds 1
fb_amt          ds 1
yd_p            ds 2
sun_d           ds 2
temp            ds 1
sun_msg         ds 1
sun_dbl         ds 1
jk_note         ds 1
ui_c            ds 1                ; ui.asm: the screen's colour,
ui_b            ds 1                ; a bar's, the keys' row
ui_f            ds 1
hp_page         ds 1
hp_timed        ds 1
ui_buf          ds 32
view            ds 1                ; 0 front, 1 rear, 2 left, 3 right
fk_prev         ds 1
xf_m            ds 1
xf_x            ds 2
xf_z            ds 2
lc_gx           ds 1
lc_gy           ds 1
lc_bd           ds 1
si_save         ds 18
comp_addr       ds 2
numbuf          ds 6

; maths scratch
md_c            ds 2
md_sign         ds 1
rp              ds 2
rq              ds 2
rnp             ds 2
ro1             ds 1
ro2             ds 1
rb1             ds 1
rb2             ds 1
tvec            ds 6
tin             ds 6
dbx             ds 1
dby             ds 1
dbz             ds 1
acc             ds 2

; projection / lines
vx_             ds 2
vy_             ds 2
vz_             ds 2
tx              ds 2
ty              ds 2
tz              ds 2
psx             ds 2
psy             ds 2
lx0             ds 2
ly0             ds 2
lx1             ds 2
ly1             ds 2
ex_             ds 2
ey_             ds 2
fx_             ds 2
fy_             ds 2
oc0             ds 1
oc1             ds 1
clipn           ds 1
ldx             ds 1
ldy             ds 1
lsx             ds 1
lsy             ds 1
ccx             ds 2
ccy             ds 2
cr_x            ds 1
cr_y            ds 1
cr_d            ds 2
cpx1            ds 2
cpx2            ds 2
cpy1            ds 2
cpy2            ds 2

; models
mdl             ds 2
mrad            ds 1
mtx             ds 9
nv              ds 1
ne              ds 1
vi              ds 1
ea              ds 1
eb              ds 1
outa            ds 1
num_            ds 2

; world
planet          ds 6
moon            ds 6                ; 0 in a system without one
dust            ds 6*NDUST
objects         ds MAXOBJ*OBJSZ
killer          ds 2                ; fx.asm: the death camera
kbest           ds 2
cam_d           ds 2
frags           ds NFRAG*FRSZ
gl_w            ds 1                ; screens.asm: glinting
mn_blk          ds BLKSZ            ; the moon's state (hidden.asm)
mn_hwt          ds 120              ; and its half widths
bp_v            ds 2                ; body_prep: the body's position
bp_r            ds 2                ; and radius
mn_on           ds 1                ; this system has a moon
roll_h          ds 1                ; world.asm: frames roll is held
pitch_h         ds 1                ; and pitch
roll_k          ds 1
pitch_k         ds 1
fk_next         ds 1                ; views.asm: the screen to flick to
fk_cur          ds 1                ; and the one shown
mus_off         ds 1                ; F5: music muted
f5_prev         ds 1
rk_old          ds 1                ; combat.asm: rank before a kill
mix_on          ds 1                ; mixer.asm: the mixer is playing
sun_seen        ds 1                ; sun_draw: sun_x, sun_y are set
display_kind ds 1
vz_latch ds 1
name_buf ds 10
text_dirty ds 1
draw_bank ds 1
surface_pen ds 1
span_pat ds 1
view_top ds 1                   ; the view's first VDG row, and the one
view_end ds 1                   ; after its last
view_dy ds 1                    ; its centre's, less CY
cr_row ds 1
sun_nx ds 1                     ; the sun in pixels (x + 64)
sun_ny ds 1
map_labels ds 32
label_count ds 1
split_active ds 1
split_dirty ds 1
live_map ds 1
irq_sp ds 2                     ; platform.asm: the interrupt
irq_armed ds 1
up_main ds 1                    ; rows of the page waiting to go over
up_src ds 1                     ; its high byte,
up_latch ds 1                   ; the VDG mode it is for,
up_split ds 1                   ; and whether it is a split screen
up_low ds 1                     ; the lower 21 rows are waiting
sp_src ds 2                     ; a split screen's next block, its page
sp_left ds 1                    ; and how many are left
cpage ds 1                      ; display.asm: the page being composed
page_ready ds 1
logo_need ds 1                  ; pages that lack the title's logo
clear_sp ds 2
obx ds 2                        ; xform.asm: the object's position
oby ds 2
obz ds 2
pp_at ds 2
cl_x1 ds 2                      ; line.asm: the right edge, the top row,
cl_y0 ds 2                      ; the bottom row,
cl_nat ds 1                     ; and whether these are VDG pixels
rec_flag ds 1
msg_on ds 1
seams ds 1                      ; obj_edges: draw plain edges
p_off ds 1                      ; solid.asm: a polygon's corners off the view
pick ds 2                       ; render: the objects by distance
order ds 4*(MAXOBJ+1)
own ds OBJSZ                    ; views.asm: our own ship, in the chase view
culled ds 1                     ; their faces are worked out (cull_faces),
fc0 ds 2                        ; and here they are
lm ds 3                         ; the light in the model's space
sh_base ds 1
py ds 2                         ; a polygon's last row, its first
lazy ds 1                       ; project_n: skip points off the view
spark ds 1                      ; world.asm: our lasers are on target
streak ds 1                     ; how far back dust streaks reach
rushing ds 1                    ; the jump drive is on
pal_flash ds 1                  ; pages to show in the other palette
contract ds 6                   ; missions.asm: the one we are on (see
jobs ds 1                       ; there), how many we have done,
fleet ds 1                      ; and how it stands with the Black Fleet
JOB_LEN         equ $-contract          ; (saved)
offers ds 4*6+1
job_n ds 1                      ; offers on the board
job_lost ds 1
nz_reg ds 2
mus_once ds 1                   ; the tune is to play through once,
tune_done ds 1                  ; and it has
small ds 1                      ; solid.asm: too small for detail
idle ds 1                       ; waiting in a menu (platform.asm)
hud_new ds 1                    ; hud.asm
hud_dirty ds 1
gauge_was ds 8
dots ds 1
dot_ptr ds 2
dot_list ds 2*(7*MAXOBJ+36)
audio_step ds 2
audio_step32 ds 2               ; a step for 32 bytes copied (580 T)
audio_adv ds 2                  ; and for a whole field
audio_phase ds 2
field_phase ds 2
vars_end:

; tables in the low window's spare pages (each array starts its own 64
; bytes; vertices are numbered in twos)
PP              equ $7B00               ; products (over the spent launcher)
PMIN            equ $7C00               ; a polygon's spans (PMAX: + 64)
USQ             equ $4E00               ; n*n/4, n = 256..511 (loaded)
RECIPX          equ $5780               ; projection, z = 128..255 (loaded)
RECIPY          equ $5580
MSGBUF          equ $4D60               ; the message line, as 5 rows of pixels
TVX             equ $5400               ; view coordinates
TVY             equ $5440
TVZ             equ $5480
VOUT            equ $54C0               ; outcodes ($80: behind us)
TSX             equ $5500               ; screen coordinates, VDG pixels
TSY             equ $5540
