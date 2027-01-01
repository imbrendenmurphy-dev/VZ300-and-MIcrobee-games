// What several shots share: a world of hills and things that is walked along each ray, and the sleeper as a land.  Object 0 is the sky.
using System;
public abstract class World : Scene {
    public double far = 1600, top = 95, hk = .55, eps = .0016, first = .5; public int steps = 150; public V L = new V(.6, .5, .4).N;
    public virtual double Hill(double x, double z) { return -1e9; }
    public virtual double D(V p) { return 1e9; }
    public double Field(V p) { double a = D(p), h = Hill(p.x, p.z); return h < -1e8 ? a : Math.Min(a, (p.y - h) * hk); }
    public bool March(V o, V d, out double t) {
        t = first; for (int i = 0; i < steps; i++) { V p = o + d * t; if (d.y >= 0 && p.y > top || t > far) return false; double s = Field(p); if (s < eps * t + .004) return true; t += Math.Max(s, .003 * t); } return t < far && d.y < 0;
    }
    public V Nor(V p, double e) { double a = Field(p); return new V(Field(new V(p.x + e, p.y, p.z)) - a, Field(new V(p.x, p.y + e, p.z)) - a, Field(new V(p.x, p.y, p.z + e)) - a).N; }
    public double Shade(V p, V l, double k, double max, int n = 26) { double s = 1, t = max * .012 + .02; for (int i = 0; i < n; i++) { V q = p + l * t; if (q.y > top) break; double h = Field(q); if (h < .001) return 0; s = Math.Min(s, k * h / t); t += Math.Max(h, max * .012); if (t > max) break; } return Sat(s); }
    public double Ao(V p, V n, double e) { double o = 0, w = 1; for (int i = 1; i < 5; i++) { double h = Field(p + n * (e * i)); o += (e * i - h) * w; w *= .6; } return Sat(1 - o / e * .55); }
    // a puff of mist or light in the way: how much of it the ray goes through
    public static double Puff(V o, V d, double t, V c, double r) { V q = c - o; double b = V.Dot(q, d); if (b < 0) return 0; if (b > t) b = t; double k = (o + d * b - c).Len / r; return k >= 1 ? 0 : (1 - k * k) * (1 - k * k); }
}
public abstract class Sleeper : World {
    // ---------------------------------------------------------------- the sleeper from the side: how high at x.  Its head is at 0, its toes at 514
    static readonly double[] LX = { -60, -30, -12, 0, 10, 22, 34, 46, 56, 62, 67, 72, 78, 84, 89, 94, 98, 101, 103, 107, 111, 115, 119, 121.5, 124, 129, 133, 137, 142, 149, 157, 164, 170, 180, 194, 212, 236, 262, 290, 318, 344, 368, 392, 412, 428, 446, 470, 488, 497, 505, 514, 530, 600 };
    static readonly double[] LY = { 4, 8, 16, 30, 41, 48, 51, 50, 46, 42, 39, 40, 47, 56, 61, 63, 61.5, 56, 47, 43, 44, 48, 47, 42, 45, 46, 41, 36, 38, 45, 46, 38, 26, 17, 19, 40, 58, 60, 50, 44, 46, 34, 30, 42, 44, 30, 18, 26, 38, 36, 14, 4, 0 };
    static readonly double[] TAB = Tab(LX, LY), SKULL = Tab(new double[] { -60, -30, -12, 0, 10, 22, 34, 46, 60, 76, 92, 106, 120, 133, 142, 150, 157, 164, 170, 180, 194, 600 }, new double[] { 2, 6, 15, 29, 40, 47, 50, 48, 44, 42, 41, 40, 39, 37, 37, 40, 40, 34, 24, 15, 10, 0 });
    static double[] Tab(double[] X, double[] Y) { int n = X.Length; double[] D = new double[n]; for (int i = 0; i < n; i++) { int a = Math.Max(0, i - 1), b = Math.Min(n - 1, i + 1); D[i] = (Y[b] - Y[a]) / (X[b] - X[a]); } double[] t = new double[1400]; int k = 0; for (int i = 0; i < 1400; i++) { double x = -80 + i * .5; while (k < n - 2 && x >= X[k + 1]) k++; double h = X[k + 1] - X[k], u = Sat((x - X[k]) / h), d0 = D[k] * h, d1 = D[k + 1] * h; t[i] = Y[k] + u * (d0 + u * (3 * (Y[k + 1] - Y[k]) - 2 * d0 - d1 + u * (2 * (Y[k] - Y[k + 1]) + d0 + d1))); } return t; }
    static double At(double[] t, double x) { double q = (x + 80) * 2; if (q < 0) return t[0]; int i = (int)q; if (i >= 1399) return t[1399]; return t[i] + (t[i + 1] - t[i]) * (q - i); }
    public double tall = 1, breath = 0, wake = 0, lid = 0;            // lid: 0 shut, 1 open
    public static double Body(double x) { return At(TAB, x); }
    static double Wide(double x) { return x < 150 ? 40 - 8 * Ss(20, -40, x) - 7 * Ss(118, 150, x) : x < 212 ? 33 + 29 * Ss(165, 212, x) : x < 330 ? 62 : 62 - 22 * Ss(330, 480, x); }
    /// the giant under its grass, seen from anywhere: h over the plain
    public double Giant(double x, double z) {
        if (x < -75 || x > 590 || z > 92 || z < -92) return 0; double w = Wide(x), q = z / w, c = 1 - q * q, a = Math.Abs(z); double f = c <= 0 ? 0 : Math.Pow(c, .55);
        if (x < 192) {                                      // a head: the skull, and down its middle what stands out of it
            double s = At(SKULL, x), d = At(TAB, x) - s, r = x > 76 && x < 106 ? 4.5 + 7 * Ss(80, 99, x) : x > 105 && x < 135 ? 15 : 24, h = s * f + d * Math.Exp(-z * z / (r * r)) * (f > 0 ? 1 : 0);
            if (x > 42 && x < 96) { double ex = x - 68, ez = a - 17, e = ex * ex / 90 + ez * ez / 130; h += -7.5 * Math.Exp(-e * .8) + (4.2 + 1.2 * lid) * Math.Exp(-e * 2.6); double b = (x - 56 - a * .06) / 5; h += 4.5 * Math.Exp(-b * b) * Ss(3, 9, a) * Ss(33, 26, a); }
            double ck = (x - 96) / 20, cz = (a - 24) / 10; h += 3.2 * Math.Exp(-ck * ck - cz * cz); double er = (x - 74) / 9, eq = (a - 39) / 4; h += 9 * Math.Exp(-er * er - eq * eq); return h * tall;
        }
        double y = At(TAB, x) + breath * Math.Max(0, 1 - Math.Pow((x - 250) / 70, 2)); double g = y * f; if (x > 300) { double leg = Ss(300, 360, x); g *= 1 - leg * .45 * Math.Exp(-z * z / 60); } return g * tall;
    }
    public static double Roll(double x, double z) { return 9 * (No(x * .011 + 3, z * .013) - .5) + 4 * (No(x * .03, z * .034 + 9) - .5); }
    // firs: cones in a grid of places.  -> how high the tree is here, 0 none; k: how bright its tip is
    public static double Fir(double x, double z, double cell, double hi, double dens, int seed) { int i = (int)Math.Floor(x / cell), j = (int)Math.Floor(z / cell); double r = Rnd(i, j, seed); if (r > dens) return 0; double cx = (i + .35 + .3 * Rnd(i, j, seed + 1)) * cell, cz = (j + .35 + .3 * Rnd(i, j, seed + 2)) * cell, e = (x - cx) * (x - cx) + (z - cz) * (z - cz), R = cell * .36; if (e > R * R) return 0; double h = hi * (.65 + .5 * Rnd(i, j, seed + 3)); return h * (1 - Math.Sqrt(e) / R); }
    // a cottage: 0 walls 1 roof 2 chimney; q: its own frame, 10 wide, 8 deep
    public static double Cot(V q) { double b = q.Len; if (b > 20) return b - 14; double w = Box(q, P(0, 3, 0), P(6, 3.4, 4)); double r = Math.Max(Math.Abs(q.z) * .66 + (q.y - 10.6) * .75, Math.Abs(q.x) - 7); r = Math.Max(r, 5.6 - q.y); double c = Box(q, P(3.5, 9, 1.2), P(1, 3.4, 1)); return Math.Min(Math.Min(w, r), c); }
    public static int CotPart(V q) { double w = Box(q, P(0, 3, 0), P(6, 3.4, 4)), r = Math.Max(Math.Max(Math.Abs(q.z) * .66 + (q.y - 10.6) * .75, Math.Abs(q.x) - 7), 5.6 - q.y), c = Box(q, P(3.5, 9, 1.2), P(1, 3.4, 1)); return w < r && w < c ? 0 : r < c ? 1 : 2; }
    public static bool CotWindow(V q) { return q.y > 2.2 && q.y < 4.9 && (Math.Abs(Math.Abs(q.x) - 3.6) < 1.1 && Math.Abs(q.z) > 3.7 || Math.Abs(q.z) < 1.1 && Math.Abs(q.x) > 5.7); }
}
