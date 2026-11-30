# Progressive Arabic and English captions

## Time the words

Use the final clean dialogue at its delivery speed. Map word onsets onto the existing edit before building titles. If alignment comes from the unretimed take, convert source times to clip-relative output frames and review the result against the rendered voice. Check brand pronunciation, colloquial forms, product notes and numerical claims manually.

Break the speech into naturally readable groups of one to three Arabic words. Keep a multiword name legible by using adjacent groups that follow its pronunciation. Translate each group briefly, using its neighbors for context. Display a word when it is spoken, then bring in the next word within that group. Leave enough frames for the last word to settle. If a rapid phrase leaves too few frames, merge related words into one short group or adjust its boundaries to a natural speech beat. The primary review point is what appears at the moment a phrase starts.

## Direct the movement

- Start with the compact Studio type sizes at 1080×1920. Use Noto Kufi Arabic at 74 px for regular groups or 84 px for an emphasis group. The key Arabic word may be 4 px larger. Use Geist at 29 px or 32 px respectively for the lightly contrasting English line. The bundled renderer uses these sizes by default. Preserve right-to-left shaping and connected wordforms. Keep the pair away from the face, product and vertical-platform controls.
- Move the whole group on the speech beat. Use a few related entrances, such as an eased lift, lateral slide, short drop or firmer scale accent for a product or verdict. Give each arrival a quick settle and a brief, clean exit. Add restrained per-word motion as its syllables land.
- Use localized gold or the approved accent within the important word. Let its color and scale change briefly with the word onset. The surrounding Arabic stays readable and the English stays subordinate. Keep the type free of panels, underlines and persistent decorations for the Studio profile.
- At 25 fps the group entrance typically settles within seven frames. The emphasized word changes color over roughly three frames and releases its scale accent over roughly seven. The short group exit takes up to four frames. Keep the word onsets and curves when the only request is a font-size revision.
- Give a bottle reveal, note or verdict its own punctuation. Judge the strongest push and the longest group at phone size. Move the caption baseline by shot when necessary to clear the product. Course-correct the crop or safe area before shrinking all text.

## Render from reviewed cues

[render_kinetic_captions.py](../scripts/render_kinetic_captions.py) takes an editable UTF-8 cue JSON and renders frame-accurate, independently replaceable RGBA MOV clips. It uses FFmpeg on PATH, Python, Pillow, freetype-py and uharfbuzz. Use the bundled fonts or pass explicit font paths. Use it when the available native title workflow cannot reproduce the desired Arabic shaping or per-word animation. Import and place the rendered clips on a dedicated video track in Premiere. Keep the cue file with the project.

```json
{
  "fps": 25,
  "clips": [
    {
      "name": "01 - Amber Wood.mov",
      "frames": 55,
      "groups": [
        {
          "start": 9,
          "end": 28,
          "words": [["الخشب", 9], ["العنبري", 16]],
          "en": "amber wood",
          "accent": 1,
          "motion": "hit",
          "baseline": 1488
        }
      ]
    }
  ]
}
```

Group frames are clip-relative and end-exclusive. The accent is a zero-based word index or null. The available motion options are `rise`, `slide`, `drop` and `hit`. The baseline is a pixel position in the 1080×1920 design coordinate system. Add a top-level `"size": [1920, 1080]` or another width and height to render for a different sequence. The renderer preserves glyph proportions and maps the group to the relative vertical position of the output. Review its safe area at the actual delivery size.

Validate first with `--validate-only`, then run `python scripts/render_kinetic_captions.py cues.json output-folder`.

Review at least three frames within a few groups to see the arrival and next spoken word. Review the fastest phrase, the product-name reveal, a close-up and the ending. Confirm the exports show progressive text, keep the bottle clear, and preserve the prior sound mix on a caption-only revision.
