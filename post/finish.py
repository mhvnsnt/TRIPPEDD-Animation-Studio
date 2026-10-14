#!/usr/bin/env python3
"""ffmpeg finishing chain: frames/MP4 -> graded, grained, letterboxed, titled, mixed, loudness-normalised master.

  finish.py --frames out/frames/f_%04d.png --fps 24 --out out/final.mp4 --post post.json
  finish.py --video in.mp4 --out out.mp4 --grade teal_orange --grain 8 --letterbox 2.39 --title "TITLE" --music m.wav --lufs -14

post.json keys (all optional):
  grade: neutral|teal_orange|bleach_bypass|noir|warm_vhs|cold_steel|gold_hour|neon_night   grain: 0-30   vignette: true
  letterbox: 2.39   fade_in / fade_out: seconds
  titles: [{text, start, end, size, y, font, color, box}]   lower_third: {name, sub, start, end, font}
  music: {path, gain_db, start, fade_out}   sfx: [{path, t, gain_db}]   lufs: -14   true_peak: -1.0
  vertical: true  (also writes a 9:16 centre-crop *_vertical.mp4)
"""
import argparse, json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
GRADES = {
 'neutral': 'eq=contrast=1.02:saturation=1.0',
 'teal_orange': "colorbalance=rs=-0.06:gs=-0.02:bs=0.10:rh=0.10:gh=0.02:bh=-0.08,eq=contrast=1.08:saturation=1.12",
 'bleach_bypass': "eq=contrast=1.25:saturation=0.55:gamma=0.95",
 'noir': "hue=s=0,eq=contrast=1.35:brightness=-0.02,curves=preset=strong_contrast",
 'warm_vhs': "colorbalance=rs=0.05:bs=-0.05:rm=0.04:bm=-0.03,eq=contrast=0.95:saturation=1.25,chromashift=cbh=2:crh=-2",
 'cold_steel': "colorbalance=rs=-0.05:bs=0.08:rm=-0.03:bm=0.05,eq=contrast=1.12:saturation=0.85",
 'gold_hour': "colorbalance=rs=0.08:gs=0.03:bs=-0.08:rh=0.06:bh=-0.06,eq=contrast=1.05:saturation=1.15",
 'neon_night': "colorbalance=rs=0.04:bs=0.10:rh=0.08:bh=0.06,eq=contrast=1.15:saturation=1.35:gamma=0.95",
}

