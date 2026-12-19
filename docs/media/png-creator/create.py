# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Create silent and narrated slideshows from images and optional JSON settings."""
from io import BytesIO
from html import escape
import json
import os
from pathlib import Path
import sys
import tempfile
from urllib.parse import quote

from export_media import export

try:
    from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps
except ModuleNotFoundError:
    sys.exit('Pillow is required. Run: python -m pip install -r "' +
             str(Path(__file__).with_name('requirements.txt')) + '"')

DEFAULTS = {
    'inputDirectory': 'input', 'outputFile': 'build/slider.png',
    'slideWidth': 1280, 'slideHeight': 720, 'delayMs': 2000,
    'bottomText': '', 'fontSize': 28, 'backgroundColor': '#FFFFFF',
    'textColor': '#000000', 'images': {},
    'voice': {'enabled': True, 'name': '', 'rate': 0},
}


def image_extensions():
    # Include installed Pillow decoders, rather than save-only formats such as PDF.
    return {extension for extension, format_name in Image.registered_extensions().items()
            if format_name in Image.OPEN} | {'.svg', '.svgz'}


def open_image(path, size):
    if path.suffix.lower() in {'.svg', '.svgz'}:
        try:
            import resvg_py
        except ModuleNotFoundError as error:
            raise ValueError('SVG support requires resvg-py. Run: python -m pip install -r "' +
                             str(Path(__file__).with_name('requirements.txt')) + '"') from error
        try:
            # Fit within the slide at render time, preserving the SVG aspect ratio.
            data = resvg_py.svg_to_bytes(svg_path=str(path), width=size[0], height=size[1])
        except ValueError as error:
            raise ValueError(f'Cannot render SVG {path.name}: {error}') from error
        return Image.open(BytesIO(data))
    return Image.open(path)


def write_preview(output, voiced=False):
    preview = output.with_suffix('.html')
    source = escape(quote(output.with_suffix('.mp4').name), quote=True)
    playback = '' if voiced else ' autoplay muted'
    links = '' if voiced else (
        f'<p><a href="{escape(quote(output.name), quote=True)}">Animated PNG</a> | '
        f'<a href="{escape(quote(output.with_suffix(".gif").name), quote=True)}">Animated GIF</a></p>')
    preview.write_text(
        '<!doctype html>\n<html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>Slideshow preview</title>\n'
        '<style>body{margin:0;padding:24px;background:#16202c;color:#fff;'
        'font:16px system-ui;text-align:center}img{display:block;width:100%;'
        'max-width:1280px;height:auto;margin:24px auto}video{width:100%;'
        'max-width:1280px}a{color:#9dd1ff}</style>\n'
        f'<h1>{"Voice" if voiced else "Silent"} slideshow</h1>'
        '<p>Slides play one after another in filename order, then repeat from the first. '
        'Press Play if playback has not started.</p>'
        f'<video src="{source}" controls loop{playback}></video>{links}\n</html>\n',
        encoding='utf-8')
    return preview


def integer(value, name, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f'{name} must be an integer between {low} and {high}')
    return value


def validate_slide(settings, name):
    integer(settings['delayMs'], f'{name}.delayMs', 1, 65535)
    if not isinstance(settings['bottomText'], str):
        raise ValueError(f'{name}.bottomText must be a string')
    if 'voiceText' in settings and not isinstance(settings['voiceText'], str):
        raise ValueError(f'{name}.voiceText must be a string')


def wrap_text(text, font, width):
    """Wrap by rendered width, including long words and explicit newlines."""
    lines = []
    for paragraph in text.split('\n'):
        line = ''
        for char in paragraph:
            if font.getlength(line + char) > width:
                if not line:
                    raise ValueError('fontSize is too large for slideWidth')
                lines.append(line)
                line = ''
            line += char
        lines.append(line)
    return '\n'.join(lines)


