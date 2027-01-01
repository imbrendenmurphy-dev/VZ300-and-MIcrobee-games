// VZonPC: an SD card on the BennVenn's SPI port ($39), presented as a FAT32 volume built from a PC folder.
// Used when the real VZDOS (VZDOS.VZ) is running. File data is read from the PC files on demand.
// Changes the DOS makes (SAVE, delete, rename, new folders) are written back to the PC folder by Flush(),
// which the machine calls once the card has been quiet for half a second, at power-off and at exit.
// Deleted files go to the Windows Recycle Bin.
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;

public sealed class SdCard
{
    public const int RES = 32, SEC = 512;
    /// <summary>Sectors per cluster (default 8: 4K clusters). Test aid: real SDHC cards are often formatted with 32K (64).</summary>
    public static int SPC = 8;
    /// <summary>Test aid: put the FAT32 volume in a partition starting at this sector, behind an MBR (0 = no partition table).</summary>
    public static long Part;
    /// <summary>Test aid: a FAT16 volume (as most cards of 2 GB or less come formatted), with a fixed 512-entry root folder.</summary>
    public static bool Fat16;
    /// <summary>Test aid: leave this many free clusters before the first file in a sub-folder, so it lies deep in a
    /// big card (e.g. past sector 2^24, 8 GB, where VZDOS 2.32 loses the top byte of a sector number). 0 = none.</summary>
    public static int GapClusters;
    bool gapDone;
    const int ROOTSECS = 32;
    /// <summary>Free clusters, so the DOS can save (16 MB at 4K a cluster). Test aid (vzemu `sdfree N`): fewer, for a nearly full card.</summary>
    public static int SPARE = 4096;
    /// <summary>Test aid (vzemu `sdfill N`): N clusters in use before the free space, so what the DOS saves lands deep in a big card.
    /// Nothing is written back to the PC folder then.</summary>
    public static int Fill;
    /// <summary>Test aid: give files their PC archive and read-only flags, as on a real card (off: every file is $20).</summary>
    public static bool RealAttributes;
    const int MAXFILES = 20000; const long MAXBYTES = 7L << 30;   // (VZDOS 2.32 cannot read past 8 GB)
    long rootBytes;   // kept free for the root's own files, which come last: VZDOS.VZ and SHELL.VZ must always be there

    public readonly string Root;
    readonly List<uint> fat = new List<uint> { 0x0FFFFFF8, 0x0FFFFFFF };
    readonly Dictionary<long, byte[]> meta = new Dictionary<long, byte[]>();   // boot sector + directories
    readonly Dictionary<long, byte[]> written = new Dictionary<long, byte[]>();
    readonly List<string> paths = new List<string>();
    int[] owner;  // per cluster: file index, or -1
    int[] ownIdx; // cluster number within the file
    int fatSz; long data0, totalSec;
    int nfiles; long nbytes;
    public int FileCount { get { return paths.Count; } }
    public long Reads, Writes;

    // ------------------------------------------------------------ building the volume
    sealed class Dir { public int Clus; public List<byte[]> Ents = new List<byte[]>(); }
    readonly List<Dir> dirs = new List<Dir>();
    readonly List<List<int>> fileClus = new List<List<int>>();  // the clusters of each file
    /// <summary>Test aid: leave a gap every FragEvery clusters of a file, as on a well-used card (0 = files in one piece).</summary>
    public static int FragEvery;
    /// <summary>Test aid: files get clusters from FileAt on (0 = straight after the folders), as Windows puts newly copied files far into a big card.
    /// Cluster 0x1C0000 with sdspc 32 is 28 GB in: past sector 2^24.</summary>
    public static int FileAt;
    /// <summary>With FileAt: only the files whose names start with this go up there (null = every file); the rest stay at the start.</summary>
    public static string FileAtName;
    int hiNext; readonly Dictionary<int, uint> hiFat = new Dictionary<int, uint>();

    public SdCard(string root)
    {
        Root = root;
        var rootDir = new Dir { Clus = Alloc(1) };   // cluster 2
        dirs.Add(rootDir);
        // the free space comes first: VZDOS looks for a free cluster from the start of the FAT, one sector at a time,
        // which took minutes to SAVE a file when it lay behind gigabytes of files
        for (int k = 0, left = Fill; left > 0; k++)
        {   // dummy files of under 4 GB each, which read as zeros: the free space then lies deep in the card
            int n = (int)Math.Min(left, 0xFFFFFFFFL / (SPC * SEC)); left -= n;
            rootDir.Ents.Add(Ent(("FILL" + k).PadRight(8) + "BIN", 0x20, Alloc(n), (long)n * SPC * SEC, new DateTime(2026, 1, 1)));
        }
        for (int i = 0; i < SPARE; i++) fat.Add(0);
        if (Directory.Exists(root)) foreach (var f in Directory.GetFiles(root)) rootBytes += new FileInfo(f).Length;
        if (Directory.Exists(root)) AddDir(rootDir, root, 0, 0);
        Finish();
    }

    int Alloc(int n)
    {
        int first = fat.Count;
        for (int i = 0; i < n; i++) fat.Add(i < n - 1 ? (uint)(first + i + 1) : 0x0FFFFFFF);
        return first;
    }

    List<int> AllocFile(int n, string name)
    {
        var r = new List<int>();
        if (FileAt > 0 && FileAtName != null && name.StartsWith(FileAtName, StringComparison.OrdinalIgnoreCase))
        {   // up high, out of the way of the other files, which go on filling the card from the start
            if (hiNext < FileAt) hiNext = FileAt;
            for (int i = 0; i < n; i++) { r.Add(hiNext); hiFat[hiNext] = i < n - 1 ? (uint)(hiNext + 1) : 0x0FFFFFFF; hiNext++; }
            return r;
        }
        if (FileAt > 0 && FileAtName == null) while (fat.Count < FileAt) fat.Add(0);
        for (int i = 0; i < n; i++)
        {
            if (FragEvery > 0 && i > 0 && i % FragEvery == 0) fat.Add(0);
            if (i > 0) fat[r[i - 1]] = (uint)fat.Count;
            r.Add(fat.Count); fat.Add(0x0FFFFFFF);
        }
        return r;
    }

