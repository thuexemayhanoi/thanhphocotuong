"""Bộ tổng hợp âm nguyên bản bằng numpy: không mẫu thu, không mô hình."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter
SR = 48000
def T(d): return np.arange(int(d*SR))/SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [max(lo, 20)/(SR/2), min(hi, 23000)/(SR/2)], 'band', output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, min(f, 23000)/(SR/2), 'low', output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f/(SR/2), 'high', output='sos'), x)
def nz(d, r): return r.standard_normal(int(d*SR))
def env(d, a=.003, dec=.2, p=1.): t = T(d); return np.minimum(t/max(a, 1e-4), 1)*np.exp(-np.maximum(t-a, 0)/dec)**p
def sweep(d, f0, f1, k=1.): t = T(d); f = f0+(f1-f0)*(t/d)**k; return np.sin(2*np.pi*np.cumsum(f)/SR)
def modes(d, F, D, A, r=None, jit=0.): 
    t = T(d); o = np.zeros(len(t))
    for f, dc, a in zip(F, D, A): f = f*(1+(r.normal(0, jit) if r is not None else 0)); o += a*np.exp(-t/dc)*np.sin(2*np.pi*f*t+(r.uniform(0, 6.28) if r is not None else 0))
    return o
def mixat(L, d=None):
    n = int((d or max(t+len(x)/SR for t, x in L))*SR)+1; o = np.zeros(n)
    for t, x in L: i = int(t*SR); m = min(len(x), n-i); o[i:i+m] += x[:m]
    return o
def rev(x, d=.8, wet=.2, r=None, lo=200, hi=6000):
    r = r or np.random.default_rng(1); ir = bp(nz(d, r)*np.exp(-T(d)/(d*.28)), lo, hi); ir /= np.sqrt((ir**2).sum()); y = fftconvolve(x, ir); y[:len(x)] = y[:len(x)]*wet+x; y[len(x):] *= wet; return y
def fin(x, pk=.84, fi=.002, fo=.02): x = np.nan_to_num(x); x = x-x.mean(); x = x/(np.abs(x).max()+1e-9)*pk; a, b = int(fi*SR), int(fo*SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); return x
def pluck(f, d, r, bright=.5, damp=.996):
    """dây gảy Karplus–Strong bằng bộ lọc IIR"""
    n = max(int(SR/f-.5), 2); b = np.zeros(int(d*SR)); e = r.uniform(-1, 1, n); e = lfilter([1-bright*.0], [1], e); k = max(1, int((1-bright)*14)); e = np.convolve(e, np.ones(k)/k, 'same'); b[:n] = e-e.mean(); a = np.zeros(n+2); a[0] = 1; g = damp**(440/f)**.5 if False else damp; a[n] = -g*.5; a[n+1] = -g*.5; return lfilter([1], a, b)*np.minimum(1, np.linspace(40, 0, len(b)))
