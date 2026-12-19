#!/usr/bin/env python3
"""Video bitrate and file size calculator. Python 3 standard library only.

Three jobs:
  size      file size from duration and bitrates
  bitrate   bitrate needed to hit a target file size (an upload limit)
  recommend starting-point bitrate for a resolution, frame rate, and codec

Units are kept honest: Mbps is megabits per second (1 Mbps = 1,000,000
bits per second), MB is 1,000,000 bytes, MiB is 1,048,576 bytes. Both
sizes are printed because upload limits and operating systems do not
always mean the same thing by "MB".
"""

import argparse
import sys

MB = 1_000_000
MIB = 1_048_576

# Starting-point video bitrates in Mbps, in line with the upload
# recommendations large video platforms publish for SDR content.
# H.265 values are roughly half of H.264 at similar quality. These are
# starting points, not guarantees: fast motion and fine detail need
# more, a talking head against a plain wall needs less.
RECOMMENDED = {
    "h264": {
        ("480p", 30): 2.5, ("480p", 60): 3.5,
        ("720p", 30): 5.0, ("720p", 60): 7.5,
        ("1080p", 30): 8.0, ("1080p", 60): 12.0,
        ("1440p", 30): 16.0, ("1440p", 60): 24.0,
        ("2160p", 30): 35.0, ("2160p", 60): 53.0,
    },
    "h265": {
        ("480p", 30): 1.3, ("480p", 60): 1.8,
        ("720p", 30): 2.5, ("720p", 60): 3.8,
        ("1080p", 30): 4.0, ("1080p", 60): 6.0,
        ("1440p", 30): 8.0, ("1440p", 60): 12.0,
        ("2160p", 30): 18.0, ("2160p", 60): 27.0,
    },
}


def parse_duration(text):
    """Accept seconds (90), mm:ss (1:30), or hh:mm:ss (1:02:30)."""
    parts = text.strip().split(":")
    try:
        nums = [float(p) for p in parts]
    except ValueError:
        raise SystemExit(f"cannot read duration: {text!r} (use seconds, mm:ss, or hh:mm:ss)")
    if len(nums) == 1:
        seconds = nums[0]
    elif len(nums) == 2:
        seconds = nums[0] * 60 + nums[1]
    elif len(nums) == 3:
        seconds = nums[0] * 3600 + nums[1] * 60 + nums[2]
    else:
        raise SystemExit(f"cannot read duration: {text!r} (use seconds, mm:ss, or hh:mm:ss)")
    if seconds <= 0:
        raise SystemExit("duration must be more than zero")
    return seconds


def fmt_size(num_bytes):
    return f"{num_bytes / MB:,.2f} MB ({num_bytes / MIB:,.2f} MiB)"


def cmd_size(args):
    seconds = parse_duration(args.duration)
    video_bps = args.video_mbps * 1_000_000
    audio_bps = args.audio_kbps * 1_000
    total_bps = video_bps + audio_bps
    raw_bytes = total_bps * seconds / 8
    print(f"Duration:        {seconds:,.1f} seconds")
    print(f"Video bitrate:   {args.video_mbps:g} Mbps")
    print(f"Audio bitrate:   {args.audio_kbps:g} kbps")
    print(f"Total bitrate:   {total_bps / 1_000_000:.3f} Mbps")
    print(f"File size:       {fmt_size(raw_bytes)}")
    if raw_bytes >= 1000 * MB:
        print(f"                 {raw_bytes / (1000 * MB):,.3f} GB")
    print("Container overhead (MP4/MKV headers, index) typically adds "
          "about 0.5 to 2 percent on top of this figure.")


