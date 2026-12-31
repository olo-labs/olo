# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Build a silent 30-second captioned demo from verified console captures."""
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[2]
MEDIA = ROOT / 'docs/media'
OUT = MEDIA / 'flagship-demo.mp4'
SCENES = [
    (4, None, 'Two agents. One incident handover.',
     'OLO | Open-source, self-hosted AI orchestration'),
    (7, 'multiagent-input.jpg', '01 / Start with an incident',
     'Provide the context your published bot needs.'),
    (6, 'multiagent-running.jpg', '02 / Follow the run',
     'Watch runtime-reported agent progress in the console.'),
    (8, 'multiagent-output.jpg', '03 / Review the handover',
     'Read the generated summary and triage. Human review is required.'),
    (5, None, 'Try OLO for yourself.',
     'ololabs.org/demos | Explore the hosted demos'),
]


def main():
    encoder = imageio_ffmpeg.get_ffmpeg_exe()
    fonts = [Path('C:/Windows/Fonts/segoeui.ttf'),
             Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')]
    font = next((p for p in fonts if p.exists()), None)
    if font is None:
        raise RuntimeError('Install Segoe UI or DejaVu Sans before rendering.')
    inventory = json.loads((MEDIA / 'screenshots.json').read_text(encoding='utf-8'))
    sources = {s['file']: s for s in inventory['screens']}
    output_dir = ROOT / 'build/media'
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output_dir) as work:
        work = Path(work)
        (work / 'font.ttf').write_bytes(font.read_bytes())
        segments = []
        for index, (seconds, name, title, subtitle) in enumerate(SCENES):
            source = MEDIA / 'olo-2026-11/console' / name if name else None
            if source:
                entry = sources[source.relative_to(MEDIA).as_posix()]
                if hashlib.sha256(source.read_bytes()).hexdigest() != entry['sha256']:
                    raise ValueError(f'Capture checksum mismatch: {name}')
            texts = {'title': title, 'subtitle': subtitle,
                     'scope': 'Saved development captures / 2026-11-19 / Not a live screen recording'}
            if not source:
                texts['detail'] = ('Incident context  >  Two-agent run  >  Reviewed result'
                                   if index == 0 else 'Like what you see? Star OLO on GitHub.')
                texts['limit'] = 'Demonstration configuration. No remediation or tool effects shown.'
            for key, value in texts.items():
                (work / f'{key}.txt').write_text(value, encoding='utf-8')
            base = ("scale=1120:530:force_original_aspect_ratio=decrease,"
                    "pad=1280:720:(ow-iw)/2:135:color=0x0c1222,setsar=1" if source
                    else 'setsar=1')
            positions = [('title', 38, 40, 28, '0xf5f7fc'),
                         ('subtitle', 23, 42, 84, '0x65e4df'),
                         ('scope', 16, 42, 692, '0xbac7de')]
            if not source:
                positions += [('detail', 32, 70, 315, '0xf5f7fc'),
                              ('limit', 23, 70, 410, '0xbac7de')]
            filters = [base] + [
                f'drawtext=fontfile=font.ttf:textfile={key}.txt:expansion=none:'
                f'fontsize={size}:x={x}:y={y}:fontcolor={color}'
                for key, size, x, y, color in positions]
            filters += ['fade=t=in:st=0:d=0.35', f'fade=t=out:st={seconds-.35}:d=0.35']
            inputs = ['-loop', '1', '-i', str(source)] if source else [
                '-f', 'lavfi', '-i', 'color=c=0x0c1222:s=1280x720:r=24']
            segment = work / f'{index}.mp4'
            subprocess.run([encoder, '-y', '-loglevel', 'error', *inputs,
                            '-vf', ','.join(filters), '-t', str(seconds), '-r', '24',
                            '-an', '-c:v', 'libx264', '-crf', '21', '-pix_fmt', 'yuv420p',
                            str(segment)], cwd=work, check=True)
            segments.append(segment)
        (work / 'concat.txt').write_text(''.join(f"file '{p.name}'\n" for p in segments))
        subprocess.run([encoder, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0',
                        '-i', 'concat.txt', '-c', 'copy', '-movflags', '+faststart', str(OUT)],
                       cwd=work, check=True)
    subprocess.run([encoder, '-y', '-loglevel', 'error', '-ss', '6', '-i', str(OUT),
                    '-frames:v', '1', str(MEDIA / 'flagship-demo-poster.png')], check=True)
    # Decode every frame; this checks encoding integrity, not runtime behavior.
    subprocess.run([encoder, '-v', 'error', '-i', str(OUT), '-f', 'null', '-'], check=True)
    print(f'{OUT}: 30 seconds, 1280x720, 24 fps, silent; full decode passed')


if __name__ == '__main__':
    main()
