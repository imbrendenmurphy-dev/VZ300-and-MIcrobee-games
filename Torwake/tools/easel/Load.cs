// The picture while the game loads: an eye, asleep.  Then it opens: four pictures
using System;
public class Load : Peep { static readonly int[] AT = { 0, 28, 36, 60 }; public override void Frame() { int g = F; F = AT[g]; K = 0; base.Frame(); F = g; } public override Ink Ray(V o, V d, double u, double v) { return base.Ray(o, d, u * 1.32, (v + .225) * 1.32); } }
