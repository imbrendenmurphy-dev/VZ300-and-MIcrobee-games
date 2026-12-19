"""Staging in depth: the hero as the 3D puppet with what he carries, cameras that move, the outdoor night."""
from common import *
import rig3d as R
import sets3d as S3

Cam = R.Cam


def cam(pos, at, f=64.0):
    return R.Cam(pos, f=f).look_at(at)


def glide(i, a, b, keys):
    """a camera moving through key (pos, at) pairs between pictures a and b, eased"""
    k = ease(seg(i, a, b))
    n = len(keys) - 1
    j = min(n - 1, int(k * n))
    u = k * n - j
    (p0, t0), (p1, t1) = keys[j], keys[j + 1]
    return cam(tuple(lerp(x, y, u) for x, y in zip(p0, p1)), tuple(lerp(x, y, u) for x, y in zip(t0, t1)))


def hero3(cv, c, x, z, pose, yaw, y=None, hold=None, t=0, glow_sword=False, shieldon=False, s=1.0, rim=None):
    """the hero with his feet on the floor at (x, z) (or hips at height y) facing yaw, and what he holds"""
    hy = R.ground_y(pose, s) if y is None else y
    sil = R.hero(cv, c, (x, hy, z), pose, yaw, s=s, rim=rim)
    hand = R.LAST.get('hand')
    if hand is None:
        return sil
    hx, hy2, hz = c.proj(hand)
    k = c.f / max(hz, 0.05)
    if hz < 1:
        return sil
    if glow_sword and pose.get('sword') is not None:
        cast.enchant(cv, sil & (np.abs(XX - hx) + np.abs(YY - hy2) < 16 * k), t)
    if shieldon:
        cast.shield(cv, hx, hy2, 0.8 * k)
    if hold == 'stone':
        paint.sunstone(cv, hx, hy2 - 2 * k, t, max(1.2, 1.9 * k), held=True)
    elif hold == 'ruby':
        cast.ruby_gem(cv, hx, hy2 - k, 0.3, t)
    elif hold == 'key':
        cast.key(cv, hx + 1.5 * k, hy2, max(0.5, 0.75 * k))
    elif hold == 'potion':
        cast.potion(cv, hx, hy2 - k)
    return sil


# ---------------------------------------------------------------- the moonlit forest, in the round
TREES = [(x + ((z * 7) % 5) - 2, z, 24 + (abs(x * 3 + z) % 11)) for x in (-46, -34, -22, 22, 34, 48) for z in range(-60, 300, 18)] + \
        [(-14 + (z % 7), z, 22 + z % 9) for z in range(150, 300, 26)] + [(14 - (z % 5), z, 24 + z % 7) for z in range(160, 300, 24)]
WOODS = TREES + [(x + (z * 13) % 11, z + (x * 7) % 13, 22 + (x * z) % 12) for x in range(-170, 171, 24) if abs(x) > 50
                 for z in range(-40, 420, 26)]
ROAD = [(0, -80), (2, 40), (-3, 120), (4, 220), (0, 340)]
CASTLE = (0.05, 0.13, 1.0)


def night(c, t=0, trees=TREES, rustle=None, eyes=None):
    """the forest road at night from camera c.  rustle: (x, z) of a pine that shakes.  eyes: (x, y, z) in the dark."""
    cv = Canvas('B')
    S3.sky(cv, c, 'BBRR', lo=0.0, hi=0.5, t=t)
    S3.moon(cv, c, (0.55, 0.42, 1.0))
    S3.mountains(cv, c, 'BR4')
    S3.far_castle(cv, c, CASTLE, 0.10, t)
    S3.ground(cv, c, stops='BBRR', tex='grass', near=30, far=260, mist=True)
    S3.road(cv, c, ROAD, 7.0, stops='RRY', far=140)
    for x, z, h in sorted(trees, key=lambda tr: -S3.depth_of(c, (tr[0], 0, tr[1]))):
        dx = 0
        if rustle is not None and abs(x - rustle[0]) + abs(z - rustle[1]) < 20:
            dx = ((t % 4) - 1.5) * 0.4
        S3.pine(cv, c, x + dx, z, h, h * 0.25)
    if eyes is not None:
        ex, ey, ez = c.proj(eyes)
        if ez > 1 and (t // 5) % 6:
            k = c.f / ez
            cv.plot(ex, ey, 'Y'); cv.plot(ex + max(1, 1.6 * k), ey, 'Y')
    return cv


def wolf3(cv, c, x, z, heading, lift=0.0, size=1.15, **kw):
    """the wolf, its paws on the ground at (x, z) (lift raises it), side-on toward `heading` (dx, dz)"""
    return S3.billboard(cv, c, (x, 7.6 * size + lift, z), cast.wolf, size, heading=heading, **kw)
draw_sorted = S3.draw_sorted
