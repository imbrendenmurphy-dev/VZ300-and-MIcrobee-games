"""The VZ's speaker: -1, 0 or +1, once every so many T-states.  encode() picks the levels whose sound, through a
low-pass like the ear's, comes closest to a waveform (a trellis with K survivors, many clips at once)."""
import numpy as np
CLOCK = 3546894


def expm(M):
    j = max(0, int(np.ceil(np.log2(np.abs(M).sum(1).max() + 1e-30))) + 1); X = M / 2 ** j
    E = np.eye(len(M)); term = np.eye(len(M))
    for i in range(1, 20): term = term @ X / i; E = E + term
    for _ in range(j): E = E @ E
    return E


def butter(order, wc):
    k = np.arange(1, order + 1); poles = wc * np.exp(1j * np.pi * (2 * k + order - 1) / (2 * order))
    a = np.real(np.poly(poles)); A = np.zeros((order, order)); A[0] = -a[1:]; A[1:, :-1] = np.eye(order - 1)
    B = np.zeros(order); B[0] = 1; C = np.zeros(order); C[-1] = wc ** order
    return A, B, C


def encode(clips, dt, K=16, filt=((5000, 3, 1.0), (12000, 2, 1.0))):
    """clips: float arrays -1..1, already one value per output sample (dt seconds each) -> int8 arrays"""
    n = sum(o for f, o, g in filt); A = np.zeros((n, n)); B = np.zeros(n); C = np.zeros(n); i = 0
    for f, o, g in filt:
        a, b, c = butter(o, 2 * np.pi * f); A[i:i + o, i:i + o] = a; B[i:i + o] = b; C[i:i + o] = g * c; i += o
    M = np.zeros((n + 1, n + 1)); M[:n, :n] = A; M[:n, n] = B; E = expm(M * dt); AdT = E[:n, :n].T; Bd = E[:n, n]
    N = max(map(len, clips)); m = len(clips); X = np.zeros((N, m))
    for q, c in enumerate(clips): X[:len(c), q] = c
    S = np.zeros((m, K, n)); cost = np.full((m, K), 1e9); cost[:, 0] = 0
    ys = np.array([-1., 0., 1.]); P = np.zeros((N, m, K), np.int8); L = np.zeros((N, m, K), np.int8)
    row = np.arange(m)[:, None]; BC = Bd @ C
    for k in range(N):
        S = S @ AdT; d = X[k][:, None] - ys                      # m x 3
        y = (S @ C)[:, :, None] + d[:, None, :] * BC
        flat = (cost[:, :, None] + y * y).reshape(m, -1)
        idx = np.argpartition(flat, K, axis=1)[:, :K]
        p, c = idx // 3, idx % 3
        S = S[row, p] + d[row, c][:, :, None] * Bd
        cost = flat[row, idx]; cost = cost - cost.min(1, keepdims=True)
        P[k] = p; L[k] = c - 1
    out = np.zeros((N, m), np.int8); i = cost.argmin(1); r = np.arange(m)
    for k in range(N - 1, -1, -1): out[k] = L[k][r, i]; i = P[k][r, i]
    return [out[:len(c), q] for q, c in enumerate(clips)]


W3 = (13, 35, 112)                                               # T-states of a sample's three levels (tools/voiceplay.py)


