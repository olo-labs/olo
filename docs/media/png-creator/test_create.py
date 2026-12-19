# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

from create import create


class SliderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.jpg = self.root / 'input'
        self.jpg.mkdir()
        # Write in reverse order to verify filename ordering.
        for name, color in [('02-blue.JPEG', 'blue'), ('01-red.jpg', 'red')]:
            with Image.new('RGB', (80, 40), color) as image:
                image.save(self.jpg / name)

    def generate(self, config):
        path = self.root / 'config.json'
        path.write_text(json.dumps(config), encoding='utf-8')
        # Image tests isolate the raster/SVG logic; media export has its own integration test.
        with patch('create.export'):
            return create(path)

    def test_empty_config_defaults_and_all_images(self):
        output = self.generate({})
        with Image.open(output) as result:
            self.assertEqual(result.size, (1280, 720))
            self.assertEqual(result.n_frames, 2)
            self.assertEqual(result.info['loop'], 0)
            self.assertEqual(result.info['duration'], 2000)
            self.assertGreater(result.getpixel((640, 360))[0], 240)
            result.seek(1)
            self.assertGreater(result.getpixel((640, 360))[2], 240)
            self.assertEqual(result.info['duration'], 2000)

    def test_overrides_captions_and_inherited_delay(self):
        output = self.generate({
            'slideWidth': 320, 'slideHeight': 180, 'delayMs': 1500,
            'images': {'01-red.jpg': {'bottomText': 'First slide', 'delayMs': 4100}},
        })
        with Image.open(output) as result:
            self.assertEqual(result.info['duration'], 4100)
            # Black caption pixels are below the image; the next slide has none.
            self.assertEqual(result.crop((0, 145, 320, 180)).getextrema()[0][0], 0)
            result.seek(1)
            self.assertEqual(result.info['duration'], 1500)
            self.assertEqual(result.crop((0, 145, 320, 180)).getextrema()[0], (255, 255))

    def test_shared_caption_can_be_cleared_and_future_override_is_allowed(self):
        output = self.generate({
            'bottomText': 'Shared caption',
            'images': {'01-red.jpg': {'bottomText': ''}, 'future.jpg': {'delayMs': 3000}},
        })
        with Image.open(output) as result:
            self.assertEqual(result.crop((0, 680, 1280, 720)).getextrema()[0], (255, 255))
            result.seek(1)
            self.assertEqual(result.crop((0, 680, 1280, 720)).getextrema()[0][0], 0)

    def test_bad_image_preserves_previous_output(self):
        output = self.generate({})
        previous = output.read_bytes()
        (self.jpg / '03-corrupt.jpg').write_text('invalid image')
        with self.assertRaises(OSError):
            self.generate({})
        self.assertEqual(output.read_bytes(), previous)

    def test_invalid_settings_and_empty_folder(self):
        for config in [{'delayMs': 0}, {'delayMs': True}, {'images': []},
                       {'images': {'a.jpg': {'delayMs': -1}}}, {'unknown': 3},
                       {'voice': {'rate': 20}}, {'voice': {'enabled': 'yes'}},
                       {'images': {'a.png': {'voiceText': 7}}}]:
            with self.subTest(config=config), self.assertRaises(ValueError):
                self.generate(config)
        for path in self.jpg.iterdir():
            path.unlink()
        with self.assertRaisesRegex(ValueError, 'No supported images'):
            self.generate({})

    def test_single_image(self):
        (self.jpg / '02-blue.JPEG').unlink()
        with Image.open(self.generate({})) as result:
            self.assertEqual(result.n_frames, 1)

    def test_mixed_raster_and_svg_images(self):
        for name, color in [('03-green.PNG', 'green'), ('05-purple.webp', 'purple'),
                            ('06-yellow.gif', 'yellow'), ('07-gray.bmp', 'gray'),
                            ('08-pink.tiff', 'pink'), ('09-orange.ico', 'orange')]:
            with Image.new('RGB', (32, 32), color) as image:
                image.save(self.jpg / name)
        (self.jpg / '04-svg.SVG').write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="80" height="40">'
            '<rect width="80" height="40" fill="cyan"/></svg>', encoding='utf-8')
        (self.jpg / 'notes.txt').write_text('Ignored non-image')
        output = self.generate({'slideWidth': 160, 'slideHeight': 160,
                                'images': {'04-svg.SVG': {'delayMs': 3500}}})
        with Image.open(output) as result:
            self.assertEqual(result.n_frames, 9)
            result.seek(2)
            self.assertEqual(result.getpixel((80, 80)), (0, 128, 0))
            result.seek(3)
            self.assertEqual(result.info['duration'], 3500)
            self.assertEqual(result.getpixel((80, 80)), (0, 255, 255))
            self.assertEqual(result.getpixel((80, 0)), (255, 255, 255))
            result.seek(8)
            self.assertEqual(result.getpixel((80, 80)), (255, 165, 0))

    def test_transparency_uses_background(self):
        with Image.new('RGBA', (32, 32), (0, 255, 0, 128)) as image:
            image.save(self.jpg / '03-transparent.png')
        with Image.open(self.generate({'slideWidth': 64, 'slideHeight': 64})) as result:
            result.seek(2)
            self.assertEqual(result.getpixel((32, 32)), (127, 255, 127))

    def test_output_inside_input_folder_is_excluded_on_rebuild(self):
        config = {'outputFile': 'input/slider.png', 'slideWidth': 64, 'slideHeight': 64}
        self.generate(config)
        with Image.open(self.generate(config)) as result:
            self.assertEqual(result.n_frames, 2)

    def test_invalid_svg_preserves_previous_output(self):
        output = self.generate({})
        previous = output.read_bytes()
        (self.jpg / '03-bad.svg').write_text('<svg>invalid')
        with self.assertRaisesRegex(ValueError, 'Cannot render SVG 03-bad.svg'):
            self.generate({})
        self.assertEqual(output.read_bytes(), previous)

    def test_failed_media_export_preserves_previous_images_and_preview(self):
        output = self.generate({})
        previous = {p: p.read_bytes() for p in output.parent.iterdir()}
        with patch('create.export', side_effect=ValueError('Speech unavailable')):
            with self.assertRaisesRegex(ValueError, 'Speech unavailable'):
                create(self.root / 'config.json')
        self.assertEqual({p: p.read_bytes() for p in output.parent.iterdir()}, previous)


if __name__ == '__main__':
    unittest.main()
