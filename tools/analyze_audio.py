import subprocess, sys, os, json, wave
import numpy as np

src = r'D:\Projects\evacuator-24\assets-src\500.mp3'
wav = r'D:\Projects\evacuator-24\assets-src\500_analysis.wav'
sr = 22050
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-vn', '-ac', '1', '-ar', str(sr), wav], check=True)

with wave.open(wav, 'rb') as w:
    n = w.getnframes()
    data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0

dur = len(data) / sr
print('duration', round(dur, 2), 'samples', len(data))

# RMS per 0.5s
hop = int(sr * 0.5)
rms = []
for i in range(0, len(data), hop):
    seg = data[i:i+hop]
    rms.append(float(np.sqrt(np.mean(seg**2) + 1e-12)))
rms = np.array(rms)
db = 20 * np.log10(rms + 1e-9)
print('RMS dB per 0.5s:')
line = []
for i, v in enumerate(db):
    line.append(f'{i*0.5:4.1f}:{v:5.1f}')
    if (i + 1) % 10 == 0:
        print('  ' + ' '.join(line)); line = []
if line: print('  ' + ' '.join(line))

# spectral flux onset envelope
nfft = 1024
hoplen = 256
win = np.hanning(nfft).astype(np.float32)
frames = 1 + (len(data) - nfft) // hoplen
# compute in chunks to save memory
mel_frames = []
for start in range(0, frames, 2000):
    end = min(frames, start + 2000)
    idx = np.arange(nfft)[None, :] + (np.arange(start, end) * hoplen)[:, None]
    chunk = data[idx] * win
    spec = np.abs(np.fft.rfft(chunk, axis=1)).astype(np.float32)
    mel_frames.append(spec)
spec = np.concatenate(mel_frames, axis=0)
# log compression
logspec = np.log1p(10 * spec)
flux = np.maximum(0, np.diff(logspec, axis=0)).sum(axis=1)
flux = np.concatenate([[0], flux])
fps = sr / hoplen
# smooth
k = 3
sm = np.convolve(flux, np.ones(k)/k, mode='same')
# tempo via autocorrelation of onset envelope (1s .. 0.3s lags)
env = sm - sm.mean()
ac = np.correlate(env, env, mode='full')[len(env)-1:]
lags = np.arange(len(ac))
bpm_min, bpm_max = 60, 200
cand = []
for bpm in np.arange(bpm_min, bpm_max + 0.01, 0.1):
    lag = 60.0 / bpm * fps
    lag_i = int(round(lag))
    if 1 <= lag_i < len(ac) - 1:
        # parabolic interp
        v = ac[lag_i]
        cand.append((v, bpm))
cand.sort(reverse=True)
print('top tempo candidates (autocorr):')
seen = []
for v, bpm in cand:
    if all(abs(bpm - s) > 3 for s in seen):
        seen.append(bpm)
        print(f'  {bpm:.1f} bpm score {v:.1f}')
    if len(seen) >= 8: break

# peak picking on flux for beat phase at chosen bpm
def peaks_at(bpm):
    period = 60.0 / bpm
    best = None
    tgrid = np.arange(0, dur, 0.01)
    # fold onset envelope on beat grid, find phase
    for ph in np.arange(0, period, 0.01):
        times = np.arange(ph, dur, period)
        idxs = np.clip((times * fps).astype(int), 0, len(sm) - 1)
        # take max in +-2 frames
        vals = []
        for ix in idxs:
            vals.append(sm[max(0, ix-3):ix+4].max())
        s = float(np.mean(vals))
        if best is None or s > best[0]:
            best = (s, ph)
    return best

for bpm in [seen[0], seen[1] if len(seen) > 1 else seen[0]]:
    for mult in (1, 2, 0.5):
        b = bpm * mult
        if 60 <= b <= 200:
            sc, ph = peaks_at(b)
            print(f'bpm {b:.2f} phase {ph:.3f} score {sc:.2f}')

# strongest onset peaks (time, strength)
thr = np.percentile(sm, 96)
peaks = []
for i in range(2, len(sm) - 2):
    if sm[i] > thr and sm[i] >= sm[i-1] and sm[i] >= sm[i+1] and sm[i] >= sm[i-2] and sm[i] >= sm[i+2]:
        if not peaks or i - peaks[-1][0] > fps * 0.12:
            peaks.append((i, float(sm[i])))
print('num strong peaks', len(peaks))
print('strong peaks (s):', ' '.join(f'{i/fps:.2f}' for i, _ in peaks))

# coarse energy / brightness by 2s for section detection
print('sections: 2s RMS dB / high-freq ratio')
for i in range(0, len(data), sr * 2):
    seg = data[i:i+sr*2]
    if len(seg) < 100: break
    r = 20 * np.log10(np.sqrt(np.mean(seg**2)) + 1e-9)
    n2 = 1024
    fr = 1 + (len(seg) - n2) // n2
    if fr > 0:
        idx = np.arange(n2)[None, :] + (np.arange(fr) * n2)[:, None]
        sp = np.abs(np.fft.rfft(seg[idx] * win[:n2], axis=1))
        freqs = np.fft.rfftfreq(n2, 1/sr)
        hi = sp[:, freqs > 2500].mean() / (sp.mean() + 1e-9)
    else:
        hi = 0
    print(f'{i/sr:5.1f}s  {r:6.1f} dB  hi {hi:.2f}')
