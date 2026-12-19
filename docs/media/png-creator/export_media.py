# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Export one slideshow cycle as silent video and Windows speech narration."""
import json
from pathlib import Path
import re
import subprocess
import wave


def run(command):
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise ValueError((result.stderr or result.stdout).strip()[-4000:])


def video(ffmpeg, work, durations, destination, audio=None):
    timeline = work / ('voice.txt' if audio else 'silent.txt')
    lines = ['ffconcat version 1.0']
    for index, delay in enumerate(durations):
        lines += [f"file 'frame-{index:05d}.png'", 'option framerate 1000',
                  f'duration {delay / 1000:.6f}']
    # The concat demuxer needs a final entry to apply the last slide's duration.
    lines += [f"file 'frame-{len(durations) - 1:05d}.png'", 'option framerate 1000']
    timeline.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    command = [ffmpeg, '-hide_banner', '-loglevel', 'error', '-y',
               '-f', 'concat', '-safe', '0', '-i', str(timeline)]
    if audio:
        command += ['-i', str(audio), '-map', '0:v:0', '-map', '1:a:0',
                    '-c:a', 'aac', '-b:a', '128k']
    else:
        command += ['-an']
    command += ['-vf', 'fps=30,pad=ceil(iw/2)*2:ceil(ih/2)*2', '-r', '30',
                '-c:v', 'libx264', '-preset', 'fast', '-pix_fmt', 'yuv420p',
                '-t', f'{sum(durations) / 1000:.6f}', '-movflags', '+faststart', str(destination)]
    run(command)


def narration(work, files, settings, voice):
    slides = []
    for index, (path, setting) in enumerate(zip(files, settings)):
        text = setting.get('voiceText') or setting['bottomText'] or re.sub(r'[_-]+', ' ', path.stem)
        slides.append({'path': str(work / f'speech-{index:05d}.wav'), 'text': text})
    manifest = work / 'speech.json'
    manifest.write_text(json.dumps({'rate': voice['rate'], 'voice': voice['name'],
                                    'slides': slides}), encoding='utf-8')
    run(['powershell.exe', '-NoLogo', '-NoProfile', '-ExecutionPolicy', 'Bypass',
         '-File', str(Path(__file__).with_name('narrate.ps1')),
         '-ManifestPath', str(manifest)])
    durations = []
    output = work / 'narration.wav'
    with wave.open(str(output), 'wb') as joined:
        joined.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
        for slide, setting in zip(slides, settings):
            with wave.open(slide['path'], 'rb') as speech:
                if (speech.getnchannels(), speech.getsampwidth(), speech.getframerate()) != (1, 2, 22050):
                    raise ValueError('Speech output must be mono 16-bit PCM at 22050 Hz')
                sample_count = speech.getnframes()
                # Keep the image visible through all speech and a short trailing pause.
                duration = max(setting['delayMs'], (sample_count * 1000 + 22049) // 22050 + 300)
                durations.append(duration)
                joined.writeframes(speech.readframes(sample_count))
                padding = max(0, round(duration * 22050 / 1000) - sample_count)
                joined.writeframes(b'\0\0' * padding)
    return output, durations


def export(frames, files, settings, voice, stage, name):
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
    except ModuleNotFoundError as error:
        raise ValueError('MP4 export requires imageio-ffmpeg; install requirements.txt') from error
    work = stage / 'work'
    work.mkdir()
    for index, frame in enumerate(frames):
        frame.save(work / f'frame-{index:05d}.png')
    ffmpeg = get_ffmpeg_exe()
    video(ffmpeg, work, [s['delayMs'] for s in settings], stage / 'Silent' / f'{name}.mp4')
    if voice['enabled']:
        audio, durations = narration(work, files, settings, voice)
        video(ffmpeg, work, durations, stage / 'Voice' / f'{name}.mp4', audio)
