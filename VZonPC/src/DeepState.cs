// DeepState: in-memory save states for the headless runner ("snap NAME" / "restore NAME").
// Snap deep-copies an object graph: our own classes, arrays and value fields; anything from
// outside this assembly (streams, delegates, framework collections) is shared, not copied.
// Restore writes a snapshot back INTO the live objects, field by field, so every object keeps
// its identity - delegates, events and references held elsewhere stay valid.
using System;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Serialization;

public static class DeepState
{
    const BindingFlags F = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;
    static readonly Dictionary<Type, FieldInfo[]> fieldCache = new Dictionary<Type, FieldInfo[]>();

    sealed class RefEq : IEqualityComparer<object>
    {
        public static readonly RefEq I = new RefEq();
        public new bool Equals(object a, object b) { return ReferenceEquals(a, b); }
        public int GetHashCode(object o) { return RuntimeHelpers.GetHashCode(o); }
    }

    static bool Ours(Type t)
    {
        if (typeof(Delegate).IsAssignableFrom(t)) return false;
        // ours, and the framework's generic collections (an SD card's SPI queue is state too)
        return t.Assembly == typeof(DeepState).Assembly || t.Namespace == "System.Collections.Generic";
    }

    static FieldInfo[] Fields(Type t)
    {
        FieldInfo[] r;
        if (fieldCache.TryGetValue(t, out r)) return r;
        var l = new List<FieldInfo>();
        for (var b = t; b != null && b != typeof(object); b = b.BaseType) l.AddRange(b.GetFields(F));
        r = l.ToArray(); fieldCache[t] = r; return r;
    }

    static bool Plain(Type t) { return t.IsPrimitive || t.IsEnum || t == typeof(string); }

    public static object Snap(object root)
    {
        return Copy(root, new Dictionary<object, object>(RefEq.I));
    }

    static object Copy(object o, Dictionary<object, object> seen)
    {
        if (o == null) return null;
        var t = o.GetType();
        if (Plain(t) || t.IsValueType) return o;
        object c;
        if (seen.TryGetValue(o, out c)) return c;
        if (t.IsArray)
        {
            var a = (Array)o; var e = t.GetElementType();
            if (Plain(e) || e.IsValueType || a.Rank != 1) { c = a.Clone(); seen[o] = c; return c; }
            var na = Array.CreateInstance(e, a.Length); seen[o] = na;
            for (int i = 0; i < a.Length; i++) na.SetValue(Copy(a.GetValue(i), seen), i);
            return na;
        }
        if (!Ours(t)) return o;                       // shared
        c = FormatterServices.GetUninitializedObject(t); seen[o] = c;
        foreach (var f in Fields(t)) f.SetValue(c, Copy(f.GetValue(o), seen));
        return c;
    }

    public static void Restore(object live, object snap)
    {
        Into(live, snap, new HashSet<object>(RefEq.I));
    }

    static void Into(object live, object snap, HashSet<object> done)
    {
        if (!done.Add(live)) return;
        foreach (var f in Fields(live.GetType()))
        {
            object sv = f.GetValue(snap), lv = f.GetValue(live);
            var ft = f.FieldType;
            if (sv == null || Plain(ft) || ft.IsValueType || (sv != null && Plain(sv.GetType()))) { f.SetValue(live, sv); continue; }
            if (lv != null && lv.GetType() == sv.GetType())
            {
                if (sv is Array)
                {
                    var la = (Array)lv; var sa = (Array)sv; var e = sv.GetType().GetElementType();
                    if (la.Rank == 1 && la.Length == sa.Length)
                    {
                        if (Plain(e) || e.IsValueType) { Array.Copy(sa, la, sa.Length); continue; }
                        for (int i = 0; i < sa.Length; i++)
                        {
                            object se = sa.GetValue(i), le = la.GetValue(i);
                            if (se != null && le != null && se.GetType() == le.GetType() && Ours(se.GetType())) Into(le, se, done);
                            else la.SetValue(Copy(se, new Dictionary<object, object>(RefEq.I)), i);
                        }
                        continue;
                    }
                    f.SetValue(live, Copy(sv, new Dictionary<object, object>(RefEq.I)));
                    continue;
                }
                if (Ours(sv.GetType())) { Into(lv, sv, done); continue; }
            }
            // a different object (or a shared one): take the snapshot's (a fresh copy of ours)
            f.SetValue(live, Ours(sv.GetType()) || sv is Array ? Copy(sv, new Dictionary<object, object>(RefEq.I)) : sv);
        }
    }
}
