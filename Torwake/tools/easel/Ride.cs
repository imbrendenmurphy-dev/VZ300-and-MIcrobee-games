// The bird's own flights, from one lookout to another: the same land as in Flight.cs, with the lookouts standing on it, and the bird itself before us, Wren on its back.  tools/scenes8.py leads the camera (build/ink/way_ride_AGE.bin) and the bird (build/ink/bird_ride_AGE.bin: for each picture where on the screen, how far off, its turn, pitch and bank, how its wings stand).
using System; using System.IO;
public static class Wing {
    static float[] b; static readonly object key = new object();
    public static void Load(string name) { lock (key) if (b == null) { byte[] q = File.ReadAllBytes("build/ink/bird_" + name + ".bin"); float[] o = new float[q.Length / 4]; Buffer.BlockCopy(q, 0, o, 0, q.Length); b = o; } }
    public static bool pale;      // in the two later colours it is cyan and orange, as in the game
    static int In1(int r) { return !pale ? r : r == PLUME ? PL2 : r == MARK ? MK3 : r == HAIR || r == BEAK ? MK2 : r; } static readonly int PL2 = Scene.Ramp("MCCC"), MK2 = Scene.Ramp("MOO"), MK3 = Scene.Ramp("MCC");
    static readonly int PLUME = Scene.Ramp("RYYY"), HAIR = Scene.Ramp("BRR"), COAT = Scene.Ramp("BBG"), BEAK = Scene.Ramp("BRR"), MARK = Scene.Ramp("BRR");
    // the bird, x to its right, y up, z ahead
    static double Body(V p, double fl) { double d = Scene.Egg(p, new V(0, 0, 0), new V(8, 7, 20)); d = Scene.Smin(d, Scene.Limb(p, new V(0, 2, 15), new V(0, 6, 25), 5, 4.6), 4); V t = new V(Math.Abs(p.x), p.y, p.z); d = Math.Min(d, Scene.Box(Scene.RotY(t - new V(3, 0, -24), -.28), new V(0, 0, 0), new V(5, 1.1, 10), 1)); return d; }
    static double Wings(V p, double fl, out double span) { V q = new V(Math.Abs(p.x) - 5, p.y - 3, p.z - 4); double a = fl * .62, c = fl * .95 - .18; V i = Scene.RotZ(q, -a); double d = Scene.Box(i, new V(12, 0, 0), new V(13, 1.5, 9.5), 1.4); V e = new V(24 * Math.Cos(a), 24 * Math.Sin(a), 0), o = Scene.RotY(Scene.RotZ(q - e, -c), -.34); double w = Scene.Box(o, new V(13, 0, -1), new V(14, 1.2, 8 - .22 * Math.Max(0, Math.Min(26, o.x))), 1); span = d < w ? i.x : 24 + o.x; return Math.Min(d, w); }
    static double Rider(V p, out int part) { double b = Scene.Limb(p, new V(0, 7, -1), new V(0, 15, -2), 4.6, 3.6), h = Scene.Ball(p, new V(0, 20.5, -1), 4.6); V t = new V(Math.Abs(p.x), p.y, p.z); b = Math.Min(b, Scene.Limb(t, new V(4, 14, -1), new V(3, 8, 8), 1.7, 1.5)); part = h < b ? 4 : 3; return Math.Min(b, h); }
    static double All(V p, double fl, out int part, out double span) { int r; double b = Body(p, fl), w = Wings(p, fl, out span), m = Rider(p, out r); part = 1; if (w < b) { b = w; part = 2; } if (m < b) { b = m; part = r; } if (part == 1 && p.z > 27.5) part = 5; return b; }
    // does this ray of the camera (in its own axes) meet it?
    public static bool Hit(int f, double u, double v, out Ink ink) {
        ink = new Ink(); int k = f * 8; double dist = b[k + 2]; if (dist <= 0) return false; V d = new V(128 * u, -((.75 - v) * 128 - 90), 230).N, c = new V(b[k] * dist / 230, b[k + 1] * dist / 230, dist); double m = V.Dot(c, d); if ((c - d * m).Len > 62) return false;
        double yaw = b[k + 3], pit = b[k + 4], bank = b[k + 5], fl = b[k + 6], t = Math.Max(1, m - 64), sp; int part; V l = In(new V(-.45, .75, -.35).N, yaw, pit, bank);
        for (int i = 0; i < 60 && t < m + 64; i++) { V p = In(d * t - c, yaw, pit, bank); double s = All(p, fl, out part, out sp); if (s < .25) { double e = .4, x; int z; V n = new V(All(p + new V(e, 0, 0), fl, out z, out x) - s, All(p + new V(0, e, 0), fl, out z, out x) - s, All(p + new V(0, 0, e), fl, out z, out x) - s).N; double q = .32 + .75 * Math.Max(0, V.Dot(n, l)); int r = PLUME; V w_ = new V(Math.Abs(p.x), p.y, p.z); if (part == 2) { bool back_ = p.z < (sp < 24 ? -1.5 : .5 - .12 * sp); r = back_ || sp > 41 ? MARK : PLUME; if (back_) q = Math.Floor(sp / 5) % 2 == 0 ? 1 : .35; } if (part == 1 && p.z < -25) { r = MARK; q = Math.Floor(w_.x / 2.6) % 2 == 0 ? .9 : .4; } if (part == 1 && p.z < 12 && p.z > -22 && w_.x < 2.2 && p.y > 0) { r = MARK; q = .8; } if (part == 3) r = COAT; if (part == 4) { r = HAIR; q += .2; } if (part == 5) { r = BEAK; q = 1; } ink = new Ink(In1(r), q, 20 + .1 * t, part == 1 || part == 2 || part == 5 ? 5 : 9); return true; } t += s * .8; }
        return false;
    }
    // from the camera's axes (x right, y up, z ahead) to the bird's
    static V In(V p, double yaw, double pit, double bank) { double c = Math.Cos(pit), s = Math.Sin(pit); V q = new V(p.x, p.y * c - p.z * s, p.y * s + p.z * c); c = Math.Cos(yaw); s = Math.Sin(yaw); q = new V(q.x * c - q.z * s, q.y, q.x * s + q.z * c); return Scene.RotZ(q, bank); }
}
public static class Lookout {       // tools/paint.py: TOWERS
    static readonly int[] P = { 420, 590, 900, 108, 660, 620, 1930, 640 }; static double[] z; const double K = 1.25;
    public static void Stand(Func<double, double, double> h) { lock (P) if (z == null) { double[] q = new double[4]; for (int i = 0; i < 4; i++) q[i] = h(P[2 * i] * 2, -(P[2 * i + 1] - 6) * 3); z = q; } }
    static double One(V q, bool ruin) { double r = 13.5 - .03 * q.y; double d = Scene.Box(q, new V(0, 40, 0), new V(r, 42, r), .6); if (ruin) { d = Math.Max(d, q.y - 58 - 9 * Math.Sin(q.x * .33 + 1) - 7 * Math.Sin(q.z * .41)); return Math.Max(d, -Scene.Box(q, new V(0, 70, 0), new V(9, 40, 9))); }
        d = Math.Min(d, Scene.Box(q, new V(0, 84, 0), new V(17, 4, 17), .5)); double a = Math.Abs(q.x), c = Math.Abs(q.z), m = Scene.Box(new V(a, q.y, c), new V(14, 92, 14), new V(3.2, 5, 3.2)); m = Math.Min(m, Scene.Box(new V(a, q.y, c), new V(0, 92, 15), new V(3, 5, 2))); m = Math.Min(m, Scene.Box(new V(a, q.y, c), new V(15, 92, 0), new V(2, 5, 3))); return Math.Min(d, m); }
    public static double D(V p, double amp, double stand, bool ruin) { double m = 1e9; for (int i = 0; i < 4; i++) { double dx = p.x - P[2 * i] * 2, dy = p.y + (P[2 * i + 1] - 6) * 3, g = Math.Sqrt(dx * dx + dy * dy) - 45; if (g > 25) { m = Math.Min(m, g); continue; } m = Math.Min(m, One(new V(dx / K, (p.z - z[i] * amp) / (K * stand), dy / K), ruin) * K * Math.Min(1, stand) * .9); } return m; }
    public static Ink Ink(V p, V n, double t, double amp, double stand, V sun, int walls) { int b = 0; double bd = 1e18; for (int i = 0; i < 4; i++) { double dx = p.x - P[2 * i] * 2, dy = p.y + (P[2 * i + 1] - 6) * 3, q = dx * dx + dy * dy; if (q < bd) { bd = q; b = i; } }
        double x = (p.x - P[2 * b] * 2) / K, y = (p.y + (P[2 * b + 1] - 6) * 3) / K, h = (p.z - z[b] * amp) / (K * stand); double l = .22 + .85 * Math.Max(0, V.Dot(n, sun)); bool door = h < 17 && Math.Abs(x) < 5 && y < 0, slit = Math.Abs(h - 52) < 6 && (Math.Abs(x) < 2 || Math.Abs(y) < 2); double row = Math.Floor(h / 7); if (t < 700 && h < 78 && (h / 7 - row < .16 || Math.Abs(((x + y) / 9 + row * .5) % 1) < .12)) l -= .22; return new Ink(walls, door || slit ? 0 : l, t, 9); }
}
public class RideGreen : FlyGreen {
    public RideGreen() { Wing.Load(Name); Lookout.Stand((x, y) => H1(x, y)); } public override string Name { get { return "ride_green"; } }
    public override double Thing(V p) { return Math.Min(base.Thing(p), Lookout.D(p, amp, stand, false)); } public override Ink ThingInk(V p, V n, double t) { return Lookout.D(p, amp, stand, false) < base.Thing(p) ? Lookout.Ink(p, n, t, amp, stand, sunL, WALLS) : base.ThingInk(p, n, t); }
    public override Ink Ray(V o, V d, double u, double v) { Ink i; return Wing.Hit(F, u, v, out i) ? i : base.Ray(o, d, u, v); }
}
public class RideCrown : FlyCrown {
    public RideCrown() { Wing.Load(Name); Lookout.Stand((x, y) => H1(x, y)); } public override string Name { get { return "ride_crown"; } }
    public override double Thing(V p) { return Math.Min(base.Thing(p), Lookout.D(p, amp, stand, false)); } public override Ink ThingInk(V p, V n, double t) { return Lookout.D(p, amp, stand, false) < base.Thing(p) ? Lookout.Ink(p, n, t, amp, stand, sunL, WALLS) : base.ThingInk(p, n, t); }
    public override Ink Ray(V o, V d, double u, double v) { Ink i; return Wing.Hit(F, u, v, out i) ? i : base.Ray(o, d, u, v); }
}
public class RideGrey : FlyGrey {
    public RideGrey() { Wing.pale = true; Wing.Load(Name); Lookout.Stand((x, y) => H1(x, y)); } public override string Name { get { return "ride_grey"; } }
    public override Ink Land(double[] k, double lum, double s, double t, V p, bool wet) { Ink i = base.Land(k, lum, s, t, p, wet); if (!wet) i.s = .5 + (i.s - .5) * 1.15 - .30 * Ss(88, 60, tilt); return i; }
    public override double Thing(V p) { return Lookout.D(p, amp, stand, true); } public override Ink ThingInk(V p, V n, double t) { return Lookout.Ink(p, n, t, amp, stand, sunL, PLUM); }
    public override Ink Ray(V o, V d, double u, double v) { Ink i; return Wing.Hit(F, u, v, out i) ? i : base.Ray(o, d, u, v); }
}
public class RideGone : FlyGone {
    public RideGone() { Wing.pale = true; Wing.Load(Name); Lookout.Stand((x, y) => H1(x, y)); } public override string Name { get { return "ride_gone"; } }
    public override Ink Land(double[] k, double lum, double s, double t, V p, bool wet) { Ink i = base.Land(k, lum, s, t, p, wet); if (!wet) i.s = .5 + (i.s - .5) * 1.15 - .30 * Ss(88, 60, tilt); return i; }
    public override double Thing(V p) { return Lookout.D(p, amp, stand, true); } public override Ink ThingInk(V p, V n, double t) { return Lookout.Ink(p, n, t, amp, stand, sunL, PLUM); }
    public override Ink Ray(V o, V d, double u, double v) { Ink i; return Wing.Hit(F, u, v, out i) ? i : base.Ray(o, d, u, v); }
}