    /// <summary>The sector holding byte n * 512 of a PC file on the card as it was built, or -1.</summary>
    public long FileLba(string path, long n)
    {
        for (int i = 0; i < paths.Count; i++)
            if (string.Equals(paths[i], path, StringComparison.OrdinalIgnoreCase))
                return n / SPC < fileClus[i].Count ? Part + ClusLba(fileClus[i][(int)(n / SPC)]) + n % SPC : -1;
        return -1;
    }

    /// <summary>The long-name entries in front of a file's 8.3 one, as a PC writes them (vzemu `sdlfn on`).</summary>
    public static bool LongNames;
    static void AddLfn(Dir d, string name, string n11)
    {
        if (!LongNames || n11.Substring(0, 8).TrimEnd() + (n11.Substring(8).Trim() == "" ? "" : "." + n11.Substring(8).TrimEnd()) == name) return;
        int sum = 0; foreach (char c in n11) sum = (((sum & 1) << 7) + (sum >> 1) + c) & 255;
        int n = (name.Length + 12) / 13; int[] at = { 1, 3, 5, 7, 9, 14, 16, 18, 20, 22, 24, 28, 30 };
        for (int i = n; i >= 1; i--)
        {
            var b = new byte[32]; b[0] = (byte)(i | (i == n ? 0x40 : 0)); b[11] = 0x0F; b[13] = (byte)sum;
            for (int k = 0; k < 13; k++) { int p = (i - 1) * 13 + k, v = p < name.Length ? name[p] : p == name.Length ? 0 : 0xFFFF; b[at[k]] = (byte)v; b[at[k] + 1] = (byte)(v >> 8); }
            d.Ents.Add(b);
        }
    }

    static byte[] Ent(string name11, int attr, int clus, long size, DateTime t)
    {
        var b = new byte[32];
        Encoding.ASCII.GetBytes(name11, 0, 11, b, 0);
        b[11] = (byte)attr;
        int d = t.Year < 1980 ? (1 << 5) | 1 : ((t.Year - 1980) << 9) | (t.Month << 5) | t.Day;
        int tm = (t.Hour << 11) | (t.Minute << 5) | (t.Second / 2);
        b[0x14] = (byte)(clus >> 16); b[0x15] = (byte)(clus >> 24);
        b[0x16] = (byte)tm; b[0x17] = (byte)(tm >> 8); b[0x18] = (byte)d; b[0x19] = (byte)(d >> 8);
        b[0x1A] = (byte)clus; b[0x1B] = (byte)(clus >> 8);
        b[0x1C] = (byte)size; b[0x1D] = (byte)(size >> 8); b[0x1E] = (byte)(size >> 16); b[0x1F] = (byte)(size >> 24);
        return b;
    }

