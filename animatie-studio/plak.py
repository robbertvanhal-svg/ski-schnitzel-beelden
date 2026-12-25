#!/usr/bin/env python3
"""Plakt meerdere scènes (elk een json-bestand van maak.py) tot één film, met zachte overgangen, stemmen, muziek en wind.

  python plak.py film.json uit.mp4 [--snel]
film.json: {"scenes": [{"bestand": "s1.json", "stem": "stem/01.wav", "stem_van": .4, "geluid": [...]}], "overgang": .35,
            "muziek": {"bestand": "x.mp3", "volume": .2, "uitvloeien": 2.5}, "wind": [[van, tot, volume]]}
"muziek" mag ook een lijst zijn; dan heeft elk nummer een "van" en "tot" (seconden) en vloeien ze in elkaar over ("invloeien").
Elke scène wordt naast de uitvoer bewaard en alleen opnieuw gemaakt als het json-bestand nieuwer is.
"""
import argparse
import json
import os
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))


def duur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True, check=True).stdout)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('film')
    a.add_argument('uit')
    a.add_argument('--snel', action='store_true')
    a = a.parse_args()
    m = os.path.dirname(os.path.abspath(a.film))
    f = json.load(open(a.film, encoding='utf-8'))
    werk = os.path.splitext(a.uit)[0] + '-scenes'
    os.makedirs(werk, exist_ok=True)
    delen, start, t, ov = [], [], 0., f.get('overgang', .35)
    for i, s in enumerate(f['scenes']):
        bron = os.path.join(m, s['bestand'])
        deel = os.path.join(werk, os.path.splitext(s['bestand'])[0] + '.mp4')
        if not os.path.exists(deel) or os.path.getmtime(deel) < os.path.getmtime(bron):
            subprocess.run([sys.executable, os.path.join(HIER, 'maak.py'), bron, deel] + (['--snel'] if a.snel else []), check=True)
        delen.append(deel)
        start.append(t)
        t += duur(deel) - (ov if i < len(f['scenes']) - 1 else 0)
    cmd, F, v = ['ffmpeg', '-v', 'error', '-y'], [], '0:v'
    for d in delen:
        cmd += ['-i', d]
    for i in range(1, len(delen)):
        F.append(f'[{v}][{i}:v]xfade=transition=fade:duration={ov}:offset={start[i]:.3f}[v{i}]')
        v = f'v{i}'
    n, A = len(delen), []
    for i, s in enumerate(f['scenes']):
        if s.get('stem'):
            cmd += ['-i', os.path.join(m, s['stem'])]
            ms = int((start[i] + s.get('stem_van', 0)) * 1000)
            F.append(f'[{n}:a]aresample=48000,adelay={ms}:all=1,volume=1.0,aformat=channel_layouts=stereo[a{n}]')
            A.append(f'[a{n}]')
            n += 1
    for g in [f['muziek']] if isinstance(f.get('muziek'), dict) else f.get('muziek', []):
        van, tot = g.get('van', 0), min(t, g.get('tot', t))
        cmd += ['-stream_loop', '-1', '-i', os.path.join(m, g['bestand'])]
        uv = g.get('uitvloeien', 2.5)
        F.append(f'[{n}:a]aresample=48000,atrim=0:{tot - van:.3f},volume={g.get("volume", .2)},afade=t=in:d={g.get("invloeien", .4)},afade=t=out:st={tot - van - uv:.3f}:d={uv},adelay={int(van * 1000)}:all=1,aformat=channel_layouts=stereo[a{n}]')
        A.append(f'[a{n}]')
        n += 1
    for van, tot, vol in f.get('wind', []):
        cmd += ['-f', 'lavfi', '-t', str(tot - van), '-i', 'anoisesrc=color=pink:r=48000:seed=4']
        F.append(f'[{n}:a]bandpass=f=420:w=380,tremolo=f=0.35:d=0.7,volume={vol},afade=t=in:d=1,afade=t=out:st={tot - van - 1}:d=1,'
                 f'adelay={int(van * 1000)}:all=1,aformat=channel_layouts=stereo[a{n}]')
        A.append(f'[a{n}]')
        n += 1
    F.append(''.join(A) + f'amix={len(A)}:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000,apad[a]')
    subprocess.run(cmd + ['-filter_complex', ';'.join(F), '-map', f'[{v}]', '-map', '[a]', '-t', f'{t:.3f}', '-c:v', 'libx264',
                          '-preset', 'medium', '-crf', '25', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-r', '24', '-c:a', 'aac', '-b:a', '192k',
                          '-movflags', '+faststart', a.uit], check=True)
    print('klaar:', a.uit, f'{t:.1f} s; scènes beginnen op', [round(x, 2) for x in start])


if __name__ == '__main__':
    main()
