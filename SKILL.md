---
name: video-bitrate-and-file-size-calculator
description: Work out a video file size from its duration and bitrate, the bitrate needed to fit an upload limit such as 25 MB, or a sensible starting bitrate for a resolution, frame rate, and codec (H.264 or H.265). Use when a creator is exporting, compressing, or uploading video and asks how big the file will be, what bitrate to use, or why an export came out larger than expected.
---

# Video Bitrate and File Size Calculator

Most export surprises come from one skipped calculation. A ten minute
video at 8 Mbps is not "about 80 MB", it is about 610 MB, because
bitrate is measured in bits and file size in bytes. This skill does
the arithmetic properly, separates audio from video, and keeps MB and
MiB apart so an upload limit is not missed by a rounding error.

## When to use this

- "How big will this export be?" before a long render.
- "What bitrate fits this clip under 25 MB?" for a chat app, email,
  or a form with an upload limit.
- "What bitrate should I export 1080p60 at?" for H.264 or H.265.
- "Why is my file bigger than the calculator said?" after an export.

## What you need from the user

- The duration, in seconds or minutes.
- One of: the bitrate they plan to use, the target file size, or the
  resolution and frame rate.
- The audio bitrate if they know it. 128 kbps stereo AAC is a fair
  default for speech and general content, 192 to 320 kbps for music.

If something is missing, state the assumption you used in the answer.
Never present a number without saying what it was based on.

## The arithmetic

```
file size in bytes = (video bitrate + audio bitrate) x seconds / 8
total bitrate      = target size in bytes x 8 / seconds
video bitrate      = total bitrate - audio bitrate
```

Units, kept straight:

| Unit | Means |
| --- | --- |
| Mbps | megabits per second, 1,000,000 bits per second |
| kbps | kilobits per second, 1,000 bits per second |
| MB | megabyte, 1,000,000 bytes |
| MiB | mebibyte, 1,048,576 bytes |
| GB | gigabyte, 1,000 MB |

The divide-by-8 is the step people miss: 8 Mbps for 60 seconds is
60 MB, not 480 MB. MB and MiB differ by about 5 percent, which is
enough to fail a strict upload limit, so always report both when a
limit is involved and ask which one the limit means if it matters.

Use the included script so the numbers are exact:

```bash
python3 scripts/bitrate.py size --duration 10:00 --video-mbps 8 --audio-kbps 128
python3 scripts/bitrate.py bitrate --duration 2:30 --target-mb 25 --audio-kbps 128
python3 scripts/bitrate.py recommend --resolution 1080p --fps 60 --codec h265 --duration 5:00
```

Duration accepts seconds (`90`), `mm:ss` (`1:30`), or `hh:mm:ss`.
If you cannot run the script, do the same arithmetic by hand and show
the working. Never guess a file size.

## Starting-point bitrates

Video bitrate in Mbps, in line with the upload recommendations large
video platforms publish for standard dynamic range content. H.265
(HEVC) needs roughly half the bitrate of H.264 at similar quality.

| Resolution | H.264 30 fps | H.264 60 fps | H.265 30 fps | H.265 60 fps |
| --- | --- | --- | --- | --- |
| 480p | 2.5 | 3.5 | 1.3 | 1.8 |
| 720p | 5 | 7.5 | 2.5 | 3.8 |
| 1080p | 8 | 12 | 4 | 6 |
| 1440p | 16 | 24 | 8 | 12 |
| 2160p (4K) | 35 | 53 | 18 | 27 |

These are starting points, not guarantees. Content decides:

- **Needs more:** fast motion, sports, water, confetti, rain, film
  grain, screen recordings with small text, gameplay with a detailed
  heads-up display.
- **Needs less:** a talking head against a plain wall, slides, slow
  pans, animation with flat colours.
- HDR, 10-bit, and high frame rates above 60 need more again. This
  table does not cover them; say so instead of extrapolating quietly.

Before a long encode, export the busiest 20 to 30 seconds at the
chosen bitrate and watch it at full size. That test settles arguments
no table can.

## Fitting an upload limit

1. Take the limit and the duration, subtract the audio bitrate, and
   hold back about 2 percent for container overhead (MP4 and MKV
   headers and index data typically add 0.5 to 2 percent). The
   script does this by default with `--margin-percent 2`.
2. Encode two-pass at that average bitrate. Two-pass is what makes
   the size land where the arithmetic says. A single-pass variable
   bitrate or quality-based (CRF) encode can overshoot the limit
   even when the average looks right.
3. If the video bitrate comes out very low for the resolution (for
   example under 1 Mbps at 1080p), say so plainly and offer the real
   options: lower the resolution, shorten the clip, lower the audio
   bitrate, or accept visible softness. Do not pretend a tiny bitrate
   will look fine.
4. If the audio alone fills the target, the script says so. The fix
   is a shorter clip, a lower audio bitrate, or a bigger limit.

## Worked examples

**How big is a 10 minute 1080p export at 8 Mbps?**
Video 8 Mbps plus audio 128 kbps is 8.128 Mbps total.
8.128 x 600 seconds / 8 = 609.60 MB (581.36 MiB), plus a little
container overhead.

**Fit a 2 minute 30 second clip under 25 MB.**
25 MB with 2 percent held back is 24.5 MB. 24.5 x 8 / 150 seconds
= 1.307 Mbps total. Minus 128 kbps audio leaves 1.179 Mbps for
video. At 1080p that will look soft; 720p or 480p will look cleaner
at the same size.

**Bitrate for 1080p60 H.265, 5 minutes.**
Starting point 6 Mbps video. With 128 kbps audio over 300 seconds:
about 229.80 MB (219.15 MiB).

## Honest limits

- This calculates and recommends. It does not encode, compress, or
  upload anything.
- Recommended bitrates are starting points from published platform
  guidance. Your footage may need more or less; test a busy section.
- Actual file size varies with container overhead and how the encoder
  spends its bit budget. Two-pass average bitrate lands close, not
  exact to the byte.
- Quality-based encoding (CRF/CQ) does not target a size at all. If
  the user needs a size, they need average bitrate, ideally two-pass.
- Audio bitrate is an assumption unless the user states it. Music at
  320 kbps changes the answer on short clips.

## Troubleshooting

- **File is about 8 times bigger than expected.** Bits and bytes were
  mixed up somewhere, usually a bitrate typed into a field that
  wanted MB, or the reverse.
- **File is a few percent over the limit.** Container overhead, or the
  limit meant MiB while the calculation used MB (or the reverse).
  Recalculate with both units shown and a 2 to 3 percent margin.
- **File is much bigger than calculated.** The encoder was probably
  in quality mode (CRF) or single-pass variable bitrate, so the
  average bitrate was a suggestion, not a budget. Switch to two-pass
  average bitrate.
- **File fits but looks blocky.** The bitrate is too low for that
  resolution and content. Drop the resolution before dropping the
  bitrate further; a clean 720p beats a starved 1080p.
- **Audio sounds watery after shrinking.** The audio bitrate was cut
  too far. 96 kbps AAC is a reasonable floor for speech, 128 kbps
  for music; take the bits from video instead.
- **Duration includes long silence or black frames.** They still cost
  bitrate in a constant or average bitrate encode. Trim first, then
  calculate.
