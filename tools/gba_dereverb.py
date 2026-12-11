"""Late-reverb spectral suppression (Lebart et al. 2001) with smoothed gains.
  dereverb_lebart.py <in.wav> <out.wav> <T60_s> <floor_dB> [Td_ms=50]"""
import sys, numpy as np, soundfile as sf
from scipy.signal import stft, istft
from scipy.ndimage import uniform_filter

inp, out, T60, floor_db = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
Td = float(sys.argv[5]) / 1000 if len(sys.argv) > 5 else 0.05
x, sr = sf.read(inp)
x = x.mean(1) if x.ndim > 1 else x
nfft, hop = 1024, 256
f, t, X = stft(x, sr, nperseg=nfft, noverlap=nfft - hop)
P = np.abs(X) ** 2
# recursive smoothing of the signal PSD (~20 ms)
a = np.exp(-hop / sr / 0.02)
Ps = np.empty_like(P)
Ps[:, 0] = P[:, 0]
for i in range(1, P.shape[1]):
    Ps[:, i] = a * Ps[:, i - 1] + (1 - a) * P[:, i]
Nd = max(1, int(round(Td * sr / hop)))
delta = 3 * np.log(10) / T60
Pr = np.zeros_like(P)
Pr[:, Nd:] = np.exp(-2 * delta * Td) * Ps[:, :-Nd]
G = 1 - Pr / (Ps + 1e-12)
G = np.maximum(G, 10 ** (floor_db / 20))
G = uniform_filter(G, size=(3, 3))  # light smoothing in time/frequency against musical noise
_, y = istft(X * G, sr, nperseg=nfft, noverlap=nfft - hop)
y = y[: len(x)]
sf.write(out, np.stack([y, y], 1), sr, subtype="PCM_24")
