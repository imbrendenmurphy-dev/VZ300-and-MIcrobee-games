// Sound -> 3-level speaker writes.   quant.exe in.f32 times.i32 out.i8 beam floorHz [shift [corner kHz, order/2 [poles and zeros]]]
// The speaker is held at -1, 0 or +1 between writes that are NOT evenly spaced.  The error (what the speaker does minus what
// the sound wanted) goes through a model of the ear's sensitivity to hiss (ITU-R 468: worst at 6 kHz), worked out exactly for
// every gap, and a beam search keeps the pulse patterns that leave the least of it.
using System; using System.IO; using System.Numerics; using System.Collections.Generic;
static class Quant
{
    const double CLK = 3546894.0;
    static Complex[] Roots(double[] c)          // c[0] + c[1] s + ...
    {
        int n = c.Length - 1; var r = new Complex[n]; for (int i = 0; i < n; i++) r[i] = Complex.Pow(new Complex(.4, .9), i + 1);
        for (int it = 0; it < 3000; it++) for (int i = 0; i < n; i++)
            { Complex p = 0, q = c[n]; for (int k = n; k >= 0; k--) p = p * r[i] + c[k]; for (int j = 0; j < n; j++) if (j != i) q *= r[i] - r[j]; r[i] -= p / q; }
        return r;
    }
    static int Main(string[] a)
    {
        var fb = File.ReadAllBytes(a[0]); var pcm = new float[fb.Length / 4]; Buffer.BlockCopy(fb, 0, pcm, 0, pcm.Length * 4);
        var tb = File.ReadAllBytes(a[1]); var tm = new int[tb.Length / 4]; Buffer.BlockCopy(tb, 0, tm, 0, tm.Length * 4);
        double fs = a.Length > 5 ? double.Parse(a[5], System.Globalization.CultureInfo.InvariantCulture) : 1; int n = tm.Length - 1, B = int.Parse(a[3]); double fl = double.Parse(a[4], System.Globalization.CultureInfo.InvariantCulture) / 1000 / fs;
        // the 468 network, frequencies in kHz: K (s + floor) / D(s)
        double[] D = { 1, 5.5594880236e-1, 1.3638944781e-1, 2.1181508876e-2, 2.0438283336e-3, 1.3066122574e-4, 4.7373389814e-6 }; const double K = .1246332637532143;
        var rt = Roots(D); var P = new List<Complex>(); var R = new List<Complex>();
        foreach (var p in rt) if (p.Imaginary > 1e-6 || Math.Abs(p.Imaginary) <= 1e-6)
            {
                Complex dd = 0; for (int k = 6; k >= 1; k--) dd = dd * p + k * D[k]; Complex r = K * (p + fl) / dd; if (p.Imaginary > 1e-6) r *= 2;
                P.Add(p * 2 * Math.PI * 1000 * fs / CLK); R.Add(r * 2 * Math.PI * 1000 * fs / CLK);
            }
        // or: everything up to a corner counts the same, and above it less and less (a Butterworth low-pass).  a[6] = corner in kHz, a[7] = order / 2
        if (a.Length > 6)
        {
            var ci = System.Globalization.CultureInfo.InvariantCulture; double fc = double.Parse(a[6], ci); int hn = int.Parse(a[7]), N = hn * 2; P.Clear(); R.Clear(); var pp = new Complex[N];
            for (int i = 0; i < N; i++) pp[i] = fc * Complex.Exp(new Complex(0, Math.PI * (2 * i + N + 1) / (2 * N)));
            for (int i = 0; i < N; i++) if (pp[i].Imaginary > 0)
            {
                Complex r = Math.Pow(fc, N); for (int j = 0; j < N; j++) if (j != i) r /= pp[i] - pp[j];
                P.Add(pp[i] * 2 * Math.PI * 1000 / CLK); R.Add(2 * r * 2 * Math.PI * 1000 / CLK);
            }
        }
        // or: poles and zeros written out.  a[8] = "p f damping p f damping z f damping ..." in kHz, two of each kind to a pair; 1.0 at 0 Hz
        if (a.Length > 8)
        {
            var ci = System.Globalization.CultureInfo.InvariantCulture; var q = a[8].Split(' '); var pp = new List<Complex>(); var zz = new List<Complex>(); double g = 1; P.Clear(); R.Clear();
            for (int i = 0; i < q.Length; i += 3)
            {
                double f = double.Parse(q[i + 1], ci), d = double.Parse(q[i + 2], ci); var c = new Complex(-f * d, f * Math.Sqrt(1 - d * d)); var l = q[i] == "p" ? pp : zz;
                l.Add(c); l.Add(Complex.Conjugate(c)); g *= q[i] == "p" ? f * f : 1 / (f * f);
            }
            foreach (var p in pp) if (p.Imaginary > 0)
            {
                Complex r = g; foreach (var z in zz) r *= p - z; foreach (var o in pp) if (o != p) r /= p - o;
                P.Add(p * 2 * Math.PI * 1000 / CLK); R.Add(2 * r * 2 * Math.PI * 1000 / CLK);
            }
        }
        int M = P.Count; var ex = new Dictionary<int, double[]>();
        double[] re = new double[M], im = new double[M]; for (int k = 0; k < M; k++) { re[k] = R[k].Real; im[k] = R[k].Imaginary; }
        var st = new double[B * 3 * M * 2]; var ns = new double[B * 3 * M * 2]; var cost = new double[B * 3]; var nc = new double[B * 3]; var idx = new int[B * 3];
        var par = new short[(long)n * B]; var qv = new sbyte[(long)n * B]; int live = 1; var sig = new Complex[M]; double sp = 0, total = 0; var keep = new int[B];
        for (int i = 0; i < n; i++)
        {
            int dt = tm[i + 1] - tm[i]; double[] e;
            if (!ex.TryGetValue(dt, out e))
            {
                e = new double[M * 4 + M * 10]; for (int k = 0; k < M; k++)
                {
                    var g = Complex.Exp(P[k] * dt); var h = (g - 1) / P[k]; e[k * 4] = g.Real; e[k * 4 + 1] = g.Imaginary; e[k * 4 + 2] = h.Real; e[k * 4 + 3] = h.Imaginary;
                    for (int j = 0; j < 5; j++) { var w = (Complex.Exp(P[k] * dt * (5 - j) / 5) - Complex.Exp(P[k] * dt * (4 - j) / 5)) / P[k]; e[M * 4 + (k * 5 + j) * 2] = w.Real; e[M * 4 + (k * 5 + j) * 2 + 1] = w.Imaginary; }
                }
                ex[dt] = e;
            }
            var ur = new double[M]; var ui = new double[M];
            for (int j = 0; j < 5; j++)
            {
                double pos = (tm[i] + dt * (j + .5) / 5) / CLK * 62500; int q = (int)pos; double x = q + 1 < pcm.Length ? pcm[q] + (pcm[q + 1] - pcm[q]) * (pos - q) : 0;
                for (int k = 0; k < M; k++) { ur[k] += x * e[M * 4 + (k * 5 + j) * 2]; ui[k] += x * e[M * 4 + (k * 5 + j) * 2 + 1]; }
            }
            double sy = 0; for (int k = 0; k < M; k++) { sig[k] = sig[k] * new Complex(e[k * 4], e[k * 4 + 1]) + new Complex(ur[k], ui[k]); sy += sig[k].Real * re[k] - sig[k].Imaginary * im[k]; }
            sp += sy * sy * dt;
            int c = 0;
            for (int b = 0; b < live; b++)
            {
                int o = b * M * 2;
                for (int q = -1; q <= 1; q++, c++)
                {
                    int w = c * M * 2; double y = 0;
                    for (int k = 0; k < M; k++)
                    {
                        double zr = st[o + k * 2], zi = st[o + k * 2 + 1], gr = e[k * 4], gi = e[k * 4 + 1];
                        double xr = zr * gr - zi * gi + q * e[k * 4 + 2] - ur[k], xi = zr * gi + zi * gr + q * e[k * 4 + 3] - ui[k]; ns[w + k * 2] = xr; ns[w + k * 2 + 1] = xi; y += xr * re[k] - xi * im[k];
                    }
                    nc[c] = cost[b] + y * y * dt; idx[c] = c;
                }
            }
            int m = Math.Min(B, c); Array.Sort(nc, idx, 0, c); double c0 = nc[0]; total += c0;
            for (int b = 0; b < m; b++) { int s = idx[b]; cost[b] = nc[b] - c0; Array.Copy(ns, s * M * 2, st, b * M * 2, M * 2); par[(long)i * B + b] = (short)(s / 3); qv[(long)i * B + b] = (sbyte)(s % 3 - 1); }
            live = m;
        }
        var o8 = new byte[n]; int cur = 0; for (int i = n - 1; i >= 0; i--) { long z = (long)i * B + cur; o8[i] = (byte)qv[z]; cur = par[z]; }
        File.WriteAllBytes(a[2], o8); Console.WriteLine("heard hiss {0:F1} dB, sound {1:F1} dB, sound/hiss {2:F1} dB", 10 * Math.Log10(total / tm[n]), 10 * Math.Log10(sp / tm[n]), 10 * Math.Log10(sp / total)); return 0;
    }
}