    static string Clean(string s)
    {
        var sb = new StringBuilder();
        foreach (char c in s.ToUpperInvariant())
            if ((c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || "!#$%&'()-@^_`{}~".IndexOf(c) >= 0) sb.Append(c);
        return sb.ToString();
    }

    /// <summary>8.3 short name (11 chars, space padded); long or odd names get a ~N alias.</summary>
    static string ShortName(string name, bool isDir, HashSet<string> used)
    {
        string bn = isDir ? name : Path.GetFileNameWithoutExtension(name), ex = isDir ? "" : Path.GetExtension(name).TrimStart('.');
        string b = Clean(bn), e = Clean(ex);
        if (e.Length > 3) e = e.Substring(0, 3);
        bool fits = b.Length > 0 && b.Length <= 8 && b == bn.ToUpperInvariant() && e == ex.ToUpperInvariant() && name.Split('.').Length <= 2;
        string n11;
        if (fits) n11 = b.PadRight(8) + e.PadRight(3);
        else
        {
            if (b.Length == 0) b = "FILE";
            int k = 1;
            do { string t = "~" + k; n11 = (b.Length > 8 - t.Length ? b.Substring(0, 8 - t.Length) : b) + t; n11 = n11.PadRight(8) + e.PadRight(3); k++; }
            while (used.Contains(n11));
        }
        if (used.Contains(n11))
        {
            int k = 1; string b2 = n11.Substring(0, 8).TrimEnd();
            do { string t = "~" + k; n11 = ((b2.Length > 8 - t.Length ? b2.Substring(0, 8 - t.Length) : b2) + t).PadRight(8) + n11.Substring(8); k++; }
            while (used.Contains(n11));
        }
        used.Add(n11);
        return n11;
    }

    void AddDir(Dir d, string path, int parentClus, int depth)
    {
        var used = new HashSet<string>();
        if (depth > 0)
        {
            d.Ents.Add(Ent(".          ", 0x10, d.Clus, 0, Directory.GetLastWriteTime(path)));
            d.Ents.Add(Ent("..         ", 0x10, parentClus, 0, Directory.GetLastWriteTime(path)));
        }
        string[] subs, files;
        try { subs = Directory.GetDirectories(path); files = Directory.GetFiles(path); } catch { return; }
        Array.Sort(subs, StringComparer.OrdinalIgnoreCase); Array.Sort(files, StringComparer.OrdinalIgnoreCase);
        // with a gap (sdgap), the root's own files go first, so the DOS and the shell stay near the card's start
        bool filesFirst = GapClusters > 0 && depth == 0;
        for (int pass = 0; pass < 2; pass++)
        {
            if ((pass == 0) != filesFirst)
            {
                foreach (var s in subs)
                {
                    var fi = new DirectoryInfo(s);
                    if ((fi.Attributes & (FileAttributes.Hidden | FileAttributes.System)) != 0 || depth >= 8) continue;
                    var sd = new Dir { Clus = Alloc(1) };
                    dirs.Add(sd);
                    string sn = ShortName(fi.Name, true, used);
                    AddLfn(d, fi.Name, sn);
                    d.Ents.Add(Ent(sn, 0x10, sd.Clus, 0, fi.LastWriteTime));
                    AddNode(new Node { IsDir = true, Clus = sd.Clus, Parent = d.Clus, Name11 = sn, PcPath = s });
                    AddDir(sd, s, depth == 0 ? 0 : d.Clus, depth + 1);
                }
            }
            else
            {
                foreach (var f in files)
                {
                    var fi = new FileInfo(f);
                    if ((fi.Attributes & (FileAttributes.Hidden | FileAttributes.System)) != 0) continue;
                    if (nfiles >= MAXFILES || nbytes + fi.Length > MAXBYTES - (depth > 0 ? rootBytes : 0) || fi.Length > 0xFFFFFFFFL) continue;
                    int n = (int)((fi.Length + SPC * SEC - 1) / (SPC * SEC));
                    if (depth > 0 && !gapDone && GapClusters > 0) { for (int g = 0; g < GapClusters; g++) fat.Add(0); gapDone = true; }
                    var chain = AllocFile(n, fi.Name); int c = n > 0 ? chain[0] : 0;
                    if (n > 0) { fileClus.Add(chain); paths.Add(f); }
                    nfiles++; nbytes += fi.Length;
                    string fn = ShortName(fi.Name, false, used);
                    // Every file is shown as freshly copied to a card ($20, archive), so the whole folder works. With
                    // RealAttributes (vzemu `sdattr real`) the PC file's own flags are used instead, as a card written by
                    // Windows has them: VZDOS 2.32 only opens a file whose attribute byte is exactly $20, so a file without
                    // the archive flag (7-Zip can leave it off) is listed by VZ-DECK but NOT FOUND by the DOS.
                    int fattr = !RealAttributes ? 0x20 : ((fi.Attributes & FileAttributes.Archive) != 0 ? 0x20 : 0) | ((fi.Attributes & FileAttributes.ReadOnly) != 0 ? 0x01 : 0);
                    AddLfn(d, fi.Name, fn);
                    d.Ents.Add(Ent(fn, fattr, c, fi.Length, fi.LastWriteTime));
                    var node = new Node { Clus = c, Parent = d.Clus, Name11 = fn, PcPath = f, Size = fi.Length, File = n > 0 ? paths.Count - 1 : -1 };
                    node.Chain.AddRange(chain);
                    AddNode(node);
                }
            }
        }
    }

    void Finish()
    {
        // directories: extend chains for big folders, then store their sectors
        int per = SPC * SEC / 32;
        var dirData = new List<KeyValuePair<List<int>, byte[]>>();
        foreach (var d in dirs)
        {
            int need = Math.Max(1, (d.Ents.Count + 1 + per - 1) / per);
            var chain = new List<int> { d.Clus };
            while (chain.Count < need) { int n = fat.Count; fat.Add(0x0FFFFFFF); fat[chain[chain.Count - 1]] = (uint)n; chain.Add(n); }
            var data = new byte[need * SPC * SEC];
            for (int i = 0; i < d.Ents.Count; i++) Array.Copy(d.Ents[i], 0, data, i * 32, 32);
            dirData.Add(new KeyValuePair<List<int>, byte[]>(chain, data));
        }
        int clusters = Math.Max(fat.Count, hiNext) + 8;
        if (Fat16 && clusters < 4086) clusters = 4086;
        if (Fat16 && clusters > 65524) throw new Exception("too many clusters for FAT16: use a bigger sdspc");
        fatSz = (clusters * (Fat16 ? 2 : 4) + SEC - 1) / SEC;
        data0 = RES + 2 * fatSz + (Fat16 ? ROOTSECS : 0);
        totalSec = data0 + (long)(clusters - 2) * SPC;
        while (fat.Count < clusters) fat.Add(0);
        foreach (var kv in hiFat) fat[kv.Key] = kv.Value;
        owner = new int[clusters]; ownIdx = new int[clusters];
        for (int i = 0; i < clusters; i++) owner[i] = -1;
        for (int f = 0; f < fileClus.Count; f++)
            for (int k = 0; k < fileClus[f].Count; k++) { owner[fileClus[f][k]] = f; ownIdx[fileClus[f][k]] = k; }
        if (Fat16)
        {
            // the root folder lives in its own region before the data, not in cluster 2
            var rd = dirData[0].Value; dirData.RemoveAt(0);
            if (dirs[0].Ents.Count > ROOTSECS * SEC / 32 - 1) throw new Exception("too many files in the card's root for FAT16");
            for (int s = 0; s < ROOTSECS; s++) { var sec = new byte[SEC]; if ((s + 1) * SEC <= rd.Length) Array.Copy(rd, s * SEC, sec, 0, SEC); meta[RES + 2 * fatSz + s] = sec; }
        }
        foreach (var kv in dirData)
            for (int i = 0; i < kv.Key.Count; i++)
                for (int s = 0; s < SPC; s++)
                {
                    var sec = new byte[SEC]; Array.Copy(kv.Value, (i * SPC + s) * SEC, sec, 0, SEC);
                    meta[ClusLba(kv.Key[i]) + s] = sec;
                }
        // boot sector (FAT32 BPB, no partition table) and FSInfo
        var b = new byte[SEC];
        b[0] = 0xEB; b[1] = 0x58; b[2] = 0x90; Encoding.ASCII.GetBytes("MSDOS5.0", 0, 8, b, 3);
        W16(b, 11, SEC); b[13] = (byte)SPC; W16(b, 14, RES); b[16] = 2; b[21] = 0xF8; W16(b, 24, 63); W16(b, 26, 255);
        if (Fat16)
        {
            W16(b, 17, ROOTSECS * SEC / 32); if (totalSec < 65536) W16(b, 19, (int)totalSec); else W32(b, 32, (uint)totalSec);
            W16(b, 22, fatSz); b[36] = 0x80; b[38] = 0x29; W32(b, 39, 0x56A30001);
            Encoding.ASCII.GetBytes("VZONPC SD  FAT16   ", 0, 19, b, 43);
        }
        else
        {
            W32(b, 32, (uint)totalSec); W32(b, 36, (uint)fatSz); W32(b, 44, 2); W16(b, 48, 1); W16(b, 50, 6);
            b[64] = 0x80; b[66] = 0x29; W32(b, 67, 0x56A30001);
            Encoding.ASCII.GetBytes("VZONPC SD  FAT32   ", 0, 19, b, 71);
        }
        b[510] = 0x55; b[511] = 0xAA;
        meta[0] = b; meta[6] = (byte[])b.Clone();
        var fsi = new byte[SEC]; W32(fsi, 0, 0x41615252); W32(fsi, 484, 0x61417272); W32(fsi, 488, 0xFFFFFFFF); W32(fsi, 492, 0xFFFFFFFF);
        fsi[510] = 0x55; fsi[511] = 0xAA; meta[1] = fsi;
    }
    static void W16(byte[] b, int o, int v) { b[o] = (byte)v; b[o + 1] = (byte)(v >> 8); }
    static void W32(byte[] b, int o, uint v) { b[o] = (byte)v; b[o + 1] = (byte)(v >> 8); b[o + 2] = (byte)(v >> 16); b[o + 3] = (byte)(v >> 24); }
    long ClusLba(int c) { return data0 + (long)(c - 2) * SPC; }

    // ------------------------------------------------------------ sectors
    FileStream cur; int curIdx = -1;

    static readonly bool readLog = Environment.GetEnvironmentVariable("SDREADLOG") == "1";
    public byte[] ReadSector(long lba)
    {
        Reads++;
        if (lba >= Part + totalSec) offReads++;
        if (readLog) Console.WriteLine("SD read {0} ({1})", lba, Where(Part > 0 && lba >= Part ? lba - Part : lba));
        if (Part > 0)
        {
            if (lba == 0) return Mbr();
            if (lba < Part) { byte[] g; return gap.TryGetValue(lba, out g) ? g : new byte[SEC]; }
            lba -= Part;
        }
        return Sector(lba);
    }

    byte[] Mbr()
    {
        var m = new byte[SEC];
        m[0x1BE] = 0; m[0x1BE + 4] = (byte)(Fat16 ? 0x06 : 0x0C);
        W32(m, 0x1BE + 8, (uint)Part); W32(m, 0x1BE + 12, (uint)totalSec);
        m[510] = 0x55; m[511] = 0xAA;
        return m;
    }

    byte[] Sector(long lba)
    {
        byte[] s;
        if (written.TryGetValue(lba, out s)) return s;
        if (meta.TryGetValue(lba, out s)) return s;
        var r = new byte[SEC];
        if (lba >= RES && lba < RES + 2 * fatSz)
        {
            int per = Fat16 ? SEC / 2 : SEC / 4;
            long off = (lba - RES) % fatSz * per;
            for (int i = 0; i < per; i++)
            {
                long e = off + i; uint v = e < fat.Count ? fat[(int)e] : 0;
                if (Fat16) W16(r, i * 2, (int)(v >= 0x0FFFFFF8 ? 0xFFFF : v)); else W32(r, i * 4, v);
            }
            return r;
        }
        if (lba >= data0)
        {
            long cl = (lba - data0) / SPC + 2; int sub = (int)((lba - data0) % SPC);
            if (cl < owner.Length && owner[cl] >= 0)
            {
                int f = owner[cl];
                try
                {
                    if (curIdx != f) { if (cur != null) cur.Dispose(); cur = new FileStream(paths[f], FileMode.Open, FileAccess.Read, FileShare.ReadWrite); curIdx = f; }
                    cur.Position = ((long)ownIdx[cl] * SPC + sub) * SEC;
                    int got = 0; while (got < SEC) { int n = cur.Read(r, got, SEC - got); if (n <= 0) break; got += n; }
                }
                catch { if (cur != null) cur.Dispose(); cur = null; curIdx = -1; }
            }
        }
        return r;
    }

    readonly Dictionary<long, byte[]> gap = new Dictionary<long, byte[]>();   // sectors written in front of the partition
    long offReads, offWrites;

    /// <summary>Checks the FAT32 volume as it stands now, as CHKDSK would (vzemu `sdcheck`). Returns what is wrong with it.</summary>
    public List<string> Check()
    {
        var bad = new List<string>();
        if (Fat16) { bad.Add("sdcheck: FAT32 only"); return bad; }
        int max = (int)((totalSec - data0) / SPC) + 2;    // one past the last cluster
        var f = new uint[max];
        for (int i = 0; i < max; i++) { var s = Sector(RES + i / 128); int o = i % 128 * 4; f[i] = (uint)(s[o] | s[o + 1] << 8 | s[o + 2] << 16 | s[o + 3] << 24) & 0x0FFFFFFF; }
        if (gap.Count > 0) bad.Add(gap.Count + " sector(s) written in front of the partition");
        if (offWrites > 0) bad.Add(offWrites + " write(s) past the end of the card");
        if (offReads > 0) bad.Add(offReads + " read(s) past the end of the card (a real card answers with an error)");
        if (f[0] != 0x0FFFFFF8) bad.Add("FAT entry 0 changed");
        int mism = 0;
        foreach (var kv in written) if (kv.Key >= RES && kv.Key < RES + fatSz)
        {
            byte[] t; if (!written.TryGetValue(kv.Key + fatSz, out t)) { mism++; continue; }
            for (int i = 0; i < SEC; i++) if (t[i] != kv.Value[i]) { mism++; break; }
        }
        if (mism > 0) bad.Add("the second FAT was not kept in step (" + mism + " sector(s))");
        var use = new Dictionary<int, string>();
        CheckDir(2, "/", f, use, bad, 0);
        int lost = 0; for (int i = 2; i < max; i++) if (f[i] != 0 && !use.ContainsKey(i)) lost++;
        if (lost > 0) bad.Add(lost + " lost cluster(s)");
        for (long l = RES + (max - 1) / 128; l < RES + fatSz; l++)
        {
            var s = Sector(l); for (int i = 0; i < 128; i++) if ((l - RES) * 128 + i >= max && (s[i * 4] | s[i * 4 + 1] | s[i * 4 + 2] | s[i * 4 + 3]) != 0) { bad.Add("FAT entry " + ((l - RES) * 128 + i) + " used, past the last cluster"); break; }
        }
        return bad;
    }

    List<int> CheckChain(int c, string who, uint[] f, Dictionary<int, string> use, List<string> bad)
    {
        var r = new List<int>();
        while (true)
        {
            if (c < 2 || c >= f.Length) { bad.Add(who + ": chain runs to cluster " + c); return r; }
            string o; if (use.TryGetValue(c, out o)) { bad.Add(who + ": shares cluster " + c + " with " + o); return r; }
            use[c] = who; r.Add(c);
            uint n = f[c]; if (n >= 0x0FFFFFF8) return r;
            if (n == 0) { bad.Add(who + ": cluster " + c + " is marked free"); return r; }
            c = (int)n;
        }
    }

    void CheckDir(int c, string path, uint[] f, Dictionary<int, string> use, List<string> bad, int depth)
    {
        if (depth > 16) return;
        var names = new HashSet<string>(); bool end = false;
        foreach (int cl in CheckChain(c, path, f, use, bad))
            for (int s = 0; s < SPC && !end; s++)
            {
                var d = (byte[])Sector(ClusLba(cl) + s).Clone();
                for (int o = 0; o < SEC; o += 32)
                {
                    if (d[o] == 0) { end = true; break; }
                    if (d[o] == 0xE5 || d[o] == '.' || (d[o + 11] & 8) != 0) continue;
                    string n = Encoding.ASCII.GetString(d, o, 11), who = path + n;
                    foreach (char ch in n) if (ch < 32 || ch > 126) { bad.Add(path + ": an entry with a bad name"); break; }
                    if (!names.Add(n)) bad.Add(who + ": there twice");
                    int fc = d[o + 26] | d[o + 27] << 8 | d[o + 20] << 16 | d[o + 21] << 24;
                    long size = BitConverter.ToUInt32(d, o + 28);
                    if ((d[o + 11] & 0x10) != 0) { CheckDir(fc, who.TrimEnd() + "/", f, use, bad, depth + 1); continue; }
                    if (size == 0 && fc == 0) continue;
                    int len = CheckChain(fc, who, f, use, bad).Count;
                    long need = (size + SPC * SEC - 1) / (SPC * SEC);
                    if (len != need) bad.Add(who + ": " + size + " bytes need " + need + " cluster(s), it has " + len);
                }
            }
    }

    public void WriteSector(long lba, byte[] d)
    {
        Writes++;
        if (Part > 0) { if (lba < Part) { gap[lba] = d; return; } lba -= Part; }
        if (lba >= totalSec) offWrites++;
        written[lba] = d;
        dirty.Add(lba);
        if (lba >= RES && lba < RES + 2 * fatSz)
        {
            // keep the FAT copy in step so later reads of either FAT agree
            int per = Fat16 ? SEC / 2 : SEC / 4;
            long off = (lba - RES) % fatSz * per;
            for (int i = 0; i < per; i++)
            {
                long e = off + i; if (e >= fat.Count) break;
                if (Fat16) { uint v = (uint)(d[i * 2] | (d[i * 2 + 1] << 8)); fat[(int)e] = v >= 0xFFF8 ? 0x0FFFFFFF : v; }
                else fat[(int)e] = (uint)(d[i * 4] | (d[i * 4 + 1] << 8) | (d[i * 4 + 2] << 16) | (d[i * 4 + 3] << 24));
            }
        }
    }

    public void Close() { if (cur != null) cur.Dispose(); cur = null; curIdx = -1; }

    // ------------------------------------------------------------ write-back to the PC folder
    sealed class Node
    {
        public bool IsDir; public int Clus, Parent; public string Name11, PcPath; public long Size; public int File = -1;
        public List<int> Chain = new List<int>();
        public string Key { get { return Clus != 0 ? "C" + Clus : "E" + Parent + "/" + Name11; } }
    }
    Dictionary<string, Node> baseline = new Dictionary<string, Node>();
    readonly HashSet<long> dirty = new HashSet<long>();
    public bool Dirty { get { return dirty.Count > 0; } }
    public int FlushedFiles;

    void AddNode(Node n) { baseline[n.Key] = n; }

    static string PcName(string n11)
    {
        string b = n11.Substring(0, 8).TrimEnd(), e = n11.Substring(8).TrimEnd();
        string n = e.Length > 0 ? b + "." + e : b;
        var sb = new StringBuilder();
        foreach (char c in n) sb.Append(c < 32 || Array.IndexOf(Path.GetInvalidFileNameChars(), c) >= 0 ? '_' : c);
        return sb.ToString();
    }

    List<int> ChainOf(int c)
    {
        var r = new List<int>();
        while (c >= 2 && c < fat.Count && r.Count < 1 << 20)
        {
            r.Add(c);
            uint nx = fat[c] & 0x0FFFFFFF;
            if (nx >= 0x0FFFFFF8 || nx < 2) break;
            c = (int)nx;
        }
        return r;
    }

    void Walk(int dirClus, string pcDir, List<Node> outList, int depth, HashSet<int> seen)
    {
        if (depth > 16 || !seen.Add(dirClus)) return;
        var secs = new List<long>();
        if (Fat16 && depth == 0) for (int s = 0; s < ROOTSECS; s++) secs.Add(RES + 2 * fatSz + s);
        else foreach (int c in ChainOf(dirClus)) for (int s = 0; s < SPC; s++) secs.Add(ClusLba(c) + s);
        foreach (long ls in secs)
            {
                byte[] sec = Sector(ls);
                for (int o = 0; o < SEC; o += 32)
                {
                    int b0 = sec[o];
                    if (b0 == 0) return;
                    int attr = sec[o + 11];
                    if (b0 == 0xE5 || attr == 0x0F || (attr & 0x08) != 0 || b0 == '.') continue;
                    string n11 = Encoding.ASCII.GetString(sec, o, 11);
                    if (b0 == 0x05) n11 = (char)0xE5 + n11.Substring(1);
                    int cl = sec[o + 0x1A] | (sec[o + 0x1B] << 8) | (sec[o + 0x14] << 16) | (sec[o + 0x15] << 24);
                    long size = (uint)(sec[o + 0x1C] | (sec[o + 0x1D] << 8) | (sec[o + 0x1E] << 16) | (sec[o + 0x1F] << 24));
                    var n = new Node { IsDir = (attr & 0x10) != 0, Clus = cl, Parent = dirClus, Name11 = n11, Size = size };
                    Node old;
                    bool known = baseline.TryGetValue(n.Key, out old) && old.IsDir == n.IsDir;
                    n.PcPath = known && old.Name11 == n11 && old.Parent == dirClus ? old.PcPath : Path.Combine(pcDir, PcName(n11));
                    if (known) n.File = old.File;
                    if (!n.IsDir) n.Chain = cl >= 2 ? ChainOf(cl) : new List<int>();
                    outList.Add(n);
                    if (n.IsDir && cl >= 2) Walk(cl, n.PcPath, outList, depth + 1, seen);
                }
            }
    }

    bool Inside(string p)
    {
        string full = Path.GetFullPath(p), root = Path.GetFullPath(Root).TrimEnd(Path.DirectorySeparatorChar) + Path.DirectorySeparatorChar;
        return full.StartsWith(root, StringComparison.OrdinalIgnoreCase);
    }

    /// <summary>Copies a PC file's data into the card image, so the PC file can be changed or removed.</summary>
    void Pin(Node old)
    {
        if (old == null || old.File < 0) return;
        foreach (int c in old.Chain)
        {
            if (c >= owner.Length || owner[c] != old.File) continue;
            for (int s = 0; s < SPC; s++)
            {
                long lba = ClusLba(c) + s;
                if (!written.ContainsKey(lba)) written[lba] = Sector(lba);
            }
            owner[c] = -1;
        }
        Close();
    }

    static void Recycle(string p, bool dir) { Portable.Trash(p, dir); }

    /// <summary>Writes the DOS's changes back to the PC folder. Returns the number of files and folders changed.</summary>
    public int Flush(Action<string> log)
    {
        if (dirty.Count == 0 || Fill > 0) return 0;   // (the dummy files must never reach the PC)
        var now = new List<Node>();
        Walk(2, Root, now, 0, new HashSet<int>());
        var nowKeys = new Dictionary<string, Node>();
        foreach (var n in now) nowKeys[n.Key] = n;
        var targets = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var n in now) targets.Add(Path.GetFullPath(n.PcPath));
        int changes = 0;

        // 1. folders: create new ones, follow renames
        foreach (var n in now)
        {
            if (!n.IsDir || !Inside(n.PcPath)) continue;
            Node old; baseline.TryGetValue(n.Key, out old);
            try
            {
                if (old != null && old.IsDir && !string.Equals(old.PcPath, n.PcPath, StringComparison.OrdinalIgnoreCase) && Directory.Exists(old.PcPath) && !Directory.Exists(n.PcPath))
                { Directory.Move(old.PcPath, n.PcPath); changes++; log("SD card: renamed folder " + Path.GetFileName(old.PcPath) + " -> " + Path.GetFileName(n.PcPath)); }
                else if (!Directory.Exists(n.PcPath)) { Directory.CreateDirectory(n.PcPath); changes++; log("SD card: new folder " + Path.GetFileName(n.PcPath)); }
            }
            catch (Exception ex) { log("SD card: can't write " + n.PcPath + ": " + ex.Message); }
        }

        // 2. files: new, changed or renamed
        foreach (var n in now)
        {
            if (n.IsDir || !Inside(n.PcPath)) continue;
            Node old; baseline.TryGetValue(n.Key, out old);
            if (old != null && old.IsDir) old = null;
            bool renamed = old != null && !string.Equals(old.PcPath, n.PcPath, StringComparison.OrdinalIgnoreCase);
            bool changed = old == null || old.Size != n.Size || old.Chain.Count != n.Chain.Count;
            if (!changed) for (int i = 0; i < n.Chain.Count; i++) if (n.Chain[i] != old.Chain[i]) { changed = true; break; }
            if (!changed)
                foreach (int c in n.Chain) { for (int s = 0; s < SPC && !changed; s++) if (dirty.Contains(ClusLba(c) + s)) changed = true; if (changed) break; }
            if (!changed && !renamed) continue;
            try
            {
                // a plain move only if nothing new now lives at the old path (NAME.TXT -> NAME.BAK
                // while a new NAME.TXT is written: copy from the card instead), and with the file closed
                if (renamed && !changed && File.Exists(old.PcPath) && !File.Exists(n.PcPath) && !targets.Contains(Path.GetFullPath(old.PcPath)))
                {
                    Close();
                    File.Move(old.PcPath, n.PcPath);
                    if (old.File >= 0) { paths[old.File] = n.PcPath; Close(); }
                    log("SD card: renamed " + Path.GetFileName(old.PcPath) + " -> " + Path.GetFileName(n.PcPath));
                }
                else
                {
                    Pin(old);
                    // also free any other PC file about to be overwritten under this name
                    foreach (var b in baseline.Values)
                        if (!b.IsDir && b.File >= 0 && string.Equals(b.PcPath, n.PcPath, StringComparison.OrdinalIgnoreCase)) Pin(b);
                    var data = new byte[n.Size];
                    long pos = 0;
                    foreach (int c in n.Chain)
                        for (int s = 0; s < SPC && pos < n.Size; s++)
                        {
                            byte[] sec = Sector(ClusLba(c) + s);
                            int k = (int)Math.Min(SEC, n.Size - pos);
                            Array.Copy(sec, 0, data, pos, k); pos += k;
                        }
                    Directory.CreateDirectory(Path.GetDirectoryName(n.PcPath));
                    File.WriteAllBytes(n.PcPath, data);
                    n.File = -1;
                    if (renamed && File.Exists(old.PcPath) && !targets.Contains(Path.GetFullPath(old.PcPath))) Recycle(old.PcPath, false);
                    log("SD card: " + (old == null ? "saved " : "updated ") + Path.GetFileName(n.PcPath) + " (" + n.Size + " bytes)");
                }
                changes++; FlushedFiles++;
            }
            catch (Exception ex) { log("SD card: can't write " + n.PcPath + ": " + ex.Message); }
        }

        // 3. deleted files and folders (to the Recycle Bin), unless something new now lives at that path
        foreach (var old in baseline.Values)
        {
            if (nowKeys.ContainsKey(old.Key)) continue;
            string p = Path.GetFullPath(old.PcPath);
            if (targets.Contains(p) || !Inside(p)) { Pin(old); continue; }
            Pin(old);
            if (old.IsDir ? Directory.Exists(p) : File.Exists(p))
            {
                Recycle(p, old.IsDir); changes++;
                log("SD card: deleted " + Path.GetFileName(p) + " (moved to the Recycle Bin)");
            }
        }

        baseline = nowKeys;
        dirty.Clear();
        return changes;
    }

