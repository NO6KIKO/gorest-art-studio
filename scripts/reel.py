"""reel.py - join several clips (any sizes) into one video with soft dips between them.

  python scripts/reel.py out.mp4 clip1.mp4 clip2.mp4 ... [--size 720x900] [--fps 24] [--fade 8]

A clip whose shape does not match the frame is shown whole, centred over a blurred, darkened copy of itself.
"""
import argparse
import os
import subprocess
import tempfile


def reel(out, clips, size=(720, 900), fps=24, fade=8, crf=22):
    W, H = size
    tmp = tempfile.mkdtemp()
    parts = []
    for i, c in enumerate(clips):
        n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames',
                                '-of', 'csv=p=0', c], capture_output=True, text=True).stdout.strip() or 0)
        vf = (f"fps={fps},split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=18:3,eq=brightness=-0.18[bg];"
              f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
              f"fade=t=in:st=0:d={fade / fps},fade=t=out:st={max(n - fade, 0) / fps}:d={fade / fps},format=yuv420p")
        p = os.path.join(tmp, f'{i:03d}.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', c, '-filter_complex', vf, '-an', '-c:v', 'libx264', '-crf', str(crf), '-r', str(fps), p],
                       check=True)
        parts.append(p)
    lst = os.path.join(tmp, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', out], check=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('clips', nargs='+')
    ap.add_argument('--size', default='720x900')
    ap.add_argument('--fps', type=int, default=24)
    ap.add_argument('--fade', type=int, default=8)
    a = ap.parse_args()
    reel(a.out, a.clips, tuple(map(int, a.size.split('x'))), a.fps, a.fade)
    print('wrote', a.out)