def encode27(clips, K=16, filt=((7000, 3, 1.0),), near=9, sub=2):
    """clips: float arrays -1..1, one value per 160 T -> samples 0-26 for the speech player.  A trellis of K paths, as
    encode(), but each sample is one of 27 patterns of three pulses, and what a pattern does to the filtered error is
    worked out exactly, sub times a sample (the pulses do not sit in the middle of a sample, and that is heard)."""
    n=sum(o for f,o,g in filt); A=np.zeros((n,n)); B=np.zeros(n); C=np.zeros(n); i=0
    for f,o,g in filt:
        a,b,c=butter(o,2*np.pi*f); A[i:i+o,i:i+o]=a; B[i:i+o]=b; C[i:i+o]=g*c; i+=o
    def resp(t):
        M=np.zeros((n+1,n+1)); M[:n,:n]=A; M[:n,n]=B; E=expm(M*(t/CLOCK)); return E[:n,:n],E[:n,n]
    T=sum(W3); lv=np.array([[s//3**k%3-1 for k in range(3)] for s in range(27)],float); val=lv@np.array(W3)/T
    # sub looks per sample: the state at each look for x and each pattern
    pts=[T*(q+1)//sub for q in range(sub)]; edge=np.concatenate([[0],np.cumsum(W3)])
    PA=[resp(p)[0] for p in pts]; PX=[resp(p)[1] for p in pts]; PR=[]
    for p in pts:
        r=np.zeros((3,n))
        for k in range(3):
            a,b=edge[k],min(edge[k+1],p)
            if b>a: r[k]=resp(p-b)[0]@resp(b-a)[1] if p>b else resp(b-a)[1]
        PR.append(lv@r)
    order=np.argsort(val); vs=val[order]
    N=max(map(len,clips)); m=len(clips); X=np.zeros((N,m))
    for q,c in enumerate(clips): X[:len(c),q]=c
    ST=np.zeros((m,K,n)); cost=np.full((m,K),1e9); cost[:,0]=0; row=np.arange(m)[:,None]; P=np.zeros((N,m,K),np.int8); L=np.zeros((N,m,K),np.int8)
    CA=np.array([C@a for a in PA]); cx=np.array([C@b for b in PX]); CR=np.array([r@C for r in PR]); cc=(cx*cx).sum()
    for k in range(N):
        y0=ST@CA.T                                         # m K sub
        want=X[k][:,None]+np.clip((y0@cx)/cc,-.4,.4)
        j=np.clip(np.searchsorted(vs,want)-near//2,0,27-near)[:,:,None]+np.arange(near); sy=order[j]
        y=y0[:,:,None,:]+(X[k][:,None]*cx)[:,None,None,:]-CR.T[sy]
        flat=(cost[:,:,None]+(y*y).sum(3)/sub).reshape(m,-1); idx=np.argpartition(flat,K,axis=1)[:,:K]; p=idx//near; c=sy.reshape(m,-1)[row,idx]
        ST=ST[row,p]@PA[-1].T+(X[k][:,None]*PX[-1][None])[:,None,:]-PR[-1][c]; cost=flat[row,idx]; cost-=cost.min(1,keepdims=True); P[k]=p; L[k]=c
    out=np.zeros((N,m),np.uint8); i=cost.argmin(1); r=np.arange(m)
    for k in range(N-1,-1,-1): out[k]=L[k][r,i]; i=P[k][r,i]
    return [out[:len(c),q] for q,c in enumerate(clips)]


def play27(s, over=8):
    """samples 0-26 -> what the speaker does, one value every 160 / over T"""
    lv = np.stack([s // 3 ** k % 3 - 1. for k in range(3)], 1); e = np.concatenate([[0], np.cumsum(W3)]); T = sum(W3)
    edge = (np.arange(len(s))[:, None] * T + e[None, :3]).ravel(); cum = np.concatenate([[0], np.cumsum(lv.ravel() * np.tile(W3, len(s)))])
    t = np.arange(len(s) * over + 1) * T / over; k = np.clip(np.searchsorted(edge, t, 'right') - 1, 0, len(edge) - 1)
    a = cum[k] + (t - edge[k]) * lv.ravel()[np.minimum(k, lv.size - 1)]
    return np.diff(a) * over / T


def resample(x, rate, dt):
    """to one value every dt seconds (averages: no aliasing worth the name)"""
    cs = np.concatenate([[0], np.cumsum(x)]); n = int(len(x) / rate / dt)
    e = np.arange(n + 1) * dt * rate; k = np.minimum(e.astype(int), len(x) - 1)
    a = cs[k] + (e - k) * x[k]
    return np.diff(a) / (dt * rate)


def latch(lv):
    """levels -> the speaker's bits"""
    return np.choose(lv + 1, [0x20, 0, 1]).astype(np.uint8)
