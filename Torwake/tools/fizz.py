"""How much fizz is in a film's sound?   py tools/fizz.py [other.npy ...]

What the speaker really does, unfiltered, against what was meant; the difference is weighed as the ear does (A-weighting, to
16 kHz).  Never judge a film by a low-passed recording or by the hiss below 5 kHz: that hid the shrill part once."""
import sys, os
import numpy as np
R = 124800
def aw(f): f2 = np.maximum(f, 1) ** 2; return 12194 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2)) * 1.259 * (f < 16000)
def played(q, t, end):
    """levels q written at times t -> R samples a second (box averages, as the wave really is)"""
    e = np.append(t, end); c = np.concatenate([[0], np.cumsum(q * np.diff(e))]); g = np.arange(int(end * R) + 1) / R; k = np.clip(np.searchsorted(e, g, 'right') - 1, 0, len(q) - 1); return np.diff(c[k] + (g - e[k]) * q[k] * (g >= e[0])) * R
def power(x):
    F = np.fft.rfft(x - x.mean()); f = np.fft.rfftfreq(len(x), 1 / R); w = aw(f); return ((np.abs(F) * w) ** 2).sum() / len(x) ** 2 * 2 + 1e-12
def seconds(got, want, sec=1.0):
    """sound / fizz in dB, a second at a time (want is scaled to fit)"""
    n = int(sec * R); o = []
    for i in range(0, min(len(got), len(want)) - n, n): g, w = got[i:i + n], want[i:i + n]; k = (g * w).sum() / ((w * w).sum() + 1e-9); o.append((10 * np.log10(power(w * k) + 1e-9), 10 * np.log10(power(g - k * w) + 1e-9)))
    return np.array(o)
