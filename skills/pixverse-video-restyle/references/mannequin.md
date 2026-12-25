# Video to Mannequin

Use this workflow after the [Restyle source choice](../SKILL.md). A single
wardrobe edit, recolor, grade or style change goes directly to the original.
Use the plate for an explicit neutral performance request or an agreed batch.
It edits a video using image references. It produces rendered footage without a
3D rig, pose tracks or an alpha channel. Motion and identity matching are
generative and need visual review. A green background alone does not anonymize
a performance, especially when source sound is retained.

Choose only the requested stage. For an existing plate, go straight to casting.
For direct replacement on original footage, use footage mode. A plate followed
by casting is two paid passes. Explain the task count and obtain authorization
for the requested scope before spending.

## One plate for multiple looks

1. Check the project for an accepted `mannequin.mp4` or supplied plate matching
   the source cut, crop, timing, lead and contact props. Reuse it without another
   plate generation. If absent and authorized, prepare the plate once, finish
   its shots and review the assembled video before making variants.
2. Save its workspace asset ID or stable project path, source intervals, shot timings on the assembled
   timeline, cast mapping, audio choice and task IDs with the project decisions.
   Check those decisions again on later requests. A changed outfit, set or style
   alone does not require rebuilding the plate.
3. For each look start from that same reviewed video. For cast changes use
   one plan per version with times relative to the assembled plate. For a full
   style treatment use the reference edit in [Restyle Routes](./routes.md)
   with the plate as the motion source and the requested look as the target.
   Specify what replaces the mannequins and green. Use separate variant project
   slugs and output folders. Repeat only the changed renders and report the
   shared pass once. Never submit the plate queue again for a new style.

For visual de-identification, explain what remains recognizable, including
movement, props and voice. Use `--no-audio` unless the user specifically wants
source sound. Inspect for residual faces, text and scene details before sharing.
Keep source comparisons private because they contain the original footage.
Deliver only the reviewed neutral video unless the user requests the originals
or comparisons. Never promise irreversible anonymization.

## Cloud processing

When desktop execution is structurally unavailable, use
[cloud media processing](../../../skills-shared/cloud-sandbox.md) for file work
and [Create Video](../../pixverse-create-video/SKILL.md) for generation.
Follow the same creative decisions, cast plan and acceptance checks below.
Skip all desktop commands. Do not install the plugin in the sandbox.

### Inputs and scope

- Before spending, verify the workspace, reference mode with video plus ordered
  images, the input transfer, authorized video downloads, session budget and
  output registration. Require FFprobe, FFmpeg with H.264, crop, scale, fps,
  tpad, concat, stack and tile filters, and AAC when keeping sound. Verify
  commands in the authorized session before submitting dependent generation.
- Import the accessible bundled files `../assets/mannequin-red.png` then
  `../assets/mannequin-white.png` once via `import_asset` as images. Wait for
  `import_status`. Bind their registered IDs directly to generation. No sandbox
  copy of either image is required. If the host cannot expose those bytes,
  use verified matching workspace assets or request accessible references
  before spending. Never silently create substitute images.
- For casting, skip both mannequin PNGs. Import only the required character
  sheets and scenes. Read the actual source and identify the lead and contacts.
  Keep ordered source intervals, frame rate, output dimensions, shot IDs,
  prompt, image roles, registered IDs and sound choice outside the temporary
  session. For an existing reviewed plate, skip plate generation entirely.

### Prepare only what changes

Use a compatible full source directly when no cut, padding, resizing or audio
removal is required. Otherwise fetch just the source into the session as
`source.mp4`. Work in a fresh directory under the sandbox user's home. Probe duration,
rotation, frame rate and sound. Review cut candidates and source frames.
Use the following shell example with measured numeric values, safe filenames
and the selected model's limits. Repeat per selected interval in one command.
Keep short exact shots separate and pad only to meet the minimum. For automatic
cuts group very short shots and split long takes at valid cuts.

