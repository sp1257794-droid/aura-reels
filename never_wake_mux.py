"""Finish Never Wake The Scripter (GitHub reel.py) with captions, music ducking, and optional voiceover.

Works seamlessly in Google Colab or locally. Accepts:
  --video film.mp4          (true 30 fps render from colab_job.py reel.py)
  --music aura-eyes.mp3     (auto-looped cleanly to match video length)
  --voice voice.mp3|.zip    (optional ElevenLabs narration MP3 or zip containing an MP3)
  --out final.mp4
"""
import argparse, glob, os, shutil, subprocess, zipfile
from PIL import Image, ImageDraw, ImageFont

FONT_SERIF_CANDS = [
    '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',
    '/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf',
]

# Exact shot-synced captions matching GitHub kit/one_tap_aura/reel.py (61.20s, 33 shots @ 30 fps)
CAPTIONS = [
    (0.15,  1.60, "IN THIS SERVER...", "NEVER WAKE THE SCRIPTER.", (255, 214, 130, 255)),
    (1.75,  3.90, "A WHOLE ARMY", "MARCHED INTO TOWN.", (255, 196, 112, 255)),
    (4.05,  6.50, "LED BY THE", "STRONGEST KNIGHT.", (255, 148, 86, 255)),
    (6.75,  8.70, "HE ROARED", "RIGHT AT THE DESK.", (255, 120, 86, 255)),
    (8.90, 10.90, "DON'T DO IT!", "HE'S SLEEPING!", (125, 232, 255, 255)),
    (11.10, 12.10, "TOO LATE.", "", (255, 120, 86, 255)),
    (12.25, 13.70, "...", "", (220, 220, 235, 255)),
    (13.80, 15.15, "FIVE MORE", "MINUTES.", (125, 232, 255, 255)),
    (15.30, 17.15, "ONE KEY.", "ENTER.", (216, 156, 255, 255)),
    (17.30, 21.40, "THE ENTIRE ARMY...", "GONE.", (255, 140, 230, 255)),
    (21.65, 23.10, "STRAIGHT INTO", "ORBIT.", (125, 232, 255, 255)),
    (23.30, 25.60, "SILENCE.", "", (255, 214, 130, 255)),
    (25.90, 28.20, "THEN THE SKY", "TORE OPEN.", (216, 156, 255, 255)),
    (28.45, 29.70, "A TOWER-SIZED", "SWORD!", (216, 156, 255, 255)),
    (31.50, 32.90, "AGAIN?", "", (200, 180, 255, 255)),
    (33.10, 34.00, "SPACE.", "TIME FROZE.", (125, 232, 255, 255)),
    (36.50, 37.60, "ONE FINGER.", "", (255, 200, 255, 255)),
    (37.75, 40.00, "SHATTERED INTO", "PETALS.", (255, 140, 230, 255)),
    (40.30, 42.90, "AND THEN...", "THE FINAL BOSS.", (255, 128, 72, 255)),
    (46.00, 47.20, "RUN!!", "", (255, 96, 72, 255)),
    (47.45, 48.85, "JUST DELETE", "IT.", (125, 232, 255, 255)),
    (49.00, 49.80, "DELETE.", "", (255, 148, 86, 255)),
    (49.95, 51.30, "SELECTED:", "FINAL BOSS.", (56, 182, 255, 255)),
    (51.45, 53.85, "ERASED.", "", (255, 214, 130, 255)),
    (54.20, 56.90, "GOOD NIGHT.", "", (255, 214, 130, 255)),
    (57.20, 61.00, "IN THIS SERVER...", "NEVER WAKE THE—", (255, 214, 130, 255)),
]


def find_font():
    for p in FONT_SERIF_CANDS:
        if os.path.exists(p):
            return p
    raise FileNotFoundError('Install fonts-liberation or fonts-dejavu-core')


def get_probe(path):
    cmd = ['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height:format=duration',
           '-of', 'default=noprint_wrappers=1', path]
    try:
        out = subprocess.check_output(cmd, text=True)
        d = {}
        for line in out.strip().splitlines():
            k, v = line.split('=', 1)
            d[k] = v
        return int(d['width']), int(d['height']), float(d['duration'])
    except Exception:
        return 810, 1440, 61.20


def resolve_voice(vpath, work):
    if not vpath or not os.path.exists(vpath):
        return None
    if vpath.lower().endswith('.zip'):
        dest = os.path.join(work, 'voice_unzip')
        os.makedirs(dest, exist_ok=True)
        with zipfile.ZipFile(vpath) as z:
            z.extractall(dest)
        mp3s = sorted(glob.glob(os.path.join(dest, '**', '*.mp3'), recursive=True) +
                      glob.glob(os.path.join(dest, '**', '*.wav'), recursive=True))
        return mp3s[0] if mp3s else None
    return vpath


