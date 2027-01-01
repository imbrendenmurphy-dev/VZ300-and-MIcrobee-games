// The sleeper by day, in every age; a lake before it, and a near bank with a cottage and a tree.
using System;
public abstract class Vista : Night {
    public int gr = LEAF, roof = BLOOD, wall = FIRE, leaf = LEAF, bark = FIRE, oak = 0, wet = NIGHT, stone = GOLD; public double amb = .2, dif = .75, near = -150, pale = 0, sink = 1, oakS = 1, castle = 0, tone = 0, cotS = 1, ruin = 0, sea = 0, blowX = 0; public int hazeR = -1; public double haze0 = 260, haze1 = 1100, hazeS = .5; public bool path = true;
    public V oakAt = new V(193, 0, -192), home = new V(264, 0, -184), fort = new V(252, 57, 0); public double homeT = .45, fortS = 1; public V sun = new V(.3, .2, .9).N; public bool spire = true;
    public double Bank(double x, double z) { return 3.5 + 7 * Ss(near - 14, near - 68, z) * (.5 + .9 * No(x * .018 + 4, z * .02)) + 1.5 * No(x * .06, z * .06); }
    public override double Hill(double x, double z) {
        double h; if (z < near + 30) { double b = Bank(x, z), e = near + 7 * Sin(x * .03 + 1) + 3 * Sin(x * .09); h = Mix(-7, b, Ss(e + 12, e - 10, z)); return h < lake ? lake : h; }
        if (sea > 0) { double g = Giant(x, z), r = 5 + 2.6 * (Roll(x, z) + 4) * .6; h = r - .42 * g * sea + 7 * Math.Exp(-Math.Pow((g - 2.5) / 3, 2)); h = Mix(h, -7, Ss(105, 128, z)); double s = shore + 10 * Sin(x * .021) + 5 * Sin(x * .057 + 1); h = Mix(h, -7, Ss(s + 14, s - 16, z)); return h < lake ? lake : h; }
        h = base.Hill(x, z); return h;
    }
    public override bool Inked(int id) { return id == 2 || id == 5 || id == 7 || id == 8 || id == 6; }
    public double Giantness = 1;
    public override double Wood(double x, double z) { double a = Math.Abs(z); return z > 100 ? .35 : x > -50 && x < 24 && a < 46 ? .75 : x > 142 && x < 200 && a < 46 ? .7 : 0; }
    public static double Oak(V p, double s, int kind, double blow = 0) {
        p = p * (1 / s); double b = (p - new V(0, 16, 0)).Len - 26; if (b > 6) return b * s; double lean = blow * Math.Max(0, p.y - 6) * .12; p.x -= lean; double d = Limb(p, P(0, -2, 0), P(.6, 14, 0), 2.3, 1.5), l = 1e9;
        for (int i = 0; i < 6; i++) { double a = i * 1.047 + .3, r = i == 5 ? 0 : 8.5, h = 20 + 3.5 * Sin(i * 2.3); V e = P(Cos(a) * r, h, Sin(a) * r * .8); d = Math.Min(d, Limb(p, P(.5, 12 + (i % 3), 0), e, .95, .35)); if (kind == 2) { V e2 = e + P(Cos(a + .7) * 5, 5, Sin(a + .7) * 5), e3 = e + P(Cos(a - .8) * 4, 4.4, Sin(a - .8) * 4); d = Math.Min(d, Math.Min(Limb(p, e, e2, .4, .2), Limb(p, e, e3, .4, .2))); } else l = Math.Min(l, Ball(p, e + P(0, 2, 0), 6.3 + Sin(i * 1.7))); }
        if (kind == 1) { l += 1.6 * Sin(p.x * .9) * Sin(p.y * .95 + 1) * Sin(p.z * .9); l *= .75; return Math.Min(d, l) * s; } return d * s;
    }
    static double Tower(V p, double r, double h, bool sp) { double a = Math.Sqrt(p.x * p.x + p.z * p.z), d = Math.Max(a - r, p.y - h); double c = Math.Max(Math.Abs(p.y - h) - 1.6, Math.Abs(a - r) - .8); if (p.y > h && ((int)Math.Floor(Math.Atan2(p.z, p.x) * 8 / Math.PI) & 1) == 0) c = Math.Max(c, .5); d = Math.Min(d, c); if (sp) d = Math.Min(d, Math.Max((a - (h + 11 - p.y) * (r + 1) / 10) * .7, h + 1 - p.y)); return d; }
    public static double Fort(V p, double grow, bool sp) {
        double b = (p - P(0, 14, 0)).Len - 40; if (b > 8) return b; double d = 1e9; double[] X = { -21, 21, -11, 11, 0 }, Z = { -5, -5, 3, 3, 0 }, R = { 4, 4, 3.4, 3.4, 5.4 }, Hh = { 15, 15, 24, 24, 34 };
        for (int i = 0; i < 5; i++) { double k = Ss((4 - i) * .1, (4 - i) * .1 + .4, grow); if (k <= 0) continue; d = Math.Min(d, Tower(p - P(X[i], (k - 1) * (Hh[i] + 12), Z[i]), R[i], Hh[i], sp)); }
        double w = Ss(.1, .5, grow); if (w > 0) { V q = p - P(0, (w - 1) * 12, -5); double a = Box(q, P(0, 4, 0), P(19, 7, 1.4)); if (q.y > 10 && (((int)Math.Floor(q.x / 1.6)) & 1) == 0) a = Math.Max(a, q.y - 10); double gate = Math.Max(Math.Abs(q.x) - 3.2, q.y - 6 + q.x * q.x * .2); a = Math.Max(a, -Math.Max(gate, -3 - q.z)); d = Math.Min(d, a); } return d;
    }
    double Keep(V p) { return Fort((p - fort) * (1 / fortS), castle, spire) * fortS; }
    public static double Ruin(V q) { double b = q.Len; if (b > 20) return b - 14; double top = 3.2 + 2.2 * Sin(q.x * 1.1 + 1) + 1.6 * Sin(q.z * 1.7); double o = Box(q, P(0, 3, 0), P(6, 4.4, 4)), i = Box(q, P(0, 3, 0), P(5, 9, 3)); double w = Math.Max(Math.Max(o, -i), (q.y - top) * .6); double beam = Limb(q, P(-5, 5.5, -3), P(4, .5, 2), .4, .4); return Math.Min(w, beam); }
    double oy, hy; public V homeY, oakY; public void Settle() { hy = Hill(home.x, home.z); oy = Hill(oakAt.x, oakAt.z); homeY = new V(home.x, hy, home.z); oakY = new V(oakAt.x, oy, oakAt.z); }
    public virtual double More(V p) { return 1e9; }
    public override double D(V p) { double m = Giantness > 0 ? base.D(p) : 1e9; if (castle > 0) m = Math.Min(m, Keep(p)); if (p.z < near + 20) { if (cotS > 0) { V q = RotY(p - homeY, homeT) * (1 / cotS); m = Math.Min(m, (ruin > 0 ? Ruin(q) : Cot(q)) * cotS); } if (oak > 0) m = Math.Min(m, Oak(p - oakY, oakS, oak, blowX)); } return Math.Min(m, More(p)); }
    public virtual Ink MoreInk(V p, V n, double s, double t) { return new Ink(stone, s, t, 8); }
    public virtual double Spot(V p, double s) { return s; }
    public override Ink Lit(V p, V d, double t, V n) {
        double sh = Shade(p + n * 1.2, L, 9, 160), df = Math.Max(0, V.Dot(n, L)) * sh, ao = Ao(p, n, 2.2), s = (amb + .12 * n.y + dif * df) * (.35 + .65 * ao) + tone; int r = gr, id = 1; double a = D(p);
        if (a < .12 + t * .0025) {
            id = 2; if (p.z < near + 20) {
                double c = cotS > 0 ? (ruin > 0 ? Ruin(RotY(p - homeY, homeT) * (1 / cotS)) : Cot(RotY(p - homeY, homeT) * (1 / cotS))) * cotS : 1e9, o = oak > 0 ? Oak(p - oakY, oakS, oak, blowX) : 1e9, m = More(p); if (m < c && m < o) return MoreInk(p, n, s, t);
                if (o < c) { V q = (p - oakY) * (1 / oakS); bool lf = oak == 1 && Oak(q, 1, 3, blowX) > .35; return new Ink(lf ? leaf : bark, lf ? .12 + 1.15 * dif * Math.Max(0, V.Dot(n, L)) + .22 * n.y + amb * .5 : s * .8, t, lf ? 7 : 6); }
                V k = RotY(p - homeY, homeT) * (1 / cotS); if (ruin > 0) return new Ink(stone, s * .9, t, 2); int pt = CotPart(k); if (pt == 1) { bool ln = Math.Abs((k.y * 1.15) % 1.0) < .22; return new Ink(roof, s * 1.1 - (ln ? .3 : 0), t, 5); } if (pt == 0) { if (Math.Abs(k.x) < 1.2 && k.y < 4 && Math.Abs(k.z) > 3.6) return new Ink(wall, 0, t, 2); if (CotWindow(k)) return new Ink(wall, lit > .5 ? 1 : 0, t, 4); return new Ink(wall, .42 + .8 * s - .15, t, 2); } return new Ink(wall, s, t, 2);
            }
            if (castle > 0 && Keep(p) < a + .05) { V q = (p - fort) * (1 / fortS); bool sp2 = spire && n.y > .35 && n.y < .85 && q.y > 15; bool win = Math.Abs((q.y % 7) - 3.5) < .9 && Math.Abs(Sin(Math.Atan2(n.z, n.x) * 3 + 1)) > .93; return new Ink(sp2 ? roof : stone, win ? .05 : .2 + .85 * s, t, 9); }
            double m2 = More(p); if (m2 < a + .05) return MoreInk(p, n, s, t); int b = 0; double bd = 1e9; for (int i = 0; i < COT.Length; i++) { double q = (p.x - COT[i].x) * (p.x - COT[i].x) + (p.z - COT[i].z) * (p.z - COT[i].z); if (q < bd) { bd = q; b = i; } } V kk = CotQ(p, b); int cp = CotPart(kk); return cp == 1 ? new Ink(roof, s, t, 5) : new Ink(wall, CotWindow(kk) ? (Rnd(b, 5) < lit ? 1 : 0) : .5 + .5 * s, t, 2);
        }
        if (p.z < near + 20) { s += .14 * (Fbm(p.x * .12, p.z * .12, 2) - .5); if (path) { double px = home.x - 16 - (p.z + 190) * .5 + 4 * Sin(p.z * .12), w = 2 - (p.z + 190) * .03; if (Math.Abs(p.x - px) < w) { s += .5; } } }
        else { s += .10 * (Fbm(p.x * .05, p.z * .05, 2) - .5); if (sea > 0 && Giant(p.x, p.z) > 3) s -= .12; }
        s = Spot(p, s); if (hazeR >= 0 && t > haze0) { double hz = Ss(haze0, haze1, t); s = Mix(s, hazeS, hz); if (hz > .6) r = hazeR; } return new Ink(r, s, t, id);
    }
    public double CloudAt(V d, double sx, double sz, double speed, double lo, double hi) { double k = 1 / (d.y + .16); return Ss(lo, hi, Fbm(d.x * k * sx + T * speed, d.z * k * sz, 4)) * Ss(.01, .10, d.y); }
    public override Ink Ray(V o, V d, double u, double v) { double t; if (!March(o, d, out t)) return Sky(d); V p = o + d * t; if (p.y <= lake + .3 + t * .005) return Pool(p, d, t); return Lit(p, d, t, Nor(p, .06 + t * .0055)); }
    public virtual Ink Pool(V p, V d, double t) { Ink k = Water(p, d, t); if (k.r != SUN) k.r = wet; k.s = k.s * poolK; k.id = 3; return k; }
    public double poolK = 1;
}
// ================================================================ morning
public class Dawn : Vista {
    double ris; public override void Frame() { near = -1e5; tall = 1.45; castle = 0; oak = 0; cotS = 0; lit = .55; cut = 36; ris = Ease(F / 40.0); top = 96; mist = 0; double k = Ease(K); sun = new V(.36, -.10 + .15 * ris, .9).N; L = new V(.62, .30 + .1 * ris, .55).N; gr = LEAF; amb = .12; dif = .9; breath = 2 * Sin(F * .09); wet = GOLD; crest = .55; ink = .4; soft = .55; spire = false; Look(new V(196 - 14 * k, 44 + 3 * k, -300), new V(208 - 14 * k, 52, 0), 1.40); Anchor(new V(70, 47, -12)); }
    public override Ink Sky(V d) {
        double c = V.Dot(d, sun), a = Math.Acos(Math.Min(1, c)); if (a < .075) return new Ink(HAZE, 1, 1e6, 98); double az = Math.Atan2(V.Dot(d, up), V.Dot(d, rt)); double ray = Ss(-.15, .15, Sin(az * 18 + F * .035)) * Math.Exp(-a * 1.1) * Sat(F / 30.0) * Ss(.04, .2, a); double s = .30 * ris + .62 * Math.Exp(-a * 6) * ris + .42 * ray + .10 * Ss(.35, 0, d.y) * ris;
        double cl = CloudAt(d, .7, 2.2, .05, .48, .60), c2 = CloudAt(new V(d.x, d.y + .03, d.z), .7, 2.2, .05, .48, .60); if (cl > .45) { double edge = c2 < .5 ? 1 : 0; s = edge > 0 ? .95 : .12 + .35 * Math.Exp(-a * 2.5); } return new Ink(PINK, s, 1e6, 0);
    }
    
