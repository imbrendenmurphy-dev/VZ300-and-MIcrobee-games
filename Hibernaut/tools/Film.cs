// The films' pictures: small scenes marched ray by ray, four rays a dot, then dithered to the VZ's 128 x 64 dots and four colours.    film.exe SCENE FIRST COUNT LENGTH OUT
// Out: for each picture 64 x 128 colour numbers, then for each row its colour set (0 warm: green yellow blue red, 1 cold: buff cyan magenta orange).
// A scene is made anew for every picture, with t = which one, n = how many.  Shade says how bright a point is (0 to 1) and on which ramp:
//   0 cool: blue green yellow / magenta cyan buff      1 hot: blue red yellow / magenta orange buff      2 a plain colour number, not dithered      3 nothing there: stars
using System; using System.IO; using System.Threading.Tasks; using System.Collections.Generic; using System.Reflection;
struct V { public float x, y, z; public V(double a, double b, double c) { x = (float)a; y = (float)b; z = (float)c; }
    public static V operator +(V a, V b) { V r; r.x = a.x + b.x; r.y = a.y + b.y; r.z = a.z + b.z; return r; } public static V operator -(V a, V b) { V r; r.x = a.x - b.x; r.y = a.y - b.y; r.z = a.z - b.z; return r; }
    public static V operator *(V a, float k) { V r; r.x = a.x * k; r.y = a.y * k; r.z = a.z * k; return r; }
    public float L { get { return (float)Math.Sqrt(x * x + y * y + z * z); } } public V N { get { return this * (1 / (L + 1e-9f)); } }
    public static float D(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; } public static V X(V a, V b) { return new V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); } }
