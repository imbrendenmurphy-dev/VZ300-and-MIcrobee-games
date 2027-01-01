// The mock-up's ray tracer (../mockup/game.js: trace, rail).  Rast maps.bin poses.bin out.bin
using System; using System.IO; using System.Threading; using System.Threading.Tasks;
class Rast {
  const int S = 12, MW = 288, W = 128, VH = 56; const float F = 300, TOP = 2.2f; static readonly int[] BAY = { 0, 2, 3, 1 };
  static float[][] H; static byte[][] M; static int[] side, ca, cb, cq; static float[][] rails; static byte[] board, ground; static float boardY; const int BW = 432, BH = 204, GW = 540, GH = 660; /* the headboard: 12 dots a unit from x -8, z -4 up; the ground 4 below the table: 6 a unit from -35, -30 */ static int LINE, no, MH, GREEN, RED; static int[] la, lb; static int[] gone = new int[32]; static int[] oid; static int[][] ob, om; static float[][] box; const int ROOM = 231, PAT = 1809;   // where build.py's camera block ends, up to the latch byte
  static void Main(string[] a) {
    BinaryReader r = new BinaryReader(File.OpenRead(a[0])); int nm = r.ReadInt32(); MH = r.ReadInt32(); int n = r.ReadInt32(); LINE = r.ReadInt32(); int phase = r.ReadInt32(); side = new int[n]; ca = new int[n]; cb = new int[n]; cq = new int[n];
    for (int i = 0; i < n; i++) { side[i] = r.ReadInt32(); ca[i] = r.ReadInt32(); cb[i] = r.ReadInt32(); cq[i] = r.ReadInt32(); }
    GREEN = r.ReadInt32(); RED = r.ReadInt32(); rails = new float[r.ReadInt32()][]; la = new int[rails.Length]; lb = new int[rails.Length]; for (int q = 0; q < rails.Length; q++) { la[q] = r.ReadInt32(); lb[q] = r.ReadInt32(); rails[q] = new float[r.ReadInt32() * 3]; for (int i = 0; i < rails[q].Length; i++) rails[q][i] = r.ReadSingle(); }
    no = r.ReadInt32(); oid = new int[no]; ob = new int[no][]; om = new int[no][]; box = new float[no][];
    for (int q = 0; q < no; q++) { oid[q] = r.ReadInt32(); ob[q] = new int[4]; om[q] = new int[4]; box[q] = new float[5]; for (int i = 0; i < 4; i++) ob[q][i] = r.ReadInt32(); for (int i = 0; i < 4; i++) om[q][i] = r.ReadInt32(); for (int i = 0; i < 5; i++) box[q][i] = r.ReadSingle(); }
    H = new float[nm][]; M = new byte[nm][]; for (int k = 0; k < nm; k++) { byte[] b = r.ReadBytes(MW * MH * 4); H[k] = new float[MW * MH]; Buffer.BlockCopy(b, 0, H[k], 0, b.Length); M[k] = r.ReadBytes(MW * MH); }
    boardY = r.ReadSingle(); board = r.ReadBytes(BW * BH); ground = r.ReadBytes(GW * GH);
    byte[] pb = File.ReadAllBytes(a[1]); float[] p = new float[pb.Length / 4]; Buffer.BlockCopy(pb, 0, p, 0, pb.Length); int np = p.Length / 7, over = 0, most = 0; FileStream fs = File.Create(a[2]); const int CH = 8192;
    ParallelOptions po = new ParallelOptions(); po.MaxDegreeOfParallelism = Math.Max(1, Environment.ProcessorCount - 2);
    for (int at = 0; at < np; at += CH) {
      int n2 = Math.Min(CH, np - at); byte[] o = new byte[n2 * 2048]; object lk = new object();
      Parallel.For(0, n2, po, delegate(int k) {
        int q = (at + k) * 7, v = (int)p[q] % 1000, turn = (int)p[q] / 1000, t = k * 2048 + PAT, end = t + ROOM - 1, lost = 0; byte[] b = Draw(p, q, turn == 0 ? v : phase + (turn - 1) * 4 + v, 0, 0, W, VH); for (int c = 0; c < W * VH; c += 4) o[k * 2048 + c / 4] = (byte)(b[c] << 6 | b[c + 1] << 4 | b[c + 2] << 2 | b[c + 3]);
        if (v < 4) {
          // each thing's changes as they are; if that is too much, the greatest ones coarser: every second row (then third, fourth) again instead of its own
          var id = new System.Collections.Generic.List<int>(); var ad = new System.Collections.Generic.List<int>(); var ww = new System.Collections.Generic.List<int>(); var hh = new System.Collections.Generic.List<int>(); var raw = new System.Collections.Generic.List<byte[]>();
          for (int j = 0; j < no; j++) {
            int x0, y0, x1, y1; if (!Rect(p, q, box[j], out x0, out y0, out x1, out y1)) continue; byte[] s = Draw(p, q, ob[j][v], x0, y0, x1, y1), d = Draw(p, q, om[j][v], x0, y0, x1, y1); int a0 = 99, a1 = -1, b0 = 99, b1 = -1;
            for (int y = y0; y < y1; y++) for (int x = x0; x < x1; x++) if (s[y * W + x] != d[y * W + x]) { a0 = Math.Min(a0, x / 4); a1 = Math.Max(a1, x / 4); b0 = Math.Min(b0, y); b1 = Math.Max(b1, y); }
            if (a1 < 0) continue; int w = a1 - a0 + 1, h = b1 - b0 + 1; byte[] x1b = new byte[w * h]; for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { int e = 0; for (int i = 0; i < 4; i++) { int g = (b0 + y) * W + (a0 + x) * 4 + i; e = e << 2 | (s[g] ^ d[g]); } x1b[y * w + x] = (byte)e; }
            id.Add(oid[j]); ad.Add(b0 * 32 + a0); ww.Add(w); hh.Add(h); raw.Add(x1b);
          }
          int m = id.Count; int[] lev = new int[m]; byte[][] enc = new byte[m][]; for (int j = 0; j < m; j++) enc[j] = Enc(raw[j], ww[j], hh[j], 0);
          for (;;) { int sum = 0; for (int j = 0; j < m; j++) sum += 4 + enc[j].Length; if (sum <= end - t) break; int big = -1; for (int j = 0; j < m; j++) if (lev[j] < 3 && enc[j].Length > 12 && (big < 0 || enc[j].Length > enc[big].Length)) big = j;
            if (big < 0) { int last = -1; for (int j = 0; j < m; j++) if (enc[j].Length > 1 && (last < 0 || enc[j].Length > enc[last].Length)) last = j; lost++; Interlocked.Increment(ref gone[id[last]]); id.RemoveAt(last); ad.RemoveAt(last); ww.RemoveAt(last); hh.RemoveAt(last); raw.RemoveAt(last); var le = new System.Collections.Generic.List<byte[]>(enc); le.RemoveAt(last); enc = le.ToArray(); var ll = new System.Collections.Generic.List<int>(lev); ll.RemoveAt(last); lev = ll.ToArray(); m--; continue; }
            lev[big]++; coarse++; enc[big] = Enc(raw[big], ww[big], hh[big], lev[big]); }
          for (int j = 0; j < m; j++) { o[t++] = (byte)id[j]; o[t++] = (byte)(enc[j].Length + 2); o[t++] = (byte)ad[j]; o[t++] = (byte)(ad[j] >> 8); foreach (byte e in enc[j]) o[t++] = e; }
        }
        o[t] = 255; lock (lk) { if (lost > 0) over++; most = Math.Max(most, t - k * 2048 - PAT); }
      }); fs.Write(o, 0, o.Length); }
    fs.Close(); Console.WriteLine("{0} pictures; most room taken by what comes and goes {1} of {2}, left something out {3} times, made something coarser {4} times", np, most, ROOM, over, coarse); for (int q = 0; q < 32; q++) if (gone[q] > 0) Console.Write("id {0}: {1}  ", q, gone[q]); Console.WriteLine();
  }
  static int coarse = 0;
  // bytes across (0: packed), rows, the changes; lv: how many rows are made alike
  static byte[] Enc(byte[] b, int w, int h, int lv) { if (lv > 0) { byte[] c = new byte[w * h]; for (int y = 0; y < h; y++) Array.Copy(b, Math.Min(h - 1, y / (lv + 1) * (lv + 1) + lv / 2) * w, c, y * w, w); b = c; } byte[] k = Pack(b, w, h); bool rle = k.Length < w * h; if (!rle) k = b; byte[] o = new byte[k.Length + 2]; o[0] = (byte)(rle ? 0 : w); o[1] = (byte)h; Array.Copy(k, 0, o, 2, k.Length); return o; }
  // a row: 1-31 leave so many bytes, $40+n the next byte n times, $80+n n bytes as they come, 0 the row ends; $20+n as a row's first: the row before again, n times
  static byte[] Pack(byte[] b, int w, int h) {
    var o = new System.Collections.Generic.List<byte>();
    for (int y = 0; y < h; y++) { int x = 0, e = w, same = 0; for (int r = y; r < h && y > 0; r++) { bool eq = true; for (int i = 0; i < w; i++) if (b[r * w + i] != b[(y - 1) * w + i]) eq = false; if (!eq) break; same++; } if (same > 0) { o.Add((byte)(0x20 + same)); y += same - 1; continue; }
       while (e > 0 && b[y * w + e - 1] == 0) e--;
      while (x < e) { int v = b[y * w + x], n = 1; while (x + n < e && b[y * w + x + n] == v) n++;
        if (v == 0) { o.Add((byte)n); x += n; continue; } if (n > 2) { o.Add((byte)(0x40 + n)); o.Add((byte)v); x += n; continue; }
        int k = n; while (x + k < e && b[y * w + x + k] != 0 && !(x + k + 2 < e && b[y * w + x + k] == b[y * w + x + k + 1] && b[y * w + x + k] == b[y * w + x + k + 2])) k++;
        o.Add((byte)(0x80 + k)); for (int i = 0; i < k; i++) o.Add(b[y * w + x + i]); x += k; }
      o.Add(0); }
    return o.ToArray(); }
  // where on the screen a box may be, a little too large, in whole bytes
  static bool Rect(float[] p, int q, float[] b, out int x0, out int y0, out int x1, out int y1) {
    double tx = p[q + 1], ty = p[q + 2], D = p[q + 3], cp = Math.Cos(p[q + 4]), sp = Math.Sin(p[q + 4]), cy = Math.Cos(p[q + 5]), sy = Math.Sin(p[q + 5]), a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; x0 = y0 = x1 = y1 = 0;
    for (int k = 0; k < 8; k++) { double x = b[(k & 1) * 2] - tx + sy * cp * D, y = b[(k >> 1 & 1) * 2 + 1] - ty + cy * cp * D, z = ((k & 4) != 0 ? b[4] : 0) - sp * D, d = x * sy * cp + y * cy * cp - z * sp; if (d < 2) return false; double sx = 64 + (x * cy - y * sy) * F / d / 2, yy = 28 - (x * sy * sp + y * cy * sp + z * cp) * F / d / 3; a0 = Math.Min(a0, sx); a1 = Math.Max(a1, sx); b0 = Math.Min(b0, yy); b1 = Math.Max(b1, yy); }
    if (a1 < -1 || b1 < -1 || a0 > W || b0 > VH) return false; x0 = Math.Max(0, (int)a0 - 2) & ~3; x1 = Math.Min(W, ((int)a1 + 6) & ~3); y0 = Math.Max(0, (int)b0 - 2); y1 = Math.Min(VH, (int)b1 + 3); return x0 < x1 && y0 < y1; }
  static byte[] Draw(float[] p, int q, int map, int wx0, int wy0, int wx1, int wy1) {
    float[] h = H[map]; byte[] m = M[map]; float cut = p[q + 6]; double tx = p[q + 1], ty = p[q + 2], D = p[q + 3], cp = Math.Cos(p[q + 4]), sp = Math.Sin(p[q + 4]), cy = Math.Cos(p[q + 5]), sy = Math.Sin(p[q + 5]);
    float fx = (float)(sy * cp), fy = (float)(cy * cp), fz = (float)-sp, rx = (float)cy, ry = (float)-sy, ux = (float)(sy * sp), uy = (float)(cy * sp), uz = (float)cp; float X0 = (float)(tx - fx * D), Y0 = (float)(ty - fy * D), Z0 = (float)(-fz * D);
    byte[] buf = new byte[W * VH]; float[] zb = new float[W * VH]; int[] cnt = new int[32], seen = new int[4]; int i, j, s, c = 0;
    for (j = wy0; j < wy1; j++) for (i = wx0; i < wx1; i++) { c = j * W + i;
      int best = 0; float depth = 0;
      for (s = 0; s < 4; s++) {
        float dx = (i + ((s & 1) != 0 ? .75f : .25f) - 64) * 2, dy = (28 - j - ((s & 2) != 0 ? .75f : .25f)) * 3, X = fx * F + rx * dx + ux * dy, Y = fy * F + ry * dx + uy * dy, Z = fz * F + uz * dy, t = 9; int mat = 0;
        if (Z < -1) {
          t = (TOP - Z0) / Z; float te = -Z0 / Z; int n = Math.Max(2, (int)Math.Ceiling(Math.Sqrt(X * X + Y * Y) * (te - t) * 11)); float dt = (te - t) / n, dz = Z * dt, z = TOP;
          for (int k = 0; k <= n; k++, t += dt, z += dz) {
            int a = (int)((X0 + X * t + 2) * S), b = (int)((Y0 + Y * t + 3) * S); if (a < 0 || b < 0 || a >= MW || b >= MH) continue; int g = b * MW + a; float v = h[g];
            if (v > 0 && z <= v) { mat = m[g]; if (v - z > -dz * 1.3f) mat = side[mat]; break; } if (k == n) mat = m[g];
          }
        }
        seen[s] = mat; depth += t; cnt[mat]++; if (cnt[mat] > cnt[best]) best = mat;
      }
      if (cnt[LINE] > 1 && best != LINE && cnt[best] < 3) best = LINE; for (s = 0; s < 4; s++) cnt[seen[s]] = 0; cnt[best] = 0;
      zb[c] = depth / 4 * F; buf[c] = (byte)(cq[best] > 0 && BAY[(j & 1) * 2 + (i & 1)] < cq[best] ? cb[best] : ca[best]);
      if (best == 0 && D > 24) {                                  // from far away: the headboard, and what the table stands in
        float dx = (i + .5f - 64) * 2, dy = (28 - j - .5f) * 3, X = fx * F + rx * dx + ux * dy, Y = fy * F + ry * dx + uy * dy, Z = fz * F + uz * dy; int col = 255; float tg = Z < -1 ? (-4 - Z0) / Z : 1e9f, tb = Y > 1 ? (boardY - Y0) / Y : 1e9f;
        if (tb > 0 && tb < tg) { int u = (int)Math.Floor((X0 + X * tb + 8) * 12), w = (int)Math.Floor((Z0 + Z * tb + 4) * 12); if (u >= 0 && w >= 0 && u < BW && w < BH) col = board[w * BW + u]; }
        if (col == 255 && tg < 1e8) { int u = (int)Math.Floor((X0 + X * tg + 35) * 6), w = (int)Math.Floor((Y0 + Y * tg + 30) * 6); if (u >= 0 && w >= 0 && u < GW && w < GH) col = ground[w * GW + u]; }
        if (col != 255) buf[c] = (byte)(col < 4 ? col : ((i + j) & 1) == 0 ? col >> 2 & 3 : col & 3); }
    }
    Action<double, double, double, int, int> dot = delegate(double x, double y, double z, int dn, int col) {
      x -= X0; y -= Y0; z -= Z0; double d = x * fx + y * fy + z * fz; if (d < .5) return; int a = (int)Math.Floor(64 + (x * rx + y * ry) * F / d / 2), b = (int)Math.Floor(28 - (x * ux + y * uy + z * uz) * F / d / 3) + dn;
      if (a < wx0 || b < wy0 || a >= wx1 || b >= wy1) return; int g = b * W + a; if (d > zb[g] + .15) return; zb[g] = (float)d; buf[g] = (byte)col; };
    for (int ri = 0; ri < rails.Length; ri++) { float[] rail = rails[ri]; double nx = 0, ny = 0; for (int k = 1; k < rail.Length / 3; k++) {
      double ax = rail[k * 3 - 3], ay = rail[k * 3 - 2], bx = rail[k * 3], by = rail[k * 3 + 1], bz = rail[k * 3 + 2], l = Math.Sqrt((bx - ax) * (bx - ax) + (by - ay) * (by - ay)), away = (bx - tx) * (bx - tx) + (by - ty) * (by - ty); if (by > cut || (D < 30 && away > 700)) continue; if (l > .06 || nx == 0) { nx = -(by - ay) / l * .75; ny = (bx - ax) / l * .75; if (k > la[ri] && k < lb[ri]) { nx = .75; ny = 0; } }
      if (k % 34 == 0 && bz > 1) for (double z = 0; z < bz; z += .1) dot(bx, by, z, 0, RED);
      if (k % 6 == 0) for (double u = -1; u <= 1; u += .1) dot(bx + nx * u, by + ny * u, bz - .1, 0, RED);
      for (int e = -1; e <= 1; e += 2) { dot(bx + nx * e, by + ny * e, bz + .3, 1, RED); dot(bx + nx * e, by + ny * e, bz + .3, 0, GREEN); }
    } }
    return buf;
  }
}
