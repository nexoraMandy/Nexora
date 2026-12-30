#!/usr/bin/env python3
"""New videos enter the repository compressed to the maximum (the owner's rule, 29/12/2026:
"videos novos entram compactados ao maximo, modelos 3d de referencia para a criacao de videos
entram com a qualidade total").

    python3 scripts/pack_video.py out/x-video/NEXORA-X.mp4     before the commit
    python3 scripts/pack_video.py --drawing out/x-video/X.mp4  the same, tighter: only drawings, text and screens
    python3 scripts/pack_video.py --check                      which new videos are still heavy
    python3 scripts/pack_video.py --post out/x-video/NEXORA-X.mp4   a copy X and Telegram accept

Packing keeps the name: the small file takes the place of the big one, and the big one stays beside
it as NAME.full.mp4, which git ignores. Send THAT one to the owner: it is the one to post. A standing film (1080x1920)
is refused by X: send the copy that --post makes, NAME-X.full.mp4.

AV1, 10 bits (no steps in the dark scenes) and Opus: smaller AND closer to the original than H.265 in
the three films compared on 29/12/2026. Above CRF 48 the face of the detective gets stains of colour,
so films stay at 45; drawings and text show no difference at 53. A whole picture (GOP) only every 900
frames: in a drawing that hardly moves, those pictures were most of the weight.
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = os.path.join(ROOT, 'data', 'old_videos.json')     # the videos that were here before the rule: {path: bytes}
MODELS = ('out/mandy-3d/', 'out/mandy-kit/')            # reference models: everything in them enters whole
SITE = ('assets/',)                                     # what the site plays has its own encoders
KINDS = ('.mp4', '.mov', '.m4v', '.mkv', '.webm')
CRF, DRAWING, PRESET, GOP, AUDIO = '45', '53', '7', '900', '64k'


def rel(path):
    return os.path.relpath(os.path.abspath(path), ROOT).replace(os.sep, '/')


def packed(path):
    """True for an AV1 file, read where the container names the codec (MP4: the first entry of a
    `stsd` box; WebM: near the beginning), so that four chance letters in the picture never count."""
    with open(path, 'rb') as f:
        data = f.read()
    if b'V_AV1' in data[:1 << 20]:
        return True
    i = data.find(b'stsd')
    while i >= 0:
        if data[i + 16:i + 20] == b'av01':
            return True
        i = data.find(b'stsd', i + 4)
    return False


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0',
                          '-show_entries', 'stream=nb_read_packets,width,height:format=duration', '-of', 'json', path],
                         check=True, capture_output=True, text=True).stdout
    d = json.loads(out)
    s = d['streams'][0]
    return {'frames': int(s['nb_read_packets']), 'size': (s['width'], s['height']), 'seconds': float(d['format']['duration'])}


def old_videos():
    with open(OLD) as f:
        return json.load(f)


def why_not(name, size, old):
    """The reason a file must not be packed, or '' when it can be."""
    if not name.lower().endswith(KINDS):
        return 'is not a video'
    if name.startswith('../'):
        return 'is outside the repository'
    if name.startswith(SITE):
        return 'is played by the site, which has its own encoders'
    if name.startswith(MODELS):
        return 'is in the folder of a reference model, which enters in full quality'
    if old.get(name) == size:
        return 'was here before the rule: another version of it would only make the repository heavier'
    return ''


def pack(path, crf=CRF):
    name = rel(path)
    no = why_not(name, os.path.getsize(path), old_videos())
    if no:
        print(f'{name}: left as it is, it {no}')
        return False
    if packed(path):
        print(f'{name}: already compressed')
        return True
    stem = os.path.splitext(path)[0]
    full, small, tmp = stem + '.full' + os.path.splitext(path)[1], stem + '.mp4', stem + '.packing.mp4'
    if os.path.exists(full):
        print(f'{name}: {rel(full)} is already there, look at it first')
        return False
    if small != path and os.path.exists(small):
        print(f'{name}: {rel(small)} is already there, look at it first')
        return False
    try:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-map', '0:v:0', '-map', '0:a?',
                        '-c:v', 'libsvtav1', '-crf', crf, '-preset', PRESET, '-g', GOP, '-pix_fmt', 'yuv420p10le',
                        '-c:a', 'libopus', '-b:a', AUDIO, '-movflags', '+faststart', tmp],
                       check=True, env={**os.environ, 'SVT_LOG': '1'})
        a, b = probe(path), probe(tmp)
        if a['frames'] != b['frames'] or a['size'] != b['size'] or abs(a['seconds'] - b['seconds']) > .15:
            raise SystemExit(f'{name}: the compressed copy does not match ({a} against {b}); nothing was changed')
        big, light = os.path.getsize(path), os.path.getsize(tmp)
        if light >= big:
            print(f'{name}: already as small as it gets ({big / 1e6:.1f} MB)')
            return True
        os.rename(path, full)
        os.rename(tmp, small)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    print(f'{rel(small)}: {big / 1e6:.1f} MB -> {light / 1e6:.1f} MB. The full one, to send to the owner: {rel(full)}')
    return True


def post(path):
    """A copy X accepts. X refuses AV1, and on 30/12/2026 it refused a standing film of 1080x1920 at 60 pictures a second:
    standing films go out at 1008x1792 and 30 (X takes 1900 of height at most). A lying one only goes back to H.264."""
    base = os.path.splitext(path)[0].removesuffix('.full')
    full = base + '.full.mp4'
    src = full if os.path.exists(full) else path
    size = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                           '-of', 'csv=p=0:s=x', src], check=True, capture_output=True, text=True).stdout.strip()
    width, height = (int(n) for n in size.split('x')[:2])
    tall = height > 1900 and height > width
    out = base + '-X.full.mp4' if tall else full
    if os.path.exists(out):
        print(f'{rel(out)} is already there')
        return
    fit = ['-vf', 'fps=30,scale=-2:1792:flags=lanczos,setsar=1', '-profile:v', 'high', '-level:v', '4.0',
           '-maxrate', '12M', '-bufsize', '18M', '-g', '60', '-ar', '44100'] if tall else []
    subprocess.run(['ffmpeg', '-v', 'error', '-n', '-i', src, *fit, '-c:v', 'libx264', '-crf', '17', '-preset', 'medium',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print(f'{rel(out)}: {os.path.getsize(out) / 1e6:.1f} MB, ready to post')


def heavy():
    """New videos (committed or about to be) that are not compressed yet."""
    names = subprocess.run(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard', 'out'],
                           cwd=ROOT, check=True, capture_output=True, text=True).stdout.split('\0')
    old, bad = old_videos(), []
    for name in sorted(set(names)):
        path = os.path.join(ROOT, name)
        if not os.path.isfile(path) or why_not(name, os.path.getsize(path), old):
            continue
        if not packed(path):
            bad.append(name)
    return bad


def main(args):
    if args == ['--check']:
        bad = heavy()
        for name in bad:
            print(f'{name}: {os.path.getsize(os.path.join(ROOT, name)) / 1e6:.1f} MB, not compressed')
        print(f'{len(bad)} new video(s) to compress' if bad else 'every new video is compressed')
        return 1 if bad else 0
    if len(args) > 1 and args[0] == '--post':
        for path in args[1:]:
            post(path)
        return 0
    crf = CRF
    if args and args[0] == '--drawing':
        crf, args = DRAWING, args[1:]
    if not args or args[0].startswith('-'):
        print(__doc__)
        return 2
    return 0 if all([pack(p, crf) for p in args]) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
