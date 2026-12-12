// Makes an MP4 (H.264 + AAC, 50 fields a second) from vzemu recordings with Windows' own encoder: nothing to install.
//   csc -optimize+ -out:build\video.exe -r:System.Drawing.dll tools\video.cs        video.exe plan.txt sound.wav out.mp4
// plan.txt, a line per piece:  recording|first field|fields|plate.png|fade in|fade out      (fades in fields)
// The plate is the whole picture; the recording is drawn over its middle, as many times its size as fits.
using System; using System.IO; using System.IO.Compression; using System.Drawing; using System.Drawing.Imaging;
using System.Collections.Generic; using System.Runtime.InteropServices;
static class Video
{
    [DllImport("mfplat.dll")] static extern int MFStartup(int v, int f);
    [DllImport("mfplat.dll")] static extern int MFShutdown();
    [DllImport("mfplat.dll")] static extern int MFCreateMediaType(out IMFMediaType t);
    [DllImport("mfplat.dll")] static extern int MFCreateSample(out IMFSample s);
    [DllImport("mfplat.dll")] static extern int MFCreateMemoryBuffer(int n, out IMFMediaBuffer b);
    [DllImport("mfreadwrite.dll")] static extern int MFCreateSinkWriterFromURL([MarshalAs(UnmanagedType.LPWStr)] string url, IntPtr bs, IntPtr attr, out IMFSinkWriter w);
    static void Ok(int hr, string what) { if (hr < 0) throw new Exception(what + ": 0x" + hr.ToString("X8")); }
    static Guid G(string s) { return new Guid(s); }
    static Guid Sub(string four) { return new Guid(four + "-0000-0010-8000-00AA00389B71"); }
    static readonly Guid MAJOR = G("48eba18e-f8c9-4687-bf11-0a74c9f96a8f"), SUB = G("f7e34c9a-42e8-4714-b74b-cb29d72c35e5");
    static IMFMediaType Vid(Guid sub)
    {
        IMFMediaType t; Ok(MFCreateMediaType(out t), "type"); t.SetGUID(MAJOR, Sub("73646976")); t.SetGUID(SUB, sub);
        t.SetUINT32(G("e2724bb8-e676-4806-b4b2-a8d6efb44ccd"), 2);                                     // progressive
        t.SetUINT64(G("1652c33d-d6b2-4012-b834-72030849a37d"), (long)W << 32 | (uint)H);
        t.SetUINT64(G("c459a2e8-3d2c-4e44-b132-fee5156c7bb0"), 50L << 32 | 1);
        t.SetUINT64(G("c6376a1e-8d0a-4027-be45-6d9a0ad39bb6"), 1L << 32 | 1);
        t.SetUINT32(G("3e23d450-2c75-4d25-a00e-b91670d12327"), 1); t.SetUINT32(G("dbfbe4d7-0740-4ee0-8192-850ab0e21935"), 2);   // BT.709, 16-235
        t.SetUINT32(G("5fb0fce9-be5c-4935-a811-ec838f8eed93"), 5); t.SetUINT32(G("c21b8ee5-b956-4071-8daf-325edf5cab11"), 2);
        return t;
    }
    static IMFMediaType Aud(Guid sub, int bytes, int align)
    {
        IMFMediaType t; Ok(MFCreateMediaType(out t), "type"); t.SetGUID(MAJOR, Sub("73647561")); t.SetGUID(SUB, sub);
        t.SetUINT32(G("f2deb57f-40fa-4764-aa33-ed4f2d1ff669"), 16); t.SetUINT32(G("37e48bf5-645e-4c5b-89de-ada9e29b696a"), 2);
        t.SetUINT32(G("5faeeae7-0290-4c31-9e8a-c534f68d9dba"), 48000); t.SetUINT32(G("1aab75c8-cfef-451c-ab95-ac034b8e1731"), bytes);
        if (align > 0) t.SetUINT32(G("322de230-9eeb-43bd-ab7a-ff412251541d"), align);
        return t;
    }
    static int W, H;
    static void Yuv(int r, int g, int b, out double y, out double u, out double v)
    {
        double R = r / 255.0, Gr = g / 255.0, B = b / 255.0, l = .2126 * R + .7152 * Gr + .0722 * B;
        y = 16 + 219 * l; u = 128 + 224 * (B - l) / 1.8556; v = 128 + 224 * (R - l) / 1.5748;
    }
    static byte Cl(double x) { return (byte)Math.Max(0, Math.Min(255, Math.Round(x))); }
    class Rec { public int w, h; public List<byte[]> f = new List<byte[]>(); public byte[] pal = new byte[768]; }
    static Rec Load(string fn)
    {
        var r = new Rec(); var b = new BinaryReader(new BufferedStream(new DeflateStream(File.OpenRead(fn), CompressionMode.Decompress), 1 << 16));
        b.ReadBytes(6); r.w = b.ReadInt16(); r.h = b.ReadInt16(); byte[] last = null;
        for (; ; )
        {
            int k = b.ReadByte(); if (k == 255) break;
            if (k == 2) { int n = b.ReadByte(); var c = b.ReadBytes(3); Array.Copy(c, 0, r.pal, n * 3, 3); continue; }
            if (k == 1) last = b.ReadBytes(r.w * r.h);
            r.f.Add(last);
        }
        return r;
    }
    static byte[] Plate(string fn)
    {
        using (var bm = new Bitmap(fn))
        {
            W = bm.Width; H = bm.Height; var d = bm.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb);
            var s = new byte[d.Stride * H]; Marshal.Copy(d.Scan0, s, 0, s.Length); bm.UnlockBits(d); var o = new byte[W * H * 3 / 2];
            for (int y = 0; y < H; y += 2) for (int x = 0; x < W; x += 2)
                {
                    double us = 0, vs = 0;
                    for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++)
                        { int p = (y + j) * d.Stride + (x + i) * 3; double a, u, v; Yuv(s[p + 2], s[p + 1], s[p], out a, out u, out v); o[(y + j) * W + x + i] = Cl(a); us += u; vs += v; }
                    o[W * H + y / 2 * W + x] = Cl(us / 4); o[W * H + y / 2 * W + x + 1] = Cl(vs / 4);
                }
            return o;
        }
    }
    static void Write(IMFSinkWriter w, int stream, byte[] d, int at, int n, long t, long dur)
    {
        IMFMediaBuffer b; Ok(MFCreateMemoryBuffer(n, out b), "buffer"); IntPtr p; int m, c; b.Lock(out p, out m, out c); Marshal.Copy(d, at, p, n); b.Unlock(); b.SetCurrentLength(n);
        IMFSample s; Ok(MFCreateSample(out s), "sample"); s.AddBuffer(b); s.SetSampleTime(t); s.SetSampleDuration(dur);
        Ok(w.WriteSample(stream, s), "write"); Marshal.ReleaseComObject(b); Marshal.ReleaseComObject(s);
    }
    static int Main(string[] a)
    {
        var recs = new Dictionary<string, Rec>(); var plates = new Dictionary<string, byte[]>(); var plan = new List<string[]>();
        foreach (var l in File.ReadAllLines(a[0])) if (l.Trim() != "")
            { var q = l.Split('|'); plan.Add(q); if (!recs.ContainsKey(q[0])) recs[q[0]] = Load(q[0]); if (!plates.ContainsKey(q[3])) plates[q[3]] = Plate(q[3]); }
        byte[] wav = File.ReadAllBytes(a[1]); int wp = 44;                  // 48 kHz stereo, 16 bits
        Ok(MFStartup(0x20070, 0), "Media Foundation"); if (File.Exists(a[2])) File.Delete(a[2]);
        IMFSinkWriter w; Ok(MFCreateSinkWriterFromURL(Path.GetFullPath(a[2]), IntPtr.Zero, IntPtr.Zero, out w), "create");
        int vs, au; var h = Vid(Sub("34363248")); h.SetUINT32(G("20332624-fb0d-4d9e-bd0d-cbf6786c102e"), 24000000); h.SetUINT32(G("ad76a80b-2d5c-4e0b-b375-64e520137036"), 100);
        Ok(w.AddStream(h, out vs), "video stream"); Ok(w.SetInputMediaType(vs, Vid(Sub("3231564E")), IntPtr.Zero), "video input");
        Ok(w.AddStream(Aud(Sub("00001610"), 24000, 0), out au), "sound stream"); Ok(w.SetInputMediaType(au, Aud(Sub("00000001"), 192000, 4), IntPtr.Zero), "sound input");
        Ok(w.BeginWriting(), "begin"); long n = 0; var pic = new byte[W * H * 3 / 2]; var send = new byte[pic.Length];
        foreach (var q in plan)
        {
            var r = recs[q[0]]; int f0 = int.Parse(q[1]), cnt = int.Parse(q[2]), fi = int.Parse(q[4]), fo = int.Parse(q[5]), z = Math.Min(W / r.w, H / r.h), x0 = (W - r.w * z) / 2 & ~1, y0 = (H - r.h * z) / 2 & ~1;
            var Y = new byte[256]; var U = new double[256]; var V = new double[256];
            for (int i = 0; i < 256; i++) { double y; Yuv(r.pal[i * 3], r.pal[i * 3 + 1], r.pal[i * 3 + 2], out y, out U[i], out V[i]); Y[i] = Cl(y); }
            Array.Copy(plates[q[3]], pic, pic.Length); byte[] shown = null; int ww = r.w * z, hh = r.h * z;
            for (int k = 0; k < cnt; k++, n++)
            {
                var f = r.f[f0 + k];
                if (f != shown)
                {
                    for (int y = 0; y < hh; y++)
                    {
                        int o = (y0 + y) * W + x0, s = y / z * r.w;
                        if (y % z == 0) for (int x = 0; x < ww; x++) pic[o + x] = Y[f[s + x / z]]; else Buffer.BlockCopy(pic, o - W, pic, o, ww);
                        if ((y & 1) == 0)
                        {
                            int s2 = Math.Min(y + 1, hh - 1) / z * r.w, c = W * H + (y0 + y) / 2 * W + x0;
                            for (int x = 0; x < ww; x += 2)
                            {
                                int p = f[s + x / z], p2 = f[s + Math.Min(x + 1, ww - 1) / z], p3 = f[s2 + x / z], p4 = f[s2 + Math.Min(x + 1, ww - 1) / z];
                                pic[c + x] = Cl((U[p] + U[p2] + U[p3] + U[p4]) / 4); pic[c + x + 1] = Cl((V[p] + V[p2] + V[p3] + V[p4]) / 4);
                            }
                        }
                    }
                    shown = f;
                }
                double g = 1; if (k < fi) g = (double)k / fi; if (cnt - 1 - k < fo) g = Math.Min(g, (double)(cnt - 1 - k) / fo);
                byte[] use = pic;
                if (g < 1)
                {
                    use = send; var ly = new byte[256]; var lc = new byte[256]; for (int i = 0; i < 256; i++) { ly[i] = Cl(16 + (i - 16) * g); lc[i] = Cl(128 + (i - 128) * g); }
                    for (int i = 0; i < W * H; i++) send[i] = ly[pic[i]]; for (int i = W * H; i < send.Length; i++) send[i] = lc[pic[i]];
                }
                Write(w, vs, use, 0, use.Length, n * 200000, 200000);
                int len = Math.Min(3840, wav.Length - wp); if (len > 0) { Write(w, au, wav, wp, len, n * 200000, 200000); wp += len; }
            }
            Console.WriteLine("{0} fields, {1:0.0} s", n, n / 50.0);
        }
        Ok(w.Finalize_(), "finish"); Marshal.ReleaseComObject(w); MFShutdown(); return 0;
    }
}
[ComImport, Guid("44ae0fa8-ea31-4109-8d2e-4cae4997c555"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IMFMediaType
{
    void a0(); void a1(); void a2(); void a3(); void a4(); void a5(); void a6(); void a7(); void a8(); void a9(); void a10(); void a11(); void a12(); void a13(); void a14(); void a15(); void a16(); void a17();
    [PreserveSig] int SetUINT32([MarshalAs(UnmanagedType.LPStruct)] Guid k, int v);
    [PreserveSig] int SetUINT64([MarshalAs(UnmanagedType.LPStruct)] Guid k, long v);
    void a20();
    [PreserveSig] int SetGUID([MarshalAs(UnmanagedType.LPStruct)] Guid k, [MarshalAs(UnmanagedType.LPStruct)] Guid v);
}
[ComImport, Guid("c40a00f2-b93a-4d80-ae8c-5a1c634f58e4"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IMFSample
{
    void a0(); void a1(); void a2(); void a3(); void a4(); void a5(); void a6(); void a7(); void a8(); void a9(); void a10(); void a11(); void a12(); void a13(); void a14();
    void a15(); void a16(); void a17(); void a18(); void a19(); void a20(); void a21(); void a22(); void a23(); void a24(); void a25(); void a26(); void a27(); void a28(); void a29();
    void s0(); void s1(); void s2(); [PreserveSig] int SetSampleTime(long t); void s4(); [PreserveSig] int SetSampleDuration(long t); void s6(); void s7(); void s8(); [PreserveSig] int AddBuffer(IMFMediaBuffer b);
}
[ComImport, Guid("045FA593-8799-42b8-BC8D-8968C6453507"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IMFMediaBuffer { [PreserveSig] int Lock(out IntPtr p, out int max, out int len); [PreserveSig] int Unlock(); void b2(); [PreserveSig] int SetCurrentLength(int n); }
[ComImport, Guid("3137f1cd-fe5e-4805-a5d8-fb477448cb3d"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IMFSinkWriter
{
    [PreserveSig] int AddStream(IMFMediaType t, out int i); [PreserveSig] int SetInputMediaType(int i, IMFMediaType t, IntPtr a); [PreserveSig] int BeginWriting(); [PreserveSig] int WriteSample(int i, IMFSample s);
    void s4(); void s5(); void s6(); void s7(); [PreserveSig] int Finalize_();
}
