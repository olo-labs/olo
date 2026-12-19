# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Actual FFmpeg and Windows speech integration; requires a desktop speech voice."""
from io import BytesIO
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image

from create import create


class MediaExportTests(unittest.TestCase):
    def test_real_speech_video_sequence_and_round_robin_previews(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = root / 'input'
            inputs.mkdir()
            for name, color in [('01-red.png', 'red'), ('02-blue.png', 'blue')]:
                with Image.new('RGB', (81, 65), color) as image:
                    image.save(inputs / name)
            config = root / 'config.json'
            config.write_text(json.dumps({
                'slideWidth': 81, 'slideHeight': 65, 'delayMs': 750,
                'images': {'01-red.png': {'voiceText': 'This is the first red slide.'},
                           '02-blue.png': {'voiceText': 'This is the second blue slide.'}},
            }), encoding='utf-8')
            output = create(config)
            self.assertEqual(output.parent.name, 'Silent')
            silent = output.with_suffix('.mp4')
            voice = output.parent.parent / 'Voice' / silent.name
            ffmpeg = get_ffmpeg_exe()
            for timestamp, channel in [('0.1', 0), ('1.1', 2)]:
                result = subprocess.run([ffmpeg, '-v', 'error', '-ss', timestamp,
                                         '-i', str(silent), '-frames:v', '1',
                                         '-f', 'image2pipe', '-vcodec', 'png', '-'],
                                        check=True, capture_output=True)
                with Image.open(BytesIO(result.stdout)) as frame:
                    self.assertEqual(frame.size, (82, 66))
                    self.assertGreater(frame.getpixel((40, 32))[channel], 240)
            audio = subprocess.run([ffmpeg, '-v', 'error', '-i', str(voice),
                                    '-map', '0:a:0', '-f', 's16le', '-'],
                                   check=True, capture_output=True).stdout
            self.assertGreater(len(audio), 22050 * 2 * 2)  # Speech extends the two short slide delays.
            self.assertTrue(any(audio))
            silent_audio = subprocess.run([ffmpeg, '-v', 'error', '-i', str(silent),
                                           '-map', '0:a:0', '-f', 'null', '-'], capture_output=True)
            self.assertNotEqual(silent_audio.returncode, 0)
            for movie in (silent, voice):
                html = movie.with_suffix('.html').read_text(encoding='utf-8')
                self.assertIn('controls loop', html)
            with Image.open(output) as png, Image.open(output.with_suffix('.gif')) as gif:
                self.assertEqual(png.n_frames, 2)
                self.assertEqual(gif.n_frames, 2)
                self.assertEqual(png.info['loop'], 0)
                self.assertEqual(gif.info['loop'], 0)


if __name__ == '__main__':
    unittest.main()
