---
name: pixverse-captions
description: "Video captions: create or correct timed subtitles from actual speech and render readable captions into supplied video, including translated subtitles when requested."
---

# Captions

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For cloud finishing, follow `../../skills-shared/cloud-sandbox.md` when the sandbox tools are callable. Before paid generation or allocation, verify the live routes for required processing, QA, media and sidecar delivery. Reuse media and QA steps with confirmed cloud equivalents for required desktop helpers. Do not run desktop setup, managed CLI or local queues there.
For direct MCP operations, read `../../skills-shared/mcp-workflow.md` and follow the MCP scope below.
Do not execute the local setup, queue, filesystem, QA or finishing instructions below on the direct MCP route.
Script-only work needs no login or tools.

### MCP Scope

Burn supplied timed text with adjustable size through [MCP editing](../../skills-shared/mcp-editing.md). Preserve Unicode input; do not infer speech timing or promise automatic transcription.

List accessible workspaces or inspect the current selection. Switch only to the user's explicitly requested workspace using the freshly verified expected_current_workspace_id. This does not authorize spending or team administration.

When this workflow generates images or video, apply `../../skills-shared/quality-policy.md`:
GPT Image 2.6 Sunburst 2K/high for images (prefer 4K/high for advertising), PixVerse V7 1080p first for video, then Seedance 2.5 1080p with its prompt enhancement,
and a stopped upgrade/fallback choice for Free/Basic or model-entitlement rejection.


Make captions follow what the audience hears. Work from the actual recording, even when a draft script exists.

For a burned-in deliverable, read `./references/burn-in.md` before transcription or layout.
It defines the four ordered gates, verified-word alignment, bold/paper/clean/UGC looks,
safe geometry, glyph coverage and voice-tail checks. Sidecar and translation requests
remain separate; neither requires rendering new video unless requested.

## Establish The Words And Clock

Inspect the video duration, audio tracks, frame size, orientation and requested output. Reuse a supplied accurate timed transcript. Otherwise transcribe or align with a tool actually available in this host, then check names, numbers, language changes and uncertain words against the audio. If alignment is unavailable, offer a clearly marked timing draft or manually time a short clip; do not present guessed word timestamps as measured.

A supplied script is a candidate transcript until compared with the recording. Translation may change displayed wording, but retain the original audio time windows and meaning. Keep original and translated tracks separate when both are requested.

## Compose Readable Captions

- Split by meaning and breathing, not by fixed character counts alone. Avoid flashing one-word fragments unless requested.
- Measure text with the selected font. One or two lines may be appropriate; leave faces, product actions and platform controls visible.
- Use the plugin subtitle style as a starting point, then check the actual portrait or landscape frame. Preserve user typography and punctuation preferences.
- Export a timed SRT or ASS. Exact text is a render layer; never ask the video model to draw the captions.
- For karaoke or word emphasis, use measured word timing. Sentence timing cannot justify precise word highlights.
- For word-highlighted or word-by-word captions, write the lines as a script (`../../skills-shared/semantic-script.md`),
  align them to the recording (`../../skills-shared/word-timing.md`) and generate the ASS with
  `"${PIXVERSE_RUNTIME}" timeline captions <timeline.json> --to captions.ass --style karaoke|bold|clean|ugc|pop`;
  role colours come from the script's speaker labels. Burn with the FFmpeg `ass` filter as usual.

## Render And Check

For ordinary local delivery, use FFmpeg and the existing subtitle helpers in `../pixverse-video-editing/SKILL.md`. Test font availability and renderer support before a full export. Inspect representative frames with short, long and mixed-language captions; watch the start and end plus several sentence transitions.

Preserve the selected soundtrack and requested video properties. Verify duration, readable placement, encoding and caption sync after rendering. A subtitle file beside an uncaptioned video does not satisfy burned-in delivery.

Changing color, font or line breaks only rerenders captions. Do not regenerate the video or TTS. Deliver the captioned file and the editable timing file; retain the source video.

## Execution

Read `../../skills-shared/production-brief.md` for reference roles, prompt construction and revisions.
For media execution, follow `../../skills-shared/cli-workflow.md`; load the gateway before manual
CLI commands or queue specs. Resolve the plugin root from this skill's installed path:
set `PIXVERSE_RUNTIME="<absolute-plugin-root>/scripts/pixverse-runtime"` and invoke `"${PIXVERSE_RUNTIME}"` with the documented arguments.
Prompt-only work ends with the usable plan and prompts; it needs no account or generation calls.