"""Check a frame-based B-roll plan before placing inserts in the editor."""

import argparse
from fractions import Fraction
import json
from pathlib import Path


TRANSITIONS = {"cut", "match", "blend"}


def frame_span(value, label):
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{label} must be a two-frame range")
    start, end = value
    if type(start) is not int or type(end) is not int or not 0 <= start < end:
        raise ValueError(f"{label} needs integer frames with 0 <= start < end")
    return start, end


def required_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must contain text")
    return value


def check(plan):
    fps = Fraction(str(plan["fps"]))
    if fps <= 0:
        raise ValueError("Set a positive sequence frame rate")
    duration = plan["duration_frames"]
    if type(duration) is not int or duration < 1:
        raise ValueError("Set a positive duration_frames integer")
    protected = []
    for item in plan.get("protected", []):
        name = required_text(item["name"], "Protected span name")
        start, end = frame_span(item["timeline"], name)
        if end > duration:
            raise ValueError(f"{name} extends beyond the sequence")
        protected.append((start, end, name))
    inserts = []
    for insert in plan["cutaways"]:
        name = required_text(insert["name"], "Cutaway name")
        start, end = frame_span(insert["timeline"], name)
        if end > duration:
            raise ValueError(f"{name} extends beyond the sequence")
        cue = insert["cue_frame"]
        if type(cue) is not int or not start <= cue < end:
            raise ValueError(f"{name} needs a cue frame inside its visible range")
        for key in ("cue", "purpose", "return_to"):
            required_text(insert[key], f"{name} {key}")
        source = insert["source"]
        required_text(source["asset"], f"{name} source asset")
        first, last = frame_span(source["available"], f"{name} available source")
        in_frame, out_frame = frame_span(source["selection"], f"{name} source selection")
        if not first <= in_frame < out_frame <= last:
            raise ValueError(f"{name} selects frames outside its usable source")
        if out_frame - in_frame != end - start:
            raise ValueError(f"{name} needs source and timeline durations to match after conforming")
        entry, exit_ = insert["entry"], insert["exit"]
        if entry not in TRANSITIONS or exit_ not in TRANSITIONS:
            raise ValueError(f"{name} uses an unknown transition")
        if entry == "blend" and in_frame - first < 2:
            raise ValueError(f"{name} needs a two-frame source head handle for its blend")
        if exit_ == "blend" and last - out_frame < 2:
            raise ValueError(f"{name} needs a two-frame source tail handle for its blend")
        for a, b, label in protected:
            if start < b and a < end:
                raise ValueError(f"{name} interrupts protected A-roll: {label}")
        inserts.append((start, end, name))
    inserts.sort()
    for (_, end, previous), (start, _, following) in zip(inserts, inserts[1:]):
        if end > start:
            raise ValueError(f"B-roll insert ranges overlap: {previous} and {following}")
    return fps, inserts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        fps, inserts = check(plan)
    except (KeyError, TypeError, ValueError, ZeroDivisionError) as exc:
        parser.exit(1, f"Cutaway check failed: {exc}\n")
    for start, end, name in inserts:
        print(f"{float(start/fps):5.2f}–{float(end/fps):5.2f}s  {name}")
    print(f"Checked {len(inserts)} cutaways at {fps} fps")


if __name__ == "__main__":
    main()
