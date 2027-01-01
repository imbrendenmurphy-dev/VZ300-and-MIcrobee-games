// weave.exe sum.i8 times.i32 out.i8 beam corner_kHz lowest [price of a step] : integer sums of pulses -> -1 0 1; nothing is changed where the sum fits, and where it does not, what is over goes where it is heard least
using System; using System.IO; using System.Numerics; using System.Collections.Generic;
static class W {
  const double CLK = 3546894.0;
  static int Main(string[] a) {
    var x = (sbyte[])(Array)File.ReadAllBytes(a[0]); var tb = File.ReadAllBytes(a[1]); var tm = new int[tb.Length / 4]; Buffer.BlockCopy(tb, 0, tm, 0, tb.Length);
    double sw = a.Length > 6 ? double.Parse(a[6], System.Globalization.CultureInfo.InvariantCulture) : 0; int n = x.Length, B = int.Parse(a[3]), LO = a.Length > 5 ? int.Parse(a[5]) : -1; double fc = double.Parse(a[4], System.Globalization.CultureInfo.InvariantCulture); int N = 4; var pp = new Complex[N]; var P = new List<Complex>(); var R = new List<Complex>();
    for (int i = 0; i < N; i++) pp[i] = fc * Complex.Exp(new Complex(0, Math.PI * (2 * i + N + 1) / (2 * N)));
    for (int i = 0; i < N; i++) if (pp[i].Imaginary > 0) { Complex r = Math.Pow(fc, N); for (int j = 0; j < N; j++) if (j != i) r /= pp[i] - pp[j]; P.Add(pp[i] * 2 * Math.PI * 1000 / CLK); R.Add(2 * r * 2 * Math.PI * 1000 / CLK); }
    int M = P.Count, S = 2 * M; var ex = new Dictionary<int, double[]>(); var st = new double[B * S]; var ns = new double[B * 3 * S]; var cost = new double[B]; var nc = new double[B * 3]; var idx = new int[B * 3]; int live = 1;
    var par = new short[(long)n * B]; var qv = new sbyte[(long)n * B]; var o8 = new byte[n]; double total = 0; int changed = 0;
    for (int i = 0; i < n; i++) {
      int dt = tm[i + 1] - tm[i]; double[] e; if (!ex.TryGetValue(dt, out e)) { e = new double[M * 4]; for (int k = 0; k < M; k++) { var g = Complex.Exp(P[k] * dt); var h = (g - 1) / P[k]; e[k * 4] = g.Real; e[k * 4 + 1] = g.Imaginary; e[k * 4 + 2] = h.Real; e[k * 4 + 3] = h.Imaginary; } ex[dt] = e; }
      int c = 0;
      for (int b = 0; b < live; b++) for (int q = LO; q <= 1; q++, c++) {
        double y = 0, d = q - x[i]; int o = b * S, w = c * S;
        for (int k = 0; k < M; k++) { double zr = st[o + 2 * k], zi = st[o + 2 * k + 1], xr = zr * e[4 * k] - zi * e[4 * k + 1] + d * e[4 * k + 2], xi = zr * e[4 * k + 1] + zi * e[4 * k] + d * e[4 * k + 3]; ns[w + 2 * k] = xr; ns[w + 2 * k + 1] = xi; y += xr * R[k].Real - xi * R[k].Imaginary; }
        nc[c] = cost[b] + y * y * dt + (i > 0 ? sw * Math.Abs(q - qv[(long)(i - 1) * B + b]) : 0); idx[c] = c; }
      Array.Sort(nc, idx, 0, c); int m = Math.Min(B, c); double c0 = nc[0]; total += c0;
      for (int b = 0; b < m; b++) { int s = idx[b]; cost[b] = nc[b] - c0; Array.Copy(ns, s * S, st, b * S, S); par[(long)i * B + b] = (short)(s / (2 - LO)); qv[(long)i * B + b] = (sbyte)(s % (2 - LO) + LO); }
      live = m; }
    int cur = 0; for (int i = n - 1; i >= 0; i--) { long z = (long)i * B + cur; o8[i] = (byte)qv[z]; if (qv[z] != x[i]) changed++; cur = par[z]; }
    File.WriteAllBytes(a[2], o8); Console.WriteLine("changed {0:F1}%", 100.0 * changed / n); return 0; } }