def make_cap(path, l1, l2, accent, w, h, font_path):
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    sc = h / 1280.0
    f1 = ImageFont.truetype(font_path, round(46 * sc))
    f2 = ImageFont.truetype(font_path, round(50 * sc))
    cx = w // 2
    y0 = round((995 if l2 else 1020) * sc)

    def draw(y, txt, font, col):
        bb = d.textbbox((0, 0), txt, font=font)
        x = cx - (bb[2] - bb[0]) // 2
        for ox in (-3, 0, 3):
            for oy in (-2, 2, 4):
                d.text((x + round(ox * sc), y + round(oy * sc)), txt, font=font, fill=(10, 8, 18, 165))
        d.text((x, y + round(3 * sc)), txt, font=font, fill=(8, 6, 14, 215))
        d.text((x, y), txt, font=font, fill=col)

    if l1:
        draw(y0, l1, f1, (255, 252, 245, 255))
    if l2:
        draw(y0 + round(58 * sc), l2, f2, accent)
    img.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--music', default='')
    ap.add_argument('--voice', default='')
    ap.add_argument('--no-captions', action='store_true')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    work = '_tmp_mux'
    if os.path.exists(work):
        shutil.rmtree(work)
    os.makedirs(work, exist_ok=True)

    w, h, dur = get_probe(args.video)
    voice = resolve_voice(args.voice, work)
    music = args.music if (args.music and os.path.exists(args.music)) else None
    print(f'Muxing {args.video} ({w}x{h}, {dur:.2f}s) | voice={voice} | music={music}', flush=True)

    inputs = ['-i', args.video]
    next_idx = 1
    fc = []

    # Video grading + optional editorial captions
    v_cur = 'v_base'
    fc.append(f'[0:v]eq=contrast=1.05:saturation=1.07,unsharp=3:3:0.35:3:3:0.0,vignette=angle=0.28[{v_cur}]')
    if not args.no_captions:
        fp = find_font()
        for i, (t0, t1, l1, l2, acc) in enumerate(CAPTIONS):
            if t0 >= dur:
                continue
            p = os.path.join(work, f'cap_{i}.png')
            make_cap(p, l1, l2, acc, w, h, fp)
            inputs += ['-loop', '1', '-t', f'{dur:.3f}', '-i', p]
            vn = f'v_{i}'
            fc.append(f"[{v_cur}][{next_idx}:v]overlay=0:0:enable='between(t,{t0:.2f},{min(t1, dur):.2f})':format=auto[{vn}]")
            v_cur = vn
            next_idx += 1

    # Audio mixing (voice with clean ducking over looped music, -14 LUFS loudness norm)
    a_map = None
    if voice and music:
        vi = next_idx; inputs += ['-i', voice]; next_idx += 1
        mi = next_idx; inputs += ['-stream_loop', '-1', '-t', f'{dur:.3f}', '-i', music]; next_idx += 1
        fc.append(f'[{vi}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.15,asplit=2[vo][vo_sc]')
        fc.append(f'[{mi}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.34,afade=t=out:st={max(0, dur - 1.2):.2f}:d=1.2[mu]')
        fc.append('[mu][vo_sc]sidechaincompress=threshold=0.04:ratio=6:attack=25:release=260[mu_d]')
        fc.append('[vo][mu_d]amix=inputs=2:duration=longest:dropout_transition=2,loudnorm=I=-14:TP=-1.5:LRA=11[a_out]')
        a_map = '[a_out]'
    elif voice:
        vi = next_idx; inputs += ['-i', voice]; next_idx += 1
        fc.append(f'[{vi}:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11[a_out]')
        a_map = '[a_out]'
    elif music:
        mi = next_idx; inputs += ['-stream_loop', '-1', '-t', f'{dur:.3f}', '-i', music]; next_idx += 1
        fc.append(f'[{mi}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=out:st={max(0, dur - 1.2):.2f}:d=1.2[a_out]')
        a_map = '[a_out]'

    cmd = ['ffmpeg', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', f'[{v_cur}]']
    if a_map:
        cmd += ['-map', a_map, '-c:a', 'aac', '-b:a', '192k', '-ar', '48000']
    cmd += [
        '-t', f'{dur:.3f}',
        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
        '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-movflags', '+faststart',
        args.out,
    ]
    subprocess.run(cmd, check=True)
    print(f'DONE: {args.out} ({os.path.getsize(args.out) / (1024 * 1024):.2f} MB)', flush=True)


if __name__ == '__main__':
    main()
