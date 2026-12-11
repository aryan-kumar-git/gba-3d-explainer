#!/usr/bin/env python3
"""Tighten a voice-over: keep listed speech ranges, replace the pauses between them with short fixed gaps.
  gba_vo_tighten.py <in.wav> <keeps.json> <out.wav>
keeps.json: [[start, end, "text", gap_after], ...]  (gap_after: silence inserted after this phrase, seconds)
Writes out.wav (48 kHz mono, loudness -16 LUFS for review) and out.map.json (old->new times per phrase)."""
import json, subprocess, sys
src, kp, out = sys.argv[1:4]
K = json.load(open(kp)); PRE, POST, FADE = 0.08, 0.09, 0.008
parts, mp, t = [], [], 0.0
for i, (a, b, txt, gap) in enumerate(K):
    a0, b0 = max(0, a - PRE), b + POST
    d = b0 - a0
    parts.append(f"[0:a]atrim={a0:.3f}:{b0:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={FADE},afade=t=out:st={d-FADE:.3f}:d={FADE},apad=pad_dur={gap:.3f}[p{i}]")
    mp.append(dict(text=txt, old=[a, b], new=[round(t + (a - a0), 3), round(t + (a - a0) + (b - a), 3)]))
    t += d + gap
fc = ";".join(parts) + ";" + "".join(f"[p{i}]" for i in range(len(K))) + f"concat=n={len(K)}:v=0:a=1,pan=mono|c0=0.5*c0+0.5*c1,loudnorm=I=-16:TP=-1.5:LRA=11[o]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", fc, "-map", "[o]", "-ar", "48000", "-c:a", "pcm_s24le", out], check=True)
json.dump(mp, open(out.rsplit('.', 1)[0] + '.map.json', 'w'), ensure_ascii=False, indent=1)
print(f"phrases {len(K)}  length {t:.2f}s")
