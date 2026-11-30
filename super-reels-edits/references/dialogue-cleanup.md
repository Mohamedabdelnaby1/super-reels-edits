# Clean and sync dialogue

## Prepare the speech stem

Identify the intended speaker and select the cleanest complete takes. Label camera audio, lavalier or boom, interviewer, prompting and useful ambience. Preserve original media and sync from the waveform or an explicit clap. Where the mic carries prompting or another speaker, pick the correct take or edit between intact words. Denoising alone cannot choose the intended line.

For a video with dialogue, clean the selected voice before detailed cutting, caption timing, music or sound effects. When the user requests Auphonic and authorizes upload, send only the chosen unsped dialogue WAV through [Auphonic](https://auphonic.com/landing). Use separate tracks if isolation or a mix requires them. Keep ambience and music editable.

```sh
ffmpeg -n -i source.mp4 -map 0:a:0 -vn -ar 48000 -c:a pcm_s24le dialogue-source.wav
```

Choose the appropriate audio stream in place of `0:a:0`. Keep the original channel layout unless the selected mic needs a channel split.

## Choose the processing

| What you hear | Starting approach | Check on playback |
| --- | --- | --- |
| Steady fan or hum | Start with the Static Denoiser and a low-frequency filter if needed | Vowels retain body and silence retains natural room tone |
| Irregular background noise | Try the Dynamic Denoiser with moderate reduction | Consonants, breaths and sentence endings survive |
| Heavy music under a voice-only stem | Audition Speech Isolation on a short excerpt | Musical bleed drops and the voice still sounds natural |
| Uneven speech level | Use a gentle Adaptive Leveler and check pauses | Quiet words improve without raising background noise |

For existing picture sync, leave automatic silence, filler and other time-changing cuts off. Export a WAV, import it beneath the camera guide and compare at similar playback levels. Check three anchors across the recording and listen for clipped syllables, pumping, competing voices and metallic artifacts. Reduce the processing or choose a cleaner take when you hear them. More detail is available in [Auphonic’s algorithm guide](https://auphonic.com/help/algorithms/singletrack.html).

For a local-only project, use clip repair and conservative noise reduction, EQ or de-essing in Premiere or Audition. Set the chosen settings after listening to a representative excerpt. For clean recordings, a light level pass may be enough. Preserve intentional ambience in cutaways and effects.

## Set delivery speed

**Default to 1.00×. Acceleration is opt-in.** If the user specifies 1.15× or another rate, align the cleaned WAV first, apply the rate once to locked picture and dialogue with speech pitch preserved, then build cut points, word cues and sound effects against the retimed timeline. Give B-roll its own timing. Keep dialogue at its intended pace if the user only asks for faster editing rhythm.
