"""QC: exact per-frame extraction (accurate seek), stream facts, cut detection.
usage: qc2.py <video> <outdir> <mode:grid|list> [frame numbers...]
mode=grid additionally extracts every GRID_STEP-th frame (0..total).
fps and total frame count are read from the stream itself.

Lessons baked in (verified against sequential decode on 2026-12-07):
- Accurate seek outputs the first frame with pts >= target, so the target must
  sit just *before* the frame's pts: n/fps - 0.0005. Writing n/fps + 0.0005
  returns frame n+1 and cannot return the last frame at all.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

GRID_STEP = 15
# Remotion's bundled minimal ffmpeg/ffprobe (full builds also work):
FFPROBE = r'D:\机器学习作业\vibe-stats-video\node_modules\@remotion\compositor-win32-x64-msvc\ffprobe.exe'
FFMPEG = r'D:\机器学习作业\vibe-stats-video\node_modules\@remotion\compositor-win32-x64-msvc\ffmpeg.exe'

video, outdir, mode = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
extra = [int(x) for x in sys.argv[4:]]
frames_dir = outdir / 'frames'
if frames_dir.exists():
    shutil.rmtree(frames_dir)
frames_dir.mkdir(parents=True)

# 1) stream facts + exact frame count
p = subprocess.run([FFPROBE, '-v', 'error', '-count_frames', '-show_entries', 'format=duration',
                    '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames',
                    '-of', 'json', str(video)], capture_output=True, text=True)
info = json.loads(p.stdout)
report = {'file': str(video), 'streams': info['streams'], 'duration': info['format']['duration']}
vs = [s for s in info['streams'] if s['codec_type'] == 'video'][0]
fps = float(re.match(r'(\d+)/(\d+)', vs['r_frame_rate']).group(1)) / \
    float(re.match(r'(\d+)/(\d+)', vs['r_frame_rate']).group(2))
total = int(vs['nb_read_frames'])
report['video_frames'] = total
report['has_audio'] = any(s['codec_type'] == 'audio' for s in info['streams'])

# 2) exact frames by accurate seek (target just BEFORE the frame's pts)
grid = list(range(0, total, GRID_STEP)) if mode == 'grid' else []
want = sorted(set(grid + extra))
for n in want:
    t = max(n / fps - 0.0005, 0.0)
    subprocess.run([FFMPEG, '-v', 'error', '-y', '-ss', f'{t:.5f}', '-i', str(video), '-frames:v', '1',
                    str(frames_dir / f'q_{n:04d}.png')], check=True)
report['extracted'] = len(list(frames_dir.glob('*.png')))
report['wanted'] = len(want)

# 3) cut detection: decode every frame to small PNGs, then frame-diff in numpy
try:
    import numpy as np
    from PIL import Image
    ana = outdir / 'analysis'
    if ana.exists():
        shutil.rmtree(ana)
    ana.mkdir()
    subprocess.run([FFMPEG, '-v', 'error', '-y', '-i', str(video), '-vf', 'scale=320:180', '-f', 'image2',
                    str(ana / 'c_%04d.png')], check=True)
    files = sorted(ana.glob('c_*.png'))
    prev = None
    diffs = []
    for fp in files:
        im = np.asarray(Image.open(fp).convert('L'), dtype=np.float32)
        if prev is not None:
            diffs.append(float(np.mean(np.abs(im - prev))))
        prev = im
    shutil.rmtree(ana)
    med = float(np.median(diffs)) + 1e-6
    mad = float(np.median(np.abs(np.array(diffs) - med))) + 1e-6
    thr = max(med + 8 * mad, 14.0)
    cut_frames = [k + 1 for k, d in enumerate(diffs) if d > thr]
    merged = []
    for c in cut_frames:
        if merged and c - merged[-1] <= 3:
            continue
        merged.append(c)
    report['decode_frames'] = len(files)
    report['n_cuts'] = len(merged)
    report['cuts_s'] = [round(c / fps, 3) for c in merged]
    report['cut_diff_threshold'] = round(thr, 2)
except ImportError as e:
    report['cut_error'] = repr(e)

json.dump(report, open(outdir / 'report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(json.dumps({k: report.get(k) for k in ['duration', 'video_frames', 'has_audio', 'extracted', 'wanted', 'decode_frames', 'n_cuts']}))
