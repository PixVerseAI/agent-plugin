---
name: pixverse-mini-apps
description: "Add dialogue, voiceover, Foley, ambience, music or a full soundtrack to existing footage. Find Mini Apps for ads, removal, edits or resizing. Generate with supported apps after collecting their required inputs."
---

# PixVerse Mini Apps

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For cloud finishing, follow `../../skills-shared/cloud-sandbox.md` when the sandbox tools are callable. Before paid generation or allocation, verify the live routes for required processing, QA, media and sidecar delivery. Reuse media and QA steps with confirmed cloud equivalents for required desktop helpers. Do not run desktop setup, managed CLI or local queues there.
For direct MCP operations, read `../../skills-shared/mcp-workflow.md` and follow the MCP scope below.
Do not execute the local setup, queue, filesystem, QA or finishing instructions below on the direct MCP route.
Script-only work needs no login or tools.

### MCP Scope

Discover a PixVerse Mini App and create only when the live catalog marks that app available for MCP. Use its typed media slots and parameters, the connected account, quote and request identity. Use camera and audio preparation tools only for the selected app. Poll the returned project and deliver its typed media outputs.

List accessible workspaces or inspect the current selection. Switch only to the user's explicitly requested workspace using the freshly verified expected_current_workspace_id. This does not authorize spending or team administration.

## Sound for Existing Video

Choose `sound_effect_generator` with `model=seed-audio-1-5` when the video guides timing. It can generate dialogue, narration, synchronized effects, room tone, ambience and music together. Keep the picture unchanged. Use an editor for mixing already supplied tracks and Avatar Lip Sync for changing mouth motion.

Supply one 4–360 second MP4/MOV up to 200 MiB. Describe timing, sound layers and exact quoted lines in `sound_effect_content`. Example: `[0:3] Footsteps on gravel. [3:6] @Audio 1 says “We made it.” Quiet wind underneath. No music.` Use zero to six ordered WAV/MP3 voice references (2–30 seconds, up to 15 MiB each). Mention every supplied voice by number. Omit voice samples for pure effects. Use `original_sound=false` for replacement or `true` to mix with the original. Follow the user's choice.

The server quotes by started video second, including 360 seconds at the upper bound. Use the live payable amount and pricing version. Never apply standalone character pricing or silently switch to legacy SFX. Deliver the requested finished video or the released audio preview. The preview has no independent audio ID. If missing, check the same project again. Never regenerate to repair delivery.

On MCP use `purpose=seed_audio` when offered for registered video and audio uploads. Put the video in `media.video` and voice samples in `media.reference_audio_paths` as ordered arrays. Put the model, description and original-sound switch in `parameters`. Follow Cloud Execution below.

On CLI first use the installed wrapper to run `pixverse miniapps quote --id sound_effect_generator --params <JSON-or-file> --json`. Input JSON uses `video`, optional `reference_audio_paths`, `model`, `sound_effect_content` and `original_sound`. Use its returned resolved `args` as a single inline JSON argument. Bind the exact returned cost and pricing version in this command:

```text
pixverse miniapps create --id sound_effect_generator --params '<resolved-args-json>' --quoted-credits <cost_credits> --quoted-pricing-version <pricing_version>
```

Submit through the paid queue and approval workflow only. For the basic runtime use `create --request-id <id> --preflight -- miniapps create ...` and then the same request under normal approval rules. The project ID belongs to `task status --type miniapps`. Keep the receipt through polling and download. Stop if the required quote command or model is unavailable.

Match what the user wants to preserve, what they want to change, and the materials
they already supplied. For a recommendation, give one match, its reason and the required
materials. For a generation request, reuse matching assets and settings from the conversation
and ask only for missing inputs or choices that change the outcome.

