import wave, numpy as np
sr = 22050
wav = r'D:\Projects\evacuator-24\assets-src\500_analysis.wav'
with wave.open(wav, 'rb') as w:
    data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
nfft, hop = 1024, 128
fps = sr / hop
win = np.hanning(nfft).astype(np.float32)
nframes = 1 + (len(data) - nfft) // hop
chunks = []
for s in range(0, nframes, 3000):
    e = min(nframes, s + 3000)
    idx = np.arange(nfft)[None, :] + (np.arange(s, e) * hop)[:, None]
    chunks.append(np.abs(np.fft.rfft(data[idx] * win, axis=1)).astype(np.float32))
spec = np.concatenate(chunks, 0)
freqs = np.fft.rfftfreq(nfft, 1 / sr)
def band_env(lo, hi):
    b = (freqs >= lo) & (freqs < hi)
    e = spec[:, b].sum(1)
    # onset = positive diff
    o = np.maximum(0, np.diff(np.log1p(e), prepend=0))
    return o
low = band_env(30, 160)
high = band_env(3000, 10000)
full = np.maximum(0, np.diff(np.log1p(spec), axis=1, prepend=0)).sum(1)

def peaks(env, t0, t1, thr_pct=92, mind=0.09):
    a, b = int(t0*fps), min(len(env), int(t1*fps))
    seg = env[a:b]
    thr = np.percentile(seg, thr_pct)
    res = []
    i = 1
    while i < len(seg) - 1:
        if seg[i] > thr and seg[i] >= seg[i-1] and seg[i] >= seg[i+1]:
            j = i
            while j < len(seg)-1 and seg[j+1] == seg[i]: j += 1
            tm = (a + i) / fps
            if not res or tm - res[-1][0] > mind:
                res.append((tm, float(seg[i])))
            i = j + 1
        else:
            i += 1
    return res

for (t0, t1) in [(48.0, 54.0), (70.0, 76.0), (26.0, 32.0)]:
    print(f'--- low peaks {t0}-{t1}')
    pk = peaks(low, t0, t1, 80, 0.08)
    prev = None
    for tm, v in pk:
        gap = '' if prev is None else f'+{tm-prev:.3f}'
        print(f'  {tm:.3f} {gap}')
        prev = tm

# autocorrelation of full onset env for section 48-66 and 70-88
for (t0, t1) in [(48, 66), (70, 88), (4, 22), (26, 46)]:
    a, b = int(t0*fps), int(t1*fps)
    e = full[a:b] - full[a:b].mean()
    ac = np.correlate(e, e, 'full')[len(e)-1:]
    lags = np.arange(len(ac)) / fps
    mask = (lags > 0.25) & (lags < 2.2)
    idx = np.where(mask)[0]
    # top local maxima
    lm = [i for i in idx[1:-1] if ac[i] > ac[i-1] and ac[i] > ac[i+1]]
    lm.sort(key=lambda i: -ac[i])
    print(f'--- acf peaks {t0}-{t1}:', ' '.join(f'{lags[i]:.3f}s({60/lags[i]:.1f}bpm)' for i in lm[:8]))