def font(name):
    lib = os.environ.get('STUDIO_LIBRARY', os.path.join(os.path.dirname(HERE), 'library'))
    if name and os.path.exists(name): return name
    cands = []
    for root, _, fs in os.walk(os.path.join(lib, 'fonts')):
        for f in fs:
            if f.lower().endswith(('.ttf', '.otf')): cands.append(os.path.join(root, f))
    want = (name or 'Anton').lower().replace(' ', '')
    hit = [c for c in cands if want in os.path.basename(c).lower()]
    return (hit or cands or ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'])[0]

def esc(t): return t.replace('\\', '\\\\').replace(':', '\\:').replace("'", "\u2019").replace('%', '\\%')

def vchain(P, w, h, dur):
    f = []
    g = P.get('grade', 'neutral'); f.append(GRADES.get(g, g))
    if P.get('vignette'): f.append('vignette=PI/5')
    if P.get('grain'): f.append(f"noise=alls={int(P['grain'])}:allf=t")
    lb = P.get('letterbox')
    if lb:
        bar = max(0, int((h - w / float(lb)) / 2))
        if bar: f.append(f'drawbox=x=0:y=0:w=iw:h={bar}:color=black:t=fill,drawbox=x=0:y=ih-{bar}:w=iw:h={bar}:color=black:t=fill')
    for t in P.get('titles', []):
        fs = int(t.get('size', h * 0.09)); y = t.get('y', '(h-text_h)/2')
        if isinstance(y, float) and y <= 1.0: y = f'h*{y}-text_h/2'  # fractional y = centre line as a fraction of height
        en = f"between(t,{t.get('start', 0)},{t.get('end', dur)})"
        a = f"if(lt(t-{t.get('start', 0)},0.4),(t-{t.get('start', 0)})/0.4,if(gt(t,{t.get('end', dur)}-0.4),({t.get('end', dur)}-t)/0.4,1))"
        f.append(f"drawtext=fontfile='{font(t.get('font'))}':text='{esc(t['text'])}':fontsize={fs}:fontcolor={t.get('color', 'white')}:x=(w-text_w)/2:y={y}:enable='{en}':alpha='{a}'"
                 + (":box=1:boxcolor=black@0.45:boxborderw=24" if t.get('box') else '') + ":shadowcolor=black@0.7:shadowx=3:shadowy=3")
    L = P.get('lower_third')
    if L:
        s, e = L.get('start', 1), L.get('end', min(dur, 5)); en = f"between(t,{s},{e})"; x0 = int(w * 0.06); y0 = int(h * 0.72)
        f.append(f"drawbox=x={x0 - 18}:y={y0 - 14}:w={int(w * 0.42)}:h={int(h * 0.15)}:color={L.get('bar', 'black')}@0.55:t=fill:enable='{en}'")
        f.append(f"drawbox=x={x0 - 18}:y={y0 - 14}:w=8:h={int(h * 0.15)}:color={L.get('accent', '0xE8B10F')}:t=fill:enable='{en}'")
        f.append(f"drawtext=fontfile='{font(L.get('font', 'Anton'))}':text='{esc(L['name'])}':fontsize={int(h * 0.06)}:fontcolor=white:x={x0}:y={y0}:enable='{en}'")
        if L.get('sub'): f.append(f"drawtext=fontfile='{font(L.get('sub_font', 'Oswald'))}':text='{esc(L['sub'])}':fontsize={int(h * 0.032)}:fontcolor=0xDDDDDD:x={x0}:y={y0 + int(h * 0.07)}:enable='{en}'")
    if P.get('fade_in'): f.append(f"fade=t=in:st=0:d={P['fade_in']}")
    if P.get('fade_out'): f.append(f"fade=t=out:st={max(0, dur - P['fade_out'])}:d={P['fade_out']}")
    f.append('format=yuv420p')
    return ','.join(x for x in f if x)

def probe(p):
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', p]))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--frames'); ap.add_argument('--video'); ap.add_argument('--fps', type=float, default=24); ap.add_argument('--out', required=True)
    ap.add_argument('--post', help='post.json'); ap.add_argument('--grade'); ap.add_argument('--grain', type=float); ap.add_argument('--letterbox', type=float)
    ap.add_argument('--title'); ap.add_argument('--music'); ap.add_argument('--lufs', type=float); ap.add_argument('--crf', type=int, default=18)
    a = ap.parse_args()
    P = json.load(open(a.post)) if a.post else {}
    for k in ('grade', 'grain', 'letterbox', 'lufs'):
        if getattr(a, k) is not None: P[k] = getattr(a, k)
    if a.title: P.setdefault('titles', []).append({'text': a.title, 'start': 0.3, 'end': 3.0})
    if a.music: P['music'] = {'path': a.music}
    src = ['-framerate', str(a.fps), '-i', a.frames] if a.frames else ['-i', a.video]
    # probe size/duration from first input
    tmp = a.out + '.probe.mp4'
    if a.frames:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *src, '-frames:v', '1', '-c:v', 'libx264', tmp], check=True); pr = probe(tmp); os.remove(tmp)
        nframes = len([f for f in os.listdir(os.path.dirname(a.frames)) if f.endswith('.png')]); dur = nframes / a.fps
    else:
        pr = probe(a.video); dur = float(pr['format']['duration'])
    vs = next(s for s in pr['streams'] if s['codec_type'] == 'video'); w, h = int(vs['width']), int(vs['height'])
    inputs = list(src); amix = []; idx = 1
    mus = P.get('music')
    if mus and mus.get('path'):
        inputs += ['-i', mus['path']]
        fo = mus.get('fade_out', 1.5)
        amix.append(f"[{idx}:a]atrim=0:{dur},asetpts=PTS-STARTPTS,adelay={int(mus.get('start', 0) * 1000)}:all=1,volume={mus.get('gain_db', -4)}dB,afade=t=out:st={max(0, dur - fo)}:d={fo}[m{idx}]"); idx += 1
    for s in P.get('sfx', []):
        inputs += ['-i', s['path']]
        amix.append(f"[{idx}:a]aresample=48000,adelay={int(s.get('t', 0) * 1000)}:all=1,volume={s.get('gain_db', 0)}dB[m{idx}]"); idx += 1
    fc = f"[0:v]{vchain(P, w, h, dur)}[v]"
    maps = ['-map', '[v]']
    if amix:
        labels = ''.join(f'[m{i}]' for i in range(1, idx))
        fc += ';' + ';'.join(amix) + f";{labels}amix=inputs={idx - 1}:normalize=0:duration=longest,atrim=0:{dur},aformat=sample_rates=48000:channel_layouts=stereo[apre]"
        fc += f";[apre]loudnorm=I={P.get('lufs', -14)}:TP={P.get('true_peak', -1.0)}:LRA=11[a]"
        maps += ['-map', '[a]', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000']
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', *inputs, '-filter_complex', fc, *maps, '-c:v', 'libx264', '-preset', 'medium', '-crf', str(a.crf),
           '-r', str(a.fps), '-t', f'{dur:.3f}', '-movflags', '+faststart', a.out]
    json.dump({'cmd': cmd}, open(a.out + '.ffmpeg.json', 'w'), indent=1)
    subprocess.run(cmd, check=True)
    if P.get('vertical'):
        vo = a.out.replace('.mp4', '_vertical.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a.out, '-vf', 'crop=ih*9/16:ih,scale=1080:1920:flags=lanczos', '-c:a', 'copy', '-c:v', 'libx264', '-crf', str(a.crf), vo], check=True)
    print('FINISH_OK', a.out)

if __name__ == '__main__':
    main()
