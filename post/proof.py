#!/usr/bin/env python3
"""Media proof (mandatory, see docs/playbooks/media-proof-standard.md): reopen the exact MP4 bytes,
ffprobe it, SHA-256 it, extract check frames + a contact sheet, measure loudness, write proof.json.
  proof.py out/final.mp4 [--frames 6]
Verdicts: PASS only if the file reopens, has video, duration > 0 and the frames decode; anything
not measured is UNKNOWN (never PASS). Visual QC stays QC_PENDING until a human/agent looks at the frames.
"""
import argparse, hashlib, json, os, re, subprocess, sys
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('mp4'); ap.add_argument('--frames', type=int, default=6); a = ap.parse_args()
    p = os.path.abspath(a.mp4); d = os.path.splitext(p)[0] + '_proof'; os.makedirs(d, exist_ok=True)
    b = open(p, 'rb').read(); sha = hashlib.sha256(b).hexdigest()
    pr = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', p]))
    dur = float(pr['format']['duration']); v = next((s for s in pr['streams'] if s['codec_type'] == 'video'), None); au = next((s for s in pr['streams'] if s['codec_type'] == 'audio'), None)
    frames = []
    for i in range(a.frames):
        t = dur * (i + 0.5) / a.frames; out = os.path.join(d, f'check_{i:02d}_{t:06.2f}s.png')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', p, '-frames:v', '1', out], check=True)
        frames.append({'t': round(t, 3), 'path': out, 'sha256': hashlib.sha256(open(out, 'rb').read()).hexdigest(), 'bytes': os.path.getsize(out)})
    sheet = os.path.join(d, 'contact_sheet.jpg')
    cols = 3; rows = (a.frames + cols - 1) // cols
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-vf', f'fps={a.frames}/{dur:.3f},scale=480:-2,tile={cols}x{rows}', '-frames:v', '1', sheet], check=True)
    loud = None
    if au:
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
        m = re.findall(r'I:\s+(-?[\d.]+) LUFS', r); tp = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)
        loud = {'integrated_lufs': float(m[-1]) if m else None, 'true_peak_dbfs': float(tp[-1]) if tp else None}
    ok = bool(v) and dur > 0 and all(f['bytes'] > 0 for f in frames)
    proof = {'file': p, 'sha256': sha, 'bytes': len(b), 'duration_s': round(dur, 3),
             'video': {k: v.get(k) for k in ('codec_name', 'width', 'height', 'r_frame_rate', 'nb_frames', 'pix_fmt')} if v else None,
             'audio': {k: au.get(k) for k in ('codec_name', 'sample_rate', 'channels')} if au else None, 'loudness': loud,
             'check_frames': frames, 'contact_sheet': sheet, 'contact_sheet_sha256': hashlib.sha256(open(sheet, 'rb').read()).hexdigest(),
             'byte_verification': 'PASS' if ok else 'FAIL', 'visual_qc': 'QC_PENDING'}
    json.dump(proof, open(os.path.join(d, 'proof.json'), 'w'), indent=1)
    open(p + '.sha256', 'w').write(f'{sha}  {os.path.basename(p)}\n')
    print(json.dumps({k: proof[k] for k in ('file', 'sha256', 'bytes', 'duration_s', 'video', 'audio', 'loudness', 'byte_verification')}, indent=1))
if __name__ == '__main__':
    main()