    // ------------------------------------------------------------ SPI (SD protocol, SDHC block addressing)
    readonly Queue<int> q = new Queue<int>();
    List<int> cmd; int last = 0xFF;
    long wrLba = -1; List<int> wrBuf; bool wrStarted; bool appCmd;

    // Test aids, all 0 (an ideal card) unless set: T-states from a read command to its data, from one block of a
    // multi-block read to the next, and the shortest time from an OUT to an IN that gets the whole byte.
    public static int Latency, BlockGap, SpiTime;
    // ... and for writes: T-states the card stays busy after a block, and how many of the next ones it refuses.
    public static int WriteBusy, WriteFail;
    // As real cards: during a multi-block read (CMD18) only CMD12 is obeyed.  Any other command is ignored and the data keep coming.
    public static bool Strict; public static int StrictHits;
    // ... and a command sent before the last one's answer has been clocked out (a byte for the answer, one more after it) is not heard.
    public static int EarlyHits; int unanswered; bool early;
    // ... and the card listens all the time: while data come, every byte sent has to be $FF.  It listens bit by bit: a 0 and
    // then a 1 start a command of 48 bits, wherever they fall in the bytes.  A real command that falls into those (the CMD12 that should
    // end the read) is not heard; and $08 over and over reads, four bits on, as $40 $80 ...: CMD0, reset.  The card is idle after that and
    // refuses to read until it is started again (CMD55 + CMD41, or CMD1).  Deselecting it ends a command half heard.
    public static int DirtyBytes, DeafHits, FalseResets; int frame, heard, before = 1; bool idle;
    void Listen(int v)
    {
        for (int b = 7; b >= 0; b--)
        {
            int bit = v >> b & 1;
            if (frame > 0)
            {
                frame--;
                if (frame >= 40) heard = heard << 1 | bit;          // the six bits that say which command
                if (frame == 0 && heard == 0) { FalseResets++; idle = true; q.Clear(); multi = -1; }
            }
            else if (before == 0 && bit == 1) { frame = 46; heard = 0; }
            before = bit;
        }
    }
    public void Deselect() { frame = 0; before = 1; }
    public static bool ByteAddressed;   // a standard-capacity card (2 GB or less): commands take byte addresses
    const int BUSY = 0x1FD;     // in the queue: 0 until busyTo
    long busyTo;
    public readonly List<string> WriteLog = new List<string>();
    string Where(long lba)
    {
        long cl = (lba - data0) / SPC + 2;
        if (lba < data0) return lba == 0 ? "boot sector" : lba < RES ? "reserved area" : lba < RES + 2 * fatSz ? "FAT" : "root folder";
        foreach (var n in baseline.Values)
        {
            int k = n.Chain.IndexOf((int)cl);
            if (k >= 0) return Path.GetFileName(n.PcPath) + " sector " + (k * SPC + (lba - data0) % SPC);
        }
        return meta.ContainsKey(lba) ? "a folder" : "free space";
    }
    public Func<long> Clock;
    const int MARK = 0x1FE;     // in the queue: the start-of-data token, held back until readyAt
    long readyAt, outAt, multi = -1;
    long Now { get { return Clock != null ? Clock() : 0; } }

