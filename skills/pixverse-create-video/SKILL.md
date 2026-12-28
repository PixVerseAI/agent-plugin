---
name: pixverse-create-video
description: "Video generation: create a clip from a prompt or reference through PixVerse. Handle requested duration, motion and sound; simple clips start directly with video."
---

# Create Video

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For cloud finishing, follow `../../skills-shared/cloud-sandbox.md` when the sandbox tools are callable. Before paid generation or allocation, verify the live routes for required processing, QA, media and sidecar delivery. Reuse media and QA steps with confirmed cloud equivalents for required desktop helpers. Do not run desktop setup, managed CLI or local queues there.
For direct MCP operations, read `../../skills-shared/mcp-workflow.md` and follow the MCP scope below.
Do not execute the local setup, queue, filesystem, QA or finishing instructions below on the direct MCP route.
Script-only work needs no login or tools.

### MCP Scope

Generate or transform clips using a live-supported mode and model. Preserve every reference and its role; do not silently replace multi-reference work with first-frame generation. Model-generated edits do not guarantee frame-exact timing, cuts or source detail. This scope does not include timeline assembly or transcription.

List accessible workspaces or inspect the current selection. Switch only to the user's explicitly requested workspace using the freshly verified expected_current_workspace_id. This does not authorize spending or team administration.

For V7 prompt writing, improvement or troubleshooting, use
`../../skills-internal/pixverse-v7-prompting/SKILL.md`. For generation, apply it whenever V7 is
selected, including by default or for Flash and Draft, before preflight. Preserve verbatim and approved
prompts. For narrative work, keep the writing workflow below and use the V7
guide to check its result.

Before drafting even a single narrative clip, follow
[Cinematic Prompt](../pixverse-cinematic-prompt/SKILL.md) for a story,
drama or script adaptation that needs a full video prompt. Keep follow-up edits
with the writer of that segment. Preserve the latest ready prompt and the
selected workflow. For prompt-only requests return text and stop. Ordinary
clips and style requests continue directly below.

For new narrative footage with acted dialogue, follow
[Audio Craft](../../skills-shared/audio-craft.md) before video preflight.
Use Create Voice for Seed Audio 1.5 dialogue references, then bind each
completed take to its matching shot in reference mode. Preserve the video
model's native mix. Keep a requested standalone prompt text-only.

Choose the supported mode matching the requested result: video, reference, transition or upscale. Transitions require exactly two ordered keyframes and a compatible model. Keep every input and ask before splitting a sequence. Use capabilities for required inputs and limits. Without a user-selected model, check PixVerse V7 at 1080p first, then Seedance 2.6 at 1080p. Use the first compatible model in the active catalog. A simple clip is one direct video task. If the requested result requires a control image, explain the additional scope before paid execution and follow the shared confirmation policy.

For execution, read `../../skills-shared/execution-surface.md`. It selects the supported CLI or MCP branch, checks account and quality requirements, and preserves submission identity through delivery.

When the requested result is a new or replaced placement in an existing PixVerse website, return the completed asset and its receipt to [Web Design](../pixverse-web-design/SKILL.md) for embedding and acceptance of the revised HTML. For a standalone asset request, complete normal media delivery.

## Kling 4.5 Preview

Use `kling-4.5-preview` in the global region when the selected surface offers it. Default to **480p for 10 seconds**. Accept 480p or 1080p and 3–45 whole seconds. Stop on an incompatible setting. Omit audio toggles, multi-shot, off-peak and task type.

- For text alone, use `video` with a prompt. Default to 16:9 or use 21:9, 4:3, 1:1, 3:4 or 9:16.
- For one opening image, use `video` with the image. For first and last frames, use `transition` with exactly those two images in order. In both cases the prompt is optional and the images supply framing. Omit the aspect ratio, including `auto`.
- This model has no multi-reference or video editing mode. Keep all inputs and resolve any mismatch before spending.

## Explicit model requests

