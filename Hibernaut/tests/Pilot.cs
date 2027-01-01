// Finds the keys to press to get the hibernaut from here to there: the game's own way of moving (hero, in game.asm), done again, picture for picture, and a search.
// Commands on stdin, one a line, numbers apart by spaces; answers on stdout.
//   map W H FILE        cells, a byte each         rings x y x y ...        got P0 .. P9        avoid x0 x1 y0 y1 ...  (feet, in dots; the last not included)
//   boxes FILE N        N pictures of a guardian's (2048 bytes each) to be lived through, from the first picture on; boxes off
//   sim HEX             -> the state after each picture with these keys (a byte each)
//   state hx hy hyf hvx hvy hmode hface hside hcurl hwet hknock hdrop hcoy jbuf hwind hrun hdash hmant under blink held ringx ringy
//   plan x0 x1 y0 y1 how max   (how: 1 on a floor, 2 curled up, 4 not curled up, 8 standing still, 16 any)   -> "ok N HEX" or "none STATES"
//   live N              the keys that keep us alive for N pictures of the boxes
using System; using System.IO; using System.Collections.Generic; using System.Text;
struct S { public int x, y, yf, vx, vy, mode, face, side, curl, wet, knock, drop, coy, jb, wind, run, dash, mant, under, blink, held, rx, ry, flow, smash, zt, zx, zy, sel, sx, sy; }
static class Pilot {
    static byte[] M; static int W, H; static int[] rings = new int[0], avoid = new int[0]; static int[] got = new int[10]; static byte[] boxes; static int nbox; static S s0; static bool sky;
    static int Cell(int x, int y) { x >>= 2; y >>= 2; if (sky && y < 0) return 0; return x < 0 || y < 0 || x >= W || y >= H ? 1 : M[y * W + x]; }
    static bool Stops(int c) { return c == 1 || c >= 6 && c < 10; }
    static bool Wet(int c) { return c == 4 || c == 10 || c == 11; }
    static bool Two(int x, int y) { return Stops(Cell(x - 4, y)) || Stops(Cell(x + 3, y)); }
    static bool Fits(int x, int y, int b) { y--; for (;;) { if (Two(x, y)) return false; if (b < 5) { if (b == 1) return true; return !Two(x, y - (b - 1)); } b -= 4; y -= 4; } }
    static bool One(ref S s, int x, int y) { int c = Cell(x, y); s.under = c; if (c == 2 || c == 3 && Cell(x, y - 4) != 3) return s.drop == 0; return Stops(c); }
    static bool Floor(ref S s, int x, int y) { if ((y & 3) != 0) return false; return One(ref s, x - 4, y) || One(ref s, x + 3, y); }
    static int Tall(ref S s) { return s.curl == 0 ? 13 : 7; }
    static bool HStep(ref S s, int d) { int x = s.x + d; if (!Fits(x, s.y, Tall(ref s))) { if (s.mode != 0 || !Fits(x, s.y - 4, Tall(ref s))) return false; s.y -= 4; } s.x = x; return true; }
    static int Beside(ref S s, int d) { return Cell(s.x + (s.side == 0 ? 4 : -5), s.y + d); }
    static int Axis(int to, int at, int by, ref int c) { int d = to - at; if (d == 0) return at; c++; if (d > by) d = by; if (d < -by) d = -by; return at + d; }
    static void Leave(ref S s, int vy) { s.mode = 1; s.vy = vy; }
    static bool Grab(ref S s, int held) {
        if (got[3] == 0 || s.wet != 0 || s.mant != 0) return false; if (s.mode != 1 && (held & 1) == 0) return false; int k = held & 12; if (k == 0 || k == 12) return false;
        s.side = k == 8 ? 0 : 1; if (Beside(ref s, -6) != 6 || s.curl != 0) return false; s.mode = 3; s.vx = s.yf = s.wind = s.dash = s.run = s.knock = s.jb = s.vy = 0; s.face = s.side ^ 1; return true;
    }
    public static void Hero(ref S s, int held) {                                          // one picture
        int pressed = held & ~s.held; s.held = held; s.blink = s.blink + 1 & 255; s.smash = 0;
        if (s.mant > 0) { s.mant--; held |= s.side == 0 ? 8 : 4; s.held = held; }
        if (s.drop > 0) s.drop--; if (s.coy > 0) s.coy--; if (s.jb > 0) s.jb--; if ((pressed & 32) != 0) s.jb = 4;
        int c = Cell(s.x, s.y - 5); s.flow = c == 10 ? 1 : c == 11 ? 2 : 0; s.wet = Wet(c) ? 1 : 0;
        if (s.mode == 2) { Climb(ref s, held); return; } if (s.mode == 3) { Ice(ref s, held); return; }
        if (s.mode == 4) { int t = ++s.zt - 4; if (t <= 0) return; int dx = s.rx - s.zx, dy = s.ry + 11 - s.zy; if (Math.Abs(dx) < 65 && Math.Abs(dy) < 65) t *= 2; if (t >= 16) { s.x = s.rx; s.y = s.ry + 11; s.mode = 5; s.sel = 0; } else { s.x = s.zx + (dx * t >> 4) & ~1; s.y = s.zy + (dy * t >> 4); } return; }
        if (s.mode == 5) { if ((held & 12) != 0) s.face = (held & 4) != 0 ? 1 : 0; if (s.jb != 0) { s.jb = 0; Leave(ref s, -0x5C0); } else if ((held & 2) != 0) Leave(ref s, 0); return; }
        if ((held & 1) != 0 && (held & 32) == 0 && s.curl == 0 && Cell(s.x, s.y - 6) == 3) { s.mode = 2; s.vx = s.yf = s.vy = 0; Climb(ref s, held); return; }
        if (s.mode == 0 && (held & 0x22) == 2 && s.curl == 0 && Cell(s.x, s.y) == 3) { if (!Fits(s.x, s.y + 4, 13)) { int d = Cell(s.x - 4, s.y) != 3 ? 2 : -2; s.vx = 0; HStep(ref s, d); return; } s.y++; s.mode = 2; s.vx = s.yf = 0; Climb(ref s, held); return; }
        if (Grab(ref s, held)) { Ice(ref s, held); return; }
        if (s.curl == 0) { if ((pressed & 2) != 0 && got[0] != 0 && s.mode == 0 && !(s.under == 2 && (held & 32) != 0)) s.curl = 1; } else if ((pressed & 0x21) != 0 && Fits(s.x, s.y, 13)) s.curl = 0;
        int v = 4; if (s.wet != 0) { if (got[4] == 0) v = 2; } else if (s.dash != 0) v = s.mode == 0 ? 8 : 6;
        if (s.knock > 0) s.knock--; else {
            int b = 0; if (s.sel != 0 && Aiming(ref s, held)) { } else { if ((held & 8) != 0) { b = v; s.face = 0; } if ((held & 4) != 0) { b = -v; s.face = 1; } }
            if (got[8] != 0) { if (b == 0 || s.curl != 0 || s.wet != 0 || s.vx == 0 || (s.vx < 0) != (b < 0)) s.run = s.dash = 0; else if (s.mode == 0) { if (s.run < 12) s.run++; else s.dash = 1; } }
            if (!(s.mode == 0 && s.under == 6 && (s.blink & 3) != 0) && s.vx != b) s.vx += s.vx - b < 0 ? 2 : -2;
        }
        if (s.vx != 0) { int d = s.vx > 0 ? 2 : -2; for (int n = Math.Abs(s.vx) >> 1; n > 0; n--) if (!HStep(ref s, d)) { if (s.dash != 0) s.smash = 1; s.vx = s.dash = s.run = 0; break; } }
        if (s.flow != 0 && got[4] == 0) { int d = s.flow == 1 ? 2 : -2; HStep(ref s, d); HStep(ref s, d); }
        if (s.wet != 0 && (held & 1) != 0 && s.vy >= 0 && Wet(Cell(s.x, s.y - 13))) s.jb = 1;
        if (s.mode == 0) {
            bool f = Floor(ref s, s.x, s.y); if (!f && Floor(ref s, s.x, s.y + 4)) { s.y += 4; f = true; }
            if (f) { s.wind = 0; if (s.jb == 0) return; s.jb = 0; if ((held & 2) != 0 && (s.under & ~1) == 2) { s.drop = 3; s.mode = 1; s.yf = 0; } else { if (s.curl != 0) return; Jump(ref s); } Rise(ref s); return; }
            s.mode = 1; s.coy = 3; s.vy = 0; s.yf = 0;
        }
        if (s.wet == 0) {
            if (s.coy > 0 && s.jb > 0) { s.jb = 0; if (s.curl != 0) return; Jump(ref s); Rise(ref s); return; }
            if ((pressed & 32) != 0 && got[7] != 0 && s.wind == 0) { s.wind = 1; s.jb = 0; s.vy = -0x5C0; }
            else if ((held & 32) == 0 && s.knock == 0 && s.vy < -0x200) s.vy = -0x200;
            Rise(ref s); return;
        }
        if (s.jb > 0) { s.jb = 0; s.vy = Wet(Cell(s.x, s.y - 13)) ? -0x2C0 : -0x5C0; }
        s.vy += 0x30; if (s.vy >= 0x100 && (s.vy & 255) >= 0x80) s.vy = 0x180; Fall(ref s);
    }
    static void Jump(ref S s) { s.vy = s.wet != 0 ? -0x400 : -0x5C0; s.coy = 0; s.mode = 1; s.yf = 0; }
    static void Rise(ref S s) { s.vy += 0x98; if (s.vy >= 0x600) s.vy = 0x600; Fall(ref s); }
    static void Fall(ref S s) {
        int t = s.yf + (s.vy & 255), n = (s.vy >> 8) + (t >> 8); s.yf = t & 255;
        for (; n > 0; n--) { if (Floor(ref s, s.x, s.y)) { s.mode = 0; s.vy = 0; return; } s.y++; }
        for (; n < 0; n++) { int r = s.y - Tall(ref s) - 1; if ((r & 3) == 3 && Two(s.x, r)) { s.vy = 0; return; } s.y--; }
    }
    static void Climb(ref S s, int held) {
        if (s.jb != 0) { s.jb = 0; Leave(ref s, (held & 2) != 0 ? 0 : -0x480); return; }
        if ((held & 1) != 0) { bool all = true; for (int i = 0; i < 3; i++) { if (!Hold(ref s)) { s.mode = 0; return; } if (!Fits(s.x, s.y - 1, 13)) { all = false; break; } s.y--; } if (all && (held & 2) != 0) Down(ref s); }
        else if ((held & 2) != 0) { if (Down(ref s)) return; }
        int d = 0; if ((held & 8) != 0) { d = 2; s.face = 0; } if ((held & 4) != 0) { d = -2; s.face = 1; } if (d != 0) HStep(ref s, d);
        if (!Hold(ref s)) Leave(ref s, 0);
    }
    static bool Hold(ref S s) { return Cell(s.x, s.y - 6) == 3 || Cell(s.x, s.y - 1) == 3; }
    static bool Down(ref S s) { for (int i = 0; i < 3; i++) { if (Floor(ref s, s.x, s.y)) { s.mode = 0; return true; } s.y++; } return false; }
    static void Ice(ref S s, int held) {
        s.face = s.side ^ 1; if (s.jb != 0) { s.jb = 0; s.mode = 1; s.vy = -0x540; s.vx = s.side == 0 ? -4 : 4; s.knock = 5; return; }
        if ((held & 1) != 0) { for (int i = 0; i < 3; i++) { int c = Beside(ref s, -7); if (c != 6) { if (c == 1) return; s.vy = -0x400; s.mode = 1; s.mant = 9; return; } if (!Fits(s.x, s.y - 1, 13)) return; s.y--; } return; }
        if ((held & 2) != 0) for (int i = 0; i < 3; i++) { if (Floor(ref s, s.x, s.y)) { s.mode = 0; return; } s.y++; }
        if (Beside(ref s, -6) != 6) Leave(ref s, 0);
    }
    static bool Aiming(ref S s, int held) { return s.mode == 5 || s.mode == 0 && s.curl == 0 && (held & 1) != 0; }
    static bool Reach(ref S s, int rx, int ry) {                                          // inreach in rings.asm
        int dx = rx - s.x, d = s.y - ry; if (dx < -96 || dx > 96 || d < -20 || d > 52) return false; if (s.mode == 5) { if (d == 11 && dx == 0) return false; } else if (d < 14) return false;
        int ax = 0, ay = 0; for (int k = 0; k < 7; k++) { ax += dx * 32; ay += (8 - d) * 32; if (Stops(Cell(s.x + (ax >> 8), s.y + (ay >> 8) - 8))) return false; } return true;
    }
    static bool Scan(ref S s, bool other, bool right) {
        int best = 255, bx = 0, by = 0;
        for (int i = 0; i + 1 < rings.Length; i += 2) { int d = rings[i] - (other ? s.sx : s.x), a = Math.Min(255, Math.Abs(d)); if (other) { if (d == 0 || d > 0 != right) continue; } else { if (a > 96) continue; if (a >= 8 && (d < 0 ? 1 : 0) != s.face) a += 128; } if (a < best && Reach(ref s, rings[i], rings[i + 1])) { best = a; bx = rings[i]; by = rings[i + 1]; } }
        if (best == 255) return false; s.sx = bx; s.sy = by; return true;
    }
    static void Rings(ref S s, int held) {
        if (got[5] == 0 || s.mode == 4) return; if (rings.Length == 0) { s.sel = 0; return; } int p = held & ~s.held;
        if (s.sel != 0) { if ((p & 12) != 0 && Aiming(ref s, held) && Scan(ref s, true, (p & 8) != 0)) { s.sel = 2; return; } if (s.sel == 2 && Aiming(ref s, held) && Reach(ref s, s.sx, s.sy)) return; }
        if ((s.blink + 1 & 1) != 0) return; s.sel = Scan(ref s, false, false) ? 1 : 0;
    }
    static void Ring(ref S s, int before) {                                              // fire, just pressed: findring
        if (got[5] == 0 || s.curl != 0 || (s.held & 16) == 0 || (before & 16) != 0 || s.sel == 0 || s.mode == 4 || s.mode != 5 && (s.held & 1) == 0 || !Reach(ref s, s.sx, s.sy)) return;
        s.rx = s.sx; s.ry = s.sy; s.zx = s.x; s.zy = s.y; s.mode = 4; s.zt = s.vx = s.dash = s.run = s.wind = s.vy = 0; if (s.rx != s.x) s.face = s.rx < s.x ? 1 : 0;
    }
    static void Step(ref S s, int held) { int b = s.held; Rings(ref s, held); Hero(ref s, held); Ring(ref s, b); }
    static bool Bad(ref S s, int t) {
        if (Cell(s.x, s.y - 1) == 5) return true;
        for (int i = 0; i + 3 < avoid.Length; i += 4) if (s.x >= avoid[i] && s.x < avoid[i + 1] && s.y >= avoid[i + 2] && s.y < avoid[i + 3]) return true;
        if (boxes != null && t < nbox) { int o = t * 2048 + 1792, n = boxes[o], top = s.y - 1 - (s.curl == 0 ? 12 : 6), bot = s.y - 1; if (top < 0) top = 0; for (int i = 0; i < n; i++) { int q = o + 5 + 4 * i; if (s.x + 3 >= boxes[q] && bot >= boxes[q + 1] && boxes[q + 2] + 3 >= s.x && boxes[q + 3] >= top) return true; } }
        return false;
    }
    static long Key(ref S s, int t) { long k = s.x >> 1; k = k * 512 + (s.mode == 0 || boxes != null ? s.y >> 1 : s.y >> 2); k = k * 8 + s.mode; k = k * 16 + (s.vy + 0x600 >> (boxes != null ? 8 : 9)); k = k * 8 + (s.vx + 8 >> 2); k = k * 4 + s.curl * 2 + (s.wind); k = k * 4 + (s.held >> 5 & 1) * 2 + s.face; k = k * 4 + (s.dash) * 2 + (s.mant > 0 ? 1 : 0); if (s.mode == 4) k = k * 8191 + s.zt * 1024 + s.rx + s.ry * 7; else if (s.sel == 2) k = k * 8191 + s.sx + s.sy * 131071; return boxes != null ? k * 256 + t : k; }
    static string Plan(int x0, int x1, int y0, int y1, int how, int max, bool live) {
        var st = new List<S>(); var par = new List<int>(); var act = new List<byte>(); var len = new List<byte>(); var tm = new List<int>(); var seen = new HashSet<long>(); st.Add(s0); par.Add(-1); act.Add(0); len.Add(0); tm.Add(0); int best = 0;
        var acts = new List<int> { 0, 4, 8, 32, 36, 40, 1, 5, 9, 2, 6, 10, 34 }; if (got[5] != 0) { acts.Add(17); acts.Add(16); } int N = boxes != null ? 3 : 4;
        var q_ = new List<List<int>>(); Action<int, int> put = (f, i) => { while (q_.Count <= f) q_.Add(new List<int>()); q_[f].Add(i); }; put(0, 0);
        for (int f = 0; f < q_.Count && st.Count < max; f++) for (int j_ = 0; j_ < q_[f].Count && st.Count < max; j_++) { int i = q_[f][j_]; foreach (int a in acts) {
            S s = st[i]; int t = tm[i], n = 0; bool bad = false, done = false;
            for (n = 0; n < N; ) { Step(ref s, a); t++; n++; if (Bad(ref s, t)) { bad = true; break; }
                if (live) { if (t >= x0) { done = true; break; } }
                else if (s.x >= x0 && s.x < x1 && s.y >= y0 && s.y < y1 && ((how & 1) == 0 || s.mode == 0) && ((how & 2) == 0 || s.curl != 0) && ((how & 4) == 0 || s.curl == 0) && ((how & 8) == 0 || s.vx == 0 && s.mode == 0)) { done = true; break; } }
            if (t > best) best = t; if (bad) continue; if (!done && !seen.Add(Key(ref s, t))) continue; st.Add(s); par.Add(i); act.Add((byte)a); len.Add((byte)n); tm.Add(t); if (live) put(t, st.Count - 1); else { int dx = s.x < x0 ? x0 - s.x : s.x >= x1 ? s.x - x1 : 0, dy = s.y < y0 ? y0 - s.y : s.y >= y1 ? s.y - y1 : 0; put(Math.Max(f, t + Math.Max(dx / 4, dy / 5)), st.Count - 1); }
            if (done) { var o = new List<string>(); for (int j = st.Count - 1; j > 0; j = par[j]) o.Add(new StringBuilder().Insert(0, act[j].ToString("X2"), len[j]).ToString()); o.Reverse(); return "ok " + t + " " + string.Concat(o.ToArray()); }
        } }
        return "none " + st.Count + " " + best;
    }
    static string Live(int n, int tx, int beam) {                                          // n pictures unhurt, to be as near to tx as we can; if there is no way, the longest
        var st = new List<S>(); var par = new List<int>(); var act = new List<byte>(); st.Add(s0); par.Add(-1); act.Add(0); int from = 0, t = 0; int[] acts = { 0, 4, 8, 32, 36, 40, 2, 6, 10, 34 }; bool ok = true;
        while (t < n) { int to = st.Count; var seen = new HashSet<long>();
            for (int i = from; i < to && st.Count - to < beam; i++) foreach (int a in acts) { S s = st[i]; bool bad = false; for (int k = 0; k < 3; k++) { Step(ref s, a); if (Bad(ref s, t + k + 1)) { bad = true; break; } } if (bad || !seen.Add(Key(ref s, 0))) continue; st.Add(s); par.Add(i); act.Add((byte)a); }
            if (st.Count == to) { ok = false; break; } from = to; t += 3; }
        int b = from; for (int i = from; i < st.Count; i++) if (Math.Abs(st[i].x - tx) + (st[i].mode != 0 ? 3 : 0) + st[i].curl * 6 < Math.Abs(st[b].x - tx) + (st[b].mode != 0 ? 3 : 0) + st[b].curl * 6) b = i;
        var o = new List<string>(); for (int j = b; j > 0; j = par[j]) { string h = act[j].ToString("X2"); o.Add(h + h + h); } o.Reverse(); return (ok ? "ok " : "none ") + t + " " + string.Concat(o.ToArray());
    }
    static string Show(ref S s) { return string.Join(" ", new[] { s.x, s.y, s.yf, s.vx, s.vy, s.mode, s.face, s.curl, s.wet, s.held }); }
    static void Main() {
        string l; var o = Console.Out;
        while ((l = Console.In.ReadLine()) != null) {
            var w = l.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries); if (w.Length == 0) continue; Func<int, int[]> ints = k => { var r = new int[w.Length - k]; for (int i = k; i < w.Length; i++) r[i - k] = int.Parse(w[i]); return r; }; string a = "ok";
            switch (w[0]) {
                case "map": W = int.Parse(w[1]); H = int.Parse(w[2]); M = File.ReadAllBytes(w[3]); break;
                case "sky": sky = true; break; case "rings": rings = ints(1); break; case "got": got = ints(1); break; case "avoid": avoid = ints(1); break;
                case "boxes": if (w[1] == "off") boxes = null; else { boxes = File.ReadAllBytes(w[1]); nbox = int.Parse(w[2]); } break;
                case "state": { var v = ints(1); s0 = new S { x = v[0], y = v[1], yf = v[2], vx = v[3], vy = v[4], mode = v[5], face = v[6], side = v[7], curl = v[8], wet = v[9], knock = v[10], drop = v[11], coy = v[12], jb = v[13], wind = v[14], run = v[15], dash = v[16], mant = v[17], under = v[18], blink = v[19], held = v[20], rx = v[21], ry = v[22], zt = v[23], zx = v[24], zy = v[25], sel = v[26], sx = v[27], sy = v[28] }; break; }
                case "sim": { var b = new StringBuilder(); S s = s0; for (int i = 0; i < w[1].Length; i += 2) { Step(ref s, Convert.ToInt32(w[1].Substring(i, 2), 16)); b.Append(Show(ref s)).Append(';'); } a = b.ToString(); break; }
                case "plan": { var v = ints(1); a = Plan(v[0], v[1], v[2], v[3], v[4], v[5], false); break; }
                case "live": { var v = ints(1); a = Live(v[0], v[1], v[2]); break; }
            }
            o.WriteLine(a); o.Flush();
        }
    }
}