def create(config_path):
    config_path = Path(config_path).resolve()
    supplied = json.loads(config_path.read_text(encoding='utf-8-sig'))
    if not isinstance(supplied, dict):
        raise ValueError('Config must be a JSON object')
    unknown = supplied.keys() - DEFAULTS.keys()
    if unknown:
        raise ValueError(f'Unknown config fields: {", ".join(sorted(unknown))}')
    config = DEFAULTS | supplied
    width = integer(config['slideWidth'], 'slideWidth', 32, 8192)
    height = integer(config['slideHeight'], 'slideHeight', 32, 8192)
    font_size = integer(config['fontSize'], 'fontSize', 8, 256)
    validate_slide(config, 'defaults')
    if not isinstance(config['voice'], dict) or config['voice'].keys() - DEFAULTS['voice'].keys():
        raise ValueError('voice supports only enabled, name and rate')
    voice = DEFAULTS['voice'] | config['voice']
    if type(voice['enabled']) is not bool or not isinstance(voice['name'], str):
        raise ValueError('voice.enabled must be boolean and voice.name must be a string')
    integer(voice['rate'], 'voice.rate', -10, 10)
    for name in ('inputDirectory', 'outputFile', 'backgroundColor', 'textColor'):
        if not isinstance(config[name], str) or not config[name].strip():
            raise ValueError(f'{name} must be a nonempty string')
    background = ImageColor.getrgb(config['backgroundColor'])
    foreground = ImageColor.getrgb(config['textColor'])
    overrides = config['images']
    if not isinstance(overrides, dict):
        raise ValueError('images must be an object keyed by exact filename')
    for name, override in overrides.items():
        if not isinstance(override, dict) or override.keys() - {'delayMs', 'bottomText', 'voiceText'}:
            raise ValueError(f'images.{name} supports only delayMs, bottomText and voiceText')
        validate_slide(config | override, f'images.{name}')
    input_dir = config_path.parent / config['inputDirectory']
    output = config_path.parent / config['outputFile']
    if output.suffix.lower() != '.png':
        raise ValueError('outputFile must end in .png')
    extensions = image_extensions()
    files = sorted((p for p in input_dir.iterdir()
                    if p.is_file() and p.suffix.lower() in extensions
                    and p.resolve() != output.resolve()),
                   key=lambda p: p.name)
    if not files:
        raise ValueError(f'No supported images in {input_dir}; copy PNG, JPG, SVG or other '
                         'supported images there and rerun create.bat')
    if width * height * len(files) > 100_000_000:
        raise ValueError('Frames exceed 100 million pixels total; reduce slide size or image count')
    font = ImageFont.load_default(size=font_size)
    settings = [config | overrides.get(p.name, {}) for p in files]
    captions = [wrap_text(s['bottomText'], font, width - 32) if s['bottomText'] else ''
                for s in settings]
    measure = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    caption_height = max((measure.multiline_textbbox((0, 0), text, font=font, spacing=6)[3]
                          + 24 for text in captions if text), default=0)
    if caption_height > height - 16:
        raise ValueError('Bottom text leaves no room for images; shorten text or increase slideHeight')
    frames = []
    try:
        for path, caption in zip(files, captions):
            frame = Image.new('RGB', (width, height), background)
            frames.append(frame)
            with open_image(path, (width, height - caption_height)) as source:
                # A single slide uses the first frame/page of animated or multipage inputs.
                oriented = ImageOps.exif_transpose(source).convert('RGBA')
                try:
                    fitted = ImageOps.contain(oriented, (width, height - caption_height))
                    try:
                        frame.paste(fitted, ((width - fitted.width) // 2,
                                            (height - caption_height - fitted.height) // 2), fitted)
                    finally:
                        fitted.close()
                finally:
                    oriented.close()
            if caption:
                ImageDraw.Draw(frame).multiline_text(
                    (width // 2, height - caption_height + 8), caption,
                    font=font, fill=foreground, anchor='ma', align='center', spacing=6)
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=output.parent) as directory:
            stage = Path(directory).resolve()
            for folder in ('Silent', 'Voice'):
                (stage / folder).mkdir()
            png = stage / 'Silent' / output.name
            frames[0].save(png, format='PNG', save_all=True, append_images=frames[1:],
                           duration=[s['delayMs'] for s in settings], loop=0, disposal=0, blend=0)
            frames[0].save(png.with_suffix('.gif'), format='GIF', save_all=True,
                           append_images=frames[1:], loop=0,
                           duration=[max(10, round(s['delayMs'] / 10) * 10) for s in settings])
            export(frames, files, settings, voice, stage, output.stem)
            write_preview(png)
            if voice['enabled']:
                write_preview(stage / 'Voice' / output.with_suffix('.mp4').name, voiced=True)
            # Finish every encoder before replacing any previous deliverables.
            for folder in ('Silent', 'Voice'):
                destination = output.parent / folder
                destination.mkdir(exist_ok=True)
                for artifact in (stage / folder).iterdir():
                    os.replace(artifact, destination / artifact.name)
            if not voice['enabled']:
                for suffix in ('.mp4', '.html'):
                    (output.parent / 'Voice' / output.with_suffix(suffix).name).unlink(missing_ok=True)
        output = output.parent / 'Silent' / output.name
        print(f'Created {len(frames)} slides in filename order; round-robin previews:')
        print(f'  Silent: {output.with_suffix(".html")} (PNG, GIF, MP4)')
        if voice['enabled']:
            print(f'  Voice:  {output.parent.parent / "Voice" / output.with_suffix(".html").name} (narrated MP4)')
        return output
    finally:
        for frame in frames:
            frame.close()


if __name__ == '__main__':
    try:
        create(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name('config.json'))
    except (OSError, ValueError, TypeError, Image.DecompressionBombError) as error:
        print(f'Slideshow creation failed: {error}', file=sys.stderr)
        sys.exit(1)
