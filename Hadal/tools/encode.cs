// Three levels, 19,270 times a second: which ones sound most like the recording?  A search with BEAM ways open at a time.  What the
// levels add (hiss) is put where the music hides it: tools/sound.py (hide) works out a weighing for every 256 looks.
//   encode IN.f32 WEIGHTS.f32 ORDER OUT      OUT: 0 down, 1 rest, 2 up
using System; using System.IO; using System.Threading.Tasks;
class Encode {
    const int BEAM = 32, CHUNK = 19270 * 4, RUN = 2048, HOP = 256;
    static float[] Load(string f) { var b = File.ReadAllBytes(f); var x = new float[b.Length / 4]; Buffer.BlockCopy(b, 0, x, 0, b.Length); return x; }
    static void Main(string[] a) {
        var x = Load(a[0]); var w = Load(a[1]); int ord = int.Parse(a[2]); var o = new byte[x.Length];
        int k = (x.Length + CHUNK - 1) / CHUNK; Parallel.For(0, k, new ParallelOptions { MaxDegreeOfParallelism = 6 }, i => One(x, w, ord, o, i * CHUNK, Math.Min(x.Length, (i + 1) * CHUNK)));
        File.WriteAllBytes(a[3], o);
    }
    static void One(float[] x, float[] W, int P, byte[] o, int lo, int hi) {          // (pieces are done side by side, each with a run-up of its own)
        int n0 = Math.Max(0, lo - RUN), n = hi - n0; int C = P * 2; var cost = new double[BEAM]; var key = new double[BEAM * 3]; var idx = new int[BEAM * 3];
        var from = new byte[n * BEAM]; var sym = new byte[n * BEAM]; int m = 1; var hist = new float[BEAM][]; var h2 = new float[BEAM][]; for (int i = 0; i < BEAM; i++) { hist[i] = new float[C + P]; h2[i] = new float[C + P]; }
        var pos = C;                                                                    // the errors so far, the last one at pos
        for (int t = 0; t < n; t++) {
            float v = x[n0 + t]; int c = 0, wo = Math.Min(W.Length / P - 1, (n0 + t) / HOP) * P;
            for (int i = 0; i < m; i++) { var h = hist[i]; float s = 0; for (int k = 0; k < P; k++) s += W[wo + k] * h[pos + k]; for (int q = 0; q < 3; q++) { double e = q - 1 - v + s; key[c] = cost[i] + e * e; idx[c] = i * 3 + q; c++; } }
            Array.Sort(key, idx, 0, c); int nm = Math.Min(BEAM, c); double best = key[0]; int np = pos - 1, room = np < 0 ? C : np;
            for (int j = 0; j < nm; j++) {
                int i = idx[j] / 3, q = idx[j] % 3; var d = h2[j]; Array.Copy(hist[i], pos, d, room + 1, P - 1); d[room] = q - 1 - v;
                from[t * BEAM + j] = (byte)i; sym[t * BEAM + j] = (byte)q; cost[j] = key[j] - best;
            }
            var z = hist; hist = h2; h2 = z; m = nm; pos = room;
        }
        int g = 0; for (int t = n - 1; t >= 0; t--) { if (n0 + t >= lo) o[n0 + t] = sym[t * BEAM + g]; g = from[t * BEAM + g]; }
    }
}