    public override double Spot(V p, double s) {
        double a = Math.Abs(p.z); s += .16 * Ss(40, 75, p.y / tall); if (p.x > 60 && p.x < 82 && p.z < 0 && F > 26) { double q = (p.x - 70) / 6.5, op = (F - 60) % 90 < 4 && F >= 60 ? .25 : Ease((F - 26) / 8.0), w = (p.y / tall - 41.5) / (4.6 * op + .01); if (q * q + w * w < 1) return Math.Abs(p.x - 71) < 1.5 ? 0 : 1.4; if (q * q * .7 + w * w * .55 < 1) return 0; } return s;
    }
    public override Ink Pool(V p, V d, double t) { V n = new V((Fbm(p.x * .11 + T * .5, p.z * .35 + T * .8, 2) - .5) * .25, 1, (Fbm(p.x * .13 - T * .6, p.z * .4 + 40, 2) - .5) * .35).N; V r = d - n * (2 * V.Dot(d, n)); if (r.y < .01) r = new V(r.x, .01, r.z).N; double q; double s = .30 + .5 * (No(p.x * .02 + T * .2, p.z * .12) - .4); if (March(p + new V(0, .6, 0), r, out q)) s = .0; double dx = Math.Abs(r.x / r.z - sun.x / sun.z); s += 1.0 * ris * Math.Exp(-dx * dx * 60) * (No(p.x * .09, p.z * .5 + T * 2) > .35 ? 1 : .2); return new Ink(s > .55 ? GOLD : NIGHT, s, t, 3); }
    public override Ink Ray(V o, V d, double u, double v) { Ink k = base.Ray(o, d, u, v); if (k.id > 0 && k.id < 90 && (.75 - v) / 1.5 * 64 < cut) { k.r = PINK; k.s = k.s * .62; } return k; }
}
// ================================================================ the four ages
public class Age0 : Vista {
    public static readonly int MOSS2 = Ramp("BGGY"), WALL = Ramp("BRYYY"), ASH = Ramp("MMOO");
    public virtual void Setup() { gr = LEAF; leaf = MOSS2; wall = WALL; cotS = 1.5; oak = 1; oakS = 1.05; L = new V(-.55, .62, -.5).N; amb = .2; dif = .75; wet = NIGHT; poolK = .55; cut = 21; lit = 0; }
    public override void Frame() { lake = -2.2; shore = -128; top = 110; mist = 0; crest = .28; ink = .45; soft = .5; split = 1; tall = 1.36; shore = -116; fort.y = 57 * tall; Setup(); double k = F / 120.0; breath = 2.5 * Sin(F * .1); Look(new V(224 + 12 * k, 33, -262 + 10 * k), new V(212 + 12 * k, 52, 0), 1.36); Settle(); Anchor(homeY + new V(0, 13, 0)); Anchor(oakY); Anchor(new V(238, Hill(238, -200), -200)); }
    public override double Spot(V p, double s) { if (p.x > 56 && p.x < 88 && p.z < 0 && p.y > 30 * tall && p.z < -8 && p.z > -30) { double a = Math.Abs(p.z), e = p.x - 71.5; if (Math.Abs(e) < 1.5) return 0; } return s; }
    public override Ink Sky(V d) { double cl = CloudAt(d, 1.5, 2.6, .06, .50, .58), lo = CloudAt(new V(d.x, d.y + .035, d.z), 1.5, 2.6, .06, .50, .58); return new Ink(AQUA, 1, 1e6, 0) { r = PALE, s = cl > .5 ? (lo > .5 || d.y > .45 ? 1 : .55) : .42 * Ss(.16, .0, d.y) }; }
}
public class Age1 : Age0 {
    public override void Setup() { gr = LEAF; leaf = MOSS2; wall = WALL; cotS = 1.5; oak = 1; oakS = 1.05; castle = 1; L = new V(.72, .40, -.45).N; sun = new V(.34, .30, .9).N; amb = .2; dif = .8; cut = 21; wet = GOLD; stone = GOLD; lit = 1; } 
    public override double Spot(V p, double s) { s = base.Spot(p, s); for (int i = 0; i < 3; i++) { double x = 210 + i * 34, y = 30 + 10 * (i % 2), dx = (p.x - x) / 5.5, dy = (p.y - y) / 7; if (p.z < 0 && p.z > -62 && dx * dx + Math.Max(0, dy) * dy < 1 && dy > -.8) return 0; if (p.z < -20 && p.z > -75 && Math.Abs(p.x - x + (p.y - y) * .2) < 7 && p.y < y - 5) s += .45; } return s; }
    public override Ink Sky(V d) { double a = Math.Acos(Math.Min(1, V.Dot(d, sun))); if (a < .10) return new Ink(HAZE, 1, 1e6, 98); double cl = CloudAt(d, .6, 2.4, .05, .50, .60), lo = CloudAt(new V(d.x, d.y + .035, d.z), .6, 2.4, .05, .50, .60); double s = .50 + .22 * Math.Exp(-a * 5) + .1 * Ss(.2, 0, d.y); if (cl > .5) s = lo > .5 ? .08 : .9; return new Ink(PINK, s, 1e6, 0); }
}
public class Age2 : Age0 {
    public override void Setup() { gr = ASH; leaf = COAL; bark = Ramp0; oak = 2; oakS = 1.3; ruin = 1; cotS = 1.5; castle = 0; split = 0; L = new V(-.6, .5, -.55).N; amb = .30; dif = .95; wet = SEA; stone = PINK; lit = 0; wall = COAL; roof = COAL; crest = .7; lid = 1; }
    static readonly int Ramp0 = Ramp("M"); double op { get { int f = F; return Ease((f - 22) / 6.0) * (f % 60 >= 50 && f % 60 < 53 ? 0 : 1); } }
    
