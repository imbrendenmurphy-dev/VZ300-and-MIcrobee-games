"""py anim.py -> out/leap.gif (25 fps, 4x6 pixels) and out/leap/NNN.bin (VZ frames).

The bridge leap: run in, anticipation crouch, take off, hang in the air over
the glowing gap, land hard, stagger, recover.  Every frame is a full
128x64 picture, as it would be streamed from the card.
"""
import math
import os
from PIL import Image
import scenes
from core import ASPECT

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, 'out')
os.makedirs(os.path.join(out, 'leap'), exist_ok=True)

STAND_HY = scenes.BRIDGE_Y - 12.5


def lerp(a, b, k):
    return a + (b - a) * k


def mix(p, q, k):
    return {key: (lerp(p[key], q[key], k) if isinstance(p.get(key), (int, float)) and isinstance(q.get(key), (int, float))
                  else (q[key] if k > 0.5 else p[key])) for key in set(p) | set(q)}


def run_pose(ph):
    s, c = math.sin(ph), math.cos(ph)
    return dict(lean=16, head=4,
                hip_f=42 * s, kn_f=-12 - 60 * max(0, c),
                hip_b=-42 * s, kn_b=-12 - 60 * max(0, -c),
                sh_f=-50 * s, el_f=70, sh_b=50 * s, el_b=70,
                cape=60 + 10 * c, sword=None, mouth='shut', brow='brave'), -1.2 * abs(c)


CROUCH = dict(lean=35, head=-10, hip_f=75, kn_f=-110, hip_b=40, kn_b=-100,
              sh_f=-60, el_f=40, sh_b=-80, el_b=30, cape=40, sword=None, mouth='shut', brow='brave')
TAKEOFF = dict(lean=30, head=-15, hip_f=80, kn_f=-60, hip_b=-35, kn_b=-10,
               sh_f=140, el_f=-10, sh_b=-120, el_b=10, cape=80, sword=None, mouth='open', brow='brave')
AIR = dict(lean=30, head=10, hip_f=100, kn_f=-75, hip_b=-40, kn_b=-55,
           sh_f=115, el_f=-25, sh_b=-110, el_b=25, cape=100, sword=None, mouth='yell', brow='brave')
REACH = dict(lean=10, head=0, hip_f=70, kn_f=-20, hip_b=-20, kn_b=-70,
             sh_f=120, el_f=-10, sh_b=-140, el_b=20, cape=110, sword=None, mouth='yell', brow='scared')
LAND = dict(lean=40, head=-5, hip_f=70, kn_f=-110, hip_b=10, kn_b=-90,
            sh_f=60, el_f=30, sh_b=-160, el_b=20, cape=70, sword=None, mouth='open', brow='scared')
STAGGER = dict(lean=-15, head=-25, hip_f=20, kn_f=-20, hip_b=-30, kn_b=-30,
               sh_f=160, el_f=40, sh_b=-160, el_b=-40, cape=50, sword=None, mouth='open', brow='scared')
STAND = dict(lean=-4, head=-8, hip_f=12, kn_f=-4, hip_b=-12, kn_b=-4,
             sh_f=20, el_f=60, sh_b=-20, el_b=40, cape=35, sword=None, mouth='shut', brow='brave')


def timeline():
    """Yield (hx, hy, pose, crumble) for each frame."""
    frames = []
    # 1. run in: 16 frames, two strides
    x = 4.0
    for i in range(16):
        pose, bob = run_pose(i * math.pi / 4)
        frames.append((x, STAND_HY + 1 + bob, pose, 0))
        x += 2.6
    # 2. anticipation: plant and crouch (4 frames), easing
    for i in range(4):
        k = (i + 1) / 4
        frames.append((x + k * 2, STAND_HY + 1 + 3.5 * math.sin(k * math.pi / 2), mix(run_pose(0)[0], CROUCH, k), 0))
    x += 2
    # 3. the leap: 14 frames on a parabola across the gap
    x0, x1 = x, scenes.GAP[1] + 9
    n = 14
    for i in range(n):
        k = (i + 1) / n
        hx = lerp(x0, x1, k)
        hy = STAND_HY + 4.5 - 16 * 4 * k * (1 - k) - 4.5 * k
        if k < 0.2:
            pose = mix(CROUCH, TAKEOFF, k / 0.2)
        elif k < 0.6:
            pose = mix(TAKEOFF, AIR, (k - 0.2) / 0.4)
        else:
            pose = mix(AIR, REACH, (k - 0.6) / 0.4)
        frames.append((hx, hy, pose, 0))
    # 4. land hard, the lip crumbles behind him
    x = x1
    for i in range(4):
        k = (i + 1) / 4
        frames.append((x + k * 2, STAND_HY + 4 * math.sin(k * math.pi / 2), mix(REACH, LAND, k), k * 0.4))
    x += 2
    # 5. stagger back towards the edge, windmilling...
    for i in range(8):
        k = (i + 1) / 8
        wob = math.sin(k * math.pi * 3) * 12
        p = mix(LAND, STAGGER, min(1, k * 2))
        p['sh_f'] += wob
        p['sh_b'] -= wob
        frames.append((x - 3 * math.sin(k * math.pi / 2), STAND_HY + 4 * (1 - k), p, 0.4 + k * 0.4))
    x -= 3
    # 6. ...and recover: stand tall, a beat of relief
    for i in range(10):
        k = min(1, (i + 1) / 6)
        frames.append((x + k * 1, STAND_HY, mix(STAGGER, STAND, k), 0.8 + k * 0.2))
    return frames


def snap(hx, hy, pose):
    """Move the hero down/up so his lowest foot rests on the bridge deck."""
    from core import Canvas
    import numpy as np
    from hero import Hero
    cv = Canvas('G')
    m = Hero(1.1).draw(cv, hx, 20, pose, outline=False)
    rows = np.where(m.any(axis=1))[0]
    return 20 + (scenes.BRIDGE_Y - 1 - rows.max())


def main():
    tl = timeline()
    fixed = []
    for i, (hx, hy, pose, cr) in enumerate(tl):
        airborne = 20 <= i < 34
        if not airborne:
            hy = snap(hx, hy, pose) + (hy - STAND_HY) * 0.0
        fixed.append((hx, hy, pose, cr))
    tl = fixed
    imgs = []
    for i, (hx, hy, pose, cr) in enumerate(tl):
        cv = scenes.bridge(t=i, hx=hx, hy=hy, pose=pose, crumble=cr)
        imgs.append(cv.rgb())
        with open(os.path.join(out, 'leap', '%03d.bin' % i), 'wb') as f:
            f.write(cv.vzbytes())
    imgs[0].save(os.path.join(out, 'leap.gif'), save_all=True, append_images=imgs[1:], duration=40, loop=0)
    # a strip of every 4th frame for review
    step = imgs[::4]
    w, h = 256, 192
    sheet = Image.new('RGB', (w * 4 + 12, h * ((len(step) + 3) // 4) + 12), (20, 20, 20))
    for j, im in enumerate(step):
        sheet.paste(im.resize((w, h), Image.NEAREST), ((j % 4) * (w + 4), (j // 4) * (h + 4)))
    sheet.save(os.path.join(out, 'leap_strip.png'))
    print(len(tl), 'frames', '%.2f s' % (len(tl) / 25))


if __name__ == '__main__':
    main()