```bash
set -eu
ffprobe -v error -show_streams -show_format -of json source.mp4
ffmpeg -nostdin -hide_banner -i source.mp4 -an -vf "scale=320:-2,select='gt(scene,0.2)',showinfo" -f null -
ffmpeg -nostdin -v error -ss "$start" -t "$length" -i source.mp4 -an \
  -vf "scale=${width}:${height},setsar=1,fps=$rate,tpad=stop_mode=clone:stop=$pad" \
  -c:v libx264 -crf 16 -pix_fmt yuv420p "$shot.mp4"
ffprobe -v error -show_entries stream=width,height,duration,avg_frame_rate -of json "$shot.mp4"
```

Set width and height to even dimensions preserving the displayed aspect and
meeting the input limits. Use source rate and the number of missing frames
for pad, zero if long enough. Verify each encoded duration, file size and
reference limits. Register each prepared shot with `sandbox_upload` action
`deliver` as video and wait for readiness. Retain the unpadded frame counts
and completed IDs. Close the session before a long generation wait.

### Generate through the connected service

Fill `./mannequin-prompts.json` in context. For a plate use `prompt` with
`{KEEP}` and `{LEAD_RULE}` describing the single red lead or white figures only.
For casting choose `cast-prompt`, `cast-scene-prompt` or `cast-footage-prompt`.
Resolve `{CAST}` to ordered @image numbers plus looks, `{SCENE}` to the final
image number and `{SETTING}` to the requested view. Check for unresolved fields.
Apply the selected model's prompt guidance. In the live `create_video` schema
use `mode=reference`, one source in `videos` and ordered `images`. Registered
references use `{"type":"upload","id":"<asset_id>"}`. Use the matching typed
task ID for supported generated assets. Use `duration_auto` and automatic
framing only when advertised. Preserve client request IDs and recover each
pending shot on its original connection. Do not reissue a paid task to poll.

### Finish and reuse

Fetch completed shots and the original source through authorized transfers.
If needed, preflight a fresh session. Align each shot to its original frame
count and rate. Compare measured duration against the padded input and flag
drift over 0.3 seconds. Use the same ordered intervals for sound and the
original comparison. This example handles one interval with sound. Use
measured final dimensions and `vstack` for landscape or `hstack` for portrait.
For silence or de-identification omit the audio map and codec and use `-an`.

```bash
set -eu
ffmpeg -nostdin -v error -ss "$start" -t "$length" -i source.mp4 -i result.mp4 \
  -filter_complex "[1:v]setpts=PTS-STARTPTS,fps=$rate,scale=${width}:${height}:force_original_aspect_ratio=increase,crop=${width}:${height},setsar=1,tpad=stop_mode=clone:stop=$frames,trim=end_frame=$frames[v]" \
  -map '[v]' -map '0:a:0?' -c:a aac -c:v libx264 -crf 16 -pix_fmt yuv420p final.mp4
ffmpeg -nostdin -v error -ss "$start" -t "$length" -i source.mp4 -i final.mp4 \
  -filter_complex "[0:v]setpts=PTS-STARTPTS,fps=$rate,scale=${width}:${height},setsar=1[src];[src][1:v]${stack}=shortest=1[out]" \
  -map '[out]' -map '1:a:0?' -c:a copy -c:v libx264 -pix_fmt yuv420p compare.mp4
ffmpeg -nostdin -v error -i compare.mp4 -vf 'fps=2,scale=320:-2,tile=6x8' -frames:v 1 compare.png
```

For multiple intervals concatenate the normalized final clips and comparisons
separately in plan order with FFmpeg concat, matching stream layouts and
timestamps. Sample across the entire assembled comparison, lowering the sample
rate to fit 48 frames for longer footage. Probe the exports, check green
coverage where expected and review the comparison before delivery. Register
only authorized outputs. Keep private comparisons inside the session for
de-identification. Reuse the reviewed plate's exact workspace ID and asset ID
across looks. A later supplied copy can be imported again. Follow the shared
close and settlement rules even on failure. No checkpoint is needed for these
disposable files.

## Prepare locally

Use the installed runtime, FFmpeg and FFprobe on desktop only.

Inspect the source with `media probe` and `media tile`. Check orientation, cuts,
people, hand contacts and props. Prefer clean footage. Resolve the lead from
clothes across cuts, asking only when the intended performer is ambiguous.
Describe people visually without names. Check which titles and overlays must
survive and adapt the prompt before preflight. Keep required attribution.

