#!/usr/bin/env python3
"""Check the delivery contract of a rendered video and extract review frames."""

import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import subprocess
import sys


def checked(*command):
    result = subprocess.run(
        [str(part) for part in command], capture_output=True, check=False
    )
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise ValueError(detail or f"{command[0]} returned {result.returncode}")
    return result


def positive(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError("expected a positive finite number")
    return number


def timestamp(value):
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise argparse.ArgumentTypeError("expected a nonnegative finite timestamp")
    return number


def rate_arg(value):
    try:
        result = Fraction(value)
        if result > 0:
            return result
    except (ValueError, ZeroDivisionError):
        pass
    raise argparse.ArgumentTypeError("expected a positive frame rate, e.g. 25 or 30000/1001")


def frame_size(value):
    match = re.fullmatch(r"([1-9]\d*)[xX]([1-9]\d*)", value)
    if not match:
        raise argparse.ArgumentTypeError("expected WIDTHxHEIGHT")
    return tuple(map(int, match.groups()))


def stream_rate(stream):
    for key in ("avg_frame_rate", "r_frame_rate"):
        try:
            rate = Fraction(stream.get(key, "0"))
        except (ValueError, ZeroDivisionError):
            continue
        if rate > 0:
            return rate
    raise ValueError("Could not establish a frame rate")


def stream_duration(stream, container):
    for value in (stream.get("duration"), container.get("duration")):
        if value in (None, "N/A"):
            continue
        seconds = float(value)
        if seconds > 0 and math.isfinite(seconds):
            return seconds
    raise ValueError("Could not establish the video duration")


def display_size(stream):
    width, height = stream["width"], stream["height"]
    for side_data in stream.get("side_data_list", []):
        if abs(int(side_data.get("rotation", 0))) % 180 == 90:
            return height, width
    return width, height


def audio_peak(video):
    result = checked(
        "ffmpeg", "-nostdin", "-hide_banner", "-v", "info", "-i", video,
        "-map", "0:a:0", "-af", "volumedetect", "-vn", "-f", "null", "-"
    )
    log = result.stderr.decode("utf-8", errors="replace")
    peaks = re.findall(r"max_volume:\s*(-inf|[+-]?[\d.]+)\s+dB", log)
    if not peaks:
        raise ValueError("Could not measure the first decoded audio stream")
    return float(peaks[-1])


def final_luma(video, stream_map, duration, frame_duration):
    # Decode several tail frames, then measure the final displayed frame.
    width, height = 32, 32
    buffer = checked(
        "ffmpeg", "-nostdin", "-v", "error", "-ss",
        f"{max(0, duration - max(.5, 4 * frame_duration)):.8f}",
        "-i", video, "-map", stream_map, "-vf", f"scale={width}:{height},format=gray",
        "-an", "-pix_fmt", "gray", "-f", "rawvideo", "-"
    ).stdout
    length = width * height
    if len(buffer) < length or len(buffer) % length:
        raise ValueError("Could not decode the final frame")
    return sum(buffer[-length:]) / length


def review_samples(args, stream_map, duration, frame_duration):
    latest = max(0, duration - frame_duration)
    samples = [(f"sample-{i}", t) for i, t in enumerate(args.sample, 1)]
    for i, cut in enumerate(args.cut, 1):
        # One near and one wider sample on either side of the edit.
        for offset in (-3, -1, 0, 1, 3):
            time = min(latest, max(0, cut + offset * frame_duration))
            samples.append((f"cut-{i}-{offset:+d}f", time))
    output = []
    if args.frames_dir and samples:
        args.frames_dir.mkdir(parents=True, exist_ok=True)
    for label, time in samples:
        entry = {"label": label, "seconds": round(time, 5)}
        if args.frames_dir:
            file = args.frames_dir / f"{label}-{time:.3f}s.png"
            checked(
                "ffmpeg", "-nostdin", "-v", "error", "-n", "-ss", f"{time:.8f}",
                "-i", args.video, "-map", stream_map, "-vf",
                "scale=640:640:force_original_aspect_ratio=decrease",
                "-frames:v", "1", "-update", "1", file
            )
            if not file.is_file() or not file.stat().st_size:
                raise ValueError(f"No frame was decoded at {time:.5f}s")
            entry["file"] = str(file)
        output.append(entry)
    return output


def verify(args):
    if not args.video.is_file():
        raise ValueError(f"Video does not exist: {args.video}")
    probe = json.loads(checked(
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", args.video
    ).stdout)
    video = next((s for s in probe["streams"] if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    if video is None:
        raise ValueError("No video stream found")
    audio = [s for s in probe["streams"] if s["codec_type"] == "audio"]
    stream_map = f"0:{video['index']}"
    size = display_size(video)
    rate = stream_rate(video)
    frame_duration = float(1 / rate)
    duration = stream_duration(video, probe.get("format", {}))
    if args.size and size != args.size:
        raise ValueError(f"Display size {size} differs from expected {args.size}")
    if args.fps and abs(float(rate - args.fps)) > .001:
        raise ValueError(f"Frame rate {rate} differs from expected {args.fps}")
    if args.duration and abs(duration - args.duration) > frame_duration + .002:
        raise ValueError(f"Duration {duration:.4f}s differs from expected {args.duration}s")
    if args.audio == "required" and not audio:
        raise ValueError("Required audio stream is missing")
    if args.audio == "absent" and audio:
        raise ValueError("Audio stream exists, but absent audio was requested")
    if any(time >= duration for time in args.sample + args.cut):
        raise ValueError("A requested sample or cut is beyond the end of the video")

    checked(
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", args.video,
        "-map", stream_map, "-map", "0:a?", "-f", "null", "-"
    )
    report = {
        "decoded": True,
        "video": str(args.video),
        "dimensions": size,
        "fps": str(rate),
        "duration_seconds": duration,
        "codec": video.get("codec_name"),
        "audio_streams": len(audio),
    }
    if args.audio == "required":
        peak = audio_peak(args.video)
        if peak < -60:
            raise ValueError(f"Required audio has insufficient decoded signal ({peak:.1f} dBFS)")
        report["first_audio_peak_dbfs"] = peak
    if args.fade_to_black:
        luma = final_luma(args.video, stream_map, duration, frame_duration)
        if luma > 2:
            raise ValueError(f"The decoded final frame is not black (mean luma {luma:.2f})")
        report["final_frame_mean_luma"] = round(luma, 3)
    report["review_samples"] = review_samples(args, stream_map, duration, frame_duration)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--size", type=frame_size)
    parser.add_argument("--fps", type=rate_arg)
    parser.add_argument("--duration", type=positive)
    parser.add_argument("--audio", choices=("optional", "required", "absent"), default="optional")
    parser.add_argument("--fade-to-black", action="store_true", help="check the final decoded frame")
    parser.add_argument("--sample", action="append", type=timestamp, default=[])
    parser.add_argument("--cut", action="append", type=timestamp, default=[])
    parser.add_argument("--frames-dir", type=Path, help="write review stills without overwriting")
    args = parser.parse_args()
    try:
        print(json.dumps(verify(args), ensure_ascii=False, indent=2, allow_nan=False))
    except (KeyError, OSError, ValueError) as error:
        print(f"Verification failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