Use Muse Video 2 (`muse-video-2`) for a named global request with a required prompt up to 10,000 Unicode characters. Choose `video` for text or a first frame and `reference` for up to 20 images, five videos and five audio clips, including audio alone. Each video must be at least four seconds and all videos together at most 30 seconds. Use 720p and 4–30 whole output seconds, default 5. Default to automatic framing only with a first frame or video input, otherwise 16:9. Fixed framing is also available. Native audio stays on. Omit the audio, task type, multi-shot and off-peak controls. Billing adds combined video input seconds rounded up once to the output duration.

For PixVerse V7 Flash (`pixverse-v7-flash`), verify availability for the current global account and mode. Use the V7 input rules below with 480p by default or explicit 720p. Check Flash access separately from V7 promotions. Never substitute standard V7 or lower a requested quality without consent.

Use `pixverse-v7-480draft` only for requested V7 Draft Mode. It creates a 480p sample in video, transition or reference mode. Ordinary 480p output is not a Draft. Check `video_draft` for stage, expiry and related IDs. For an eligible Draft, obtain separate approval for a paid Final. Queue this separately through normal preflight and approval using `pixverse create draft-final --video-id <draft-id> --quality 1080p` (720p and 1440p also supported). On MCP, verify that capabilities offers `draft-final` and call `create_video` with `mode=draft-final`, `source_draft_video_id`, `quality` and a fresh stable `client_request_id`. The first MCP call previews the Final. Show the source, quality and returned `approval_url`. Ask the user to verify their account and approve the paid Final personally at that link. Never complete the approval on their behalf. Only then return the unchanged request with its unexpired `final_confirmation_token`. For CLI queues, run the displayed plan with `--confirmed` only after approval. Never upscale a Draft or retry a Final automatically.

## PixVerse V7 eligibility and controls

Check the selected surface for `pixverse-v7` and the requested mode. If either is missing, including on older CLI versions, report unavailability on that surface. Preserve explicit model, audio and quality choices. Recover uncertain submissions on the original account and workspace.

On MCP, use live `capabilities` for the current region, independently of any promotion. V7 supports `video`, `reference` and two-frame `transition` in the global region. Stop for any unavailable model or operation, including retired commands. Confirm a supported alternative before creating a new request. Never convert a retired operation into a paid reference task automatically.

Seedance 2.6 requires a prompt of up to 15,000 characters. Use 720p, 1080p or 2160p and 4–30 whole seconds. Reference mode accepts up to 30 images, 10 videos and 10 audio clips, including audio alone. Video and audio each have a separate 30-second total. Use automatic duration only with video references and automatic framing. A first frame sets framing. A transition needs two ordered images and no ratio. Omit task type, audio, multi-shot and off-peak switches. Describe motion, edits and sound in the prompt.

For explicitly named standard V7 with omitted settings, use **720p, 5 seconds and 16:9** for fixed settings. Supported qualities are 480p, 720p, 1080p and 1440p. Use whole seconds from 3 to 60 and fixed ratios of 16:9, 21:9, 4:3, 1:1, 3:4, 9:16, 3:2 or 2:3. The service controls audio for all V7 models. Omit audio and Relax flags. If silence is essential, agree on audio removal at export before generation. V7 has no multi-shot, off-peak or Seedance task-type controls.

- Use `video` with a prompt and fixed framing for text alone. An opening image uses automatic framing. A first-frame prompt is optional for standard V7 and Draft, required for Flash.
- Use `transition` for exactly two ordered images, first frame then last frame. The prompt is optional. Omit the aspect ratio and use the frames for composition.
- Use `reference` with at least one media item. Exactly one video defaults to automatic duration and framing, even with images or audio. Each setting can be fixed independently.
- A single image alone defaults to automatic framing and fixed duration. All other combinations use fixed settings. A prompt is required except with audio alone.

In `reference` mode, verify these limits against live capabilities. Count repeated images toward the total. Keep all references and request a correction if a limit is exceeded.

