#!/usr/bin/env python3
"""Audio mix for the Oil Change explainer: voice (cleaned, -16 LUFS) + CC0 music bed ducked under the voice + CC0 SFX on picture cues.
Two-pass loudnorm to -14 LUFS / -1.5 dBTP.  ->  render/mix.wav ;  then muxes with render/video_only.mp4 -> render/OilChange_final.mp4"""
import os, json, subprocess, re

HERE = os.path.dirname(os.path.abspath(__file__))
SFX = os.environ.get('GBA_SFX', os.path.join(HERE, 'assets', 'sfx'))
VOICE = os.path.join(HERE, 'audio', 'vo_v3_75s_clean.wav')
MUSIC = os.path.join(os.environ.get('GBA_MUSIC', os.path.join(HERE, 'assets', 'music')), 'Seth_Makes_Sounds-Commercial_Music_I_Guess.mp3')
MUSIC_OFFSET = 10.54      # the track's beat drop (15.99 s) lands at 5.45 s, as the hook ends
DUR = 74.81
OUT = os.environ.get('MIXOUT', os.path.join(HERE, 'render'))

CUTS = [5.45, 11.0, 13.45, 19.5, 22.8, 32.15, 35.2, 40.55, 45.35, 50.05, 55.95, 57.85, 62.55, 65.05, 68.45]
EVENTS = [(t - 0.18, 'whoosh_fast', -17) for t in CUTS] + [
    (1.0, 'pop_1', -13), (3.6, 'pop_1', -13),                      # 5,000 / 10,000 pop
    (12.96, 'impact_hit', -9),                                     # MYTH stamp
    (17.7, 'whoosh_deep', -16),                                    # oil turns black (diesel)
    (19.67, 'wrong_buzz_short', -16),                              # X on colour
    (20.75, 'type_key', -14), (20.9, 'ding', -9), (21.5, 'ding', -9),   # odometer rolls, KM / TIME ticks
    (26.6, 'pop_tiny', -12),                                       # 10,000 km highlight
    (31.12, 'impact_boom', -8),                                    # BUT……
    (34.0, 'whoosh_swipe', -15),                                   # severe page
    (35.55, 'pop_1', -13), (36.4, 'pop_1', -13), (37.3, 'pop_1', -13), (37.95, 'pop_1', -13),   # plinths
    (41.5, 'whoosh_deep', -16), (43.4, 'pop_tiny', -12), (44.05, 'pop_tiny', -12),             # towers
    (47.36, 'ding', -7), (48.8, 'wrong_buzz_short', -16),          # city mein sahi / wajah galat
    (51.5, 'type_key', -15),                                       # calendar flips
    (56.42, 'impact_hit', -16), (57.27, 'impact_hit', -16),        # oil can, filter land
    (59.45, 'ding', -9), (62.63, 'ding', -9), (65.12, 'ding', -9), # rule rows
    (70.48, 'pop_1', -13), (71.49, 'whoosh_space', -14), (73.45, 'ding', -7),
]

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def build(norm=None):
    ins = ['-i', VOICE, '-ss', str(MUSIC_OFFSET), '-t', str(DUR + 0.5), '-i', MUSIC]
    for _, name, _ in EVENTS: ins += ['-i', os.path.join(SFX, name + '.wav')]
    fc = ['[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[v][vkey]',
          # music: -11 dB bed, short dip on "kaun sa lein?", fade out; ducked by the voice
          '[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-11dB,'
          "volume='if(between(t,31.05,32.2),0.2,1)':eval=frame,afade=t=out:st=%.2f:d=2.6[mraw]" % (DUR - 2.6),
          '[mraw][vkey]sidechaincompress=threshold=0.04:ratio=5:attack=25:release=350:makeup=1[m]']
    labels = ['[v]', '[m]']
    for k, (t, name, g) in enumerate(EVENTS):
        ms = max(0, int(t * 1000))
        fc.append(f'[{k + 2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[s{k}]')
        labels.append(f'[s{k}]')
    fc.append(''.join(labels) + f'amix=inputs={len(labels)}:duration=first:normalize=0,atrim=0:{DUR}[mix]')
    ln = 'loudnorm=I=-14:TP=-1.5:LRA=11'
    if norm:
        ln += ':measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true'.format(**norm)
    fc.append(f'[mix]{ln}' + (',aresample=48000' if norm else ':print_format=json') + '[out]')
    return ins, ';'.join(fc)

def main():
    os.makedirs(OUT, exist_ok=True)
    ins, fc = build()
    r = run(['ffmpeg', '-hide_banner', '-y'] + ins + ['-filter_complex', fc, '-map', '[out]', '-f', 'null', '-'])
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr, re.S)
    if not m: print(r.stderr[-3000:]); raise SystemExit('loudnorm pass 1 failed')
    norm = json.loads(m.group(0)); print('pass1', {k: norm[k] for k in ('input_i', 'input_tp')})
    ins, fc = build(norm)
    mix = os.path.join(OUT, 'mix.wav')
    r = run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '[out]', '-c:a', 'pcm_s24le', mix])
    if r.returncode: print(r.stderr[-3000:]); raise SystemExit('mix failed')
    print('wrote', mix)
    vid = os.path.join(OUT, 'video_only.mp4')
    if os.path.exists(vid):
        final = os.path.join(OUT, 'OilChange_final.mp4')
        r = run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
                 '-ar', '48000', '-shortest', '-movflags', '+faststart', final])
        if r.returncode: print(r.stderr[-2000:]); raise SystemExit('mux failed')
        print('wrote', final)

if __name__ == '__main__':
    main()
