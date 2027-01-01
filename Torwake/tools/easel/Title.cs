// The title film: the vale by night, its face, its eye, the morning.
using System;
public abstract class Night : Sleeper {
    public static readonly V[] COT = { new V(92, 0, -96), new V(118, 0, -84), new V(150, 0, -104), new V(176, 0, -88), new V(232, 0, -98), new V(262, 0, -86), new V(312, 0, -100), new V(44, 0, -92) }; static readonly double[] TURN = { .2, -.5, .1, .6, -.2, .4, -.4, .5 };
    public double lake = -2.2, lit = 1, mist = 1, shore = -128; static double[] COTY;
    public Night() { L = new V(.70, .62, -.34).N; soft = .5; crest = .5; ink = .45; if (COTY == null) { double[] c = new double[COT.Length]; for (int i = 0; i < c.Length; i++) c[i] = Hill(COT[i].x, COT[i].z); COTY = c; } }
    public virtual double Wood(double x, double z) { return x > -60 && x < 30 && Math.Abs(z) < 50 ? .8 * Ss(34, 18, x + Math.Abs(z) * .2) : x > 138 && x < 205 && Math.Abs(z) < 50 ? .75 : z > -125 && z < -62 && (x < 74 || x > 196) ? .34 : z > 92 ? .5 : 0; }
    public override double Hill(double x, double z) {
        double g = Giant(x, z), r = Roll(x, z), h = Smax(g, r + 1.5 + 15 * Ss(160, 420, z) * (No(x * .009, z * .008) + .15) + 30 * Ss(-60, -200, x) + 34 * Ss(560, 740, x), 9); double s = shore + 10 * Sin(x * .021) + 5 * Sin(x * .057 + 1); h = Mix(h, -7, Ss(s + 14, s - 16, z));
        if (h < lake - .5) return lake; double d = Wood(x, z); if (d > 0) h += Fir(x, z, 7.5, 11, d, 7); else if (z < -40) h += .5 * No(x * .2, z * .2); return h < lake ? lake : h;
    }
    public override double D(V p) { double m = 1e9; if (p.y > 40 || p.z > -60) return m; for (int i = 0; i < COT.Length; i++) { double dx = p.x - COT[i].x, dz = p.z - COT[i].z; if (dx * dx + dz * dz > 900) { double q = Math.Sqrt(dx * dx + dz * dz) - 16; if (q < m) m = q; continue; } double c = Cot(RotY(new V(dx, p.y - COTY[i] - 1, dz), TURN[i])); if (c < m) m = c; } return m; }
    public V CotQ(V p, int b) { return RotY(new V(p.x - COT[b].x, p.y - COTY[b] - 1, p.z - COT[b].z), TURN[b]); }
    public V moon = new V(.30, .37, .9).N;
    public virtual Ink Sky(V d) { double c = V.Dot(d, moon), a = Math.Acos(Math.Min(1, c)); V o = new V(.42, .12, 0); double a2 = Math.Acos(Math.Min(1, V.Dot(d, (moon + rt * .034 + up * .012).N))); if (a < .062) return a2 < .054 ? new Ink(NIGHT, .1, 1e6, 99) : new Ink(SUN, 1, 1e6, 98);
        double s = .36 * Math.Exp(-a * 9); double cl = Fbm(d.x / (d.y + .18) * .8 + T * .03, d.z / (d.y + .18) * 2.6, 4); cl = Ss(.50, .72, cl) * Ss(.05, .2, d.y); s += cl * (.16 + .62 * Math.Exp(-a * 3.2)); if (s < .2) s *= .5; return new Ink(NIGHT, s, 1e6, 0); }
    public virtual Ink Lit(V p, V d, double t, V n) {
        double a = D(p); double sh = Shade(p + n * .3, L, 9, 220), df = Math.Max(0, V.Dot(n, L)) * sh, rim = Math.Pow(1 - Math.Max(0, -V.Dot(n, d)), 3), ao = Ao(p, n, 2.2), s = (.06 + .10 * n.y + .78 * df) * (.3 + .7 * ao) + .05 * (Fbm(p.x * .09, p.z * .09 + p.y * .05, 3) - .5) * 4 * df; int r = NIGHT, id = 1;
        if (a < .25) { int b = -1; double bd = 1e9; for (int i = 0; i < COT.Length; i++) { double q = (p.x - COT[i].x) * (p.x - COT[i].x) + (p.z - COT[i].z) * (p.z - COT[i].z); if (q < bd) { bd = q; b = i; } } V k = RotY(new V(p.x - COT[b].x, p.y - COTY[b] - 1, p.z - COT[b].z), TURN[b]); int c = CotPart(k); id = 2; if (c == 1) { r = BLOOD; s = .35 + .9 * df + .25 * n.y; } else if (c == 0) { r = CotWindow(k) && Rnd(b, 5) < lit ? SUN : FIRE; s = r == SUN ? 1 : .18 + .7 * df + .2 * ao; } else { r = FIRE; s = .3 + df; } return new Ink(r, s, t, id); }
        double gl = 0; if (p.z < -50 && p.z > -150) for (int i = 0; i < COT.Length; i++) if (Rnd(i, 5) < lit) { double e = (p.x - COT[i].x) * (p.x - COT[i].x) + (p.z - COT[i].z + 5) * (p.z - COT[i].z + 5); gl += .55 * Math.Exp(-e / 130); } s += gl * (.5 + .5 * ao);
        double m = mist * .9 * Math.Exp(-Math.Max(0, p.y) / 6) * Ss(.42, .6, Fbm(p.x * .012 + T * .07, p.z * .02 - T * .03, 3)) * Ss(-90, -50, p.z); s = Mix(s, .55, Sat(m)); if (p.z > 120) s = s * .35; return new Ink(r, s, t, id);
    }
    public Ink Water(V p, V d, double t) {
        double w = .03 + .05 * Ss(700, 60, t); V n = new V((Fbm(p.x * .11 + T * .5, p.z * .35 + T * .8, 2) - .5) * w * 3, 1, (Fbm(p.x * .13 - T * .6, p.z * .4 - T * .5 + 40, 2) - .5) * w * 4).N; V r = d - n * (2 * V.Dot(d, n)); if (r.y < .01) r = new V(r.x, .01, r.z).N; double q; Ink k;
        double gz = Math.Pow(Math.Max(0, V.Dot(r, moon)), 260); if (March(p + new V(0, .6, 0), r, out q)) { V h = p + r * q; k = Lit(h, r, q, Nor(h, .3)); k.s = k.s * .75 - .04; if (k.r == BLOOD) k.r = DUSK; } else { k = Sky(r); if (k.id == 98) { k.r = NIGHT; k.s = 1; } else k.s = k.s * .8; } k.s += gz * 1.1 + (No(p.x * .05 + T * .3, p.z * .5) > .8 ? .16 : 0); k.d = t; k.id = 3; return k;
    }
    public override Ink Ray(V o, V d, double u, double v) { double t; if (!March(o, d, out t)) return Sky(d); V p = o + d * t; if (p.y <= lake + .3 + t * .005 && p.z < shore + 40) return Water(p, d, t); return Lit(p, d, t, Nor(p, .06 + t * .0045)); }
}
public class Vale : Night {
    public override void Frame() { tall = 1.3; double k = Ease(K); breath = 2.6 * Sin(F * .09); top = 96; Look(new V(262 - 128 * k, 13 + 7 * k, -330 + 50 * k), new V(240 - 118 * k, 31, 0), 1.55); Anchor(new V(95, 63, 0)); foreach (V c in COT) if (nan < 21) Anchor(new V(c.x + 3, 15, c.z)); }
    public override void After(byte[] I, double[] z, byte[] css, int[] ids) { Stars(I, ids, 3, 420, 1, 0); }
}
public class Near : Night {
    double tw; public override void Frame() { tw = Ease((F - 78) / 5.0) * (1 - Ease((F - 104) / 8.0)); double k = Ease(K), sh = (F % 2 * 2 - 1) * tw * .5; lid = tw * .6; Look(new V(20 + 52 * k, 47 + 5 * k + sh, -124 + 6 * k), new V(72 + 6 * k + sh, 34, 0), 1.6); moon = new V(.72, .34, .6).N; L = new V(.74, .55, -.42).N; Anchor(new V(94, 64, 0)); Anchor(new V(103, 50, -4)); mist = .9; }
    public override double Wood(double x, double z) { double a = Math.Abs(z); return 0 * a + base.Wood(x, z); }
    public override double Hill(double x, double z) { double h = base.Hill(x, z); double a = Math.Abs(z); if (x > 50 && x < 62 && a > 7 && a < 30) h += Fir(x, z, 2.6, 5.5, .8, 31); if (tw > 0 && a < 30 && x > 60 && x < 76) h += tw * .8 * Sin(F * 2.1 + z * .5) * Math.Exp(-Math.Pow((a - 17) / 9, 2)); return h; }
    public override Ink Lit(V p, V d, double t, V n) {
        Ink k = base.Lit(p, d, t, n); double a = Math.Abs(p.z); if (k.id != 1) return k; if (p.x > 40 && p.x < 140 && a < 40) { double e = p.x - 71.5 - .012 * (a - 17) * (a - 17) * -1, l = Math.Abs(e) < 1.1 && a > 6 && a < 28 ? 1 : 0; if (l > 0) k.s = lid > .25 && Math.Abs(e) < .9 * lid ? 1 : 0; double las = Math.Abs(Sin(p.z * 1.05)) < .35 && e > 0 && e < 4.2 && a > 7 && a < 27 ? 1 : 0; if (las > 0) k.s *= .25; k.s += .1 * (Fbm(p.x * .2, p.z * .2, 3) - .5) * 2; if (Math.Abs(p.x - 121.6) < .9 && a < 13) k.s = 0; double ns = (p.x - 103) * (p.x - 103) / 5 + (a - 4.5) * (a - 4.5) / 5; if (ns < 1) k.s = 0; }
        return k;
    }
    public override Ink Ray(V o, V d, double u, double v) { Ink k = base.Ray(o, d, u, v); if (F < 84) for (int i = 0; i < 3; i++) { double a = (F + i * 23) % 69 / 69.0; V c = new V(107 + 20 * a, 50 + 34 * a, -5 - 6 * a); double q = Puff(o, d, k.d, c, 5 + 13 * a) * (1 - a); if (q > 0) { k.s = Math.Max(k.s, Mix(k.s, .95, q * 1.1)); } } return k; }
    public override void After(byte[] I, double[] z, byte[] css, int[] ids) { Stars(I, ids, 9, 380, 1, 0); }
}
public class Eye : Scene {
    double op, zm, lx, ly, pr; public override void Frame() { split = 0; op = Ease((F - 14) / 9.0) - .8 * (Ease((F - 36) / 3.0) - Ease((F - 40) / 3.0)); zm = 1 + 1.9 * Math.Pow(Ease((F - 52) / 22.0), 3) * 3.1; lx = 24 * (Ease((F - 44) / 5.0) - Ease((F - 54) / 5.0)) - 20 * (Ease((F - 26) / 4.0) - Ease((F - 44) / 5.0)); ly = 3 * Sin(F * .21); pr = 24 - 10 * Ease((F - 20) / 14.0) + 5 * Ease((F - 52) / 14.0); soft = .95; }
    static double Up(double q, double op) { double m = 1 - q * q; return m <= 0 ? 0 : 50 * m * Math.Max(0, op) - 15 * (1 - op) * m; }
    static double Dn(double q) { return -38 * Math.Max(0, 1 - q * q); }
    double Skin(double x, double y) { double b = 1 - (x * x / 15000 + y * y / 5200), h = 44 * Math.Sqrt(Math.Max(0, b)); double q = x / 104, ln = Up(q, op); double f1 = y - ln - 11 - 7 * op; h -= 7 * Math.Exp(-f1 * f1 / 14) * Sat(1.1 - q * q); double f2 = y - Dn(q) + 12; h -= 4.5 * Math.Exp(-f2 * f2 / 30) * Sat(1.1 - q * q); double f3 = y - Dn(q) + 24; h -= 3 * Math.Exp(-f3 * f3 / 40) * Sat(.9 - q * q); h += 15 * Math.Exp(-Math.Pow((y - 78 + .0035 * x * x) / 14, 2)); h += 9 * Fbm(x * .035, y * .05, 3); return h; }
    public override Ink Ray(V o, V d, double u, double v) {
        double x = (u * 128 - 0) / zm + lx * (1 - 1 / zm), y = (v * 128 - 2) / zm + ly * (1 - 1 / zm); double q = x / 104, a = Up(q, op), b = Dn(q); V l = new V(-.45, .62, .64).N;
        if (Math.Abs(q) < 1 && y < a && y > b) {
            double ex = x - lx, ey = y - ly, r = Math.Sqrt(ex * ex + ey * ey), dz = Math.Sqrt(Math.Max(0, 1 - (x * x + y * y) / 12500)); V n = new V(x / 112, y / 112, dz).N; double sh = .22 + .95 * Math.Max(0, V.Dot(n, l)) - .75 * Math.Exp(-(a - y) / 9) - .3 * Math.Exp(-(y - b) / 7) - .35 * q * q; double cx = ex + 15, cy = ey - 17, c2 = ex - 17, c3 = ey + 20;
            if (cx * cx + cy * cy < 46 && r < 60) return new Ink(WHITE, 1, 1, 5); if (c2 * c2 + c3 * c3 * 1.6 < 14) return new Ink(WHITE, 1, 1, 5);
            if (r < pr) { double s = Math.Exp(-(pr - r) / 5) * .22; if (F > 42) { double k = Refl(ex, ey); if (k > 0) return new Ink(PINK, k, 1, 9); s += .18 * Ss(-16, 2, -ey) * 0; } return new Ink(PINK, s, 1, 4); }
            if (r < 44) { double an = Math.Atan2(ey, ex), t = (r - pr) / (44 - pr), fi = .5 + .5 * Sin(an * 46 + 5 * No(an * 9 + 20, r * .05) + 2 * Sin(r * .2)), cr = No(Cos(an) * 7 + 9, Sin(an) * 7 + 9, r * .09); double s = .18 + .75 * (1 - Math.Abs(t - .42) * 1.5) * (.45 + .55 * fi) + .4 * (cr - .5) + .28 * Math.Max(0, V.Dot(new V(ex / 44, ey / 44, .5).N, new V(.5, -.6, .5).N)) - .6 * Ss(.84, 1, t) - .55 * Math.Exp(-(a - y) / 10); if (t < .14) return new Ink(PINK, .45 + .4 * fi, 1, 6); return new Ink(SEA, s, 1, 6); }
            double ve = No(x * .07 + 3 * No(y * .05, 3), y * .12) ; double lv = Math.Abs(ve - .5) < .018 && Math.Abs(q) > .55 ? .35 : 0; return new Ink(PALE, sh + .1 - lv, 1, 5);
        }
        if (Math.Abs(q) < 1.04) { if (y >= a && y < a + 4.5 * (1 - .5 * q * q)) return new Ink(PINK, 0, 1, 7); if (y <= b && y > b - 3) return new Ink(PINK, .55 + .3 * Sin(x), 1, 7); }
        for (int i = -9; i <= 9; i++) { double q0 = i / 9.6, bx = q0 * 104, by = Up(q0, op) + 2, ln = (op > .3 ? 21 : -15) * (1 - .35 * Math.Abs(q0)), tx = bx + q0 * 20 + 3, ty = by + ln; if (Math.Abs(x - bx) > 34) continue; double ax = tx - bx, ay = ty - by, tt = Sat(((x - bx) * ax + (y - by) * ay) / (ax * ax + ay * ay)), cu = 4 * tt * tt * Math.Sign(i), dx = x - bx - ax * tt - cu, dy = y - by - ay * tt; if (dx * dx + dy * dy < Math.Pow(2.3 * (1 - tt * .8), 2)) return new Ink(PINK, 0, 1, 8); }
        double e = 1.2, h = Skin(x, y); V m = new V(-(Skin(x + e, y) - h) / e, -(Skin(x, y + e) - h) / e, 1).N; double df = Math.Max(0, V.Dot(m, l)), sp = Math.Pow(Math.Max(0, V.Dot(m, (l + new V(0, 0, 1)).N)), 24); return new Ink(PINK, .08 + .62 * df + .5 * sp - .25 * Math.Exp(-Math.Pow((y - a - 4) / 9, 2)) * (Math.Abs(q) < 1.1 ? 1 : 0), 1, 1);
    }
    // somebody stands in it, small: the sunrise, the rise, the spade
    double Refl(double x, double y) { x *= 1.1; y = y * 1.1 + 2; double g = -9 - x * x * .03; double bo = Math.Min(Math.Min(Lim(x, y, 0, -1, 0, -6, 2.6, 2.2), Lim(x, y, -1, -6, -1.6, -11, 1.1, 1)), Math.Min(Lim(x, y, 1, -6, 1.6, -11, 1.1, 1), Math.Sqrt(x * x + (y - 3.2) * (y - 3.2)) - 2.7)); double sp = Math.Min(Lim(x, y, 3, -4, -5, 7, .7, .7), Math.Sqrt((x + 6) * (x + 6) + (y - 8.4) * (y - 8.4)) - 2); if (bo < 0) return y > 3.4 ? .5 : y > .6 ? 1 : .5; if (sp < 0) return 1; if (y < g) return .5; double s = Math.Exp(-Math.Pow((x * x + (y + 6) * (y + 6)) / 130, 1)); return s > .45 ? s * .5 : 0; }
    static double Lim(double x, double y, double ax, double ay, double bx, double by, double r0, double r1) { double ex = bx - ax, ey = by - ay, t = Sat(((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey)), dx = x - ax - ex * t, dy = y - ay - ey * t; return Math.Sqrt(dx * dx + dy * dy) - Mix(r0, r1, t); }
}