- Up to 30 JPEG, PNG or WebP images, each at most 20 MiB and 4096 px per side after compression, strictly below 400 MP combined.
- Up to five MP4 or MOV videos, each at most 200 MiB. Each video must be at least 3 seconds, with at most 30 seconds of video in total. Check the selected surface for dimension limits.
- Up to five MP3, audio-only M4A or WAV files, each at most 15 MiB and at least 3 seconds, with at most 30 seconds of audio in total.

Check `account` before submitting. For standard V7 and Draft, personal Basic requires an upgrade. For personal Standard at 1080p or 1440p, compare `high_quality_times` with the output count. Pause if the reported balance is insufficient. An absent field is unknown. The service decides eligibility. Use the active team plan in a team workspace.

Draft and Final cannot consume standard V7 free generations. Personal `video_model_free_remaining` entries for V7 share one promotional balance across eligible resolutions and Canvas. Never add them together or count them as HD trials. Standard promotions cover only 480p and 720p. Never promise free generation or request Relax mode for V7. Stop on entitlement errors and obtain consent before any fallback.

# Create Videos

Answer requests for ideas or prompts in text. If creation intent is unclear, ask
before account lookup or generation. For one explicitly requested simple clip without a prepared prompt,
turn the supplied subject, action or source into a single
coherent shot. Fill routine framing and motion details locally. Preserve an exact
prompt when requested. Skip concept selection, storyboards and prompt review unless
requested or required for the result.

For narrative, advertising, animation or existing-footage requests whose production
workflow is unresolved, use [Creative Routing](../pixverse-creative-routing/SKILL.md)
before generation. A clear simple clip stays here. When another Skill already selected
this video step, keep its recipe and return the clip to it without restarting routing.

## CLI Execution

Apply `../../skills-shared/quality-policy.md` to all generated images/videos: GPT Image 2.6 Sunburst 2K/high (prefer 4K/high for advertising),
PixVerse V7 1080p first, then Seedance 2.6 1080p with its prompt enhancement, and an explicit upgrade/fallback
choice for Free/Basic or model-entitlement rejection.

For an explicitly selected Canvas project or node, read
`../../skills-internal/pixverse-agent-canvas/SKILL.md` first and follow its Canvas
preflight and delivery contract; the ordinary queue/local route below does not replace it.

For ordinary creation or editing, read `../../skills-shared/cli-workflow.md` before
executing this workflow. It contains the existing account-aware routing, paid-work
confirmation, progress, preview and project-handoff rules. Studio and Production are
not prerequisites. The shared account, confirmation and direct-medium rules govern the
examples and defaults below. Read the gateway only when writing manual CLI commands or queue specs.
Creation command examples below are queue-task fragments, not permission to submit paid
`pixverse create` commands directly.

Read this when the user wants a moving-image result. Ordinary single clips deliver directly after generation and download, without automatic playback inspection, frame sampling, audio checks or QA commands. Checks below apply only when a selected specialized production workflow explicitly needs them or the user requests review.

For one explicitly requested new standalone shot, use the shared contract's
one-call `route queue` with `--standalone` and `--prepared-model <model-id>` once the selected model is known. Prepare V7 and Seedance prompts with their respective guides before execution. Omit the shortcut for
ads, multi-shot clips, edits, batches and production steps. A supplied image alone
requires no new control art.
Load these references only when the brief needs them:

- `../../skills-shared/capability-priority.md`: exact control assets, motion/reference modes
- `../../skills-shared/model-routing.md`: custom models, unfamiliar parameters or comparison
- `../../skills-shared/prompt-craft.md`: complex action, composition or prompt repair

For sketch-at-timestamp edits, generative reframing, reference-driven ad inputs or
other non-model workflows, read `../../skills-shared/extended-capabilities.md`.
Preserve a selected specialist workflow’s shot/board/voice recipe over generic
production-depth advice below.

## Choose Route

