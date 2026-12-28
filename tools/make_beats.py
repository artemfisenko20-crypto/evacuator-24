# -*- coding: utf-8 -*-
"""make_beats.py - detect kick/bass onsets in the 47.9-88.8 s segment of 500.mp3,
write ad/beats.json (times relative to the clip start)."""
import wave, json, os
import numpy as np

sr = 22050
wav = r'D:\Projects\evacuator-24\assets-src\500_analysis.wav'
with wave.open(wav, 'rb') as w:
    data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
nfft, hop = 1024, 128
fps = sr / hop
win = np.hanning(nfft).astype(np.float32)
nframes = 1 + (len(data) - nfft) // hop
freqs = np.fft.rfftfreq(nfft, 1 / sr)
lowb = (freqs >= 35) & (freqs <= 150)
lo, hi = 47.9, 88.8
a, b = int(lo * fps), min(nframes, int(hi * fps))
env = []
for s in range(a, b, 2000):
    e = min(b, s + 2000)
    idx = np.arange(nfft)[None, :] + (np.arange(s, e) * hop)[:, None]
    sp = np.abs(np.fft.rfft(data[idx] * win, axis=1))[:, lowb].sum(1)
    env.append(np.log1p(sp))
env = np.concatenate(env)
onset = np.maximum(0, np.diff(env, prepend=env[0]))
thr = np.percentile(onset, 86)
peaks = []
for i in range(1, len(onset) - 1):
    if onset[i] > thr and onset[i] >= onset[i - 1] and onset[i] > onset[i + 1]:
        t = (a + i) / fps - lo
        if not peaks or t - peaks[-1] > 0.24:
            peaks.append(round(float(t), 3))
# beat grid fit: period ~0.5543, offset ~0.145
period = 60.0 / 108.14
offset = 0.145
grid = []
t = offset
while t < (hi - lo):
    grid.append(round(t, 3))
    t += period
out = {'clip_start': lo, 'clip_end': hi, 'duration': round(hi - lo, 3),
       'period': round(period, 4), 'bpm': 108.14, 'offset': offset,
       'onsets': peaks, 'grid': grid}
os.makedirs(r'D:\Projects\evacuator-24\ad', exist_ok=True)
json.dump(out, open(r'D:\Projects\evacuator-24\ad\beats.json', 'w'), indent=1)
print('onsets', len(peaks), 'grid', len(grid), 'first grid', grid[:8])
