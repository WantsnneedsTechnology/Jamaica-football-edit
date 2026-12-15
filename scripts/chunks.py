"""Render a film as independent chunks so a fix re-renders only what changed.

Use from a renderer:
    from chunks import build
    CHUNKS = {'000_intro': lambda: gen_intro(), '010_goal1': lambda: gen_goal1()}  # yield BGR frames
    build(CHUNKS, 'out/film.mp4', only=sys.argv[1:], audio='work/a.wav')
Chunk names sort into play order. `only` empty = render missing chunks.
"""
import os, subprocess

def encode(frames, path, fps, size, kbps):
    w, h = size
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}',
        '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-b:v', f'{kbps}k',
        '-maxrate', f'{int(kbps*1.7)}k', '-bufsize', f'{kbps*3}k', '-pix_fmt', 'yuv420p', path + '.tmp.mp4'],
        stdin=subprocess.PIPE)
    for f in frames:
        assert f.shape[:2] == (h, w), f.shape
        p.stdin.write(f.tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError('ffmpeg failed on ' + path)
    os.replace(path + '.tmp.mp4', path)

def build(chunks, out, only=(), audio=None, fps=30, size=(1920, 1080), kbps=800, workdir='work/chunks'):
    os.makedirs(workdir, exist_ok=True)
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    unknown = set(only) - set(chunks)
    if unknown: raise SystemExit(f'unknown chunks: {unknown}')
    names = sorted(chunks)
    for n in names:
        path = os.path.join(workdir, n + '.mp4')
        if n in only or not os.path.exists(path):
            print('render', n); encode(chunks[n](), path, fps, size, kbps)
    lst = os.path.join(workdir, 'list.txt')
    with open(lst, 'w') as f:
        f.writelines(f"file '{n}.mp4'\n" for n in names)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst]
    if audio: cmd += ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '96k', '-shortest']
    subprocess.run(cmd + ['-c:v', 'copy', '-movflags', '+faststart', out], check=True)
