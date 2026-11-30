# Dynamic editing and B-roll

## Build rhythm from the scene

1. Mark the hook, a reveal or decision, the most useful demonstration and the ending. Place changes around words, hand motion, changes of direction or purposeful sound.
2. Alternate short emphasis beats and longer readable holds. Brisk pacing comes from removing redundancy, choosing a new angle, changing shot scale or opening the next scene early with sound. Keep recorded speech at its chosen playback rate.
3. Give each moment one primary emphasis, such as a closer angle, a motivated camera move, a short cutaway, a caption accent or a small sound. Use compatible accents together when they reinforce the same action. Rest the frame at a product reveal, a key number or a complex step.
4. Map uninterrupted passages before adding cutaways. If the shot must stay whole, use a restrained camera move or a detail overlay that keeps the original take and spoken words intact.

## Design a cutaway

Write each cutaway against an exact phrase or visible action. Capture the timeline range, intended visual and reason it helps, candidate source, entry and exit, planned return shot and sound. For an instructional beat, prioritize a shot where the relevant action and result can both be read. For a visual metaphor, preserve the distinction between an illustrative shot and proof of a claim. Use a sound bridge or match on action when it helps retain continuity.

| Edit | Good insert | Timing and return |
| --- | --- | --- |
| Product review | Real detail shot or verified packshot of the exact model | Show the feature as named and return to the presenter on the verdict |
| Food or process | Actual action such as a pour, crust break or plate landing | Cut into the movement, align natural sound, then return once the result reads |
| Tutorial | A crop of the actual action and resulting screen or workspace | Enter just before the step and hold until the result registers |
| Interview or travel | Place, person or action that clarifies the spoken point | Carry the voice or ambience across the cut and return on a complete breath or scene beat |

Prefer supplied footage and appropriately reusable assets. If a source is unavailable, use relevant generated B-roll with the user's authorized service, such as Flow or an available Claude-connected generation tool. Inspect the resulting clip, choose usable frames with heads and tails, and retain asset provenance. For a real product or procedure, use verified footage to represent factual details.

## Check and execute the plan

Use the [restaurant example](../examples/food-cutaways.json) or [tutorial example](../examples/tutorial-cutaways.json) as a starting point. Run the standard-library validator before placing timed inserts.

```sh
python scripts/check_cutaway_plan.py examples/food-cutaways.json
```

All ranges in the plan are integer frames and end-exclusive. Use the sequence frame rate for timeline and conformed source frames. `timeline` is the visible B-roll region. `cue_frame` is the triggering speech or action inside the region. `source.available` is the verified usable span, and `source.selection` is the chosen visible material. A `blend` entry needs at least two extra source frames before the selection, and a `blend` exit needs them after it. Lead and tail handles should also be available on the neighboring timeline shots. A protected span stays as uninterrupted A-roll.

The validator checks planning and frame allocation. Before delivery, inspect the real source and renders. In Premiere, lay inserts above the camera track, keep the dialogue underneath, and use After Effects for tracked or alpha composites when needed. Check a frame before the cut, the first frame of the insert, the first frame of the return and the mix at normal speed. Remove stray flashes, clipped words, double exposure and unnecessary transitions.
