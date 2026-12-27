// Finds the keys that take her from where she is to somewhere else: the game's own running, jumping, climbing, swimming and flying (game.asm hero, moth.asm), picture by picture.
// tests/whole.py talks to it, a line at a time:   world FILE | goal X Y RX RY | path x y vx vy hyf mode curl twice dust jheld wet got  ->  keys, a letter a picture, and where she then is.
// FILE (tests/whole.py): the cells, which platform each place belongs to, who reaches whom (tools/prove.py).  The platforms say which way is nearer; from one to the next all her moves are tried
using System; using System.IO; using System.Text; using System.Collections.Generic;
class Pilot {
    const int W = 1024, CHT = 288, H = CHT * 4; const int U = 1, D = 2, L = 4, R = 8, J = 32;
    static byte[] c; static int[] comp; static List<int>[] back; static int[] dist; static int n, gx, gy, rx, ry; static int got;
    struct S { public short x, y, vy; public sbyte vx; public byte hyf, mode, curl, twice, drop, coy, jbuf, under, wet, dust, prev, leap; public int from; public byte key; public ushort t; }
    static int Cell(int x, int y) { if (x < 0 || y < 0) return 1; x >>= 2; y >>= 2; return x >= W || y >= CHT ? 1 : c[y * W + x]; }
    static bool Stops(int k) { return k == 1 || k >= 6; }
    static bool Two(int x, int y) { return Stops(Cell(x - 4, y)) || Stops(Cell(x + 3, y)); }
    static bool Fits(int x, int y, int b) { y--; while (true) { if (Two(x, y)) return false; if (b < 5) break; b -= 4; y -= 4; } if (b == 1) return true; return !Two(x, y - (b - 1)); }
    static bool One(ref S s, int x, int y) { int k = Cell(x, y); s.under = (byte)k; return k == 2 ? s.drop == 0 : Stops(k); }
    static bool Floor(ref S s, int x, int y) { return (y & 3) == 0 && (One(ref s, x - 4, y) || One(ref s, x + 3, y)); }
    static int Tall(ref S s) { return s.curl == 0 ? 15 : s.curl == 1 ? 11 : 7; }
    static bool HStep(ref S s, int d) { int nx = s.x + d, b = Tall(ref s); if (Fits(nx, s.y, b)) { s.x = (short)nx; return true; } if (s.mode != 0 || !Fits(nx, s.y - 4, b)) return false; s.y -= 4; s.x = (short)nx; return true; }
    static bool Fold(ref S s) { if (!Fits(s.x, s.y, 15)) return false; s.curl = 0; s.hyf = 0; s.vy = 0; s.mode = 1; return true; }
    static void Climb(ref S s, int h) {
        if (s.jbuf > 0) { s.jbuf = 0; s.mode = 1; s.vy = (short)((h & D) != 0 ? 0 : -0x480); return; }
        if ((h & U) != 0) { for (int i = 0; i < 3; i++) { if (Cell(s.x, s.y - 6) != 3 || !Fits(s.x, s.y - 1, 15)) break; s.y--; } }
        else if ((h & D) != 0) for (int i = 0; i < 3; i++) { if (Floor(ref s, s.x, s.y)) { s.mode = 0; return; } s.y++; }
        int d = (h & L) != 0 ? -2 : (h & R) != 0 ? 2 : 0; if (d != 0) HStep(ref s, d); if (Cell(s.x, s.y - 6) != 3) { s.mode = 1; s.vy = 0; }
    }
    static void Fly(ref S s, int h, int pressed) {
        if ((pressed & J) != 0 && Fold(ref s)) { s.jbuf = 0; return; }
        if (s.dust > 0) s.dust--; else if (Fold(ref s)) return;
        int d = (h & R) != 0 ? 2 : (h & L) != 0 ? -2 : 0; if (d != 0 && HStep(ref s, d)) HStep(ref s, d); int k;
        if ((h & U) != 0 && s.dust > 0) { for (int i = 0; i < 2; i++) { if (!Fits(s.x, s.y - 1, 7)) return; s.y--; } return; }
        if ((h & D) != 0 && (h & U) == 0) k = 3; else { if ((s.t & 1) != 0) return; k = 1; }
        for (; k > 0; k--) { if (Floor(ref s, s.x, s.y)) { s.dust = 75; if (Fold(ref s)) s.mode = 0; return; } s.y++; }
    }
    static int Vine(ref S s, int q) { foreach (int d in new int[] { 0, 4, -4 }) if (Cell(s.x + d, s.y - q) == 3) return s.x + d; return 0; }
    static void Step(ref S s, int h) {
        int pressed = h & ~s.prev; s.prev = (byte)h; s.t++; if (s.drop > 0) s.drop--; if (s.coy > 0) s.coy--; if (s.jbuf > 0) s.jbuf--; if ((pressed & J) != 0) s.jbuf = 4;
        int k = Cell(s.x, s.y - 5); if (k != 2) s.wet = (byte)(k == 4 ? 1 : 0);
        if (s.mode == 2) { Climb(ref s, h); return; } if (s.mode == 3) { Fly(ref s, h, pressed); return; }
        if ((h & U) != 0 && (h & J) == 0 && s.curl == 0) for (int q = 10; q < 30 && s.mode == 0 && s.wet == 0; q += 4) if (Vine(ref s, 6) == 0 && Vine(ref s, q) != 0) { s.jbuf = 4; s.leap = 1; break; }
        if ((h & U) != 0 && (h & J) == 0 && s.curl == 0 && Vine(ref s, 6) != 0) { s.x = (short)Vine(ref s, 6); s.mode = 2; s.vx = 0; s.hyf = 0; s.vy = 0; Climb(ref s, h); return; }
        if (s.mode == 0 && (h & D) != 0) s.curl = 1; else if (s.curl != 0 && Fits(s.x, s.y, 15)) s.curl = 0;
        int v = s.wet != 0 ? 2 : 4, b = 0; if (s.curl == 0 || s.mode != 0) b = (h & L) != 0 ? -v : (h & R) != 0 ? v : 0;
        if (s.vx != b) s.vx += (sbyte)(s.vx < b ? 2 : -2);
        for (int i = Math.Abs(s.vx) >> 1; i > 0; i--) if (!HStep(ref s, s.vx < 0 ? -2 : 2)) { s.vx = 0; break; }
        if (s.wet != 0 && (h & U) != 0 && s.vy >= 0) { k = Cell(s.x, s.y - 13); if (k == 2 || k == 4) s.jbuf = 1; }
        bool rise = false;
        if (s.mode == 0) {
            bool on = Floor(ref s, s.x, s.y); if (!on && Floor(ref s, s.x, s.y + 4)) { on = true; s.y += 4; }
            if (on) {
                s.dust = 75; s.twice = 1; if (s.jbuf == 0) { s.leap = 0; return; } s.jbuf = 0; if ((h & D) != 0) { if (s.under != 2) return; s.drop = 3; } else { if (s.curl != 0) return; s.vy = (short)(s.wet != 0 ? -0x400 : -0x5C0); s.coy = 0; }
                s.mode = 1; s.hyf = 0; rise = true;
            } else { s.mode = 1; s.coy = 3; s.vy = 0; s.hyf = 0; }
        }
        if (!rise) {
            if (s.wet != 0) {
                if (s.jbuf > 0) { s.jbuf = 0; s.vy = (short)(Cell(s.x, s.y - 13) == 4 ? -0x2C0 : -0x5C0); } s.vy += 0x30; if (s.vy > 0x180) s.vy = 0x180; Fall(ref s); return;
            }
            if (s.coy > 0 && s.jbuf > 0) { s.jbuf = 0; if (s.curl != 0) return; s.vy = -0x5C0; s.coy = 0; s.hyf = 0; }
            else {
                if ((pressed & J) != 0) { if ((got & 1) != 0 && s.twice != 0) { s.twice = 0; s.jbuf = 0; s.vy = -0x500; } else if ((got & 2) != 0 && s.dust > 0) { s.vx = 0; s.hyf = 0; s.vy = 0; s.mode = 3; s.curl = 2; return; } }
                if ((h & J) == 0 && !(s.leap != 0 && (h & U) != 0) && s.vy < -0x200) s.vy = -0x200;
            }
        }
        s.vy += 0x98; if (s.vy > 0x600) s.vy = 0x600; Fall(ref s);
    }
    static void Fall(ref S s) {
        int q = s.hyf + (s.vy & 255); s.hyf = (byte)q; int a = (s.vy >> 8) + (q >> 8); if (a == 0) return;
        if (a > 0) { for (; a > 0; a--) { if (Floor(ref s, s.x, s.y)) { s.mode = 0; s.vy = 0; return; } s.y++; } return; }
        for (int b = Tall(ref s); a < 0; a++) { int r = s.y - b - 1; if ((r & 3) == 3 && Two(s.x, r)) { s.vy = 0; return; } s.y--; }
    }
    static int Plat(ref S s) { int i = s.y * W + (s.x + 2 >> 2); if (s.x < 0 || s.y < 0 || i >= comp.Length) return -1; int k = comp[i]; if (k < 0) k = comp[s.y * W + (s.x >> 2)]; for (int r = 1; k < 0 && r < 4 && s.y >= r; r++) k = comp[i - r * W]; return k; }
    const int CAP = 1 << 21, HN = 1 << 23; static S[] q = new S[CAP]; static long[] seen = new long[HN]; static long gen = 0;
    static bool New(ref S s) {
        long k = (long)(s.x >> 2) | (long)s.y << 10 | (long)s.mode << 21 | (long)s.twice << 23 | (long)(s.mode == 3 ? s.dust >> 3 : s.mode == 1 ? 0 : (s.vy + 0x800) >> 8 & 15) << 24 | (long)(s.jbuf > 0 || s.coy > 0 ? 1 : 0) << 28 | (long)((s.prev & J) != 0 ? 1 : 0) << 29 | (long)(s.mode == 0 ? s.vx + 4 >> 1 : s.mode == 1 ? (s.vy + 0x800) >> (s.wet != 0 ? 5 : 7) & 127 : 0) << 30 | gen << 37;
        int i = (int)((ulong)(k * -7046029254386353131L) >> 41); while (true) { long o = seen[i]; if (o >> 37 != gen) { seen[i] = k; return true; } if (o == k) return false; i = i + 1 & HN - 1; }
    }
    static bool There(ref S s) { return Math.Abs(s.x - gx) <= rx && Math.Abs(s.y - gy) <= ry && s.mode != 1 && s.mode != 3; }
    // how far it is from every cell to the nearest place that is better, round the walls: where to look first
    static int[] hf = new int[W * CHT], bk = new int[8192], nx = new int[CAP], fq = new int[W * CHT];
    static void Field(int d0, bool goal) {
        for (int i = 0; i < hf.Length; i++) hf[i] = 1 << 20; int a = 0, b = 0;
        for (int y = 4; y < H; y++) for (int x = 0; x < W; x++) { int k = comp[y * W + x]; if (k < 0 || dist[k] >= d0) continue; if (dist[k] == 0 && (Math.Abs(x * 4 - gx) > rx + 3 || Math.Abs(y - gy) > ry)) continue; int c0 = (y - 1 >> 2) * W + x; if (hf[c0] != 0) { hf[c0] = 0; fq[b++] = c0; } }
        while (a < b) { int i = fq[a++], x = i % W, y = i / W, v = hf[i] + 1; for (int dy = -1; dy < 2; dy++) for (int dx = -1; dx < 2; dx++) { int X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= W || Y >= CHT) continue; int j = Y * W + X; if (hf[j] > v && !Stops(c[j])) { hf[j] = v; fq[b++] = j; } } }
    }
    static int Pri(ref S s) { int x = s.x >> 2, y = s.y - 6 >> 2; if (x < 0 || y < 0 || x >= W || y >= CHT) return 8191; int h = hf[y * W + x]; if (h > 1 << 19) h = Math.Min(hf[y * W + Math.Max(0, x - 1)], hf[Math.Min(CHT - 1, y + 1) * W + x]); return h > 1 << 19 ? 8000 : Math.Min(8000, s.t + h * 3 / 2); }
    static readonly int[] A0 = { L, R, J, J | L, J | R, 0 }, DIR = { 0, L, R };
    static string Path(S s) {
        gen++; int head = 0, tail = 1, best = -1; double cost = 1e9; s.from = -1; s.t = 0; int p0 = Plat(ref s); int d0 = p0 < 0 ? 9999 : dist[p0]; if (d0 == 9999 && p0 >= 0 && (s.mode == 0 || s.mode == 2)) return "none 0 9999"; q[0] = s; New(ref s); int[] ks = new int[24]; Field(d0 == 0 ? 1 : d0, d0 == 0); for (int i = 0; i < bk.Length; i++) bk[i] = -1; int f0 = Pri(ref s); bk[f0] = 0; nx[0] = -1; int past = 0;
        while (tail < CAP - 32) {
            while (f0 < 8192 && bk[f0] < 0) f0++; if (f0 >= 8192) break; head = bk[f0]; bk[f0] = nx[head]; if (best >= 0 && past++ > 400) break; S a = q[head]; int m = 0;
            if (a.mode == 0) { foreach (int k in A0) if ((k & J) == 0 || (a.prev & J) == 0) ks[m++] = k; if (a.under == 2 && (a.prev & J) == 0) ks[m++] = D | J; }
            else if (a.mode == 1) { bool up = a.vy < -0x200, may = (a.prev & J) == 0 && ((got & 1) != 0 && a.twice != 0 || (got & 2) != 0) && a.wet == 0; foreach (int d in DIR) { if (a.wet != 0) { ks[m++] = d; ks[m++] = d | U; } else { ks[m++] = d; if (up && (a.prev & J) != 0 || may) ks[m++] = d | J; } } }
            else if (a.mode == 2) { ks[m++] = U; ks[m++] = D; ks[m++] = L; ks[m++] = R; if ((a.prev & J) == 0) { ks[m++] = J | L; ks[m++] = J | R; ks[m++] = J; } }
            else { foreach (int d in DIR) { ks[m++] = d | U; ks[m++] = d; ks[m++] = d | D; } if ((a.prev & J) == 0) ks[m++] = J; }
            if (a.mode < 2 && Cell(a.x, a.y - 6) == 3) { ks[m++] = U; }
            for (int i = 0; i < m; i++) {
                S b = a; Step(ref b, ks[i]); if (Cell(b.x, b.y - 1) == 5 || b.y < 8 || !New(ref b)) continue; b.from = head; b.key = (byte)ks[i];
                if (b.mode != 1 && (b.mode != 3 || b.dust == 75 && a.dust < 74)) {      // (on a floor too low for her she stays a moth, with new dust)
                    bool th = There(ref b); int p = Plat(ref b); double v = th ? b.t - 100 : p >= 0 && dist[p] > 0 && dist[p] < d0 && dist[p] < 9999 ? b.t + 25 * dist[p] : 1e9; if (v < cost) { cost = v; best = tail; } }
                int f = Pri(ref b); nx[tail] = bk[f]; bk[f] = tail; if (f < f0) f0 = f; q[tail++] = b;
            }
        }
        if (best < 0) return "none " + tail + " " + d0; var o = new List<S>(); for (int i = best; i > 0; i = q[i].from) o.Add(q[i]); o.Reverse(); var sb = new StringBuilder("path"); foreach (S b in o) sb.Append(' ').Append((int)b.key).Append(',').Append(b.x).Append(',').Append(b.y).Append(',').Append(b.mode); return sb.ToString();
    }
    static void Main() {
        string l; while ((l = Console.ReadLine()) != null) {
            string[] a = l.Split(' ');
            if (a[0] == "world") {
                using (var f = new BinaryReader(new BufferedStream(File.OpenRead(l.Substring(6)), 1 << 20))) { c = f.ReadBytes(W * CHT); comp = new int[W * H]; var b = f.ReadBytes(W * H * 2); for (int i = 0; i < W * H; i++) comp[i] = BitConverter.ToInt16(b, 2 * i); n = f.ReadInt32(); int m = f.ReadInt32(); back = new List<int>[n]; for (int i = 0; i < n; i++) back[i] = new List<int>(); var fr = f.ReadBytes(m * 2); var to = f.ReadBytes(m * 2); for (int i = 0; i < m; i++) back[BitConverter.ToInt16(to, 2 * i)].Add(BitConverter.ToInt16(fr, 2 * i)); }
                Console.WriteLine("ok");
            } else if (a[0] == "goal") {
                gx = int.Parse(a[1]); gy = int.Parse(a[2]); rx = int.Parse(a[3]); ry = int.Parse(a[4]); dist = new int[n]; for (int i = 0; i < n; i++) dist[i] = 9999; var qu = new Queue<int>();
                for (int y = Math.Max(0, gy - ry); y <= Math.Min(H - 1, gy + ry); y++) for (int x = Math.Max(1, (gx - rx) / 4); x <= Math.Min(W - 1, (gx + rx) / 4); x++) { int k = comp[y * W + x]; if (k >= 0 && dist[k] != 0) { dist[k] = 0; qu.Enqueue(k); } }
                int s = qu.Count; while (qu.Count > 0) { int k = qu.Dequeue(); foreach (int j in back[k]) if (dist[j] == 9999) { dist[j] = dist[k] + 1; qu.Enqueue(j); } } Console.WriteLine("ok " + s);
            } else if (a[0] == "path") {
                var v = Array.ConvertAll(l.Substring(5).Split(' '), int.Parse); got = v[11]; var s = new S { x = (short)v[0], y = (short)v[1], vx = (sbyte)v[2], vy = (short)v[3], hyf = (byte)v[4], mode = (byte)v[5], curl = (byte)v[6], twice = (byte)v[7], dust = (byte)v[8], prev = (byte)(v[9] != 0 ? J : 0), wet = (byte)v[10] }; if (s.mode == 0) { Floor(ref s, s.x, s.y); }
                Console.WriteLine(Path(s));
            }
            Console.Out.Flush();
        }
    }
}