    public int In() { return SpiTime > 0 && Now - outAt < SpiTime ? (last << 1 | 1) & 0xFF : last; }

    int Next()
    {
        if (q.Count == 0 && multi >= 0) { readyAt = Now + BlockGap; QueueBlock(++multi); }
        if (q.Count == 0) return 0xFF;
        if (q.Peek() == BUSY) { if (Now < busyTo) return 0; q.Dequeue(); return 0xFF; }
        if (q.Peek() == MARK) { if (Now < readyAt) return 0xFF; q.Dequeue(); return 0xFE; }
        return q.Dequeue();
    }

    void QueueBlock(long lba)
    {
        q.Enqueue(MARK);
        foreach (var x in ReadSector(lba)) q.Enqueue(x);
        q.Enqueue(0); q.Enqueue(0);
    }

    public void Out(int v)
    {
        outAt = Now;
        if (wrLba >= 0)
        {
            if (!wrStarted)
            {
                if (v == 0xFE) wrStarted = true;
                last = q.Count > 0 ? q.Dequeue() : 0xFF; return;
            }
            wrBuf.Add(v);
            if (wrBuf.Count == SEC + 2)
            {
                var d = new byte[SEC]; for (int i = 0; i < SEC; i++) d[i] = (byte)wrBuf[i];
                bool ok = WriteFail <= 0; if (!ok) WriteFail--;
                WriteLog.Add(Where(wrLba) + (ok ? "" : " (refused)"));
                if (ok) WriteSector(wrLba, d);
                wrLba = -1; busyTo = Now + WriteBusy;
                q.Clear(); q.Enqueue(ok ? 0x05 : 0x0D); q.Enqueue(0x00); q.Enqueue(BUSY);
            }
            last = 0xFF; return;
        }
        if (cmd != null)
        {
            cmd.Add(v); last = 0xFF;
            if (cmd.Count == 6) { Do(cmd); cmd = null; }
            return;
        }
        if (Strict && (q.Count > 0 || multi >= 0) && (frame > 0 || v != 0xFF && (v & 0xC0) != 0x40))
        {
            if (v != 0xFF && (v & 0xC0) != 0x40) DirtyBytes++;
            if (frame > 0 && (v & 0xC0) == 0x40) DeafHits++;
            Listen(v);
            if (unanswered > 0) unanswered--;
            last = Next(); return;
        }
        if ((v & 0xC0) == 0x40 && (q.Count == 0 || multi >= 0)) { cmd = new List<int> { v }; early = unanswered > 0; last = 0xFF; return; }
        if (unanswered > 0) unanswered--;
        last = Next();
    }

