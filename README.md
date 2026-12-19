# Video Bitrate and File Size Calculator

[![CI](https://github.com/arghhub666/video-bitrate-and-file-size-calculator/actions/workflows/ci.yml/badge.svg)](https://github.com/arghhub666/video-bitrate-and-file-size-calculator/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![Agensi](https://img.shields.io/badge/Agensi-free_skill-7c3aed)](https://agensi.io/skills/video-bitrate-and-file-size-calculator)

A free AI-agent skill for creators who export and upload video.

Most export surprises come from one skipped calculation. Bitrate is
measured in bits, file size in bytes, and that factor of eight turns a
planned 80 MB upload into a 610 MB one.

## What it does

- Calculates file size from duration, video bitrate, and audio bitrate
- Works backwards from a target size, such as a 25 MB upload limit,
  to the video bitrate that fits
- Keeps audio and video bitrate separate so neither is forgotten
- Shows MB and MiB side by side, because upload limits do not always
  mean the same thing by "MB"
- Recommends starting bitrates for 480p to 4K, H.264 and H.265,
  30 and 60 fps
- Warns when a bitrate is too low for the resolution instead of
  pretending it will look fine

A small Python 3 script (standard library only) does the arithmetic
exactly. Recommended bitrates are starting points in line with
published platform upload guidance, not guarantees: fast motion and
fine detail need more, a static talking head needs less.

## Example

A 10 minute video at 8 Mbps video plus 128 kbps audio:
8.128 Mbps x 600 seconds / 8 = 609.60 MB (581.36 MiB).

Fitting a 2 minute 30 second clip under 25 MB, with audio kept aside
and 2 percent held back for container overhead: 1.179 Mbps for video,
encoded two-pass to land on the target.

## Get the skill

Free on Agensi: https://agensi.io/skills/video-bitrate-and-file-size-calculator

## What's inside

This repository contains the complete free skill package:

- `SKILL.md`
- `scripts/bitrate.py`
- `LICENSE` - MIT License
- `.github/workflows/ci.yml` - automated checks that run on every push

The same skill is also listed for free on Agensi: https://agensi.io/skills/video-bitrate-and-file-size-calculator

## License

[MIT](LICENSE). Copyright (c) 2026 ARGH.