Use the parent quality policy and current capabilities for one source video
plus ordered images, automatic duration and framing. The helper supports
`pixverse-v7`, `seedance-2.6` and explicitly requested `seedance-2.6-flash`.
Respect a named model. For other models verify the requested inputs and controls
before building a manual queue. Do not substitute silently.

```bash
"${PIXVERSE_RUNTIME}" media mannequin source.mp4 --project dance --out projects/dance/plate \
  --model pixverse-v7 --lead "the dancer in the striped jacket" \
  --keep "steps, handrail and stool" --note "Keep both hands on the cane." --dry-run
```

Review the task list, then omit `--dry-run` to write silent references,
`assembly.json` and `queue.json` in a new directory. Neither command submits.
The helper groups short shots and splits long takes near cuts. For exact ranges
use `--shots 0-2.5,4-7.6` in seconds. Only those intervals are assembled in the
listed order. Short shots get a frozen tail for generation. Check padded lengths
when estimating cost. Use `--quality` for an explicit supported resolution.

The red and white PNGs in `../assets/` are always image 1 and 2, respectively.
Use only their color, clothing and material. Preserve the source crop, body
proportions, hand shapes, camera path and cuts. Keep the background instruction
first, contact surfaces grey and held objects charcoal. If a shot has no lead,
use `--lead nobody` for that range or edit that task's lead rule to require
only white figures. Do not introduce a red performer. For explicitly requested
new reference designs use the reference-image template with the chosen color
in Create Image, then bind approved replacements in the same order.

## Cast a plate or the original footage

Use one approved sheet per character, ideally a portrait and full body on white.
Save a plan beside the images. Name every visible person by viewer-relative
position, depth and orientation per shot. Track identity through reversals.
Image numbers follow first mention within each shot. The scene comes last.

```json
{
  "characters": {
    "wave": {"image": "wave.png", "look": "teal swept hair, black satin shirt"},
    "cube": {"image": "cube.png", "look": "orange bowl cut, powder-blue suit"}
  },
  "scenes": {"platform": "station.png"},
  "shots": [
    {"start": 0, "end": 2.5, "cast": "RED at right facing away = {wave}. WHITE at far left = {cube}.", "scene": "platform", "setting": "Looking down the tracks."}
  ]
}
```

Omit both `scenes` and every shot's `scene` to retain green. Otherwise bind each
shot to a scene with the right camera angle. Use separate views for reverse
angles. For original footage add `"base": "footage"`, provide scenes and
describe people by clothing and position instead of color codes.

```bash
"${PIXVERSE_RUNTIME}" media mannequin mannequin.mp4 --project dance --out projects/dance/cast \
  --model pixverse-v7 --plan plan.json
```

## Execute and compare

Review each prepared prompt against the selected model's guide and the ordered
assets. Use the parent gateway and `quote queue <folder>/queue.json` before
`queue run <folder>/queue.json` under the effective approval policy. Preserve
request IDs and receipts. Recover interrupted work through the same queue.
Stop on a rejection, identify the shot and ask about changing or skipping it.
Never delete receipts or submit another generation to repair delivery.

Pass downloaded results in task order, one file per shot. Use a fresh output
directory. Source sound is restored for the selected intervals by default.
Pass `--no-audio` for silence or when the original voice should not be reused.

```bash
"${PIXVERSE_RUNTIME}" media mannequin-finish projects/dance/plate shot1.mp4 shot2.mp4 --out projects/dance/review
```

Low green coverage and duration drift trigger review hints. A tight crop can
legitimately hide the green screen. Review `compare.png` and the difficult moments in `compare.mp4`. The source is
above the result for landscape and on the left for portrait. Check lead color,
background completeness, distant people, occlusions, fingers, prop contact,
crop, cut timing and audio sync. For casting, verify identity, wardrobe, scene
perspective and light across cuts. Outside de-identification work, deliver `mannequin.mp4` or `cast.mp4` and
the comparisons. Report mismatches and preserve accepted shots.