def cmd_bitrate(args):
    seconds = parse_duration(args.duration)
    if args.target_mb is not None and args.target_mib is not None:
        raise SystemExit("give only one of --target-mb and --target-mib")
    if args.target_mb is not None:
        target_bytes = args.target_mb * MB
        target_label = f"{args.target_mb:g} MB"
    elif args.target_mib is not None:
        target_bytes = args.target_mib * MIB
        target_label = f"{args.target_mib:g} MiB"
    else:
        raise SystemExit("give a target size with --target-mb or --target-mib")
    usable_bytes = target_bytes * (1 - args.margin_percent / 100)
    total_bps = usable_bytes * 8 / seconds
    audio_bps = args.audio_kbps * 1_000
    video_bps = total_bps - audio_bps
    print(f"Duration:        {seconds:,.1f} seconds")
    print(f"Target size:     {target_label} "
          f"({target_bytes / MB:,.2f} MB, {target_bytes / MIB:,.2f} MiB)")
    if args.margin_percent:
        print(f"Safety margin:   {args.margin_percent:g} percent held back "
              f"for container overhead")
    print(f"Total bitrate:   {total_bps / 1_000_000:.3f} Mbps "
          f"({total_bps / 1_000:,.0f} kbps)")
    print(f"Audio bitrate:   {args.audio_kbps:g} kbps")
    if video_bps <= 0:
        print("Video bitrate:   nothing left. The audio alone fills the "
              "target. Shorten the video, lower the audio bitrate, or "
              "raise the target size.")
        return
    print(f"Video bitrate:   {video_bps / 1_000_000:.3f} Mbps "
          f"({video_bps / 1_000:,.0f} kbps)")
    print("Use a two-pass encode at this average bitrate to land close "
          "to the target. A single-pass variable bitrate encode can "
          "overshoot.")


def cmd_recommend(args):
    codec = args.codec.lower().replace(".", "").replace("-", "")
    if codec not in RECOMMENDED:
        raise SystemExit("codec must be h264 or h265")
    fps = 60 if args.fps > 30 else 30
    key = (args.resolution.lower(), fps)
    table = RECOMMENDED[codec]
    if key not in table:
        choices = ", ".join(sorted({r for r, _ in table}))
        raise SystemExit(f"resolution must be one of: {choices}")
    mbps = table[key]
    print(f"{args.resolution.lower()} at {args.fps:g} fps, "
          f"{'H.264' if codec == 'h264' else 'H.265'}")
    print(f"Starting-point video bitrate: {mbps:g} Mbps")
    if args.duration:
        seconds = parse_duration(args.duration)
        audio_bps = args.audio_kbps * 1_000
        raw_bytes = (mbps * 1_000_000 + audio_bps) * seconds / 8
        print(f"With {args.audio_kbps:g} kbps audio over "
              f"{seconds:,.1f} seconds: about {fmt_size(raw_bytes)}")
    print("This is a starting point in line with published platform "
          "upload recommendations, not a guarantee. Fast motion, "
          "confetti, water, and fine detail need more; a static "
          "talking head needs less. Encode a short busy section first "
          "and look at it before committing to the whole video.")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Video bitrate and file size calculator")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("size", help="file size from duration and bitrates")
    p.add_argument("--duration", required=True,
                   help="seconds, mm:ss, or hh:mm:ss")
    p.add_argument("--video-mbps", type=float, required=True)
    p.add_argument("--audio-kbps", type=float, default=128)
    p.set_defaults(func=cmd_size)

    p = sub.add_parser("bitrate", help="bitrate for a target file size")
    p.add_argument("--duration", required=True,
                   help="seconds, mm:ss, or hh:mm:ss")
    p.add_argument("--target-mb", type=float)
    p.add_argument("--target-mib", type=float)
    p.add_argument("--audio-kbps", type=float, default=128)
    p.add_argument("--margin-percent", type=float, default=2.0,
                   help="held back for container overhead (default 2)")
    p.set_defaults(func=cmd_bitrate)

    p = sub.add_parser("recommend",
                       help="starting-point bitrate by resolution and codec")
    p.add_argument("--resolution", required=True,
                   help="480p, 720p, 1080p, 1440p, or 2160p")
    p.add_argument("--fps", type=float, default=30)
    p.add_argument("--codec", default="h264", help="h264 or h265")
    p.add_argument("--duration", help="optional: also estimate file size")
    p.add_argument("--audio-kbps", type=float, default=128)
    p.set_defaults(func=cmd_recommend)

    args = parser.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
