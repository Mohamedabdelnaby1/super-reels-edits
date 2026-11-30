"""Generate short dry stereo effects and a frame-aligned Premiere cue list."""

import argparse
import json
import math
from pathlib import Path
import re
import wave

import numpy as np
from scipy import signal


SAMPLE_RATE = 48000
LENGTHS = {"impact": .37, "sweep": .29, "riser": .22, "glass": .36,
           "metal": .24, "shine": .31, "tick": .18, "spray": .30}


def foley(kind, peak, offset):
    rng = np.random.default_rng(218794 + offset)
    length = LENGTHS[kind]
    t = np.arange(round(length * SAMPLE_RATE)) / SAMPLE_RATE

    def noise(low, high):
        band = signal.butter(2, (low, high), "bandpass", fs=SAMPLE_RATE, output="sos")
        return signal.sosfilt(band, rng.normal(size=t.size))

    def ring(frequency, decay):
        return np.sin(2 * np.pi * frequency * t) * np.exp(-decay * t)

    if kind in ("sweep", "riser"):
        end = 82 if kind == "sweep" else 485
        slide = signal.chirp(t, f0=185, t1=length, f1=end, method="quadratic")
        y = (noise(220, 2200) + .43 * noise(800, 6000) + slide * .48) * np.sin(np.pi * t / length) ** 1.9
    elif kind == "impact":
        y = signal.chirp(t, 128, length, 41, "logarithmic") * np.exp(-16 * t)
        y += .33 * ring(58, 10) + .27 * noise(400, 3800) * np.exp(-36 * t)
    elif kind == "glass":
        y = .47 * ring(418, 20) + .58 * ring(977, 19) + .42 * ring(1563, 31) + .14 * ring(2653, 39)
        y += noise(700, 4400) * np.exp(-48 * t) * .63
    elif kind == "metal":
        y = .55 * ring(286, 37) + .56 * ring(814, 32) + .27 * ring(2171, 46)
        y += noise(680, 8600) * np.exp(-68 * t) * 1.1
    elif kind == "shine":
        y = .54 * ring(890, 16) + .56 * ring(1679, 19) + .23 * ring(2637, 26)
        y += .22 * noise(2500, 6600) * np.sin(np.pi * t / length) ** 2
    elif kind == "tick":
        y = .62 * ring(1120, 39) + .36 * ring(1544, 36) + .19 * ring(3200, 73)
    else:
        y = (noise(2400, 9500) + .40 * noise(560, 2300)) * t / .052 * np.exp(-t / .052)
    y *= np.minimum(1, t / .003) * np.minimum(1, (length - t) / .033)
    y *= peak / np.max(abs(y))
    side = .03 if offset % 2 else -.03
    return np.column_stack((y * (.96 + side), y * (.96 - side)))


def write_cues(config, folder):
    fps = config["fps"]
    if not math.isfinite(fps) or fps <= 0:
        raise ValueError("Frame rate must be positive")
    events = sorted(config["events"], key=lambda e: e["start_seconds"])
    timings = []
    track_ends = []
    folder.mkdir(parents=True, exist_ok=True)
    for index, event in enumerate(events):
        start = event["start_seconds"]
        strength = event.get("strength", .8)
        gain = event.get("gain_db", .7)
        if not math.isfinite(start) or start < 0 or not 0 < strength <= 1 or not math.isfinite(gain):
            raise ValueError(f"Invalid time, strength or gain at effect {index + 1}")
        kind = event["kind"]
        if kind not in LENGTHS:
            raise ValueError(f"Unknown effect {kind!r}. Choose from {', '.join(LENGTHS)}")
        clip = foley(kind, strength * .238, index)
        first = round(start * fps)
        count = math.ceil(len(clip) * fps / SAMPLE_RATE)
        end = first + count
        samples = round(end * SAMPLE_RATE / fps) - round(first * SAMPLE_RATE / fps)
        voice = np.pad(clip, ((0, samples - len(clip)), (0, 0)))
        clean = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "-", event["name"]).strip(" .") or kind
        path = folder / f"{index + 1:02d} - {clean}.wav"
        with wave.open(str(path), "wb") as wav:
            wav.setparams((2, 2, SAMPLE_RATE, len(voice), "NONE", "not compressed"))
            wav.writeframes(np.round(voice * 32767).astype("<i2").tobytes())
        lane = next((i for i, finish in enumerate(track_ends) if finish <= first), len(track_ends))
        if lane == len(track_ends):
            track_ends.append(end)
        else:
            track_ends[lane] = end
        timings.append({"name": event["name"], "file": path.name, "start_frame": first,
                        "start_seconds": first / fps, "frames": count, "gain_db": gain,
                        "premiere_audio_track_index": lane + 1})
    result = {"fps": fps, "sample_rate": SAMPLE_RATE, "clips": timings}
    (folder / "sound-cues.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return timings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cues", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    config = json.loads(args.cues.read_text(encoding="utf-8-sig"))
    clips = write_cues(config, args.output)
    print(f"Rendered {len(clips)} effects at {SAMPLE_RATE} Hz")


if __name__ == "__main__":
    main()
