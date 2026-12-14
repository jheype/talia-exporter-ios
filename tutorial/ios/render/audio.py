#!/usr/bin/env python3
"""Split one narration MP3 into its lines, time scenes to them, and build the soundtrack.

audio.py spec.json narration.mp3 out_spec.json out.wav
- Detects the pauses between lines (the narrator reads one paragraph per scene).
- Writes speech lengths into the spec, renders the timeline, then lays each line at its scene's
  speech start, adds a soft click at each tap, and writes a 48 kHz stereo WAV.
"""
import json, re, subprocess, sys
import numpy as np

SR = 48000
FORCED = None


def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def split_lines(x, n, texts=None):
    """Cut the narration into n lines at real pauses. With the script, pick the pauses whose times
    best match where each line should end (by its length), favouring longer pauses."""
    win = int(0.02 * SR)
    frames = len(x) // win
    rms = np.sqrt((x[:frames * win].reshape(frames, win) ** 2).mean(axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    thr = max(db.max() - 38, -50)
    voiced = db > thr
    runs, start = [], None
    for i, v in enumerate(voiced):
        if not v and start is None:
            start = i
        if v and start is not None:
            runs.append((start, i)); start = None
    first = int(np.argmax(voiced)); last = len(voiced) - int(np.argmax(voiced[::-1]))
    cands = [(a, b) for a, b in runs if a > first and b < last and (b - a) * 0.02 >= 0.12]
    if FORCED:
        # cut points pinned by hand (seconds): use the pause that contains each
        cuts = []
        for t in FORCED:
            f = t / 0.02
            r = min(cands, key=lambda ab: 0 if ab[0] - 2 <= f <= ab[1] + 2 else min(abs(ab[0] - f), abs(ab[1] - f)))
            cuts.append(r)
    elif texts is None:
        cands.sort(key=lambda r: r[1] - r[0], reverse=True)
        cuts = sorted(cands[:n - 1])
    else:
        # expected end of each line from its share of the script's characters (minus pauses)
        lens = np.array([len(t) for t in texts], float)
        speech_frames = last - first
        exp = first + np.cumsum(lens)[:-1] / lens.sum() * speech_frames
        m = len(cands)
        mid = np.array([(a + b) / 2 for a, b in cands])
        dur = np.array([(b - a) * 0.02 for a, b in cands])
        INF = 1e18
        # DP over (line cut k, candidate j): cost = (distance in s)^2 - weight * pause length
        cost = np.full((n - 1, m), INF); back = np.zeros((n - 1, m), int)
        def c(k, j):
            d = (mid[j] - exp[k]) * 0.02
            return d * d - 6.0 * dur[j]
        for j in range(m):
            cost[0, j] = c(0, j)
        for k in range(1, n - 1):
            best, bj = INF, -1
            for j in range(m):
                if j > 0 and cost[k - 1, j - 1] < best:
                    best, bj = cost[k - 1, j - 1], j - 1
                if bj >= 0:
                    cost[k, j] = best + c(k, j); back[k, j] = bj
        j = int(np.argmin(cost[n - 2])); idx = [j]
        for k in range(n - 2, 0, -1):
            j = back[k, j]; idx.append(j)
        cuts = [cands[j] for j in reversed(idx)]
    if len(cuts) != n - 1:
        raise SystemExit(f'found {len(cuts) + 1} lines, expected {n}')
    bounds, s = [], first
    for a, b in cuts:
        bounds.append((s, a)); s = b
    bounds.append((s, last))
    segs = []
    for a, b in bounds:
        a0, b0 = max(0, a * win - int(0.04 * SR)), min(len(x), b * win + int(0.08 * SR))
        segs.append(x[a0:b0])
    gaps = [(b - a) * 0.02 for a, b in cuts]
    return segs, gaps


def click():
    n = int(0.045 * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(7)
    noise = rng.standard_normal(n).astype(np.float32)
    # soft, short "tick": band-limited noise + a low thump, fast decay
    k = np.exp(-t * 110)
    thump = np.sin(2 * np.pi * 180 * t) * np.exp(-t * 70)
    from numpy.fft import rfft, irfft, rfftfreq
    f = rfftfreq(n, 1 / SR)
    spec = rfft(noise); spec[(f < 1500) | (f > 6000)] = 0
    band = irfft(spec, n)
    s = (band / (np.abs(band).max() + 1e-9) * 0.5 + thump * 0.5) * k
    return (s / np.abs(s).max() * 0.16).astype(np.float32)


def main():
    spec = json.load(open(sys.argv[1]))
    x = decode(sys.argv[2])
    global FORCED
    FORCED = spec.get('cuts')
    peak = np.abs(x).max() or 1
    segs, gaps = split_lines(x, len(spec['scenes']), [sc['narration'] for sc in spec['scenes']])
    for sc, seg in zip(spec['scenes'], segs):
        sc['speech'] = round(len(seg) / SR, 3)
    sys.path.insert(0, __file__.rsplit('/', 1)[0])
    import render
    render.build_timeline(spec)
    total = spec['total']
    out = np.zeros(int(total * SR) + SR, np.float32)
    for sc, seg in zip(spec['scenes'], segs):
        i = int(sc['speech_at'] * SR)
        out[i:i + len(seg)] += seg
    ck = click()
    for sc in spec['scenes']:
        if sc.get('tap'):
            at = sc['start'] + sc['trans'] + 0.25 + sc.get('tap_delay', 1.4)
            i = int(at * SR)
            out[i:i + len(ck)] += ck
    # loudness: speech peaks at about -3 dBFS, never clipping
    out *= 0.7 / max(1e-6, np.abs(out).max())
    out = out[:int(total * SR)]
    st = np.stack([out, out], axis=1)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-',
                    '-c:a', 'pcm_s16le', sys.argv[4]], input=st.astype(np.float32).tobytes(), check=True)
    spec['audio'] = sys.argv[4]
    json.dump(spec, open(sys.argv[3], 'w'), indent=1)
    print('lines', [sc['speech'] for sc in spec['scenes']], 'gaps', [round(g, 2) for g in gaps], 'total', round(total, 2))


if __name__ == '__main__':
    main()
