// Where can she go?  Every place she can stand (or hang, or swim) is worked out to the row with the game's own jump, and joined up into platforms; from each platform everything that a jump, a second jump,
// a fall or a flight as the moth can reach.  Flag 4: she flies a good hound's leap further.  In: a file of worlds (one for each castle and each set of powers).  Out: the platforms, and who reaches whom.  Used by tools/prove.py
using System; using System.IO; using System.Collections.Generic; using System.Threading; using System.Threading.Tasks;
class Prove {
    static int W, H; const int TALL = 15, LOW = 7;
    static int[] A1, A2;                                                     // rows moved, picture by picture: the first jump, the second.  After that she falls six a picture
    static int[] Arc(int v) { var o = new List<int>(); int y = 0; while (v < 0x600) { v = Math.Min(0x600, v + 0x98); int n = y + v; o.Add((n >> 8) - (y >> 8)); y = n; } return o.ToArray(); }
    static int Zero(int[] A) { for (int i = 0; i < A.Length; i++) if (A[i] >= 0) return i; return 0; }
    static int Cut(int[] A) { for (int i = 0; i < A.Length; i++) if (A[i] >= -2) return i; return 0; }
    class World {
        public byte[] c; public bool jump2, moth; public int far = 75; public bool[] tall, low, floor, hold; public int[] comp; public int n; public List<int>[] pts; public HashSet<int>[] to;
        byte Cell(int x, int y) { return x < 0 || y < 0 || x >= W || y >= H ? (byte)1 : c[(y >> 2) * W + x]; }
        bool Sol(int x, int y) { byte k = Cell(x, y); return k == 1 || k >= 6; }
        bool Two(int x, int y) { return Sol(x - 1, y) || Sol(x, y); }        // at x she stands on the cells x - 1 and x
        public void Prepare() {
            int N = W * H; tall = new bool[N]; low = new bool[N]; floor = new bool[N]; hold = new bool[N];
            for (int x = 1; x < W; x++) {
                int free = 0;
                for (int y = 0; y < H; y++) {
                    int i = y * W + x; tall[i] = free >= TALL; low[i] = free >= LOW; floor[i] = (y & 3) == 0 && (Two(x, y) || Cell(x - 1, y) == 2 || Cell(x, y) == 2);
                    hold[i] = tall[i] && ((y >= 6 && Cell(x, y - 6) == 3) || (y >= 5 && Cell(x, y - 5) == 4));
                    if (Two(x, y) || Cell(x - 1, y) == 5 || Cell(x, y) == 5) free = 0; else free++;       // (spikes count as no way)
                }
            }
            comp = new int[N]; for (int i = 0; i < N; i++) comp[i] = -1; var P = new List<List<int>>(); var st = new Stack<int>();
            for (int i = 0; i < N; i++) {                                    // platforms: walk one way and back
                if (comp[i] >= 0 || i % W == 0 || !(Stand(i) || hold[i])) continue; var l = new List<int>(); comp[i] = P.Count; st.Push(i);
                while (st.Count > 0) {
                    int j = st.Pop(), x = j % W, y = j / W; l.Add(j);
                    if (hold[j]) { Join(x + 1, y, P.Count, st, true); Join(x - 1, y, P.Count, st, true); Join(x, y + 1, P.Count, st, true); Join(x, y - 1, P.Count, st, true); }
                    if (Stand(j)) for (int s = -1; s < 2; s += 2) for (int dy = -4; dy <= 4; dy += 4) Join(x + s, y + dy, P.Count, st, false);
                }
                P.Add(l);
            }
            n = P.Count; pts = P.ToArray(); to = new HashSet<int>[n];
        }
        bool Stand(int i) { return floor[i] && (tall[i] || (moth && low[i])); }
        void Join(int x, int y, int k, Stack<int> st, bool holding) { if (x < 1 || x >= W || y < 1 || y >= H) return; int i = y * W + x; if (comp[i] < 0 && (holding ? hold[i] : Stand(i))) { comp[i] = k; st.Push(i); } }
        public void Run(int k, Work w) {
            var o = new HashSet<int>(); w.Reset(); int N = W * H, z1 = Zero(A1);
            foreach (int i in pts[k]) {
                int x = i % W, y = i / W;
                if (comp[i] >= 0 && hold[i] && floor[i]) o.Add(comp[i]);
                if (tall[i]) {
                    w.Push(i, 0, 0); if (hold[i]) w.Push(i, z1, 0);
                    if (floor[i] && !Two(x, y)) for (int d = 1; d < 3; d++) if (y + d < H && tall[i + d * W]) w.Push(i + d * W, z1, 0);      // down through a ledge
                }
                for (int s = -1; s < 2; s += 2) {
                    int j = i + s; if (j % W == 0) continue; if (comp[j] >= 0) o.Add(comp[j]); if (floor[j]) continue;
                    if (tall[j]) w.Push(j, z1, 0); if (!tall[i] && low[j]) w.Fly(j, far);
                }
                if (!tall[i]) w.Fly(i, far);
            }
            while (w.Any()) {
                while (w.stack.Count > 0) {
                    long q = w.stack.Pop(); int i = (int)(q >> 16), ph = (int)(q >> 2) & 0x3FFF, used = (int)(q & 3); int[] A = used == 0 ? A1 : A2; int dy = ph < A.Length ? A[ph] : 6, next = Math.Min(ph + 1, A.Length);
                    if (hold[i]) o.Add(comp[i]);
                    if (ph > 1) { if (used == 0 && jump2) w.Push(i, 0, 1); if (moth && (used == 1 || !jump2)) { int e = i; while ((e / W & 3) != 0 && e + W < N && low[e + W]) e += W; if ((e / W & 3) == 0) w.Fly(e, far - 2); } }
                    if (dy < -2) w.Push(i, Cut(A), used);                    // let go of the key: the jump is short
                    for (int s = -1; s < 2; s++) {
                        int j = i + s, ph2 = next; if (j % W == 0 || !tall[j]) continue; bool stop = false;
                        for (int r = 0; r < Math.Abs(dy) && !stop; r++) {
                            if (dy > 0) { if (floor[j]) { if (comp[j] >= 0) o.Add(comp[j]); stop = true; } else if (j + W < N && tall[j + W]) j += W; else stop = true; }
                            else if (j >= W && tall[j - W]) j -= W; else { ph2 = Math.Max(next, Zero(A)); break; }
                            if (!stop && hold[j]) o.Add(comp[j]);
                        }
                        if (stop) continue; if (dy >= 0 && floor[j]) { if (comp[j] >= 0) o.Add(comp[j]); } else w.Push(j, ph2, used);
                    }
                }
                int f; if (!w.PopFly(out f)) continue; int dust = w.dust[f];
                if (floor[f] && comp[f] >= 0) o.Add(comp[f]); if (hold[f]) o.Add(comp[f]);
                if (dust <= 0) { if (tall[f]) w.Push(f, Zero(A2), 2); continue; }      // (until then, whatever she reaches by falling she reaches by flying)
                for (int s = -1; s < 2; s++) {
                    int j = f + s; if (j % W == 0 || !low[j]) continue; if (s != 0) w.Fly(j, dust - 1); if (dust < 2) continue;      // four rows at a time, two pictures each
                    if (j >= 4 * W && low[j - W] && low[j - 2 * W] && low[j - 3 * W] && low[j - 4 * W]) w.Fly(j - 4 * W, dust - 2);
                    if (!floor[j] && j + 4 * W < N && low[j + W] && low[j + 2 * W] && low[j + 3 * W] && low[j + 4 * W]) w.Fly(j + 4 * W, dust - 2);
                }
            }
            o.Remove(k); o.Remove(-1); to[k] = o;
        }
    }
    class Work {
        int[] seen, dgen; uint[] mask; int gen; public int[] dust; public Stack<long> stack = new Stack<long>(); List<int>[] fly = new List<int>[110];
        public Work(int N) { seen = new int[N * 3]; mask = new uint[N * 3]; dust = new int[N]; dgen = new int[N]; for (int i = 0; i < 110; i++) fly[i] = new List<int>(); }
        public void Reset() { gen++; stack.Clear(); foreach (var l in fly) l.Clear(); }
        public void Push(int i, int ph, int used) { int k = i * 3 + used; if (seen[k] != gen) { seen[k] = gen; mask[k] = 0; } uint b = 1u << ph; if ((mask[k] & b) != 0) return; mask[k] |= b; stack.Push(((long)i << 16) | (long)(ph << 2) | (long)used); }
        public void Fly(int i, int d) { if (dgen[i] == gen && dust[i] >= d) return; dgen[i] = gen; dust[i] = d; fly[d].Add(i); }
        public bool Any() { if (stack.Count > 0) return true; foreach (var l in fly) if (l.Count > 0) return true; return false; }
        public bool PopFly(out int f) { for (int d = 109; d >= 0; d--) while (fly[d].Count > 0) { int e = fly[d].Count - 1; f = fly[d][e]; fly[d].RemoveAt(e); if (dust[f] == d) return true; } f = -1; return false; }
    }
    static void Main(string[] a) {
        A1 = Arc(-0x5C0 + 0x20); A2 = Arc(-0x500 + 0x20); if (Math.Max(A1.Length, A2.Length) > 30) throw new Exception("arc");      // both a little weaker than hers.  used: 0 neither the second jump nor the moth, 1 the second jump, 2 the moth's dust as well
        using (var f = new BinaryReader(File.OpenRead(a[0]))) using (var g = new BinaryWriter(new BufferedStream(File.Create(a[1]), 1 << 20))) {
            W = f.ReadInt32(); int ch = f.ReadInt32(), n = f.ReadInt32(); H = ch * 4;
            for (int q = 0; q < n; q++) {
                var w = new World(); int fl = f.ReadInt32(); w.jump2 = (fl & 1) != 0; w.moth = (fl & 2) != 0; if ((fl & 4) != 0) w.far = 105; w.c = f.ReadBytes(W * ch); w.Prepare(); int k = 0; var tm = System.Diagnostics.Stopwatch.StartNew();
                Parallel.For(0, 6, new ParallelOptions { MaxDegreeOfParallelism = 6 }, t => { var wk = new Work(W * H); while (true) { int m = Interlocked.Increment(ref k) - 1; if (m >= w.n) break; w.Run(m, wk); } });
                Console.Error.WriteLine("world {0}: {1} platforms, {2} ms", q, w.n, tm.ElapsedMilliseconds); g.Write(w.n); for (int i = 0; i < W * H; i++) g.Write(w.comp[i]); for (int i = 0; i < w.n; i++) { g.Write(w.to[i].Count); foreach (int t in w.to[i]) g.Write(t); }
            }
        }
    }
}
