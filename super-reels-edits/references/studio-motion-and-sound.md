# Studio motion, transitions and sound

Build an event map against the selected dialogue and picture at their delivery speed. Keep the caption, camera, B-roll, transparent graphics and sound cues independent. Use the motion and sound below for relevant beats. Choose the actual timestamps and framing from the new footage.

## Camera and cut handoffs

- Use a push, a small release and a settle through a longer shot. Give the bottle reveal and engraved detail a stronger push if the label stays readable. Use approximately 6–12% relative scale travel as a starting point. At the strongest frame, check the centered bottle, skin, hands and caption safe area. Keep continuous takes intact for named lines and leave a short product hold and fade after the last line when requested.
- Sample a half-cosine ease between important scale anchors. At short B-roll handoffs, match the visual direction, movement or gesture. Preserve the outgoing word and align the outgoing insert with its intended return shot. Check the actual frames around the end of any opacity fade for a one-frame return to the previous angle.
- Use the short Directional Blur handoff for selected hard cuts that still jump after matching the framing. At 25 fps the outgoing Amount is zero four frames before the edit, about 42% of the peak two frames before, and at the peak in the last frame. The incoming Amount starts at the peak, falls to 44% after one frame and clears after three. An Amount peak of 3.1–4.8 worked for the tested studio cuts. Use a clean cut where the movement already connects.
- Anchor closing motion to the main subject. Preserve the playback rate and approved ending when revising a single graphics layer.

[plan_studio_motion.py](../scripts/plan_studio_motion.py) generates clip-relative Motion Scale and Directional Blur Amount keyframes from lane-independent anchors. Set the camera center in Premiere to match the actual bottle. Verify the connector's time domain before placing keys on a trimmed or retimed source. The example scale values correspond to about 75% fitting a 1440×2560 source in a 1080×1920 sequence. Recalculate scale when the source dimensions or crop change.

```json
{
  "fps": 25,
  "clips": [
    {"name": "Product reveal", "frames": 96,
     "scale": [[0, 80], [0.46, 84], [0.66, 83], [0.87, 96], [1, 92]],
     "blur": {"head": 4.8}}
  ]
}
```

Run `python scripts/plan_studio_motion.py motion.json motion-keyframes.json`. Place the listed keys and verify their values and timing in the sequence, then review the rendered cut.

## Product animation and color

- Use a short controlled glint where the real bottle catches light. Keep it local to the engraving or edge, with roughly 0.4 seconds of travel and a soft decay.
- For a named comparison, show the real packshot with transparency and the correct concentration. A useful starting entrance is a 0.30-second eased offset and scale settle from approximately 78% to 100%, with a small overshoot and a 0.22-second exit. Match it to the spoken name. Leave the presenter's eyes, hands and primary product readable. Optional note or performance callouts sit in unused picture space.
- Keep the base grade and the studio accents separate. Balance white balance and exposure, then use hue and saturation keys with feathered masks to bring out red and magenta in existing set lighting. Shape black level and highlight roll-off per shot. Review skin and label detail at the strongest crop.

## Dry effects and mix

- Use a short impact for a strong opening or chapter accent. Add a small sweep into a motivated handoff. On the reveal, place the riser just before the gesture and glass or metal contact on the action. Place the cap click on visible movement, atomizer on the spray, and a light tick or shine on the note or label accent when it helps the beat.
- Keep the voice at the chosen pitch-preserving delivery speed. Mix each event against the actual word and action. Leave the lower effects lane for overlapping hits when needed. Keep a requested dry mix free of a music bed. For music-led edits, place effects where they add dimension around the track. Verify that important sounds remain clear on a phone speaker.

[render_studio_foley.py](../scripts/render_studio_foley.py) synthesizes the reusable dry effects as separate 48 kHz stereo WAVs and writes frame-aligned placement and gain metadata. It uses NumPy and SciPy. Available sounds are `impact`, `sweep`, `riser`, `glass`, `metal`, `shine`, `tick` and `spray`. Strength controls the baked effect amplitude. The suggested Premiere gain stays separate for mixing and is written to the cue map. The zero-based Premiere audio track indices start at 1, leaving A1 for dialogue.

```json
{
  "fps": 25,
  "events": [
    {"name": "Reveal rise", "kind": "riser", "start_seconds": 5.96, "strength": 0.73},
    {"name": "Bottle contact", "kind": "glass", "start_seconds": 6.32, "strength": 0.94, "gain_db": 3.6}
  ]
}
```

Run `python scripts/render_studio_foley.py effects.json effects-media`. Import and place the WAVs using `effects-media/sound-cues.json`. Lower or raise individual effects against dialogue. Check the opening, a layered hit, a point with only dialogue and the closing fade in the delivered export.