    public override void Frame() { base.Frame(); if (F % 44 < 12) { ro = ro + up * (F % 2 * 1.2); } }
    public override Ink Lit(V p, V d, double t, V n) { Ink k = base.Lit(p, d, t, n); if (k.id == 1 && p.x > 52 && p.x < 92 && p.z < 0 && p.y > 24 * tall) { double q = (p.x - 70) / 12, w = (p.y / tall - 40) / (7.5 * op + .6), e = q * q + w * w; if (e < 1) { double pu = Math.Abs(p.x - 70 - 3 * Sin(F * .12)); return op < .1 ? new Ink(COAL, 0, t, 1) : new Ink(pu < 2.6 ? COAL : BRIGHT, pu < 2.6 ? 0 : 1, t, 1); } if (e < 1.7) { k.s = 0; } } return k; }
    public override Ink Sky(V d) { double k = 1 / (d.y + .2), a = Fbm(d.x * k * .5 + T * .12, d.z * k * 1.6, 4), b = Fbm(d.x * k * 1.1 + T * .22 + 9, d.z * k * 3.1, 3); double s = .15 + 1.25 * (a * .65 + b * .35 - .25); s = .5 + 1.5 * (s - .42); return new Ink(SEA, s, 1e6, 0); }
    public override Ink Pool(V p, V d, double t) { double w = No(p.x * .05 + T, p.z * .5); return new Ink(AQUA, .55 + (w > .6 ? .5 : 0) - .5 * Ss(-175, -130, p.z), t, 3); }
}
public class Age3 : Age0 {
    public override void Setup() { gr = Ramp3; leaf = COAL; oak = 0; ruin = 1; cotS = 1.5; Giantness = 0; sea = .8; split = 0; L = new V(.7, .38, .25).N; sun = new V(.33, .20, .9).N; amb = .30; dif = .7; stone = PINK; wall = COAL; roof = COAL; crest = .2; ink = .4; } public static readonly int Ramp3 = Ramp("MOOW");
    V hand = new V(226, -2, -56); static readonly double[] FX = { -10, -3.5, 3.5, 10 };
    public override double Wood(double x, double z) { return 0; }
    public override double More(V p) { V q = (p - hand) * (1 / 1.25); double b = (q - P(0, 20, 0)).Len; if (b > 50) return (b - 42) * 1.25; double d = Limb(q, P(0, -14, 0), P(1, 20, 0), 9, 7.5); d = Smin(d, Box(q, P(1, 27, 0), P(10, 8, 4), 3.5), 5); for (int i = 0; i < 4; i++) d = Smin(d, Math.Min(Limb(q, P(1 + FX[i] * .8, 33, 0), P(1 + FX[i] * 1.15, 44 - Math.Abs(i - 1.4) * 2, -1), 3, 2.6), Limb(q, P(1 + FX[i] * 1.15, 44 - Math.Abs(i - 1.4) * 2, -1), P(1 + FX[i] * 1.2, 53 - Math.Abs(i - 1.4) * 3, -6), 2.6, 2)), 1.2); d = Smin(d, Math.Min(Limb(q, P(-7, 23, 0), P(-17, 31, -2), 3.4, 2.8), Limb(q, P(-17, 31, -2), P(-19, 39, -5), 2.8, 2.1)), 2); return d * 1.25; }
    public override Ink MoreInk(V p, V n, double s, double t) { return new Ink(PINK, .1 + .95 * Math.Max(0, V.Dot(n, new V(.6, .55, -.55).N)), t, 8); }
    public override Ink Sky(V d) { double a = Math.Acos(Math.Min(1, V.Dot(d, sun))); if (a < .085) return new Ink(ROSE, 0, 1e6, 98); double cl = CloudAt(d, .5, 2.6, .04, .50, .58); double s = .5 * Ss(.02, .30, d.y) ; if (cl > .5) s = s > .25 ? 1 : .55; return new Ink(Rs, s, 1e6, 0); } static readonly int Rs = Ramp("WWC");
    public override Ink Pool(V p, V d, double t) { double w = No(p.x * .03 / (1 + t * .001) + T * .6, p.z * 24 / (40 + t * .5)); double gl = Math.Abs(p.x - ro.x - (p.z - ro.z) * sun.x / sun.z) / (12 + t * .05); double s = w > .72 ? .8 : .0; if (gl < 1 && No(p.x * .1, p.z * 30 / (40 + t * .5) + T * 2) > .4) return new Ink(HAZE, 0, t, 3); return new Ink(PALE, s, t, 3); }
}
