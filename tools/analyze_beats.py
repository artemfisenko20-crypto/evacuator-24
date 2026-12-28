import subprocess, json, wave
import numpy as np

sr = 22050
wav = r'D:\Projects\evacuator-24\assets-src\500_analysis.wav'
with wave.open(wav, 'rb') as w:
    data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
dur = len(data) / sr
nfft, hop = 1024, 256
fps = sr / hop
win = np.hanning(nfft).astype(np.float32)
nframes = 1 + (len(data) - nfft) // hop
chunks = []
for s in range(0, nframes, 3000):
    e = min(nframes, s + 3000)
    idx = np.arange(nfft)[None, :] + (np.arange(s, e) * hop)[:, None]
    sp = np.abs(np.fft.rfft(data[idx] * win, axis=1)).astype(np.float32)
    chunks.append(sp)
spec = np.concatenate(chunks, 0)
# band energy flux (log)
logspec = np.log1p(20 * spec)
flux = np.maximum(0, np.diff(logspec, axis=0)).sum(1)
flux = np.concatenate([[0], flux])
# low band flux (bass/kick)
freqs = np.fft.rfftfreq(nfft, 1 / sr)
lowbins = freqs < 150
lowflux = np.maximum(0, np.diff(logspec[:, lowbins], axis=0)).sum(1)
lowflux = np.concatenate([[0], lowflux])
env = flux
t = np.arange(len(env)) / fps

# onset strength function that combines local max
def grid_score(bpm, phase, e=env, subdiv=1):
    period = 60.0 / bpm / subdiv
    times = np.arange(phase, dur, period)
    idx = np.round(times * fps).astype(int)
    idx = idx[(idx >= 1) & (idx < len(e) - 1)]
    vals = (e[idx - 1] + e[idx] + e[idx + 1]) / 3.0
    return float(np.mean(vals))

# fine tempo search
best = []
for bpm in np.arange(138.0, 150.0, 0.02):
    period = 60.0 / bpm
    # evaluate over phases coarse
    bs = -1; bp = 0
    for ph in np.arange(0, period, 0.01):
        s = grid_score(bpm, ph)
        if s > bs: bs, bp = s, ph
    best.append((bs, bpm, bp))
best.sort(reverse=True)
print('best tempo candidates 138-150:')
seen = []
for s, bpm, ph in best:
    if all(abs(bpm - x[0]) > 0.15 for x in seen):
        seen.append((bpm, ph, s))
        print(f'  bpm {bpm:.2f} phase {ph:.3f} score {s:.2f}')
    if len(seen) >= 8: break

# global over wide range with finer steps + harmonic check
print('wide range candidates:')
wbest = []
for bpm in np.arange(60.0, 200.0, 0.05):
    period = 60.0 / bpm
    bs = -1; bp = 0
    for ph in np.arange(0, period, 0.02):
        s = grid_score(bpm, ph)
        if s > bs: bs, bp = s, ph
    wbest.append((bs, bpm, bp))
wbest.sort(reverse=True)
seen = []
for s, bpm, ph in wbest:
    if all(abs(bpm - x[0]) > 1.0 and abs(bpm * 2 - x[0]) > 1.0 and abs(bpm - x[0]*2) > 1.0 for x in seen):
        seen.append((bpm, ph, s))
        print(f'  bpm {bpm:.2f} phase {ph:.3f} score {s:.2f}')
    if len(seen) >= 10: break

# with tempo from top of 138-150 (likely double-time), list beat strengths and detect section boundaries
def beat_list(bpm, phase):
    period = 60.0 / bpm
    times = np.arange(phase, dur - 0.05, period)
    idx = np.round(times * fps).astype(int)
    strength = np.array([(env[max(0, i-1):i+2]).mean() for i in idx])
    return times, strength

for cand in [seen[0][0]]:
    pass

# choose candidate manually from top
top_bpm, top_ph = seen[0][0], seen[0][1]
print('chosen', top_bpm, top_ph)
# check 4-beat bar alignment: find best bar phase by summed beat strengths at every 4
times, strength = beat_list(top_bpm, top_ph)
phase_scores = [sum(strength[k::4]) for k in range(4)]
print('4-beat phase scores', [round(x, 1) for x in phase_scores])

# print section summary per 2 seconds: RMS dB, low-band energy ratio
for t0 in np.arange(0, dur, 1.0):
    seg = data[int(t0*sr):int((t0+1)*sr)]
    if len(seg) < 100: break
    r = 20 * np.log10(np.sqrt(np.mean(seg**2)) + 1e-9)
    print(f'{t0:4.0f}s {r:6.1f}')
