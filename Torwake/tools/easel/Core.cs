// The easel: sculpts a scene, lights it, and paints it in the 6847's colours, 128 x 64 dots.  A scene says for a ray which ramp of colours it meets and how bright; ramps are the painter's, not the camera's.
//   easel.exe SHOT COUNT OUT [first step last]      each picture: 8192 colours, 64 colour sets, 8 anchors of 3 floats
using System; using System.Collections.Generic; using System.IO; using System.Threading.Tasks; using System.Reflection;
public struct V {
    public double x, y, z; public V(double a, double b, double c) { x = a; y = b; z = c; }
    public static V operator +(V a, V b) { return new V(a.x + b.x, a.y + b.y, a.z + b.z); }
    public static V operator -(V a, V b) { return new V(a.x - b.x, a.y - b.y, a.z - b.z); }
    public static V operator *(V a, double k) { return new V(a.x * k, a.y * k, a.z * k); }
    public double Len { get { return Math.Sqrt(x * x + y * y + z * z); } }
    public V N { get { double l = Len; return l < 1e-12 ? new V(0, 1, 0) : this * (1 / l); } }
    public static double Dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
    public static V Cross(V a, V b) { return new V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
    public static V Lerp(V a, V b, double t) { return a + (b - a) * t; }
}
public struct Ink { public int r; public double s, d; public int id; public Ink(int ramp, double tone, double depth, int obj) { r = ramp; s = tone; d = depth; id = obj; } }
public abstract class Scene {
    public int F, N; public double T, K; public V ro, fw, rt, up; public double zoom = 1.6; public float[] anchor = new float[24]; protected int nan = 0;
    // ---- what a scene has to say
    public abstract void Frame();
    public abstract Ink Ray(V o, V d, double u, double v);
    public virtual void After(byte[] I, double[] depth, byte[] css, int[] sky) { }
    public virtual bool Tidy(int id) { return id > 0 && id != 3 && id < 90; }      // a dot alone among others is no drawing
    public virtual bool Inked(int id) { return false; }
    public int cut = -1;                    // or: this many rows of set 1, and then set 0
    public int split = 1;                   // how often the colour set may change on the way down
    public double soft = .85, crest = 0, ink = 0;        // crest: light on an edge that stands against something farther; ink: shade on what lies just behind it
    // ---- camera: u -1..1 across, v up; the picture is 256 x 192 units
    public void Look(V from, V at, double z, double roll = 0) { ro = from; fw = (at - from).N; rt = V.Cross(new V(0, 1, 0), fw).N; up = V.Cross(fw, rt); if (roll != 0) { double c = Math.Cos(roll), s = Math.Sin(roll); V r = rt * c + up * s; up = up * c - rt * s; rt = r; } zoom = z; }
    public V Dir(double u, double v) { return (fw * zoom + rt * u + up * v).N; }
    public bool Proj(V p, out double px, out double py, out double dist) { V q = p - ro; double z = V.Dot(q, fw); dist = q.Len; if (z < 1e-3) { px = py = -999; return false; } double u = V.Dot(q, rt) / z * zoom, v = V.Dot(q, up) / z * zoom; px = (u + 1) * 64; py = (.75 - v) / 1.5 * 64; return true; }
    public void Anchor(V p) { double x, y, d; Proj(p, out x, out y, out d); anchor[nan++] = (float)x; anchor[nan++] = (float)y; anchor[nan++] = (float)d; }
    public void Reset() { nan = 0; Array.Clear(anchor, 0, 24); }
    // ---- numbers
    public static double Sat(double x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
    public static double Mix(double a, double b, double t) { return a + (b - a) * t; }
    public static double Ss(double a, double b, double x) { double t = Sat((x - a) / (b - a)); return t * t * (3 - 2 * t); }
    public static double Ease(double t) { t = Sat(t); return t * t * (3 - 2 * t); }
    public static double Smin(double a, double b, double k) { double h = Math.Max(k - Math.Abs(a - b), 0) / k; return Math.Min(a, b) - h * h * k * .25; }
    public static double Smax(double a, double b, double k) { return -Smin(-a, -b, k); }
    public static double Sin(double x) { return Math.Sin(x); }
    public static double Cos(double x) { return Math.Cos(x); }
    static uint H(int x, int y, int z) { uint h = (uint)(x * 374761393 + y * 668265263 + z * 1274126177); h = (h ^ (h >> 13)) * 1274126177; h ^= h >> 16; h *= 2246822519; return h ^ (h >> 13); }
    public static double Rnd(int x, int y = 0, int z = 0) { return H(x, y, z) / 4294967296.0; }
    public static double No(double x, double y) { int i = (int)Math.Floor(x), j = (int)Math.Floor(y); double f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); double a = Rnd(i, j), b = Rnd(i + 1, j), c = Rnd(i, j + 1), d = Rnd(i + 1, j + 1); return a + (b - a) * f + (c - a) * g + (a - b - c + d) * f * g; }
    public static double No(double x, double y, double z) { int k = (int)Math.Floor(z); double f = z - k; f = f * f * (3 - 2 * f); return Mix(No3(x, y, k), No3(x, y, k + 1), f); }
    static double No3(double x, double y, int k) { int i = (int)Math.Floor(x), j = (int)Math.Floor(y); double f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); double a = Rnd(i, j, k), b = Rnd(i + 1, j, k), c = Rnd(i, j + 1, k), d = Rnd(i + 1, j + 1, k); return a + (b - a) * f + (c - a) * g + (a - b - c + d) * f * g; }
    public static double Fbm(double x, double y, int o = 4) { double s = 0, a = .5, t = 0; for (int i = 0; i < o; i++) { s += a * No(x + i * 17.3, y - i * 9.1); t += a; a *= .5; double q = x * 1.6 + y * 1.2; y = y * 1.6 - x * 1.2; x = q; } return s / t; }
    public static double Fbm(V p, int o = 3) { double s = 0, a = .5, t = 0; for (int i = 0; i < o; i++) { s += a * No(p.x, p.y, p.z); t += a; a *= .5; p = new V(p.y * 2.03 + 3.1, p.z * 2.01 + 1.7, p.x * 2.02 - 5.3); } return s / t; }
    // ---- shapes
    public static V P(double x, double y, double z) { return new V(x, y, z); }
    public static V RotY(V p, double a) { double c = Math.Cos(a), s = Math.Sin(a); return new V(p.x * c + p.z * s, p.y, p.z * c - p.x * s); }
    public static V RotX(V p, double a) { double c = Math.Cos(a), s = Math.Sin(a); return new V(p.x, p.y * c - p.z * s, p.z * c + p.y * s); }
    public static V RotZ(V p, double a) { double c = Math.Cos(a), s = Math.Sin(a); return new V(p.x * c - p.y * s, p.y * c + p.x * s, p.z); }
    public static double Ball(V p, V c, double r) { return (p - c).Len - r; }
    public static double Egg(V p, V c, V r) { V q = p - c; double a = Math.Sqrt(q.x * q.x / (r.x * r.x) + q.y * q.y / (r.y * r.y) + q.z * q.z / (r.z * r.z)), b = Math.Sqrt(q.x * q.x / (r.x * r.x * r.x * r.x) + q.y * q.y / (r.y * r.y * r.y * r.y) + q.z * q.z / (r.z * r.z * r.z * r.z)); return b < 1e-9 ? -Math.Min(r.x, Math.Min(r.y, r.z)) : a * (a - 1) / b; }
    public static double Limb(V p, V a, V b, double r0, double r1) { V q = p - a, e = b - a; double t = Sat(V.Dot(q, e) / V.Dot(e, e)); return (q - e * t).Len - Mix(r0, r1, t); }
    public static double Box(V p, V c, V b, double r = 0) { double x = Math.Abs(p.x - c.x) - b.x + r, y = Math.Abs(p.y - c.y) - b.y + r, z = Math.Abs(p.z - c.z) - b.z + r; double ox = Math.Max(x, 0), oy = Math.Max(y, 0), oz = Math.Max(z, 0); return Math.Sqrt(ox * ox + oy * oy + oz * oz) + Math.Min(Math.Max(x, Math.Max(y, z)), 0) - r; }
    public static double Ring(V p, V c, double R, double r) { V q = p - c; double a = Math.Sqrt(q.x * q.x + q.z * q.z) - R; return Math.Sqrt(a * a + q.y * q.y) - r; }
    public static double Tube(V p, V c, double r, double h) { V q = p - c; double a = Math.Sqrt(q.x * q.x + q.z * q.z) - r, b = Math.Abs(q.y) - h; return Math.Min(Math.Max(a, b), 0) + Math.Sqrt(Math.Max(a, 0) * Math.Max(a, 0) + Math.Max(b, 0) * Math.Max(b, 0)); }
    // ---- ramps
    public static List<int[]> Ramps = new List<int[]>(); public static List<int> Sets = new List<int>();
    public static int Ramp(string s) { int set = "WCMO".IndexOf(s[0]) >= 0 ? 1 : 0; int[] r = new int[s.Length]; for (int i = 0; i < r.Length; i++) r[i] = (set == 1 ? "WCMO" : "GYBR").IndexOf(s[i]); Ramps.Add(r); Sets.Add(set); return Ramps.Count - 1; }
    public static readonly int NIGHT = Ramp("BGY"), FIRE = Ramp("BRY"), LEAF = Ramp("BGGY"), GOLD = Ramp("BRYY"), DUSK = Ramp("BBR"), SUNNY = Ramp("GGY"), MOSS = Ramp("BGGR"), DEEP = Ramp("BBBG"), PINK = Ramp("MOW"), SEA = Ramp("MCW"), PALE = Ramp("CWW"), SAND = Ramp("MOOW"), ROSE = Ramp("OOW"), SKY1 = Ramp("CCW"), HAZE = Ramp("OW"), PLUM = Ramp("MMO"), RUST = Ramp("RRY"), BLOOD = Ramp("BRR"), INKY = Ramp("BY"), EMBER = Ramp("RY"), SHORE = Ramp("GY"), DARK = Ramp("B"), WHITE = Ramp("W"), SUN = Ramp("Y"), TWI = Ramp("BRG"), AQUA = Ramp("MC"), COAL = Ramp("MO"), BRIGHT = Ramp("MWW");
    static readonly int[] Bay = { 0, 32, 8, 40, 2, 34, 10, 42, 48, 16, 56, 24, 50, 18, 58, 26, 12, 44, 4, 36, 14, 46, 6, 38, 60, 28, 52, 20, 62, 30, 54, 22, 3, 35, 11, 43, 1, 33, 9, 41, 51, 19, 59, 27, 49, 17, 57, 25, 15, 47, 7, 39, 13, 45, 5, 37, 63, 31, 55, 23, 61, 29, 53, 21 };
    public static double Bayer(int x, int y) { return (Bay[(y & 7) * 8 + (x & 7)] + .5) / 64; }
    // the same place in the other set: green - cyan, yellow - buff, blue - magenta, red - orange.  In set 0: G 0 Y 1 B 2 R 3; in set 1: W 0 C 1 M 2 O 3
    static int Other(int c) { return c < 2 ? 1 - c : c; }
    public int AA = 2;
    public void Paint(int f, int n, byte[] o, int at) {
        F = f; N = n; T = f / 25.0; K = f / (double)n; Reset(); Frame(); const int W = 128, H = 64; byte[] I = new byte[W * H], css = new byte[H]; double[] dep = new double[W * H], ton = new double[W * H]; int[] ids = new int[W * H], rp = new int[W * H]; int m = AA * AA; Ink[] q = new Ink[m];
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
            for (int k = 0; k < m; k++) { double u = (x + (k % AA + .5) / AA) / 64 - 1, v = .75 - (y + (k / AA + .5) / AA) / 64 * 1.5; q[k] = Ray(ro, Dir(u, v), u, v); }
            int best = 0, bn = -1; for (int k = 0; k < m; k++) { int c = 0; for (int j = 0; j < m; j++) if (q[j].r == q[k].r && q[j].id == q[k].id) c++; if (c > bn || c == bn && q[k].d < q[best].d) { bn = c; best = k; } }
            double s = 0, d = 0; int w = 0; for (int k = 0; k < m; k++) if (q[k].r == q[best].r && q[k].id == q[best].id) { s += q[k].s; d += q[k].d; w++; }
            int i = y * W + x; ton[i] = s / w; dep[i] = d / w; ids[i] = q[best].id; rp[i] = q[best].r;
        }
        if (crest > 0 || ink > 0) { double[] t2 = (double[])ton.Clone(); for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { int i = y * W + x; if (ids[i] == 0 || ids[i] == 3 || ids[i] > 90) continue; double d = dep[i]; if (y > 0 && dep[i - W] > d * 1.16 + 2) t2[i] += crest; else if (x < W - 1 && dep[i + 1] > d * 1.2 + 3) t2[i] += crest * .5; if (y < H - 1 && ids[i + W] != 3 && dep[i + W] < d * .86 - 2) t2[i] -= ink; else if (y < H - 2 && ids[i + 2 * W] != 3 && dep[i + 2 * W] < d * .8 - 3) t2[i] -= ink * .6; } ton = t2; }
        // which rows are of which set: as few dots as may be in a borrowed colour, with at most SPLIT changes
        int[,] co = new int[H + 1, 2]; for (int y = 0; y < H; y++) { int a = 0; for (int x = 0; x < W; x++) a += Sets[rp[y * W + x]]; co[y, 0] = a; co[y, 1] = W - a; }
        int[, ,] be = new int[H + 1, 2, split + 2], fr = new int[H + 1, 2, split + 2]; for (int y = 1; y <= H; y++) for (int c = 0; c < 2; c++) for (int s = 0; s <= split; s++) { int a = be[y - 1, c, s], b = s > 0 ? be[y - 1, 1 - c, s - 1] + 20 : int.MaxValue; fr[y, c, s] = b < a ? 1 : 0; be[y, c, s] = Math.Min(a, b) + co[y - 1, c]; }
        int cc = 0, ss = split; for (int c = 0; c < 2; c++) if (be[H, c, split] < be[H, cc, ss]) cc = c; for (int y = H; y > 0; y--) { css[y - 1] = (byte)cc; if (fr[y, cc, ss] == 1) { cc = 1 - cc; ss--; } }
        if (cut >= 0) for (int y = 0; y < H; y++) css[y] = (byte)(y < cut ? 1 : 0);
        int[] sky = new int[W * H];
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { int i = y * W + x; int[] r = Ramps[rp[i]]; double p = Sat(ton[i]) * (r.Length - 1); int k = (int)Math.Floor(p + .5 + (Bayer(x, y) - .5) * soft); k = k < 0 ? 0 : k >= r.Length ? r.Length - 1 : k; int c = r[k]; if (Sets[rp[i]] != css[y]) c = Other(c); I[i] = (byte)c; sky[i] = ids[i]; }
        for (int pass = 0; pass < 2; pass++) { byte[] J = (byte[])I.Clone(); for (int y = 1; y < H - 1; y++) for (int x = 1; x < W - 1; x++) { int i = y * W + x; if (!Tidy(ids[i])) continue; int[] c = new int[4]; for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) if (a != 0 || b != 0) c[J[i + a * W + b]]++; if (c[J[i]] > 0) continue; int z = 0; for (int w = 1; w < 4; w++) if (c[w] > c[z]) z = w; if (c[z] > 4) I[i] = (byte)z; } }
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { int i = y * W + x; bool e = false; for (int k = 0; k < 4 && !e; k++) { int a = x + (k == 0 ? 1 : k == 1 ? -1 : 0), b = y + (k == 2 ? 1 : k == 3 ? -1 : 0); if (a < 0 || b < 0 || a >= W || b >= H) continue; int j = b * W + a; if (ids[j] != ids[i] && Inked(ids[j]) && dep[j] < dep[i] * .95) e = true; } if (e) I[i] = 2; }
        After(I, dep, css, sky); Buffer.BlockCopy(I, 0, o, at, W * H); Buffer.BlockCopy(css, 0, o, at + W * H, H); Buffer.BlockCopy(anchor, 0, o, at + W * H + H, 96);
    }
    public static void Dot(byte[] I, int x, int y, int c) { if (x >= 0 && y >= 0 && x < 128 && y < 64) I[y * 128 + x] = (byte)c; }
    // stars stay where they are in the sky when the camera turns.  only where the picture shows object 0
    public void Stars(byte[] I, int[] ids, int seed, int n, int bright, int dim, double lowest = .02) {
        for (int i = 0; i < n; i++) { double a = Rnd(i, seed) * 6.28318, h = lowest + Math.Pow(Rnd(i, seed, 1), 1.5) * .95; V d = new V(Math.Cos(a), h, Math.Sin(a)).N; double x, y, z; if (!Proj(ro + d * 1000, out x, out y, out z)) continue; int px = (int)Math.Floor(x), py = (int)Math.Floor(y); if (px < 0 || py < 0 || px > 127 || py > 63 || ids[py * 128 + px] != 0) continue; double tw = Sin(T * (1.5 + 3 * Rnd(i, seed, 2)) + i); if (tw < -.85) continue; bool big = Rnd(i, seed, 3) > .7; Dot(I, px, py, big || tw > .9 ? bright : dim); if (big && tw > .93) { Dot(I, px - 1, py, dim); Dot(I, px + 1, py, dim); Dot(I, px, py - 1, dim); Dot(I, px, py + 1, dim); } }
    }
}
public static class Program {
    public static string Dir = "";
    public static int Main(string[] a) {
        Type t = Type.GetType(a[0]); if (t == null) { Console.WriteLine("no scene " + a[0]); return 1; } int n = int.Parse(a[1]), st = a.Length > 3 ? int.Parse(a[3]) : 0, step = a.Length > 4 ? int.Parse(a[4]) : 1, last = a.Length > 5 ? int.Parse(a[5]) : n - 1; List<int> fs = new List<int>(); for (int f = st; f <= last; f += step) fs.Add(f);
        const int Z = 8192 + 64 + 96; byte[] o = new byte[fs.Count * Z]; Activator.CreateInstance(t);
        int th = 6; string e = Environment.GetEnvironmentVariable("EASEL"); if (e != null) th = int.Parse(e);
        Parallel.For(0, fs.Count, new ParallelOptions { MaxDegreeOfParallelism = th }, () => (Scene)Activator.CreateInstance(t), (i, s, sc) => { sc.Paint(fs[i], n, o, i * Z); return sc; }, sc => { });
        File.WriteAllBytes(a[2], o); return 0;
    }
}
