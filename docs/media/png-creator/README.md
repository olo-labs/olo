<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Create image slideshows

Requires Windows, Python 3.12+ on PATH, Windows PowerShell 5.1 with an installed
Windows speech voice, and the Python dependencies below. Narration uses the local
Windows speech engine; it does not upload image content or text.

Install/update dependencies from this folder:

```bat
python -m pip install -r requirements.txt
```

Copy images into `input/`, then run `create.bat`. The supplied `config.json` can
remain `{}`. Images play **one after another in filename order**, then the preview
repeats from the first image (round robin). Use names such as `01-intro.png` and
`02-overview.svg` to choose the order. Inputs are preserved and subfolders excluded.

## Outputs

The default output contains two folders:

| Folder | Files | Playback |
| --- | --- | --- |
| `build/Silent` | `slider.png`, `slider.gif`, `slider.mp4`, `slider.html` | All three formats without audio |
| `build/Voice` | `slider.mp4`, `slider.html` | Narrated video |

Double-click either `slider.html` to preview in a browser. Its MP4 player repeats
with `loop`; Voice playback may require clicking Play. Silent previews autoplay
muted when permitted by the browser. PNG and GIF loop indefinitely on their own.
MP4 files contain one cycle; use the HTML preview or the video player's repeat
setting for continuous playback. PNG/GIF cannot contain audio. Some PNG viewers
show only the first frame; use the browser preview, GIF or MP4 instead.

Defaults are 1280 x 720 pixels, a white background, no bottom caption, and a
2000-millisecond delay per image. Silent outputs use the configured delays.
Narration uses each image's `voiceText`, then `bottomText`, then its filename
(with underscores/hyphens replaced by spaces), whichever is first nonempty.
A Voice slide stays visible for at least its configured delay and until speech
finishes plus a 300-millisecond pause. No images are skipped or shown together.

PNG/JPG/JPEG, SVG/SVGZ, WebP, GIF, BMP, TIFF, ICO and other formats with installed
Pillow decoders can be mixed in `input/`. SVG uses resvg-py and available system
fonts. Images keep their proportions without cropping; EXIF orientation is applied.
Transparent pixels blend onto the background. Animated/multipage inputs contribute
their first frame/page. Unknown extensions are ignored; unreadable supported images
fail the run. The configured output filename is excluded from input scanning.

## Optional configuration

Every setting is optional. Override captions, speech and delays by exact filename:

```json
{
  "delayMs": 2000,
  "voice": { "enabled": true, "rate": 0 },
  "images": {
    "01-intro.png": {
      "bottomText": "Welcome to ToolGate",
      "voiceText": "Welcome. Here is an overview of ToolGate.",
      "delayMs": 4000
    },
    "02-overview.svg": { "bottomText": "Platform overview" }
  }
}
```

The second image inherits the default delay and reads its bottom text aloud.
Override keys match filenames exactly, including case and extension. Overrides
for absent files are allowed so images can be copied later.

| Setting | Default | Meaning |
| --- | --- | --- |
| `inputDirectory` | `input` | Input image folder |
| `outputFile` | `build/slider.png` | Output root and basename: creates `Silent/slider.*` and `Voice/slider.*` under `build` |
| `slideWidth`, `slideHeight` | `1280`, `720` | Frame dimensions, 32 to 8192 pixels each |
| `delayMs` | `2000` | Default hold time, 1 to 65535 milliseconds |
| `bottomText` | `""` | Shared caption, overridden per image; `""` hides it |
| `fontSize` | `28` | Built-in Pillow caption font size, 8 to 256 pixels |
| `backgroundColor` | `#FFFFFF` | Padding/caption background color |
| `textColor` | `#000000` | Caption color |
| `images` | `{}` | Per-file `bottomText`, `voiceText` and `delayMs` overrides |
| `voice.enabled` | `true` | Generate narrated MP4; `false` leaves Voice empty for this basename |
| `voice.name` | `""` | Installed Windows desktop voice name; empty uses the default voice |
| `voice.rate` | `0` | Windows speech speed from -10 to 10 |

Captions wrap to fit, including explicit `\n` line breaks. A common bottom caption
area is reserved across slides. Text support follows Pillow's built-in font;
complex-script captions are not qualified. GIF has reduced colors and timing
rounded to 10 milliseconds; MP4 timing is quantized to 30 fps, and odd dimensions
are padded to even pixels. Very short video delays may be rounded by the encoder.

Use `create.bat "C:\path\to\config.json"` for another configuration. Relative
paths resolve against that configuration's directory. `outputFile` must end in
`.png`; its parent selects the output root and its stem names every format.
`create.bat` can be invoked from any working directory.

All artifacts are encoded in temporary staging before existing deliverables are
replaced. Failed image conversion, speech or video encoding leaves previous
outputs intact. More than 100 million frame pixels, invalid settings, an empty
input folder or an excessive caption returns a nonzero exit code. Reduce dimensions
for large collections. Identical adjacent PNG/GIF frames may be combined with their
durations added. All `input/` contents (except its `.gitignore` placeholder) and
generated `build/` output are ignored by Git, including nested folders and files
without extensions.

## Verify

Image/configuration tests isolate media export:

```bat
python -m unittest discover -s . -p "test_create.py" -v
```

Actual speech/video integration tests require a normal Windows desktop session
with a working installed speech voice and FFmpeg from `imageio-ffmpeg`:

```bat
python -m unittest discover -s . -p "test_export.py" -v
```