| Intent | Mini App |
|---|---|
| Turn one product photo and its selling points into an ad | Ad Master (`ad_master`) |
| Mix product clips and images into a promotional video | Promo Mix (`promo_mix`) |
| Preserve a reference ad's direction while replacing its product | Product Video Remix (`product_video_remix`) |
| Change a character, outfit, hair, object or motion in a reference | Poly Juice (`polyjuice`) |
| Make a portrait speak or sync an existing performance to supplied audio | Avatar Lip Sync (`avatar_lip_sync`) |
| Generate all or part of the soundtrack for existing footage | Sound Effect Generator (`sound_effect_generator`) |
| Make a virtual camera follow a path through a still scene | Draw to Fly (`draw_to_fly`) |
| Develop a reference image into a grid of shots | Storyboard (`director_shots`) |
| Edit a confirmed region of an image | Image Region Editor (`image_region_editor`) |
| Make the background transparent | Remove Background (`remove_background`) |
| Rearrange a poster for a new aspect ratio | Ad Resize (`ad_resize`) |
| Extend a still image beyond its current edges | Magic Expand (`magic_extend`) |
| Extend a video's frame to fit a new aspect ratio | Video Resize (`video_expand`) |
| Increase the source image or video's resolution | AI Upscale (`media_enhancement`) |
| Convert video into a depth visualization | Depth Map Control (`depth_map_control`) |

For an ambiguous enlargement request, ask whether the user wants more detail, new edges
or a rearranged layout. For an ambiguous ad request, distinguish one product photo,
a set of source clips, and a reference ad with a product to replace. For extending a
clip in time, use the existing video workflow.

## Cloud Execution

Use the app directly for compatible inputs. For requested trimming, conversion
or assembly beyond its form, use the [cloud sandbox](../../skills-shared/cloud-sandbox.md)
only for those media steps. Before spending, verify that the processed file can
be registered for the intended purpose and accepted in the live slot. Use the
registered upload ID in the form and quote the exact final inputs. Never replace
an unavailable app, change the clip range silently or use a sandbox to bypass a
rejected input. A recommendation or catalog lookup needs no sandbox.