struct Col { public float v; public int r; public float d; public Col(double a, int b, double c) { v = (float)a; r = b; d = (float)c; } }
abstract class Scene
{
    public float t, n, k; public V ro, fw, rt, up; public float zoom = 1.6f, cy = 24, far = 60; public bool ink, rim; public float near = 0; public float step = 1; public int maxs = 90; public float gain = 1.75f;
    public abstract void Init(); public abstract Col Shade(float u, float v); public virtual int Css(int row) { return 0; } public virtual float Map(V p, ref int m) { return 1e9f; } public virtual void After(byte[] o) { }
    // ---- sums
    public static float S(double a) { return (float)Math.Sin(a); } public static float C(double a) { return (float)Math.Cos(a); } public static float Cl(double a) { return a < 0 ? 0 : a > 1 ? 1 : (float)a; }
    public static float Ease(double a) { float q = Cl(a); return q * q * (3 - 2 * q); } public static float Mix(float a, float b, float q) { return a + (b - a) * q; } public static float Fl(double a) { return (float)Math.Floor(a); } public static float Md(float a, float b) { return a - b * Fl(a / b); }
    public static float H(double a, double b = 0, double c = 0) { uint h = (uint)((int)Math.Floor(a) * 374761393 + (int)Math.Floor(b) * 668265263 + (int)Math.Floor(c) * 1274126177); h = (h ^ h >> 13) * 1274126177; h ^= h >> 16; h *= 2246822519; h ^= h >> 13; return (h & 0xFFFFFF) / 16777216f; }
    public static float No(float x, float y, float z) { float a = Fl(x), b = Fl(y), c = Fl(z); x -= a; y -= b; z -= c; x = x * x * (3 - 2 * x); y = y * y * (3 - 2 * y); z = z * z * (3 - 2 * z);
        return Mix(Mix(Mix(H(a, b, c), H(a + 1, b, c), x), Mix(H(a, b + 1, c), H(a + 1, b + 1, c), x), y), Mix(Mix(H(a, b, c + 1), H(a + 1, b, c + 1), x), Mix(H(a, b + 1, c + 1), H(a + 1, b + 1, c + 1), x), y), z); }
    public static float Fb(float x, float y, float z) { return No(x, y, z) * .55f + No(x * 2.1f, y * 2.1f, z * 2.1f) * .28f + No(x * 4.3f, y * 4.3f, z * 4.3f) * .17f; }
    public static float Box(V p, float a, float b, float c, float r) { float x = Math.Abs(p.x) - a + r, y = Math.Abs(p.y) - b + r, z = Math.Abs(p.z) - c + r; float o = (float)Math.Sqrt((x > 0 ? x * x : 0) + (y > 0 ? y * y : 0) + (z > 0 ? z * z : 0)); return o + Math.Min(Math.Max(x, Math.Max(y, z)), 0) - r; }
    public static float Cap(V p, V a, V b, float r0, float r1) { V pa = p - a, ba = b - a; float h = Cl(V.D(pa, ba) / V.D(ba, ba)); return (pa - ba * h).L - Mix(r0, r1, h); }
    public static float Seg(float x, float y, float ax, float ay, float bx, float by) { float h = Cl(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) * (bx - ax) + (by - ay) * (by - ay))); x -= ax + (bx - ax) * h; y -= ay + (by - ay) * h; return (float)Math.Sqrt(x * x + y * y); }
    public static float Hy(float a, float b) { return (float)Math.Sqrt(a * a + b * b); } public static float Sm(float a, float b, float k) { float h = Cl(.5 + .5 * (b - a) / k); return Mix(b, a, h) - k * h * (1 - h); }
    public static V Ry(V p, float a) { float c = C(a), s = S(a); return new V(p.x * c + p.z * s, p.y, p.z * c - p.x * s); } public static V Rz(V p, float a) { float c = C(a), s = S(a); return new V(p.x * c - p.y * s, p.x * s + p.y * c, p.z); } public static V Rx(V p, float a) { float c = C(a), s = S(a); return new V(p.x, p.y * c - p.z * s, p.y * s + p.z * c); }
    // ---- the camera, the march
    public void Look(V from, V to, float roll = 0) { ro = from; fw = (to - from).N; V w = new V(S(roll), C(roll), 0); rt = V.X(w, fw).N; up = V.X(fw, rt); }
    public V Ray(float u, float v) { return (fw * zoom + rt * u + up * v).N; }
    public bool Hit(V rd, out float d, out int m) { d = near; m = 0; for (int i = 0; i < maxs; i++) { float h = Map(ro + rd * d, ref m); if (h < .0016f * d + .0006f) return true; d += h * step; if (d > far) break; } return false; }
    public V Norm(V p, float e) { int m = 0; float a = Map(p + new V(e, -e, -e), ref m), b = Map(p + new V(-e, -e, e), ref m), c = Map(p + new V(-e, e, -e), ref m), d = Map(p + new V(e, e, e), ref m); return new V(a - b - c + d, -a - b + c + d, -a + b - c + d).N; }
    public float Shut(V p, V l, float most) { float d = .06f; int m = 0; for (int i = 0; i < 18; i++) { float h = Map(p + l * d, ref m); if (h < .004f) return 0; d += h + .02f; if (d > most) break; } return 1; }          // is it in the shade?
    public Col Stars(float u, float v) { return new Col(0, 3, 1e6); }
    // ---- one picture
    static readonly float[] B4 = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 }; static readonly byte[][] RAMP = { new byte[] { 2, 0, 1 }, new byte[] { 2, 3, 1 }, new byte[] { 2, 1, 0 }, new byte[] { 2, 3, 0 } };
    public byte[] Paint()
    {
        k = t / n; Init(); var o = new byte[64 * 128 + 64]; var dep = new float[64 * 128]; var bg = new bool[64 * 128];
        for (int y = 0; y < 64; y++)
        {
            int cs = Css(y); o[8192 + y] = (byte)cs;
            for (int x = 0; x < 128; x++)
            {
                var c = new Col[4]; float dd = 1e9f; for (int q = 0; q < 4; q++) { float u = (x + .25f + .5f * (q & 1) - 64) / 48f, v = (cy - (y + .25f + .5f * (q >> 1))) / 32f; c[q] = Shade(u, v); dd = Math.Min(dd, c[q].d); }
                int best = 0, cnt = 0; for (int q = 0; q < 4; q++) { int e = 0; for (int j = 0; j < 4; j++) if (c[j].r == c[q].r) e++; if (e > cnt) { cnt = e; best = q; } }
                int r = c[best].r; float s = 0; for (int j = 0; j < 4; j++) if (c[j].r == r) s += c[j].v; s /= cnt; int i = y * 128 + x; dep[i] = dd;
                if (r == 2) o[i] = (byte)c[best].v; else if (r == 3) { o[i] = 2; bg[i] = cnt >= 3; } else { float w = Cl(s) * 2, f; int a = w >= 2 ? 1 : (int)w; f = Cl((w - a - .5f) * gain + .5f); o[i] = RAMP[r + 2 * cs][a + (f > (B4[(y & 3) * 4 + (x & 3)] + .5f) / 16 ? 1 : 0)]; }
            }
        }
        for (int i = 0; i < 260; i++) { V s = new V(H(i, 1) * 2 - 1, H(i, 2) * 2 - 1, H(i, 3) * 2 - 1).N; float z = V.D(s, fw); if (z < .1f) continue; float X = 64 + V.D(s, rt) / z * zoom * 48, Y = cy - V.D(s, up) / z * zoom * 32; if (X >= 0 && X < 128 && Y >= 0 && Y < 64 && bg[(int)Y * 128 + (int)X]) o[(int)Y * 128 + (int)X] = (byte)(i % 3 == 0 ? 1 : 0); }
        if (ink) { var p = (byte[])o.Clone(); for (int y = 1; y < 63; y++) for (int x = 1; x < 127; x++) { int i = y * 128 + x; float d = dep[i]; if (dep[i - 1] > d * 1.12f + .25f || dep[i + 1] > d * 1.12f + .25f || dep[i - 128] > d * 1.12f + .25f || dep[i + 128] > d * 1.12f + .25f) o[i] = 2; } }
        if (rim) for (int y = 0; y < 64; y++) for (int x = 0; x < 128; x++) { int i = y * 128 + x; if (dep[i] < 1e4f) continue; for (int b = -1; b < 2; b++) for (int a = -1; a < 2; a++) if (x + a >= 0 && x + a < 128 && y + b >= 0 && y + b < 64 && dep[i + b * 128 + a] < 9e3f) o[i] = 2; }      // what is near stands out dark before the world behind it
        After(o); return o;
    }
}
// ---------------------------------------------------------------- the ark: bow at z = 0, stern at 92.  A long wedge of armour, a town of towers on its back, gardens under three glass domes, fins, and the engines
abstract class ArkS : Scene
{
    public bool flip; public float burn, frost; public V sun = new V(-.6, .55, -.55).N; public V at = new V(0, 0, 0); public float bank; 
    static float Bx(float x, float y, float z, float a, float b, float c) { x = Math.Abs(x) - a; y = Math.Abs(y) - b; z = Math.Abs(z) - c; float o = (x > 0 ? x * x : 0) + (y > 0 ? y * y : 0) + (z > 0 ? z * z : 0); return o > 0 ? (float)Math.Sqrt(o) : Math.Max(x, Math.Max(y, z)); }
    static readonly float[] TOWN = { 66, 6.4f, 7.0f, 8.0f,  67, 4.2f, 4.6f, 11.5f,  68, 6.0f, 1.9f, 14.5f,  69, 1.4f, 1.6f, 18.5f }, DOME = { 48, 7.4f,  31, 5.7f,  18, 3.9f };      // towers: z, half as wide, half as long, how high; domes: z, how big
    public float Hull(V p, ref int m)
    {
        float z = p.z, x = Math.Abs(p.x), y = p.y; m = 1; float q = z < 0 ? 0 : z < 76 ? z : 76; float w = .5f + q * .150f, h = .5f + q * .062f;
        float d = Math.Max(Math.Max(x - w, (x * .30f + Math.Abs(y + .4f) - h - w * .17f) * .95f), Math.Max(-z, z - 78)); float deck = h + w * .17f - .4f;
        if (z > 8 && z < 76) { float g = Md(z + 6, 17.5f); if (g < 1.0f) { d += .3f; m = 7; } }                                                    // plates
        if (y < deck - .5f && Math.Abs(y + .5f) < .42f && z > 14 && z < 76 && Md(z, 5f) < 2.8f && x > w * .6f) m = 4;                                // lights along each side
        if (y < -h * .8f - .4f && z > 10 && z < 76) { float bx = Math.Abs(x - w * .42f), bz = Md(z, 11f); if (x < .8f) { d -= .5f; m = 3; } else if (bx < w * .20f && bz > 2.5f && bz < 8) { d += .35f; m = bz > 4.6f && bz < 5.6f ? 4 : 7; } }      // below: the keel, and a row of bays
        for (int i = 0; i < DOME.Length; i += 2) { float R = DOME[i + 1], e = Hy(Hy(x, z - DOME[i]), y - deck * .85f); float c = Math.Max(Math.Abs(Hy(x, z - DOME[i]) - R - .3f) - .8f, Math.Abs(y - deck) - .9f); if (c < d) { d = c; m = 3; } if (e - R < d) { d = e - R; m = 8; } }      // gardens under glass
        for (int i = 0; i < TOWN.Length; i += 4) { float e = Bx(x, y - TOWN[i + 3] * .5f, z - TOWN[i], TOWN[i + 1], TOWN[i + 3] * .5f, TOWN[i + 2]); if (e < d) { d = e; m = 3; if (i == 8 && y > 12.3f && y < 13.5f) m = 4; else if (i == 0 && Math.Abs(y - 6.4f) < .5f && Md(z, 2.6f) < 1.5f) m = 4; } }
        float b = Bx(x, y - .2f, z - 82, 12.2f, 5.6f, 6.5f); if (b < d) { d = b; m = Math.Abs(z - 79) < .7f ? 7 : 1; }                                // the engines
        float f = Math.Max(Bx(x - 17, y - (x - 11) * .62f, z - 83 - (x - 11) * .70f, 7f, .7f, 6.4f - (x - 11) * .30f) * .75f, 10 - x); if (f < d) { d = f; m = 3; }      // fins, up and back
        for (int i = -1; i < 2; i++) { float e = Hy(p.x - i * 7.4f, y - .2f); float c = Math.Max(Math.Abs(e - 2.9f) - .6f, Math.Abs(z - 90) - 2.4f); if (c < d) { d = c; m = 3; } c = Math.Max(e - 2.6f, Math.Abs(z - 89) - 1); if (c < d) { d = c; m = 5; } }
        if (frost > 0 && y < -.5f && z > 14 && z < 76) { float ic = Fb(p.x * .7f, 1, z * .5f); if (ic > .48f) { float e = d - (ic - .48f) * 9 * frost; if (e < d) { d = e; m = 6; } } }
        return d * .72f;
    }
    public override float Map(V p, ref int m) { return Hull(In(p), ref m); } public V In(V p) { p = p - at; if (bank != 0) p = Rz(p, -bank); if (flip) { p.z = 92 - p.z; p.x = -p.x; } return p; } public V Out(V p) { if (flip) { p.z = 92 - p.z; p.x = -p.x; } if (bank != 0) p = Rz(p, bank); return p + at; }
    public Col Skin(V rd, float d, int m)
    {
        V p = ro + rd * d, q = Norm(p, .04f + d * .0012f); float l = Math.Max(0, V.D(q, sun)), v = .34f + .78f * l; if (m == 5) return new Col(burn > .05f ? 1 : .2f, 1, d); if (m == 4) return new Col(1, 2, d); if (m == 7) return new Col(v * .45f, 1, d); if (m == 6) return new Col(.55f + .5f * l, 0, d); if (m == 3) v = .32f + .88f * l; if (m == 8) { V z = In(p); float g = .36f + .75f * l * l; if (Math.Abs(Md((float)Math.Atan2(z.x, z.z - (z.z > 39.5f ? 48 : z.z > 24 ? 31 : 18)) * 1.27324f + .5f, 1) - .5f) < .07f) g = .1f; return new Col(g, 0, d); } if (m == 2) v *= .9f; return new Col(v, 1, d);
    }
    public bool Flame(V rd, float dmax, out Col c)
    {
        c = new Col(0, 1, 0); if (burn <= 0) return false; float best = 0; for (int i = -1; i < 2; i++) { V b = Out(new V(i * 7.4, .2, 91)), e = Out(new V(i * 7.4, .2, 91 + 26 * burn * (.85f + .3f * H(t, i)))); for (int j = 0; j < 16; j++) { V p = b + (e - b) * (j / 15f); V w = p - ro; float s = V.D(w, rd); if (s <= 0 || s > dmax + 1) continue; float q = (ro + rd * s - p).L; float r = 2.1f * (1 - j / 16f) + .25f; if (q < r) best = Math.Max(best, (1 - j / 17f) * (1.25f - q / r * .7f)); } }
        if (best <= .08f) return false; c = new Col(.35f + best, 1, 20); return true;
    }
    public bool Ball(V rd, V c, float R, V l, float sc, out Col o, float seed = 0, float turn = 0)                      // a world: seas dark, land, white cloud, and air along its edge.  Only ever in the cool colours, and the ark in the hot ones: so the one stands out before the other
    {
        o = new Col(0, 0, 1e5); V w = ro - c; float b = V.D(w, rd), near2 = V.D(w, w) - b * b, q = R * R - near2; if (b > 0) return false; if (q < 0) { float a = ((float)Math.Sqrt(near2) - R) / R; V e = (w - rd * b).N; if (a < .018f && V.D(e, l) > -.15f) { o = new Col(.62f * Cl(.5f + V.D(e, l)) * (1 - a / .024f), 0, 1e5); return true; } return false; }
        float s = -b - (float)Math.Sqrt(q); if (s < 0) return false; V p = (ro + rd * s - c) * (1 / R), g = Ry(p, turn); float f = No(g.x * sc + seed, g.y * sc * 1.4f, g.z * sc) * .75f + .25f * No(g.x * sc * 3, g.y * sc * 3, g.z * sc * 3 + seed), cl = No(g.x * sc * .8f + 30, g.y * sc * 3.2f, g.z * sc * .8f) * .8f + .2f * No(g.x * sc * 4, g.y * sc * 8, g.z * sc * 4); float li = Cl(V.D(p, l) * 1.7f + .10f), edge = 1 - Cl(-V.D(p, rd) * 2.4f); o = new Col(Math.Max((cl > .70f ? .80f : f > .50f ? .50f : .24f) * li, .6f * edge * li), 0, 1e5); return true;
    }
}
class Flyover : ArkS                                                                              // it comes over our heads, and goes on, and on
{
    public override void Init() { rim = true; gain = 2.6f; far = 210; maxs = 150; near = .5f; flip = true; burn = .45f; float s = t / n; at = new V(0, 0, -96 + 150 * (.75f * s + .25f * Ease(s))); float q = Ease((s - .55f) / .45f); Look(new V(7 - 12 * q, -11.5f - 5 * q, 0), new V(-1.6f + q, -6.5f + 3.4f * q, 26), .20f - .30f * s); zoom = .84f; sun = new V(-.50, -.62, -.60).N; }
    public override Col Shade(float u, float v) { V rd = Ray(u, v); float d; int m; bool h = Hit(rd, out d, out m); Col c; if (Flame(rd, h ? d : 1e4f, out c)) return c; if (h) return Skin(rd, d, m); if (Ball(rd, new V(80, -90, 260), 92, new V(-.55, .55, -.8).N, 3.4f, out c, 9, t * .0006f)) return c; return Stars(u, v); }
}
class TitleArk : ArkS                                                                             // five shots, cut on the tune (tools/filmscore.py, TITLE): dawn over the world; the ark goes by; round it; over its roofs; and away
{
    public V ball, lb; public float R = 300, turn, dawn = -1;
    public override void Init()
    {
        rim = true; gain = 2.6f; cy = t < 96 ? 37 : 32; far = 260; maxs = 130; turn = t * .0011f; sun = new V(.5, .72, -.48).N; lb = sun;
        if (t < 96) { float s = t / 96; dawn = s; burn = .5f; flip = true; at = new V(-120 + 84 * s, 42 - 4 * s, 250); Look(new V(0, 0, 0), new V(0, 1, 100)); zoom = 1.25f; ball = new V(0, -322, 190); R = 330; lb = new V(0, .55, .84).N; sun = new V(.2, .9, -.2).N; }
        else if (t < 288) { float s = (t - 96) / 192, e = .5f * s + .5f * s * s; flip = true; burn = .9f; bank = .50f - .95f * s; at = new V(-62 + 108 * s, -19 + 27 * s, -50 + 165 * e); Look(new V(0, 0, 0), new V(0, 2, 60), .06f * S(s * 6)); zoom = 1.25f; ball = new V(190, -258, 330); R = 300; sun = new V(-.50, .72, -.48).N; lb = sun; }
        else if (t < 480) { float s = (t - 288) / 192, a = 2.35f - 1.75f * s; at = new V(0, 0, -46); burn = .8f; Look(new V(S(a) * 76, 42 - 18 * Ease(s), -C(a) * 76), new V(0, 6.0f, -2), .14f - .28f * s); zoom = 1.72f; ball = fw * 420 + up * -262 + rt * (150 - 300 * s); R = 276; lb = (up * .8f + rt * -.5f - fw * .4f).N; sun = new V(-.55, .76, -.15).N; }
        else if (t < 576) { float s = (t - 480) / 96; Look(new V(-19 + 7 * s, 23 - 9 * s, 104 - 78 * s), new V(0, 6 - 2 * s, 26 - 40 * s), .10f - .14f * s); zoom = 1.0f; ball = new V(40, -215, -330); R = 255; sun = new V(.62, .68, .25).N; lb = new V(-.5, .7, .4).N; }
        else { float s = (t - 576) / 192, a = -.95f + .60f * s; at = new V(0, 0, -46); burn = Ease(s * 9); float r = 56 + 30 * Ease(s); Look(new V(S(a) * r, 27 - 5 * s, C(a) * r), new V(0, 6, -2), -.12f + .16f * s); zoom = 1.55f; ball = fw * 420 + up * -268 + rt * (40 + 60 * s); R = 276; lb = (up * .75f + rt * .5f - fw * .5f).N; sun = new V(.52, .76, .10).N; }
    }
    public override int Css(int row) { return t < 96 ? 1 : t < 130 ? (row < (t - 96) * 2 ? 0 : 1) : t < 700 ? 0 : row < (t - 700) * 2 ? 1 : 0; }
    public override Col Shade(float u, float v)
    {
        V rd = Ray(u, v); float d; int m; bool h = Hit(rd, out d, out m); Col c; if (Flame(rd, h ? d : 1e4f, out c)) return c; if (h) return Skin(rd, d, m);
        if (Ball(rd, ball, R, lb, 5, out c, 2, turn)) return c;
        if (dawn >= 0) { float su = u, sv = v + .06f - .36f * dawn, r = Hy(su, sv * 1.0f), an = (float)Math.Atan2(sv, su); if (r < .17f) return new Col(1, 1, 1e5); float ray = (.5f + .5f * S(an * 14 + t * .05f)) * .30f + .55f; float g = ray * (1.05f - r * (1.5f - .5f * dawn)); if (g > .12f) return new Col(g * .8f, 1, 1e5); }
        return Stars(u, v);
    }
}
class TitleMask : TitleArk { public override Col Shade(float u, float v) { V rd = Ray(u, v); float d; int m; Col c; return new Col(Hit(rd, out d, out m) || Flame(rd, 1e4f, out c) ? 1 : 2, 2, 1); } }      // where the ark is: it goes by in front of the name
class MenuArk : ArkS                                                                              // behind the menu: a narrow strip, and it goes round
{
    public override void Init() { rim = true; gain = 2.6f; cy = 39; far = 200; at = new V(0, 0, -46); burn = .6f; float a = -1.25f + .22f * S(k * 6.2832f); Look(new V(S(a) * 150, 14 + 5 * C(k * 6.2832f), C(a) * 150), new V(0, 1, 0)); zoom = 1.9f; sun = new V(-.6, .65, .45).N; }
    public override int Css(int row) { return k < .5f ? (row < (t - 4) * 2 ? 0 : 1) : (row < (t - n / 2 - 4) * 2 ? 1 : 0); }
    public override Col Shade(float u, float v) { V rd = Ray(u, v); float d; int m; bool h = Hit(rd, out d, out m); Col c; if (Flame(rd, h ? d : 1e4f, out c)) return c; if (h) return Skin(rd, d, m); if (Ball(rd, ro + fw * 420 + up * -236, 228, (up * .8f + rt * -.5f - fw * .35f).N, 5, out c, 2, .1f * S(k * 6.2832f))) return c; return Stars(u, v); }
}
class Depart : ArkS                                                                               // out from home, all engines
{
    public override void Init() { rim = true; gain = 2.6f; far = 230; maxs = 120; burn = Ease(t / 24); at = new V(0, 0, -46); float a = 2.60f - .75f * k; float r = 128 - 62 * Ease(k); Look(new V(S(a) * r, 40 - 12 * k, C(a) * r), new V(0, 3, 0), -.10f + .16f * k); zoom = 1.25f; sun = new V(-.45, .80, -.35).N; }
    public override Col Shade(float u, float v) { V rd = Ray(u, v); float d; int m; bool h = Hit(rd, out d, out m); Col f; if (Flame(rd, h ? d : 1e4f, out f)) return f; if (h) return Skin(rd, d, m); Col c; if (Ball(rd, new V(-70 - 60 * k, -60 - 14 * k, 250 + 420 * k), 100, new V(.5, .6, -.65).N, 3.4f, out c, 9)) return c; return Stars(u, v); }
}
class Freeze : ArkS                                                                               // the engines go out, one by one; the cold comes from both edges
{
    public override void Init() { far = 200; maxs = 120; burn = 0; frost = Ease((k - .3f) / .6f); at = new V(0, 0, -46); float a = .72f - .12f * k; Look(new V(S(a) * 88, 15, C(a) * 88), new V(0, 4, 4), .04f); zoom = 1.55f; sun = new V(.45, .85, .35).N; }
    float lit(int i) { float e = 14 + i * 18; return t < e ? 1 : t < e + 10 ? H(t, i) * .6f : 0; }
    public override int Css(int row) { float g = 25 * Ease((t - 74) / 46); return row < g || row >= 48 - g ? 1 : 0; }
    public override Col Shade(float u, float v)
    {
        V rd = Ray(u, v); float d; int m; bool h = Hit(rd, out d, out m); float best = 0; for (int i = 0; i < 3; i++) { float q = lit(i); if (q <= 0) continue; V b = at + new V(i * 7.4 - 7.4, .2, 91); for (int j = 0; j < 10; j++) { V p = b + new V(0, 0, j * 2.0f * q); V w = p - ro; float s = V.D(w, rd); if (s > (h ? d + 1 : 1e4f)) continue; float e = (ro + rd * s - p).L, r = 2.0f * (1 - j / 10f) + .2f; if (e < r) best = Math.Max(best, (1 - j / 11f) * (1.3f - e / r * .7f)); } }
        if (best > .1f) return new Col(.35f + best, 1, 20); float g = Ease((t - 60) / 70); float cr = Fb(u * 5, v * 5, 3) * .5f + Hy(u / 1.35f, v / .8f) * .75f; if (g > 0 && cr > 1.32f - .55f * g) return new Col(.55f + .6f * Fb(u * 14, v * 14, 1) + (cr - 1.32f + .55f * g), 0, 1); if (h) return Skin(rd, d, m); return Stars(u, v);
    }
}
// ---------------------------------------------------------------- the hibernaut: 1.9 high, feet at y = 0, looking along +z
class Man
{
    public V o; public float turn, lean, hipL, kneeL, hipR, kneeR, shL, elL, shR, elR, look, crouch; V pel, chest, neck, head, kL, fL, kR, fR, hL, hR, sL, sR, eL, eR, tL, tR; public bool gun = true;
    static V Dn(float a, float l) { return new V(0, -Math.Cos(a) * l, Math.Sin(a) * l); }
    public Man Set() { pel = new V(0, .86f - crouch, 0); V u = new V(0, Math.Cos(lean), Math.Sin(lean)); chest = pel + u * .42f; neck = pel + u * .62f; head = pel + u * .84f + new V(0, 0, .03); V a = pel + new V(-.13, 0, 0), b = pel + new V(.13, 0, 0); hL = a; hR = b; kL = a + Dn(hipL, .40f); fL = kL + Dn(hipL - kneeL, .42f); kR = b + Dn(hipR, .40f); fR = kR + Dn(hipR - kneeR, .42f); sL = chest + new V(-.27, .08, 0); sR = chest + new V(.27, .08, 0); eL = sL + Dn(shL, .29f); tL = eL + Dn(shL + elL, .28f); eR = sR + Dn(shR, .29f); tR = eR + Dn(shR + elR, .30f); return this; }
    public Man Run(float ph) { hipL = .75f * Scene.S(ph) + .15f; hipR = -.75f * Scene.S(ph) + .15f; kneeL = .35f + .85f * Math.Max(0, Scene.C(ph)); kneeR = .35f + .85f * Math.Max(0, -Scene.C(ph)); shL = -.8f * Scene.S(ph); shR = .8f * Scene.S(ph); elL = elR = 1.3f; lean = .24f; crouch = .02f + .05f * Math.Abs(Scene.C(ph)); return Set(); }
    public Man Walk(float ph) { hipL = .42f * Scene.S(ph) + .04f; hipR = -.42f * Scene.S(ph) + .04f; kneeL = .12f + .45f * Math.Max(0, Scene.C(ph)); kneeR = .12f + .45f * Math.Max(0, -Scene.C(ph)); shL = -.35f * Scene.S(ph); shR = .35f * Scene.S(ph); elL = elR = .35f; lean = .06f; return Set(); }
    public V Gun { get { return Scene.Ry(tR + Dn(shR + elR, .3f), turn) + o; } } public V Head { get { return Scene.Ry(head, turn) + o; } }
    /// 11 suit   12 visor   13 pack   14 gun, boots   15 the band on the helmet
    public float Map(V p, ref int m)
    {
        p = Scene.Ry(p - o, -turn); float far = (p - new V(0, .95, 0)).L - 1.35f; if (far > .5f) return far; float d = 9, e; int k = 11;
        V h = Scene.Ry(p - head, -look); e = Hx(h); d = e; float vis = Scene.Box(h - new V(0, .0, .20), .19f, .12f, .11f, .08f); if (vis < d) { d = vis; k = 12; } if (k == 11 && Math.Abs(h.x) > .245f && Math.Abs(h.y) < .09f) k = 14;
        V c = p - (pel + (neck - pel) * .55f); c = Scene.Rx(c, lean); e = Scene.Box(c, .245f, .33f, .17f, .12f); if (e < d) { d = e; k = c.z > .13f && Math.Abs(c.x) < .10f && Math.Abs(c.y - .06f) < .07f ? 14 : 11; } e = Scene.Box(c - new V(0, .08, -.25), .20f, .27f, .13f, .05f); if (e < d) { d = e; k = 13; }
        e = Scene.Cap(p, hL, kL, .125f, .105f); if (e < d) { d = e; k = 11; } e = Scene.Cap(p, kL, fL, .105f, .11f); if (e < d) { d = e; k = p.y < fL.y + .10f ? 14 : 11; } e = Scene.Cap(p, hR, kR, .125f, .105f); if (e < d) { d = e; k = 11; } e = Scene.Cap(p, kR, fR, .105f, .11f); if (e < d) { d = e; k = p.y < fR.y + .10f ? 14 : 11; }
        e = Scene.Cap(p, sL, eL, .10f, .085f); if (e < d) { d = e; k = 11; } e = Scene.Cap(p, eL, tL, .085f, .085f); if (e < d) { d = e; k = 11; } e = Scene.Cap(p, sR, eR, .10f, .085f); if (e < d) { d = e; k = 11; } e = Scene.Cap(p, eR, tR, .085f, .09f); if (e < d) { d = e; k = 11; }
        if (gun) { e = Scene.Cap(p, tR, tR + Dn(shR + elR, .30f), .10f, .07f); if (e < d) { d = e; k = 14; } }
        m = k; return d;
    }
    float Hx(V h) { return Hy2(h) - .27f; } static float Hy2(V h) { h.y *= .96f; return h.L; }
    public static Col Skin(int m, float l, float d) { if (m == 12) return new Col(.35f + .65f * l * l, 1, d); if (m == 14) return new Col(.42f + .35f * l, 1, d); if (m == 13) return new Col(.22f + .55f * l, 0, d); return new Col(.42f + .62f * l, 0, d); }
}
// ---------------------------------------------------------------- the hall of cradles
abstract class HallS : Scene
{
    public float lamp = 1;
    public float Hall(V p, ref int m)                                                               // an aisle along z, three storeys of cradles on either side
    {
        float x = Math.Abs(p.x), z = Md(p.z, 2f) - 1, fy = Fl((p.y + .1f) / 2.6f); fy = Math.Max(0, Math.Min(2, fy)); float y = p.y - fy * 2.6f; int k = 1; float d = p.y, e; if (Math.Abs(p.x) < 1.0f && Md(p.z, 1f) < .12f) d += .03f;
        e = 3.9f - x; if (e < d) { d = e; k = 2; } e = 7.9f - p.y; if (e < d) { d = e; k = 2; } V q = new V(x - 3.05f, y - 1.22f, z); q = Rz(q, -.22f);
        e = Cap(new V(q.x, q.y, q.z), new V(0, -.62, 0), new V(0, .62, 0), .52f, .52f); float g = Cap(new V(q.x + .13f, q.y, q.z), new V(0, -.5, 0), new V(0, .5, 0), .44f, .44f); if (e < d) { d = e; k = 3; } if (g < d) { d = g; k = 4; }
        e = Box(new V(x - 3.1f, y - .16f, z), .75f, .17f, .9f, .04f); if (e < d) { d = e; k = 2; } e = Math.Max(Math.Abs(z) - 0, 0); e = Box(new V(x - 2.75f, p.y - 4, Math.Abs(z) - 1), .10f, 4f, .10f, .02f); if (e < d) { d = e; k = 2; }
        float ix = Fl(p.x / .7f), iz = Fl(p.z / .7f), il = H(ix, iz, 2); if (il > .55f) { V i = new V(p.x - ix * .7f - .35f, p.y, p.z - iz * .7f - .35f); float len = 1.8f * (il - .5f) * 2; float yy = 7.9f - p.y; e = yy < len ? Hy(i.x, i.z) - .16f * (1 - yy / len) : Hy(Hy(i.x, i.z), yy - len); e *= .8f; if (e < d) { d = e; k = 5; } else if (yy < 3) d = Math.Min(d, .25f + Math.Max(0, yy - len) * .5f); } else if (p.y > 5.6f) d = Math.Min(d, .22f + Math.Max(0, 7.9f - 1.8f - p.y));
        m = k; return d;
    }
    public Col HallSkin(V rd, float d, int m)
    {
        V p = ro + rd * d, q = Norm(p, .01f + d * .002f); float l = .5f + .5f * V.D(q, new V(-.3, .8, -.5).N), f = Cl((d - 7) / 30); float v;
        if (m == 4) { float x = Math.Abs(p.x), z = Md(p.z, 2f) - 1, fy = Fl((p.y + .1f) / 2.6f), y = p.y - fy * 2.6f - 1.22f; float hd = Hy(z, (y - .52f)) - .21f, bd = Math.Max(Math.Abs(z) - .24f + .05f * Math.Abs(y), y - .30f); v = hd < 0 || bd < 0 ? .0f : 1; }
        else if (m == 3) v = .5f; else if (m == 5) v = .55f + .6f * l; else if (m == 1) v = Math.Abs(p.x) < 1.0f ? (Md(p.z, 1f) < .14f ? .5f : 1) : Math.Abs(p.x) < 1.2f ? 0 : .5f; else v = .02f + .22f * l;
        return new Col(Mix(v * lamp, lamp, f * f * (3 - 2 * f)), 0, d);
    }
    public override float Map(V p, ref int m) { return Hall(p, ref m); } public override int Css(int row) { return 1; }
}
class Hall : HallS
{
    public override void Init() { far = 42; float z = 60 * (k * 1.25f - .25f * k * k * k); Look(new V(-.6f + 1.2f * Ease(k), 1.4f + 2.6f * Ease(k * 1.1f), z), new V(2.4f - 4.8f * Ease(k), 2.2f + 1.7f * k, z + 6), .18f * S(k * 6.3f)); zoom = 1.0f; }
    public override Col Shade(float u, float v) { V rd = Ray(u, v); float d; int m; if (Hit(rd, out d, out m)) return HallSkin(rd, d, m); return new Col(1, 0, 60); }
}
class Door : Hall                                                                                 // two leaves of iron come apart, and there is the cold behind them
{
    float g; public override void Init() { base.Init(); float z = -14 + 6 * Ease(k); Look(new V(0, 1.6, z), new V(0, 2.6, z + 8)); ink = false; g = 27 * Ease((t - 20) / 26); if (t > 8 && t < 20) g = .6f * (H(t) > .5 ? 1 : 0); }
    public override int Css(int row) { return Math.Abs(row - 23.5f) < g ? 1 : 0; }
    public override Col Shade(float u, float v)
    {
        float y = v * 32; if (Math.Abs(y) < g) return base.Shade(u, v); float q = Math.Abs(y) - g, x = u * 48, e = 9; float zg = Md(x, 16) < 8 ? 0 : 3; if (q - zg * 0 < 1.2f) return new Col(1, 0, 1); if (q < 2.2f) return new Col(0, 0, 1); if (q < 6 && Md(x + y * (y > 0 ? 1 : -1), 10) < 5) return new Col(1, 0, 1); if (q < 6) return new Col(.5f, 1, 1); if (q < 7) return new Col(0, 0, 1);
        e = Md(q - 7, 11); float r = Md(x + (Fl((q - 7) / 11) % 2) * 11, 22); if (e < 1 || r < 1) return new Col(0, 0, 1); if (e < 2 || r < 2) return new Col(1, 0, 1); if (Hy(Math.Abs(r - 11.5f) - 8, (Math.Abs(e - 6) - 3) * 1.5f) < 1.1f) return new Col(1, 0, 1); return new Col(.40f - .16f * e / 11, 0, 1);
    }
}
// ---------------------------------------------------------------- number twelve behind the glass of the cradle
class Pod : Scene
{
    Man h; float open, clear, crack; public override int Css(int row) { return 1; } float[,] cr;
    public override void Init() { h = new Man(); h.gun = false; h.shL = .1f; h.shR = .1f; h.elL = h.elR = .5f; h.Set(); far = 9; float q = Ease(t / 150); Look(new V(.10f * S(t * .02f), 1.70f, 2.2f - 1.02f * q), new V(0, 1.64f, 0), .05f * S(t * .015f)); zoom = 1.55f; clear = Ease((t - 40) / 80); open = t < 128 ? 0 : t < 134 ? (t - 128) / 6 : t < 141 && t > 136 ? .15f : 1; crack = Cl((t - 166) / 40); ink = true;
        cr = new float[60, 5]; int c = 0; for (int i = 0; i < 12; i++) { float a = i * .5236f + H(i, 4) * .4f, x = .08f, y = .1f; for (int j = 0; j < 5; j++) { float l = .22f + .2f * H(i, j), b = a + (H(i, j, 1) - .5f) * 1.1f; cr[c, 0] = x; cr[c, 1] = y; x += C(b) * l; y += S(b) * l; cr[c, 2] = x; cr[c, 3] = y; cr[c++, 4] = j / 5f; } } }
    public override float Map(V p, ref int m) { float d = h.Map(p, ref m); float e = p.z + .55f; if (e < d) { d = e; m = 1; } return d; }
    public override Col Shade(float u, float v)
    {
        float rx = Math.Abs(u) - .92f, ry = Math.Abs(v + .02f) - .60f, fr = Hy(Math.Max(rx + .3f, 0), Math.Max(ry + .3f, 0)) - .3f;
        if (fr > .06f) { float a = (float)Math.Atan2(v, u); if (fr < .10f) return new Col(0, 0, .1f); if (fr < .17f) return new Col(1, 0, .1f); if (Hy(Md(u + 2, .3f) - .15f, Md(v + 2, .3f) - .15f) < .035f) return new Col(0, 0, .1f); return new Col(.32f + .15f * v, 0, .1f); } if (fr > 0) return new Col(0, 0, .1f);
        if (crack > 0) for (int i = 0; i < 60; i++) if (cr[i, 4] < crack * 1.2f && Seg(u, v, cr[i, 0], cr[i, 1], cr[i, 2], cr[i, 3]) < .014f + .012f * crack) return new Col(2, 2, .1f);
        float f = Fb(u * 4 + 3, v * 4, 1.5f) * .7f + .45f * Hy(u, v * 1.3f); if (f > .28f + .62f * clear) return new Col(.62f + .7f * (f - .28f - .62f * clear) + .5f * (Fb(u * 13, v * 13, 2) - .5f), 0, .1f);
        V rd = Ray(u, v); float d; int m; if (!Hit(rd, out d, out m)) return new Col(.3f, 0, 9); V p = ro + rd * d, q = Norm(p, .01f); float l = Cl(.35f + .65f * V.D(q, new V(-.5, .6, .6).N)); if (m == 1) return new Col(.12f + .25f * Fb(p.x * 3, p.y * 3, 0), 0, d);
        if (m == 12) { V e = p - h.Head; float ex = Math.Abs(e.x) - .085f, ey = e.y - .0f; if (Hy(ex, ey * 1.4f / (open + .02f)) < .052f) return new Col(open > .5f ? 0 : 3, 2, d); if (Math.Abs(ey) < .012f && Math.Abs(ex) < .05f) return new Col(3, 2, d); return new Col(S((e.x + e.y) * 16 + 1.2f) > .955f ? 1 : 0, 0, d); }
        return Man.Skin(m, l, d);
    }
}
class Burst : Scene                                                                               // and the glass flies at us
{
    float[,] s; public override int Css(int row) { return 1; }
    public override void Init() { s = new float[46, 7]; for (int i = 0; i < 46; i++) { float a = H(i, 1) * 6.283f, sp = .25f + H(i, 2) * 1.1f, z = 2.6f - t * (.055f + .05f * H(i, 3)); if (z < .12f) { s[i, 6] = -1; continue; } float r = (.12f + sp * t * .055f) / z, ro_ = H(i, 5) * 6 + t * (H(i, 6) - .5f) * .5f, w = (.12f + .20f * H(i, 7)) / z * 1.5f; for (int j = 0; j < 3; j++) { float b = ro_ + j * 2.1f + H(i, j, 9) * .7f; s[i, j * 2] = C(a) * r + C(b) * w; s[i, j * 2 + 1] = S(a) * r * .8f + S(b) * w * .75f; } s[i, 6] = z; } }
    public override Col Shade(float u, float v)
    {
        float bz = 9; int w = -1; for (int i = 0; i < 46; i++) { float z = s[i, 6]; if (z < 0 || z > bz) continue; float a = E(i, 0, 2, u, v), b = E(i, 2, 4, u, v), c = E(i, 4, 0, u, v); if (a > 0 == b > 0 && b > 0 == c > 0) { bz = z; w = i; float mi = Math.Min(Math.Abs(a), Math.Min(Math.Abs(b), Math.Abs(c))); if (mi < .010f) w += 100; } }
        if (w >= 100) return new Col(0, 0, bz); if (w >= 0) return new Col(H(w, 11, t / 5) > .5f ? 1 : .5f, 0, bz); float r = Hy(u, v); return new Col(1.15f - r * (1.5f - 1.4f * t / n), 1, 20);
    }
    float E(int i, int a, int b, float u, float v) { float x = s[i, a], y = s[i, a + 1], X = s[i, b] - x, Y = s[i, b + 1] - y; return ((u - x) * Y - (v - y) * X) / (Hy(X, Y) + 1e-6f); }
}
// ---------------------------------------------------------------- running, in the ice
class Run : Scene
{
    Man h; public override int Css(int row) { return 1; } float z0;
    public override void Init() { h = new Man(); z0 = t * .17f; h.o = new V(0, 0, z0); h.Run(t * .42f); far = 26; ink = true; bool side = t < n / 2; float q = t / n; if (side) Look(new V(-3.0f, .75f, z0 + 1.7f - q * 2), new V(0, .98, z0 + .2f), .05f); else Look(new V(1.5f - (q - .5f) * 3.4f, .36f + (q - .5f), z0 + 3.1f - (q - .5f) * 1.9f), new V(0, 1.02, z0), -.10f); zoom = 1.95f; }
    public override float Map(V p, ref int m)
    {
        float d = h.Map(p, ref m), e = p.y - .05f * Fb(p.x * 2, 0, p.z * 2); if (e < d) { d = e; m = 1; }
        for (int s = 0; s < 2; s++) { float x = s == 0 ? p.x - 2.3f : p.x - 4.2f; if (t >= n / 2 && s == 0) x = Math.Abs(p.x) - 2.2f; float zz = 1.55f + s, c = Fl(p.z / zz), q = p.z - c * zz - zz / 2 + (H(c, s) - .5f) * .5f; float yy = p.y; float r = .10f + .34f * (float)Math.Pow(Math.Abs(yy - 1.5f - H(c, 3)) / 2.2f, 1.6f); e = (Hy(x - (H(c, s + 5) - .5f) * .6f, q) - Math.Min(r, .8f)) * .7f; if (e < d) { d = e; m = 2; } }
        e = 5.6f - Math.Abs(p.x); if (e < d) { d = e; m = 3; } return d;
    }
    public override Col Shade(float u, float v)
    {
        V rd = Ray(u, v); float d; int m; if (!Hit(rd, out d, out m)) return new Col(1, 0, 40); V p = ro + rd * d, q = Norm(p, .012f); float l = Cl(.4f + .6f * V.D(q, new V(-.45, .75, .5).N)), f = Cl((d - 5) / 18); if (m > 10) return Man.Skin(m, l, d);
        float s = m == 1 ? Hy(p.x, p.z - z0) < .55f ? .25f : Fb(p.x * 1.2f, 0, p.z * 3) > .56f ? .55f : 1 : m == 2 ? .10f + .75f * l * (.7f + .5f * Fb(p.x * 2, p.y * 3, p.z * 2)) : .8f; return new Col(Mix(s, 1, f), 0, d);
    }
}
class Leap : Scene                                                                                // over the gap, at us
{
    Man h; public override int Css(int row) { return 0; }
    public override void Init() { h = new Man(); float q = k; h.o = new V(-1.5f + 1.5f * q, .1f + 2.6f * q - 2.3f * q * q, 5.6f - 6.3f * q * (.55f + .45f * q)); h.turn = 3.1416f - .25f; h.hipL = 1.15f; h.kneeL = 1.5f; h.hipR = -.55f; h.kneeR = .5f; h.lean = .35f; h.shR = 1.35f; h.elR = .15f; h.shL = -1.2f; h.elL = .6f; h.Set(); Look(new V(.3, .5, -1.7), h.o + new V(.1, .95, .6), .16f - .26f * q); zoom = 1.75f; far = 40; }
    public override float Map(V p, ref int m) { float d = h.Map(p, ref m); float w = 5.5f + 1.2f * Fb(p.y * .5f, p.z * .5f, 1), e = (w - Math.Abs(p.x)) * .7f; if (e < d) { d = e; m = 1; } float zc = Md(p.z, 5) - 2.5f; e = Box(new V(Math.Abs(p.x) - 5, p.y + 1.6f - 2.2f * H(Fl(p.z / 5), p.x > 0 ? 1 : 2), zc), 2.2f, .35f, 1.5f, .1f); if (e < d) { d = e; m = 2; } return d; }
    public override Col Shade(float u, float v)
    {
        V g = h.Gun - ro; float gz = V.D(g, fw), gx = V.D(g, rt) / gz * zoom, gy = V.D(g, up) / gz * zoom; if (t % 12 < 4 && gz > .2f) { float a = (float)Math.Atan2(v - gy, u - gx), r = Hy(u - gx, v - gy) * gz; if (r < .55f + .35f * S(a * 7 + t)) return new Col(1.1f - r * .7f, 1, .5f); }
        V rd = Ray(u, v); float d; int m; if (!Hit(rd, out d, out m)) return new Col(.15f + .7f * Cl(.5f - 1.2f * Hy(u, v)), 1, 60); V p = ro + rd * d, q = Norm(p, .012f); float l = Cl(.35f + .75f * V.D(q, new V(.4, .7, -.6).N)); if (m > 10) return Man.Skin(m, l, d); float f = Cl(1 - d / 30);
        return m == 2 ? new Col(q.y > .5f ? .95f * f : .3f * f, 0, d) : new Col((.10f + .5f * l * Fb(p.x, p.y * 2, p.z)) * f + .55f * Cl(-p.y / 4 - .1f), p.y < -1.5f ? 1 : 0, d);
    }
}
// ---------------------------------------------------------------- the hearth
class Light : Scene
{
    Man h; const int CATCH = 84; float fire, warm; V he = new V(0, 0, 0); float row0;
    public override void Init() { h = new Man(); h.o = new V(-1.55, 0, -3.1); h.turn = .46f; h.shR = 1.45f; h.elR = .1f; h.shL = .25f; h.elL = .4f; h.hipL = .3f; h.kneeL = .1f; h.hipR = -.25f; h.kneeR = .1f; h.Set(); fire = Ease((t - CATCH) / 40f); warm = Ease((t - CATCH - 6) / 34f); float q = Ease(k); Look(new V(-3.1f + 1.9f * q, 1.25f + .35f * q, -5.6f + .2f * q), new V(-.35f + .3f * q, 1.40f, 0), .04f); zoom = 1.6f; far = 30; ink = warm < .02f; row0 = 25; }
    public override int Css(int row) { return Math.Abs(row - row0) < warm * 45 - .5f ? 0 : 1; }
    public override float Map(V p, ref int m)
    {
        float d = h.Map(p, ref m), e = p.y - .06f * Fb(p.x * 2, 0, p.z * 2); if (e < d) { d = e; m = 1; } float r = Hy(p.x, p.z); e = Math.Max(Math.Abs(p.y - .32f) - .32f, Math.Abs(r - .82f + .15f * p.y) - .16f) * .8f; if (e < d) { d = e; m = 4; }
        for (int i = 0; i < 3; i++) { float a = i * 2.094f + .5f; V b = new V(C(a) * 1.05, 0, S(a) * 1.05); e = Cap(p, b, new V(C(a) * .8, 1.9, S(a) * .8), .13f, .06f); if (e < d) { d = e; m = 4; } }
        float w = Mix(1, .25f, warm); e = (5.2f + .8f * S(p.y * 1.7f + p.z) * w - Hy(p.x, p.z * .8f) - 1.1f * Fb(p.x * 1.2f, p.y * (.5f + .8f * warm), p.z * 1.2f)) * .5f; if (p.z < -1) e = Math.Max(e, 0) + (-1 - p.z) * .4f + .1f; if (e < d) { d = e; m = 2; }
        float ix = Fl(p.x / 1.1f), iz = Fl(p.z / 1.1f), il = H(ix, iz, 8); if (il > .45f && Hy(ix + .5f, iz + .5f) > 1.7f && iz > -2) { V q = new V(p.x - ix * 1.1f - .55f, p.y, p.z - iz * 1.1f - .55f); if (warm < .98f) { float len = 2.4f * (il - .4f) * (1 - warm), yy = 4.6f - p.y; e = (yy < len ? Hy(q.x, q.z) - .26f * (1 - yy / len) : Hy(Hy(q.x, q.z), yy - len)) * .8f; if (e < d) { d = e; m = 3; } } if (warm > .02f && iz > -2) { float g = warm * (il - .3f) * 1.7f; float bend = .18f * S(p.y * 3 + ix + t * .08f); e = (p.y < g * 1.5f ? Hy(q.x - bend, q.z) - .05f : 9); V bl = q - new V(.18 * S(g * 4.5f + ix + t * .08f), g * 1.5, 0); e = Math.Min(e, bl.L - .34f * g) * .8f; if (e < d) { d = e; m = 5; } } }
        return Math.Min(d, .45f);
    }
    public override Col Shade(float u, float v)
    {
        V rd = Ray(u, v); float d; int m; bool hit = Hit(rd, out d, out m);
        // the bolts (whoever stands before them hides them)
        for (int i = 0; i < 4; i++) { float q = (t - 22 - i * 16) / 7; if (q < 0 || q > 1.9f) continue; V g = h.Gun, a = g + (new V(0, .7, 0) - g) * Math.Min(1, q) - ro; float z = V.D(a, fw), r = Hy(u - V.D(a, rt) / z * zoom, v - V.D(a, up) / z * zoom) * z; float w = q > 1 ? (2.2f - 1.9f * (q - 1)) * (.72f + .28f * S(7 * (float)Math.Atan2(v - V.D(a, up) / z * zoom, u - V.D(a, rt) / z * zoom) + i)) : .17f; if (hit && m > 10 && d * V.D(rd, fw) < z - .1f) continue; if (r < w) return new Col(q > 1 ? .7f : 1, 1, .5f); if (r < w * 1.5f) return new Col(3, 2, .5f); }
        if (!hit) d = far;
        if (fire > 0) { V a = he - ro; float z = V.D(new V(a.x, 0, a.z), new V(fw.x, 0, fw.z).N); float s = -V.D(ro, new V(fw.x, 0, fw.z).N) / V.D(rd, new V(fw.x, 0, fw.z).N); if (s > 0 && s < d + .9f) { V p = ro + rd * s; float x = V.D(p, rt), y = p.y - .35f, hh = 4.2f * fire * (.9f + .1f * S(t * .7f)); if (y > 0 && y < hh) { float wd = 1.25f * (1 - y / hh) * (.6f + .8f * Cl(y * 2)) * (.7f + .3f * fire); float nx = x + (Fb(x * 1.6f, y * 1.4f - t * .16f, t * .05f) - .5f) * 1.3f * Cl(y); float f = 1 - Math.Abs(nx) / (wd + .02f); if (f > .06f) return new Col(.42f + f * .85f, 1, s); } } }
        if (!hit) return new Col(warm > .5f ? .1f : 1, 0, 40); V P = ro + rd * d, N = Norm(P, .014f); float l = Cl(.4f + .6f * V.D(N, new V(-.4, .75, -.5).N)); V to = new V(0, 1.4, 0) - P; float lf = fire * Cl(V.D(N, to.N) * .9f + .25f) * 6.0f / (1.5f + to.L * to.L); float w2 = warm; if (m > 10) { Col c = Man.Skin(m, l, d); float ri = 1 - Math.Abs(V.D(N, rd)); c.v = Mix(c.v, .22f + .25f * l + 1.6f * fire * ri * ri * ri + .7f * fire * Cl(V.D(N, to.N)), w2); return c; }
        float cold = m == 1 ? .72f + .2f * Fb(P.x * 3, 0, P.z * 3) : m == 2 ? .30f + .62f * l * (.6f + .8f * Fb(P.x * 2, P.y, P.z * 2)) : m == 3 ? .5f + .5f * l : m == 4 ? .10f + .35f * l : .5f; if (m == 1 && Hy(P.x + 1.55f, P.z + 3.1f) < .5f) cold = .25f;
        float hot = m == 1 ? .02f + .62f * lf * (.5f + Fb(P.x * 4, 0, P.z * 4)) : m == 2 ? .0f + .9f * lf * (.3f + 1.2f * Fb(P.x * 3, P.y * 3, P.z * 3)) : m == 5 ? .36f + .9f * lf : .10f + .8f * lf; bool re = m == 4 || m == 1 && lf > .75f; return new Col(Mix(cold, hot, w2), re ? 1 : 0, d);
    }
}
// ---------------------------------------------------------------- something looks at us out of the ice
class Eye : Scene
{
    public override int Css(int row) { return 1; } float o, px, py; float[,] cr;
    public override void Init() { o = Ease((t - 22) / 14); if (t > 60 && t < 68) o *= .15f + .85f * Math.Abs(t - 64) / 4; px = t < 48 ? -.05f : t < 53 ? Mix(-.05f, .30f, (t - 48) / 5) : t < 72 ? .30f : Mix(.30f, 0, Cl((t - 72) / 4)); py = -.03f; cr = new float[40, 4]; int c = 0; for (int i = 0; i < 8; i++) { float a = i * .785f + .3f, x = -.9f, y = .5f; for (int j = 0; j < 5; j++) { float l = .3f + .3f * H(i, j, 7), b = a + (H(i, j, 3) - .5f) * 1.2f; cr[c, 0] = x; cr[c, 1] = y; x += C(b) * l; y += S(b) * l; cr[c, 2] = x; cr[c++, 3] = y; } } }
    public override Col Shade(float u, float v)
    {
        for (int i = 0; i < 40; i++) if (Seg(u, v, cr[i, 0], cr[i, 1], cr[i, 2], cr[i, 3]) < .013f) return new Col(0, 2, 1); float z = 1 + .12f * k; u /= z; v /= z; float a = u * .97f - v * .15f, b = v + u * .12f, L = .60f * (1 - a * a / 1.05f), up_ = L * (.95f * o + .02f), dn = -L * (.72f * o + .02f); bool in_ = Math.Abs(a) < 1.02f && b < up_ && b > dn;
        if (in_) { float x = a - px, y = b - py, r = Hy(x, y); float slit = .035f + .05f * (1 - o) + .035f * S(t * .21f) * (o); if (Math.Abs(x) < slit * 1.6f * (float)Math.Sqrt(Math.Max(0, 1 - y * y / .16f)) + .004f && Math.Abs(y) < .4f) return new Col(2, 2, 1); if (Hy(x + .13f, y - .17f) < .06f) return new Col(0, 2, 1); if (r < .44f) { float s = S((float)Math.Atan2(y, x) * 15 + r * 6) * .5f + .5f; return new Col(.42f + .35f * s + (r < .2f ? .3f : 0) - (r > .39f ? .5f : 0), 1, 1); } if (b > up_ - .07f) return new Col(2, 2, 1); return new Col(.95f - .3f * Cl(Math.Abs(a) * 1.3f - .4f) - (Math.Abs(S(a * 13 + b * 9)) < .10f ? .3f : 0), 0, 1); }
        float e = b > 0 ? b - up_ : dn - b; if (e < .045f) return new Col(2, 2, 1); float sc = S(e * 30 + 2 * Fb(a * 4, b * 4, 1)) * .5f + .5f; float sk = .10f + .42f * sc * Cl(1 - e * .9f) + .2f * Fb(a * 6, b * 6, 0); float ice = Fb(u * 2.2f, v * 2.2f, 5); return new Col(Mix(sk, .95f, Cl((ice - .42f) * 3 + Hy(u, v) * .55f - .35f)), 0, 1);
    }
}
// ---------------------------------------------------------------- twelve suits in their places; one lamp after another goes out
class Suits : Scene
{
    Man[] h; public override int Css(int row) { return 1; } float cx; public override void Init() { h = new Man[1]; h[0] = new Man(); h[0].gun = false; h[0].turn = 3.1416f; h[0].shL = .12f; h[0].shR = .12f; h[0].elL = h[0].elR = .2f; h[0].Set(); float q = Ease((t - 8) / (n - 40)); cx = Mix(1.2f, 11 * 1.7f, q); Look(new V(cx - 1.2f * (1 - q), 1.45, -3.3f + .7f * Ease((k - .8f) / .2f)), new V(cx, 1.32, 0), 0); zoom = 1.6f; far = 14; ink = true; }
    public override float Map(V p, ref int m) { int i = Math.Max(0, Math.Min(11, (int)Fl(p.x / 1.7f + .5f))); V q = new V(p.x - i * 1.7f, p.y, p.z); float d = 9, e; d = i == 11 || true ? h[0].Map(q, ref m) : 9; e = p.y; if (e < d) { d = e; m = 1; } e = .75f - p.z; if (e < d) { d = e; m = 2; } float wx = Math.Abs(q.x) - .85f; e = Box(new V(wx, p.y - 1.4f, p.z - .3f), .10f, 1.6f, .55f, .02f); if (e < d) { d = e; m = 3; } e = Box(new V(q.x, p.y - 2.45f, p.z - .2f), .9f, .16f, .6f, .02f); if (e < d) { d = e; m = 3; } return d; }
    public override Col Shade(float u, float v)
    {
        V rd = Ray(u, v); float d; int m; if (!Hit(rd, out d, out m)) return new Col(1, 0, 20); V p = ro + rd * d, q = Norm(p, .01f); int i = Math.Max(0, Math.Min(11, (int)Fl(p.x / 1.7f + .5f))); float off = 30 + i * (n - 70) / 12f; bool on = i == 11 || t < off || t < off + 9 && H(t, i) > .5f; float l = Cl(.4f + .6f * V.D(q, new V(-.3, .7, -.65).N));
        if (m > 10) { Col c = Man.Skin(m, l, d); if (!on) { c.r = 0; c.v = m == 12 ? 0 : .36f + .2f * l; } return c; } float s = m == 1 ? .6f : m == 2 ? .85f : .25f + .3f * l; if (m == 2) s = on ? 1 : .0f; if (m == 1) s = on ? (Math.Abs(p.x - i * 1.7f) < .7f ? 1 : .5f) : .25f; if (m == 3) s = on ? .5f : .12f; return new Col(s, 0, d);
    }
    public override void After(byte[] o) { for (int i = 0; i < 12; i++) { V a = new V(i * 1.7f, 2.46, -.42) - ro; float z = V.D(a, fw); int x = (int)(64 + V.D(a, rt) / z * zoom * 48), y = (int)(cy - V.D(a, up) / z * zoom * 32); string s = (i + 1).ToString(); int w = s.Length * 4 - 1; for (int j = 0; j < s.Length; j++) for (int r = 0; r < 5; r++) for (int c = 0; c < 3; c++) if ((D[s[j] - '0'][r] >> (2 - c) & 1) == 1) { int X = x - w / 2 + j * 4 + c, Y = y - 2 + r; if (X >= 0 && X < 128 && Y >= 0 && Y < 48) o[Y * 128 + X] = (byte)(i == 11 ? 3 : 0); } } }
    static readonly int[][] D = { new[] { 7, 5, 5, 5, 7 }, new[] { 2, 6, 2, 2, 7 }, new[] { 7, 1, 7, 4, 7 }, new[] { 7, 1, 3, 1, 7 }, new[] { 5, 5, 7, 1, 1 }, new[] { 7, 4, 7, 1, 7 }, new[] { 7, 4, 7, 5, 7 }, new[] { 7, 1, 1, 2, 2 }, new[] { 7, 5, 7, 5, 7 }, new[] { 7, 5, 7, 1, 7 } };
}
class Helm : Scene                                                                                // the helmet, and a fire in its glass
{
    Man h; public override void Init() { h = new Man(); h.gun = false; h.look = .5f - .55f * Ease(k); h.Set(); far = 12; Look(new V(-.40f + .3f * k, 1.80f, 1.30f - .42f * Ease(k)), new V(0, 1.70, 0), .06f - .08f * k); zoom = 1.6f; } public override int Css(int row) { return 0; }
    public override float Map(V p, ref int m) { return h.Map(p, ref m); }
    public override Col Shade(float u, float v)
    {
        V rd = Ray(u, v); float d; int m; if (!Hit(rd, out d, out m)) { float s = v * 5 + t * .07f; float fl = Fb(u * 4, v * 4 - t * .02f, 3); if (H(Fl(u * 30), Fl(v * 20 - t * .35f)) > .985f) return new Col(1, 1, 9); return new Col(fl * .55f - .15f + .25f * Cl(-v), 1, 9); } V p = ro + rd * d, q = Norm(p, .006f); float l = Cl(.12f + .88f * V.D(q, new V(-.65, .35, .55).N)), fk = .85f + .15f * S(t * .9f);
        if (m == 12) { V e = Ry(p - h.Head, -h.look); float x = e.x * 5.2f + .15f, y = (e.y + .115f) * 5.0f; if (S((e.x * .9f + e.y) * 13 + 2.4f) > .965f) return new Col(1, 0, d); float hh = 1.05f * fk; if (y > 0 && y < hh) { float w = .5f * (1 - y / hh) * (.6f + .9f * Cl(y * 2)); float nx = x + (Fb(x * 3, y * 3 - t * .16f, 1) - .5f) * .7f * y; float f = 1 - Math.Abs(nx) / (w + .02f); if (f > .05f) return new Col(.42f + f * .8f, 1, d); } return new Col(y < 0 ? .3f : .03f, 1, d); }
        if (m == 14) return new Col(.35f + .5f * l, 1, d); return new Col(.06f + 1.0f * l * fk, 0, d);
    }
}
// ---------------------------------------------------------------- a land that thaws
class Valley : Scene
{
    float w, z0; public override int Css(int row) { return row < 50 * Ease((t - 92) / 30) ? 0 : 1; }
    public override void Init() { w = Ease((t - 88) / 46); z0 = t * .11f; far = 34; Look(new V(.9f * S(t * .02f), 2.0f + .4f * S(t * .015f), z0), new V(1.2f * S(t * .02f + .8f), 1.55f, z0 + 6), .06f * S(t * .02f + 1)); zoom = 1.25f; step = .8f; maxs = 100; }
    float G(float x, float z) { return 1.5f * Cl((Math.Abs(x) - 1.3f) / 3) + .9f * Fb(x * .55f, 0, z * .55f) * Cl(Math.Abs(x) - .8f); }
    public override float Map(V p, ref int m)
    {
        float g = G(p.x, p.z), d = (p.y - g) * .75f; m = 1; if (d > 4.5f) return d - 3.5f + .5f; float e = p.y - .22f - (w > 0 ? .03f * S(p.z * 5 + t * .25f) * w : 0); if (e < d) { d = e; m = 2; }
        float s = 1.9f, ix = Fl(p.x / s), iz = Fl(p.z / s), h = H(ix, iz, 1); float cx = ix * s + s / 2 + (h - .5f) * .7f, cz = iz * s + s / 2 + (H(ix, iz, 2) - .5f) * .7f; if (Math.Abs(cx) > 1.7f && h > .22f)
        {
            float gy = G(cx, cz), x = p.x - cx, y = p.y - gy, z = p.z - cz, r = Hy(x, z), big = 1.1f + 1.3f * H(ix, iz, 3);
            if (w < .98f) { float hh = big * 1.25f * (1 - w); e = (r * .9f + (y - hh) * .32f) * .85f; float a = Math.Abs(Md((float)Math.Atan2(z, x) / 1.0472f, 1) - .5f); e = Math.Max(e + .12f * a * r, -y) ; if (y > hh + .4f) e = Hy(r, y - hh); if (e < d) { d = e; m = 3; } }
            if (w > .02f) { float q = big * w; float sw = .10f * S(t * .07f + ix) * y; e = y < q ? Hy(x - sw, z) - .09f : 9; if (e < d) { d = e; m = 4; } V c = new V(x - sw, y - q, z); e = c.L - .72f * q * .62f; V c2 = c - new V(.35 * q * S(h * 40), -.18 * q, .3 * q * C(h * 40)); e = Sm(e, c2.L - .32f * q, .15f); e -= .05f * S(p.x * 9) * S(p.y * 9) * S(p.z * 9); e *= .8f; if (e < d) { d = e; m = 5; } }
        }
        return Math.Min(d, .5f);
    }
    public override Col Shade(float u, float v)
    {
        V rd = Ray(u, v); float d; int m; bool hit = Hit(rd, out d, out m); float sky = Mix(.95f - .3f * Cl(v), .0f + .35f * Cl(.55f - v), w); if (!hit) { if (w > .3f && Hy(u - .55f, v - .52f) < .17f * w) return new Col(1, 1, 90); return new Col(sky, w > .5f && v < .4f ? 1 : 0, 90); }
        V p = ro + rd * d, q = Norm(p, .012f + d * .002f); float l = Cl(.3f + .7f * V.D(q, new V(.5, .7, .2).N)), f = Cl((d - 4) / 26); float cold = m == 1 ? .70f + .3f * l : m == 2 ? (Math.Abs(S(p.x * 4 + 3 * Fb(p.x, 0, p.z))) < .12f ? .3f : .62f) : .05f + .85f * l * l; float hot = m == 1 ? .28f + .4f * l * Fb(p.x * 5, 0, p.z * 5) * 1.6f : m == 2 ? (S(p.z * 7 + t * .4f + 5 * Fb(p.x * 2, 0, p.z)) > .55f ? .5f : .04f) : m == 4 ? .3f : .22f + .85f * l * (.6f + .6f * Fb(p.x * 6, p.y * 6, p.z * 6)); if (w > .5f && m == 5 && H(Fl(p.x * 7), Fl(p.y * 7), Fl(p.z * 7)) > .94f) return new Col(3, 2, d); return new Col(Mix(Mix(cold, .97f, f), Mix(hot, .02f, f), w), 0, d);
    }
}
// ---------------------------------------------------------------- somebody in the ice, in our suit
class Iceman : Scene
{
    Man h; public override int Css(int row) { return 1; } float lamp; public override void Init() { h = new Man(); h.gun = false; h.turn = 3.1416f + .25f; h.shR = 2.35f; h.elR = .25f; h.shL = .5f; h.elL = .9f; h.look = .1f; h.hipL = .25f; h.kneeL = .3f; h.Set(); far = 10; float q = Ease(k * 1.15f); Look(new V(1.0f - .95f * q, 1.25f + .35f * q, -3.7f + 1.7f * q), new V(0, 1.18f + .32f * q, 0), .05f - .08f * q); zoom = 1.5f; ink = true; lamp = Ease((t - 20) / 50); }
    public override float Map(V p, ref int m) { float d = h.Map(p, ref m), e = 1.3f - p.z; if (e < d) { d = e; m = 1; } return d; }
    public override Col Shade(float u, float v)
    {
        V rd = Ray(u, v); float s = (-.62f - ro.z) / rd.z; V a = ro + rd * s; float cra = Math.Abs(Fb(a.x * 1.5f + 9, a.y * 1.5f, 2) - .5f); if (cra < .012f) return new Col(1, 2, .5f); float fr = Fb(a.x * 2.6f, a.y * 2.6f, 7); float r = Hy(a.x - .05f, a.y - 1.4f); float hole = .45f + .75f * lamp; if (r > hole + (fr - .5f) * .8f) return new Col(.84f + .5f * (Fb(a.x * 8, a.y * 8, 1) - .5f) + .3f * Cl(r - hole), 0, .5f);
        float d; int m; if (!Hit(rd, out d, out m)) return new Col(.5f, 0, 10); V p = ro + rd * d, q = Norm(p, .01f); float l = Cl(.4f + .6f * V.D(q, new V(-.4, .6, -.7).N)); if (m == 1) return new Col(.12f, 0, d); Col c = Man.Skin(m, l, d); if (m == 12) { V e = Ry(p - h.Head, -h.turn - h.look); return new Col(S((e.x + e.y) * 15 + 1) > .95f ? 1 : .05f, 0, d); } if (m != 14) c.v = .25f + .6f * l; return c;
    }
}
// ---------------------------------------------------------------- footprints, and far off a fire that is not ours
class Prints : Scene
{
    public bool him; Man h; public override int Css(int row) { return 1; }
    public override void Init() { far = 40; float q = Ease(k); Look(new V(.35f, .95f + .3f * q, -1 + 7.5f * k), new V(.1f, .6f + .2f * q, 14), .02f); zoom = 1.45f; ink = true; if (him) { h = new Man(); h.o = new V(-.75f, 0, 1.4f + t * .048f + 5 * k); h.gun = true; h.Walk(t * .24f); } }
    float Foot(float x, float z) { float c = Fl(z / .75f), side = Md(c, 2) < 1 ? -1 : 1; float fx = x + .1f - side * .17f, fz = z - c * .75f - .37f; return Hy(fx * 1.7f, fz) - .25f; }
    public override float Map(V p, ref int m)
    {
        float d = 9, e; if (h != null) d = h.Map(p, ref m); float f = Foot(p.x, p.z), g = .10f * Fb(p.x * .8f, 0, p.z * .8f) * Cl(Math.Abs(p.x) - .3f); e = (p.y - g + (f < 0 && p.z < 19 ? .05f : 0)) * .8f; if (e < d) { d = e; m = f < 0 && p.z < 19 ? 5 : 1; }
        float zz = 3.2f, c = Fl(p.z / zz); V q = new V(Math.Abs(p.x) - 2.6f, p.y, p.z - c * zz - 1.6f); e = Hy(q.x + (.35f - .7f * H(c, p.x > 0 ? 1 : 2)), q.z) - (.28f + .10f * (float)Math.Pow(Math.Abs(p.y - 1.6f), 1.7f)); e *= .7f; if (e < d) { d = e; m = 2; } e = 4.2f - Math.Abs(p.x); if (e < d) { d = e; m = 3; } e = 4.6f - p.y - .5f * Fb(p.x, p.z, 1); if (e < d) { d = e; m = 3; }
        if (p.z > 18) { e = Math.Max(21 - p.z, -Math.Max(Hy(p.x, Math.Max(0, p.y - 1.4f)) - 1.15f, -p.y)); if (e < d) { d = e; m = 4; } } return d;
    }
    public override Col Shade(float u, float v)
    {
        V rd = Ray(u, v); float d; int m; bool hit = Hit(rd, out d, out m); if (!hit || m == 4 && ro.z + rd.z * d > 21.5f) { d = 30; hit = false; } if (rd.z > 0) { float s = (22 - ro.z) / rd.z; if (s < d + 8) { V p = ro + rd * s; float y = p.y - .1f, hh = 1.9f * (.9f + .1f * S(t * .8f)); if (y > 0 && y < hh) { float w = .62f * (1 - y / hh) * (.6f + .9f * Cl(y * 2)); float nx = p.x + (Fb(p.x * 2, y * 2 - t * .15f, 1) - .5f) * .7f * y; float f = 1 - Math.Abs(nx) / (w + .02f); if (f > .04f) return new Col(f > .5f ? 0 : 3, 2, s); } } }
        if (!hit) return new Col(2, 2, 40); V P = ro + rd * d, N = Norm(P, .012f + d * .001f); float l = Cl(.45f + .55f * V.D(N, new V(-.4, .75, -.4).N)), fo = Cl((d - 6) / 26); if (m > 10) return Man.Skin(m, l, d); float glow = Cl(1.35f - (new V(0, .5, 21) - P).L / 9) * (.8f + .2f * S(t * .8f)); if (m == 5) return new Col(.12f, 0, d); if (glow > .25f && N.y + (-N.z) > .3f) return new Col(Cl(.45f + glow * .3f), 1, d);
        float c = m == 1 ? 1.0f : m == 2 ? .12f + .7f * l : m == 4 ? .15f + .2f * l : .5f + .3f * l; return new Col(Mix(c, .75f, fo), 0, d);
    }
}
class Leave : Prints { public override void Init() { him = true; base.Init(); } }
// ---------------------------------------------------------------- waking: the glass before our eyes, then the lid goes
class Lid : HallS
{
    float g; public override void Init() { far = 40; Look(new V(-1.4, 1.45f + .15f * Ease((t - 90) / 50), 1), new V(3, 1.7f, 1.0f + 2.5f * Ease((t - 96) / 60)), .10f * S(t * .03f)); zoom = 1.1f; g = 30 * Ease((t - 74) / 34); lamp = t < 74 ? .35f + .65f * Ease((t - 14) / 40) * (t > 24 && t < 32 && H(t) > .5f ? .4f : 1) : 1; ink = true; }
    public override Col Shade(float u, float v)
    {
        float y = v * 32; float bl = t < 14 ? 0 : t < 22 ? (t - 14) / 8 : t < 34 ? 1 - .9f * Cl(1 - Math.Abs(t - 28) / 4) : 1; if (Math.Abs(v) > .92f * bl * (1 - .25f * u * u)) return new Col(2, 2, .1f);
        bool glass = y < 24 - g * 1.9f; if (glass) { float e = Math.Abs(y - (24 - g * 1.9f)); if (g > 0 && e < 2) return new Col(e < 1 ? 0 : 2, 2, .1f); float f = Fb(u * 3.5f + 2, v * 3.5f, 4) + .42f * Hy(u, v); if (f > 1.02f - .35f * Cl(1 - t / 60f)) return new Col(.7f + .7f * (Fb(u * 12, v * 12, 1) - .5f), 0, .1f); if (Math.Abs(S((u + v * .7f) * 2.2f + .8f)) < .03f) return new Col(1, 0, .1f); }
        V rd = Ray(u, v); float d; int m; if (Hit(rd, out d, out m)) return HallSkin(rd, d, m); return new Col(lamp, 0, 60);
    }
}
static class Go
{
    static int Main(string[] a)
    {
        var ty = Type.GetType(a[0]); int f = int.Parse(a[1]), c = int.Parse(a[2]); float n = float.Parse(a[3]); var o = new byte[c][]; Parallel.For(0, c, new ParallelOptions { MaxDegreeOfParallelism = a.Length > 5 ? int.Parse(a[5]) : 6 }, i => { var s = (Scene)Activator.CreateInstance(ty); s.t = f + i; s.n = n; o[i] = s.Paint(); });
        using (var w = File.Create(a[4])) foreach (var b in o) w.Write(b, 0, b.Length); return 0;
    }
}