    void Do(List<int> c)
    {
        int n = c[0] & 0x3F; long arg = ((long)c[1] << 24) | ((long)c[2] << 16) | ((long)c[3] << 8) | (long)c[4];
        if (ByteAddressed && (n == 17 || n == 18 || n == 24)) arg /= SEC;
        if (Strict && early) { EarlyHits++; return; }
        unanswered = 2;
        if (Strict && multi >= 0 && n != 12) { StrictHits++; return; }
        q.Clear(); multi = -1;
        bool app = appCmd; appCmd = false;
        if (idle)
        {
            if (n == 1 || app && n == 41) idle = false;
            else if (n != 0 && n != 8 && n != 55 && n != 58) { q.Enqueue(0x05); return; }    // illegal while idle
        }
        switch (n)
        {
            case 0: q.Enqueue(0x01); break;
            case 8: foreach (int x in new[] { 0x01, 0, 0, 1, 0xAA }) q.Enqueue(x); break;
            case 55: q.Enqueue(0x01); appCmd = true; break;
            case 41: q.Enqueue(0x00); break;
            case 1: q.Enqueue(0x00); break;
            case 58: foreach (int x in new[] { 0x00, ByteAddressed ? 0x80 : 0xC0, 0xFF, 0x80, 0x00 }) q.Enqueue(x); break;
            case 16: q.Enqueue(0x00); break;
            case 12: q.Enqueue(0xFF); q.Enqueue(0x00); break;
            case 13: q.Enqueue(0x00); q.Enqueue(0x00); break;
            case 9: case 10:
                {
                    q.Enqueue(0x00); q.Enqueue(0xFF); q.Enqueue(0xFE);
                    var reg = new byte[16];
                    if (n == 9) { reg[0] = 0x40; long cs = Math.Max(1, (totalSec + Part) / 1024) - 1; reg[7] = (byte)(cs >> 16); reg[8] = (byte)(cs >> 8); reg[9] = (byte)cs; }
                    else { reg[0] = 0x03; reg[1] = (byte)'V'; reg[2] = (byte)'Z'; }
                    foreach (var x in reg) q.Enqueue(x);
                    q.Enqueue(0); q.Enqueue(0);
                }
                break;
            case 17:
                {
                    q.Enqueue(0x00); q.Enqueue(0xFF); readyAt = Now + Latency;
                    QueueBlock(arg);
                }
                break;
            case 18:    // read blocks from here on, until CMD12
                q.Enqueue(0x00); q.Enqueue(0xFF); readyAt = Now + Latency; multi = arg;
                QueueBlock(arg);
                break;
            case 24: q.Enqueue(0x00); wrLba = arg; wrBuf = new List<int>(); wrStarted = false; break;
            default: q.Enqueue(app ? 0x00 : 0x04); break;
        }
    }
}