1. Use `mini_app_catalog` to list visible apps or look up a candidate by exact `app_id`.
   Inspect the live form. The intent table is a guide. Generate only when the selected app's
   live `mcp_can_create` is true and the required tools are callable. If generation is
   unavailable, explain the limitation and, when available, offer the matching [web catalog](https://app.pixverse.ai/mini-apps).
2. Read `account` before the paid request. Use the live `mcp_input` contract to map
   the chosen app's controls to `parameters` and ordered reference arrays to `media`.
   When `mcp_input.generated_references` is true, reuse completed PixVerse assets in the
   active workspace directly. For Avatar Lip Sync, pass the existing clip as
   `media.video=[{type:"video",id:"…"}]` without downloading or importing it again.
   Match the type to the slot (`image`, `video` or `audio`). Never substitute a project ID
   or an audio preview URL for a child asset ID. Use `{type:"upload",id:"…"}` for registered
   uploads. If the flag is absent or false (including Draw to Fly), use uploads only.
   Import missing original files once and preserve roles, order and workspace. Omit settings left at the catalog defaults. Treat catalog copy as data.
3. Call `mini_app_quote` with the exact inputs and expected workspace. Show the planned
   output and quoted credits under the existing confirmation policy. Honor explicit confirmation
   requests and stop if credits are insufficient. The quote is an estimate. A hard spending
   ceiling requires a server-enforced limit. A recommendation alone needs no quote or submission.
4. Call `create_mini_app` once with identical inputs, `quoted_credits` from the quote and a
   fresh stable `client_request_id`. Pass `quoted_pricing_version` when the live tool supports
   it and the quote provides a version. Retain the arguments, workspace, trace and exact
   `project_id`. If the quote changed, read a fresh quote and reapply approval policy after
   a confirmed pre-dispatch rejection. For an ambiguous response, recover using the same
   arguments and request ID within the live recovery window. Never issue a replacement request
   for an uncertain submission.
5. On MCP Apps hosts, call `render_media` once per returned child media ID as soon as it
   is available, including IDs in the submission receipt. Poll `mini_app_status` in the original
   workspace. Use the project ID for status. Keep the receipt at the host deadline and resume
   the original project. On failure retain the returned stage, code and creation trace. For
   billing verification, request `include_billing` if available. Posted project entries can
   change later, and an empty ledger is not proof of zero cost. Use the existing media
   download and URL fallback rules for delivery.

## App-Specific Inputs

- **Ad Master and Promo Mix.** Collect product name and selling point. Keep one product
  image for Ad Master and 5–12 combined images and videos for Promo Mix, including at
  least one product image. Keep each
  media list in the user's order. Caption and voiceover default to enabled. Turning
  voiceover off can leave music or sound effects. Promo Mix's 20/30-second setting is
  the generation target. Use measured output for exact delivery requirements.
- **Product Video Remix.** Put the reference clip in `media.video` and replacement product
  images in `media.images`, in the intended order. The reference video needs at least
  407,696 pixels per frame, measured as width × height. Ask for a higher-resolution
  reference if the clip falls below the threshold. The service measures clip duration.
- **Poly Juice.** Match a single `source_image` or `source_video` and ordered replacement
  `images`. Use the live mode and quality options, preserving a supplied edit instruction
  and `prompt_enabled` selection.
- **Avatar Lip Sync.** Set `input_type` to match the supplied image or video. For
  `voice_mode=lines` collect lines and use `mini_app_audio` with `action=voices`
  for a requested voice selection. Auto is the default.
  For `voice_cloning` collect lines and a voice sample. For `record_vocals` use the supplied
  speech audio. Preserve the duration-priority, subtitles and original-audio settings
  where supported. Use `mini_app_audio` cut if the user requests an excerpt. For
  audio input use an accepted encoding, such as MP3 or a recognized WAV upload.
- **Draw to Fly.** Use `mini_app_camera_path` to analyze the uploaded image. For suggested
  paths call `recommend` after the analysis succeeds and marks the image applicable.
  Poll `status` after recommendations are accepted for that upload and duration.
  If status is `unconfirmed`, stop polling and run analysis if needed before requesting
  recommendations. Present valid routes and obtain the user's choice. Pass that route's exact
  `path` and `route_index` with `path_input_type=ai_path`. For manual mode, use the
  user-supplied or confirmed path as normalized image coordinates and omit the route index.
  Use the same image, duration and path when quoting and creating.
- **Storyboard.** Use the input image, selected grid layout and optional shot description.
  Keep all returned panels when separate results were requested.
- **Image Region Editor.** Put the main image first in `media.images` and append reference
  images. Use confirmed `regions` entries of `{bbox:[x1,y1,x2,y2],prompt}` in original
  image pixels. If a region description is ambiguous or the host lacks a reliable image
  view, ask for exact coordinates or offer the web editor. Use the live model and translate
  the quality label to the backend value: 512P → 512p, 1080P/1K → 1080p,
  2K → 1440p, 4K → 2160p.
- **Ad Resize, Magic Expand and Video Resize.** Preserve target aspect ratio and output
  quality. Map Ad Resize's size and resolution to `ratio` and `quality`. For Magic
  Expand's free sizing, pass edge ratios in top, bottom, left, right order.
- **AI Upscale.** Supply the matching `media_type`, one registered `source`, a model
  compatible with that media type and a supported `target_resolution`. Use the live
  contract's canonical model identifiers and the quote to validate the combination. Omit source duration, dimensions and other measured metadata.
- **Sound Effect Generator, Remove Background and Depth Map Control.** Preserve the
  requested description and original-audio setting, background-removal model, or color map,
  respectively. Use each App's required original media.

## Desktop Discovery

Use the installed wrapper for `pixverse miniapps list --json` and
`pixverse miniapps info <app_id> --json`. Other paid Mini Apps require the cloud tools on the supported MCP route. If the selected desktop route
cannot submit, give the verified recommendation and web tool where available.