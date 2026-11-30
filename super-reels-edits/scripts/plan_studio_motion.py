"""Plan clip-relative Premiere Motion Scale and Directional Blur keyframes."""

import argparse
import json
import math
from pathlib import Path


def scale_curve(frames, anchors):
    if frames < 2 or len(anchors) < 2 or anchors[0][0] != 0 or anchors[-1][0] != 1:
        raise ValueError("Supply a clip of at least two frames and anchors from 0 through 1")
    if any(not 0 <= phase <= 1 or not math.isfinite(scale) or scale <= 0 for phase, scale in anchors):
        raise ValueError("Anchor phases must be between 0 and 1 and scales must be positive")
    points = [(round(phase * (frames - 1)), scale) for phase, scale in anchors]
    keys = {}
    for (start, first), (end, last) in zip(points, points[1:]):
        if start >= end:
            raise ValueError("Motion anchors need distinct frames in increasing order")
        for frame in {round(start + (end - start) * step / 5) for step in range(6)}:
            progress = (frame - start) / (end - start)
            eased = (1 - math.cos(math.pi * progress)) / 2
            keys[frame] = round(first + (last - first) * eased, 4)
    return sorted(keys.items())


def directional_blur(frames, fps, edge, peak):
    if edge == "head":
        keys = [(0, peak), (round(.04 * fps), peak * .44), (round(.12 * fps), 0)]
    elif edge == "tail":
        keys = [(frames - round(.16 * fps), 0), (frames - round(.08 * fps), peak * .42),
                (frames - max(1, round(.04 * fps)), peak)]
    else:
        raise ValueError("Blur edge must be head or tail")
    result = {}
    for frame, value in keys:
        if not 0 <= frame < frames:
            raise ValueError("Clip is too short for this blur handoff")
        result[frame] = round(value, 4)
    return sorted(result.items())


def keyframes(pairs, fps):
    return [{"frame": frame, "time_seconds": frame / fps, "value": value} for frame, value in pairs]


def make_plan(config):
    fps = config["fps"]
    if not math.isfinite(fps) or fps <= 0:
        raise ValueError("Frame rate must be positive")
    output = []
    for item in config["clips"]:
        frames = item["frames"]
        entry = {"name": item["name"], "frames": frames,
                 "scale": keyframes(scale_curve(frames, item["scale"]), fps)}
        blur = {}
        for edge, peak in item.get("blur", {}).items():
            if not math.isfinite(peak) or peak <= 0:
                raise ValueError("Blur strength must be positive")
            blur[edge] = directional_blur(frames, fps, edge, peak)
        if len(blur) == 2 and blur["head"][-1][0] >= blur["tail"][0][0]:
            raise ValueError(f"Blur handoffs overlap in {item['name']}")
        entry["directional_blur_amount"] = keyframes(
            sorted(point for points in blur.values() for point in points), fps
        )
        output.append(entry)
    return {"fps": fps, "time_domain": "clip-relative", "clips": output}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cues", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    config = json.loads(args.cues.read_text(encoding="utf-8-sig"))
    plan = make_plan(config)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Planned motion for {len(plan['clips'])} clips at {plan['fps']} fps")


if __name__ == "__main__":
    main()