For an explicitly requested MiniMax H3 Max or other alternate model, read
`../../skills-shared/pixverse-cli-models.md`, then author a capability-checked manual
queue. H3 Max supports video/reference/two-frame transition, with distinct framing
rules and at most 12 mixed references; it has no generated-audio control.

Choose PixVerse V7 1080p first. If the mode or inputs are unsupported, choose Seedance 2.6 1080p. For V7, apply `../../skills-internal/pixverse-v7-prompting/SKILL.md` before preflight. Only for Seedance, apply `../../skills-internal/pixverse-seedance-prompt-enhance/SKILL.md` before preflight. Free/Basic must stop for the subscription/fallback choice; only an accepted fallback uses v6 540p. Preserve the requested mode and references, and explain any capability conflict.

| User intent | Route |
|---|---|
| single simple lightweight prompt-only clip | direct video; PixVerse V7 1080p first, then Seedance 2.6 1080p; v6 540p only after fallback consent; no hidden image task |
| serious/high-fidelity single clip without identity lock | PixVerse V7 1080p first, then Seedance 2.6 1080p; v6 540p only after fallback consent |
| short clip with exact character/product/opening-frame lock | bind the existing suitable reference or opening frame; create a missing control only within the authorized scope, then use the account-compatible video/reference mode |
| style/identity uncertain | check existing selections first and add a board only for an authorized unresolved need |
| user uploaded subject/product/character | image-to-video or compatible reference mode; do not drop the asset |
| multiple subjects need consistency | `pixverse create reference` |
| first/last frame transformation | `pixverse create transition` |
| motion follows a reference video | compatible `create reference`; assign the video's motion role |
| continue an existing clip | reference with the source video and a continuation prompt |
| change an existing clip | reference with the source video and an edit prompt |
| improve resolution | `pixverse create upscale` |
| stitch clips/subtitle/BGM | `../pixverse-video-editing/SKILL.md` |

## Default Work Shape

For a simple shot with suitable references, proceed directly. Use the planning guidance
below only when additional production work is needed. Before adding control art, check
[character-asset reuse](../pixverse-creative-routing/SKILL.md#reuse-existing-character-assets)
and create only concrete missing assets within the authorized scope.

- Quick task: usually one shot/beat, no recurring identity, no exact plate, low revision stakes. Generate the requested medium directly.
- Controlled shot: short can still be serious when product, character, exact first frame, UI/text, or brand fidelity matters. Add only the necessary explicit control asset.
- Short-film project: linked scenes or beats with continuity, dialogue or planned coverage. Lock character, scene/look, and individual shot boards before motion.
- Long-form project: episodic or feature-length. Lock script and bibles, then divide into acts/reels/scenes/shots and independently approved scene batches.

For serious work:

1. clarify only if a missing choice changes cost or format
2. classify user assets as identity, product, storyboard, style, motion, audio, or raw material
3. plan 2-4 creative routes when aesthetics are open
4. reuse supplied or accepted controls; preflight any needed new assets under the effective confirmation policy
5. carry forward prior character, look and board selections; present new options when a selection is required
6. render video from the approved per-shot route
7. surface each successful preview immediately; perform QA only when this specialized workflow names required checks, then record memory and hand off project files

## Model Bias

- Apply the same model order to drafts and final video. Check V7 parameters against the selected mode. The following Seedance limits apply only to Seedance.
- Use its `video`, `reference` or two-frame `transition` contract as appropriate. Edits and
  extensions use `create reference`; motion references also use reference.
- Preserve the reference chain on creative failure. Account failures stop for user choice.
- After explicit fallback consent, use `v6` at 540p only within its supported modes/limits.
- Seedance 2.6 has no CLI audio, multi-shot or off-peak flags. Put sound/cuts in the prompt.
  A guaranteed silent export requires removing its audio track through the editing workflow.
- Ordinary generation still delivers directly; enhancement does not add automatic media QA.

Read `../../skills-shared/exploration-patterns.md` for requested concept exploration.