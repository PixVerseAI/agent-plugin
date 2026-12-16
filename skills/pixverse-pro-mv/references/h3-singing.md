# Singing on camera with MiniMax H3 Max

For visible lip sync, prefer MiniMax H3 Max (`minimax-h3-max`) at 1080p. Use standard H3 only when the user chooses it. The isolated vocal drives the performance during reference generation. Keep the film's own art direction.

## Cut one vocal window

Choose a moment where the intended voice is audible and the mouth can be seen. Get the isolated vocal from the exact master via [music analysis](./music-analysis.md) or matching user stem. Verify the stem shares the master's time origin. Keep leading silence, breaths and the original speed. Check for backing vocals that might drive the wrong mouth.

Set the window from the absolute start in the song and the supported generation duration. Include any handles for the edit. Convert both boundaries independently to samples at 44,100 Hz with `round(ms * 44100 / 1000)`. This example cuts a seven-second take starting at 40 seconds.

```bash
ffmpeg -nostdin -v error -i vocals.wav -map 0:a:0 -vn \
  -af 'aresample=44100,atrim=start_sample=1764000:end_sample=2072700,asetpts=PTS-STARTPTS' \
  -ac 1 -ar 44100 -c:a pcm_s16le vocal-40-47.wav
ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate,channels,time_base,duration_ts \
  -of default=nw=1 vocal-40-47.wav
```

Expect 308,700 samples for this example. Check the actual count against end minus start. If the vocal is missing, short or offset, resolve the source or move the generation window while preserving the edit. Never submit a compromised take as synchronized singing.

## Direct the take

Use the existing video creation workflow in reference mode. Pass the selected model explicitly and verify its duration, resolution, audio input and reference slots on the active surface. Standard H3 has different resolutions. Keep audio output switches unset.

A useful arrangement is the performer's identity in `@image1`, an optional location in `@image2` and only the isolated slice in `@audio1`. Match the actual order of the supplied references. On desktop use the existing `create reference` queue with `--images` and `--audios`. In the cloud, register the cut WAV as an ordinary audio upload via `sandbox_upload` without a special purpose. Follow `import_status` to readiness. For `create_video` with `mode=reference`, supply the ordered `images` and a single reference in `audios` with `type=upload` and `id` set to the cut’s exact `asset_id` string. Follow the live reference schema.

Describe expression, blocking, camera and light freely. Identify who sings. Keep sung words, phonetic spellings, translations and dialogue tags out of the prompt. Adapt this direction to the shot.

> Preserve the face, hair and wardrobe from @image1. Let the expression change with the performance. Use the space and materials from @image2, reframed for this shot. Only the lead singer follows the isolated vocal in @audio1, syllable by syllable, including breaths, pauses and held notes. Rest during silence. Leave cut-off phrases unfinished. Continue at the same audio position across any change of view. No additional music or score.

## Cut back to the song

Check a visible onset, a pause or held note and the end against the original recording. Keep usable singing at normal speed. Trim confirmed excess handles and preserve the matching source offset. Discard take audio for the final mix and lay the original recording continuously under the picture. An exact input window alone cannot verify lip sync.
