# Adobe production and delivery

## Target and protect the edit

Discover relevant Premiere and After Effects tools. Verify the live host, project path, active sequence, track layout and whether footage is online. Listing MCP tools is not proof of a live connection. Use the expected project identity where the tool exposes it. Work in a versioned copy and preserve the approved baseline.

Keep camera, grade, B-roll, graphics, dialogue and effects independently editable where practical. Retain the media map, cue text and relevant asset provenance. Import before placement. Re-read clip and track identities after replacements. Serialize edits to the same sequence. On a timeout or host change, inspect timeline and recovery status before repeating a mutation. Verify start, end, source In, gaps, track membership and accidental audio placement.

## Timing, zoom and composites

Premiere may expose different timeline, source and clip-relative time domains, particularly for speed-changed footage. Use the supported domain. Where keys cannot be set on native retimed material, use a verified picture-only intermediate from that source range or finish the shot in After Effects. Keep the selected audio, effective speed and intended color. Compare frame edges and lip sync after the change.

Build smooth Motion Scale curves with temporal easing or sampled eased values. Keep steps frame-aligned and avoid exposing edges at minimum scale. Render After Effects transparency in a supported alpha format such as ProRes 4444, re-import the result and verify it in context. Check the last outgoing frames after compositing as well as the standalone alpha. A file can probe successfully after memory or disk errors and still contain black frames or a flat alpha tail. Inspect logs and decoded frames. Render individual compositions when needed, and replace only the affected media.

Use native Adobe operations when a chosen connector does not expose the needed operation. The Dakkshin bridge runs supported After Effects commands and may depend on an active panel. Verify results in the real project and render. Diagnose ACL, permission, disk and host errors against the current setup. Keep storage paths explicit and scope any setting changes to the authorized task.

## Verify the export

Use a fresh output path. Confirm actual frame dimensions, frame rate, duration, audio and decode success. Review the exported edit, especially the opening, reported seams, strongest reframing, captions, music status and ending. For picture-only revisions, compare decoded audio or the actual used stems with the approved baseline if available.

The helper uses Python 3 and FFmpeg/FFprobe on PATH. It works with arbitrary input paths. Example for a portrait reel and its cut review.

    python scripts/verify_reel.py "export.mp4" --size 1080x1920 --fps 25 --duration 46.2 --audio required --fade-to-black --cut 3.76 --sample 7.08 --sample 44.6 --frames-dir "review-frames"

The script reports technical stream conformance and exports requested review images. Review those images and play the export to judge the cut, timing and sound. An editor save and encoder completion are separate checks.

## Build a before-and-after version

Build the comparison from the rendered final master. Use the original camera take ranges for the Before panel, mapped to the actual delivery speed. Keep its source framing and color, with the necessary panel sizing. Match speech and gestures at a few anchors across the edit, and keep the After panel's intentional B-roll, reframing and final hold.

Use a side-by-side layout with simple English labels when requested. The timeline artwork can use a distinct dark editing-interface style with a moving playhead, clip boundaries, thumbnails and waveforms from the real Premiere sequence. Update it from the current track map after revisions, keeping the layout legible at phone size.

For the final comparison, use one sound mix from the standalone master to avoid doubled voices. If the layout was exported with re-encoded audio, remux the standalone audio directly when codecs permit. Verify the finished comparison and standalone have matching duration and audio, then inspect an opening, the named product insert and the closing hold in the two panels.

## Retire source media

Keep a verified independent MP4 outside the old camera and scratch folders. The skill's example frames are optional and self-contained. Its procedure does not depend on the old names, paths, accounts or media.

If the old edit must remain editable, collect and check only the needed dependencies. That can include linked media on another drive, After Effects sources, audio stems, generated inserts, caption art or cue text and fonts where permitted. Confirm the archived project opens with its media online and produces a short test export. Keeping a project file alone does not preserve its linked media.

When only the playable final and reusable workflow matter, retain the standalone master and skill. The user's plan to delete source footage is not authorization to delete it on their behalf.
