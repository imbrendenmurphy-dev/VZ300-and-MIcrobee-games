// tools/r3d.py's draw(), compiled: many pictures at once.   rast.exe job.bin out.bin      (tools/fast.py writes the job)
// job:  int meshes; each: int faces; each: byte corners, byte ramp length, byte both sides, byte 0, float light, ramp colours (6 bytes), 2 spare, corners x 3 floats
//       int pictures; each: 8192 dots to start from, int rows, 15 doubles (camera place, its 9 of rotation, f, cx, cy), int draws; each draw (see Draw)
// out:  for each picture its 8192 dots, then for each draw that is a sprite: byte x0, y0, width, height, then its dots (255 = none); width 0 = nothing to see
using System; using System.IO; using System.Collections.Generic; using System.Threading.Tasks;
static class Rast
{
    const int W = 128, H = 64; const double ASP = 2 / 3.0;
    class Face { public int n; public bool two; public double lift; public byte[] mat; public double[] v; }
    class Draw { public int mesh, sprite; public double[] pos = new double[3], R = new double[9], sun = new double[3]; public double scale, amb, fog0, fog1, flat; }
    class Picture { public byte[] a; public int y1; public double[] c = new double[15]; public Draw[] d; }
    static bool Dith(int q, int x, int y)
    { int m = ((x - 2 * y) % 4 + 4) % 4; return q == 0 ? false : q == 1 ? m == 0 : q == 2 ? ((x + y) & 1) == 0 : q == 3 ? m != 2 : true; }
    static void One(Draw d, Face[] mesh, double[] c, byte[] a, double[] z, int y1, byte[] mark)
    {
        double px = c[0], py = c[1], pz = c[2], f = c[12], cx = c[13], cy = c[14]; var V = new double[24 * 3]; var C = new double[24 * 3]; var O = new double[48 * 3]; var sx = new double[48]; var sy = new double[48];
        foreach (var F in mesh)
        {
            int n = F.n; double far = -1e9, near = 1e9;
            for (int i = 0; i < n; i++)
            {
                double x = F.v[i * 3] * d.scale, y = F.v[i * 3 + 1] * d.scale, w = F.v[i * 3 + 2] * d.scale; var R = d.R;
                double X0 = R[0] * x + R[1] * y + R[2] * w + d.pos[0], Y0 = R[3] * x + R[4] * y + R[5] * w + d.pos[1], Z0 = R[6] * x + R[7] * y + R[8] * w + d.pos[2]; V[i * 3] = X0; V[i * 3 + 1] = Y0; V[i * 3 + 2] = Z0;
                X0 -= px; Y0 -= py; Z0 -= pz; for (int k = 0; k < 3; k++) C[i * 3 + k] = X0 * c[3 + k] + Y0 * c[6 + k] + Z0 * c[9 + k];
                far = Math.Max(far, C[i * 3 + 2]); near = Math.Min(near, C[i * 3 + 2]);
            }
            if (far < .12) continue;
            double ax = V[3] - V[0], ay = V[4] - V[1], az = V[5] - V[2], bx = V[6] - V[0], by = V[7] - V[1], bz = V[8] - V[2], nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx, ln = Math.Sqrt(nx * nx + ny * ny + nz * nz);
            if (ln < 1e-9) continue; nx /= ln; ny /= ln; nz /= ln;
            if (nx * (px - V[0]) + ny * (py - V[1]) + nz * (pz - V[2]) < 0) { if (!F.two) continue; nx = -nx; ny = -ny; nz = -nz; }
            int m = 0;
            if (near < .12)
            {
                for (int i = 0; i < n; i++)
                {
                    int j = (i + n - 1) % n; double z0 = C[j * 3 + 2], z1 = C[i * 3 + 2];
                    if ((z0 >= .12) != (z1 >= .12)) { double t = (.12 - z0) / (z1 - z0); for (int k = 0; k < 3; k++) O[m * 3 + k] = C[j * 3 + k] + (C[i * 3 + k] - C[j * 3 + k]) * t; m++; }
                    if (z1 >= .12) { for (int k = 0; k < 3; k++) O[m * 3 + k] = C[i * 3 + k]; m++; }
                }
                if (m < 3) continue;
            }
            else { m = n; Array.Copy(C, O, n * 3); }
            double x0 = 1e9, x1 = -1e9, yy0 = 1e9, yy1 = -1e9, area = 0, dist = 0;
            for (int i = 0; i < m; i++) { double iz = 1 / O[i * 3 + 2]; sx[i] = cx + f * O[i * 3] * iz; sy[i] = cy - f * ASP * O[i * 3 + 1] * iz; x0 = Math.Min(x0, sx[i]); x1 = Math.Max(x1, sx[i]); yy0 = Math.Min(yy0, sy[i]); yy1 = Math.Max(yy1, sy[i]); dist += O[i * 3 + 2] / m; }
            if (x0 >= W || x1 <= -2 || yy0 >= y1 || yy1 <= -2) continue;
            int ix0 = Math.Max(0, (int)Math.Max(-9, x0)), ix1 = Math.Min(W, (int)Math.Min(W + 9, x1) + 2), iy0 = Math.Max(0, (int)Math.Max(-9, yy0)), iy1 = Math.Min(y1, (int)Math.Min(H + 9, yy1) + 2);
            for (int i = 0; i < m; i++) { int j = (i + m - 1) % m; area += sx[j] * sy[i] - sx[i] * sy[j]; }
            if (Math.Abs(area) < 1e-6) continue; double s = area > 0 ? 1 : -1;
            double ux = O[3] - O[0], uy = O[4] - O[1], uz = O[5] - O[2], wx = O[6] - O[0], wy = O[7] - O[1], wz = O[8] - O[2], qx = uy * wz - uz * wy, qy = uz * wx - ux * wz, qz = ux * wy - uy * wx, D = qx * O[0] + qy * O[1] + qz * O[2];
            if (Math.Abs(D) < 1e-9) continue;
            double l = d.amb + (1 - d.amb) * Math.Max(0, nx * d.sun[0] + ny * d.sun[1] + nz * d.sun[2]) + F.lift;
            if (d.fog1 > 0) l *= Math.Min(1, Math.Max(0, (d.fog1 - dist) / (d.fog1 - d.fog0)));
            int st = F.mat.Length - 1; if (d.flat > 0 && dist > d.flat && st > 0) l = Math.Round(Math.Min(1, l) * st) / st;
            byte ca = F.mat[0], cb = ca; int q = 0; if (st > 0) { double g = Math.Min(.9999, Math.Max(0, l)) * st; int k = (int)g; q = (int)Math.Round((g - k) * 4); ca = F.mat[k]; cb = F.mat[Math.Min(k + 1, st)]; }
            for (int y = iy0; y < iy1; y++) for (int x = ix0; x < ix1; x++)
                {
                    double X = x + .5, Y = y + .5; bool ok = true;
                    for (int i = 0; i < m && ok; i++) { int j = i == 0 ? m - 1 : i - 1; ok = s * ((sx[i] - sx[j]) * (Y - sy[j]) - (sy[i] - sy[j]) * (X - sx[j])) >= -1e-9; }
                    if (!ok) continue; double Z = (qx * (X - cx) / f - qy * (Y - cy) / (f * ASP) + qz) / D; int o = y * W + x;
                    if (Z > z[o]) { z[o] = Z; a[o] = Dith(q, x, y) ? cb : ca; if (mark != null) mark[o] = 1; }
                }
        }
    }
    static byte[] Do(Picture p, Face[][] M)
    {
        var a = p.a; var z = new double[W * H]; var o = new MemoryStream(); bool wrote = false; Action bg = () => { if (!wrote) { o.Write(a, 0, a.Length); wrote = true; } };
        foreach (var d in p.d)
        {
            if (d.sprite == 0) { One(d, M[d.mesh], p.c, a, z, p.y1, null); continue; }
            bg(); var b = new byte[W * H]; var zz = (double[])z.Clone(); var mk = new byte[W * H]; One(d, M[d.mesh], p.c, b, zz, p.y1, mk);
            var e = new byte[W * H]; for (int i = 0; i < b.Length; i++) e[i] = mk[i] != 0 ? b[i] : (byte)255;                 // a dark edge, where nothing nearer is
            double far = 1 / (((d.pos[0] - p.c[0]) * p.c[5] + (d.pos[1] - p.c[1]) * p.c[8] + (d.pos[2] - p.c[2]) * p.c[11])); int x0 = W, x1 = -1, y0 = H, y1 = -1;
            for (int y = 0; y < p.y1; y++) for (int x = 0; x < W; x++)
                {
                    int i = y * W + x; if (mk[i] == 0 && z[i] < far && (x > 0 && mk[i - 1] != 0 || x < W - 1 && mk[i + 1] != 0 || y > 0 && mk[i - W] != 0 || y < H - 1 && mk[i + W] != 0)) e[i] = 2;
                    if (e[i] != 255) { x0 = Math.Min(x0, x); x1 = Math.Max(x1, x); y0 = Math.Min(y0, y); y1 = Math.Max(y1, y); }
                }
            if (x1 < 0) { o.Write(new byte[4], 0, 4); continue; }
            o.WriteByte((byte)x0); o.WriteByte((byte)y0); o.WriteByte((byte)(x1 - x0 + 1)); o.WriteByte((byte)(y1 - y0 + 1)); for (int y = y0; y <= y1; y++) o.Write(e, y * W + x0, x1 - x0 + 1);
        }
        bg(); return o.ToArray();
    }
    static int Main(string[] A)
    {
        using (var r = new BinaryReader(new BufferedStream(File.OpenRead(A[0]), 1 << 20))) using (var w = new BufferedStream(File.Create(A[1]), 1 << 20))
        {
            var M = new Face[r.ReadInt32()][];
            for (int i = 0; i < M.Length; i++)
            {
                M[i] = new Face[r.ReadInt32()];
                for (int j = 0; j < M[i].Length; j++) { var f = new Face(); f.n = r.ReadByte(); int k = r.ReadByte(); f.two = r.ReadByte() != 0; r.ReadByte(); f.lift = r.ReadSingle(); f.mat = r.ReadBytes(8); Array.Resize(ref f.mat, k); f.v = new double[f.n * 3]; for (int q = 0; q < f.v.Length; q++) f.v[q] = r.ReadSingle(); M[i][j] = f; }
            }
            int n = r.ReadInt32(); var P = new Picture[n];
            for (int i = 0; i < n; i++)
            {
                var p = new Picture(); p.a = r.ReadBytes(W * H); p.y1 = r.ReadInt32(); for (int k = 0; k < 15; k++) p.c[k] = r.ReadDouble(); p.d = new Draw[r.ReadInt32()];
                for (int j = 0; j < p.d.Length; j++) { var d = new Draw(); d.mesh = r.ReadInt32(); d.sprite = r.ReadInt32(); foreach (var v in new[] { d.pos, d.R, d.sun }) for (int k = 0; k < v.Length; k++) v[k] = r.ReadDouble(); d.scale = r.ReadDouble(); d.amb = r.ReadDouble(); d.fog0 = r.ReadDouble(); d.fog1 = r.ReadDouble(); d.flat = r.ReadDouble(); p.d[j] = d; }
                P[i] = p;
            }
            for (int i = 0; i < n; i += 256) { int k = Math.Min(256, n - i); var o = new byte[k][]; int b = i; Parallel.For(0, k, new ParallelOptions { MaxDegreeOfParallelism = int.Parse(Environment.GetEnvironmentVariable("RAST_THREADS") ?? "4") }, j => { o[j] = Do(P[b + j], M); P[b + j] = null; }); foreach (var q in o) w.Write(q, 0, q.Length); }
        }
        return 0;
    }
}
