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
band = (freqs > 30) & (freqs < 180)
e = spec[:, band].sum(1)
on = np.maximum(0, np.diff(np.log1p(e), prepend=0))
# smooth a bit
on = np.convolve(on, [0.25, 0.5, 0.25], mode='same')
t = np.arange(len(on)) / fps

def score_grid(t0, t1, bpm, phase, subdiv=1):
    period = 60.0 / bpm / subdiv
    k0 = int(np.ceil((t0 - phase) / period))
    k1 = int(np.floor((t1 - phase) / period))
    times = phase + np.arange(k0, k1 + 1) * period
    idx = np.round(times * fps).astype(int)
    idx = idx[(idx > 1) & (idx < len(on) - 2)]
    vals = np.maximum.reduce([on[idx-2], on[idx-1], on[idx], on[idx+1], on[idx+2]])
    return float(vals.mean())

for (t0, t1) in [(48.0, 66.0), (70.0, 88.0), (26.0, 46.0), (4.0, 22.0), (48.0, 88.0)]:
    results = []
    for bpm in np.arange(104.0, 112.0, 0.02):
        period = 60.0 / bpm
        for ph in np.arange(0.0, period, 0.005):
            s = score_grid(t0, t1, bpm, ph)
            results.append((s, bpm, ph))
    results.sort(reverse=True)
    top = results[0]
    print(f'section {t0}-{t1}: bpm {top[1]:.2f} period {60/top[1]:.4f} phase {top[2]:.3f} score {top[0]:.3f}')

# use global fit then list bar grid for 48..88; try best fit from combined sections
best = []
for bpm in np.arange(105.0, 111.0, 0.02):
    period = 60.0 / bpm
    for ph in np.arange(0.0, period, 0.005):
        s = score_grid(48.0, 66.0, bpm, ph) + score_grid(70.0, 88.0, bpm, ph) + score_grid(26.0, 46.0, bpm, ph) + score_grid(4.0, 22.0, bpm, ph)
        best.append((s, bpm, ph))
best.sort(reverse=True)
s, bpm, ph = best[0]
print('GLOBAL FIT', 'bpm', round(bpm, 3), 'period', round(60/bpm, 4), 'phase', round(ph, 3))
period = 60.0 / bpm
print('beats around section starts:')
for target in [4.0, 26.0, 48.0, 66.0, 70.0, 88.0]:
    n = round((target - ph) / period)
    print(target, '->', round(ph + n * period, 3), 'offset', round(ph + n * period - target, 3))
print('bar grid from 48 (every 4 beats):')
for i in range(0, 26):
    tt = ph + (round((48.0 - ph) / period) + i * 4) * period
    print(i, round(tt, 3), 'rel', round(tt - 48.0, 3))
