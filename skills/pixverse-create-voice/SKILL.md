---
name: pixverse-create-voice
description: "Prefer Seed Audio 1.5 for speech, dialogue, effects and ambience. Use Sound Effect Generator for a synchronized video soundtrack."
---

# Create Voice

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For cloud finishing, follow `../../skills-shared/cloud-sandbox.md` when the sandbox tools are callable. Before paid generation or allocation, verify the live routes for required processing, QA, media and sidecar delivery. Reuse media and QA steps with confirmed cloud equivalents for required desktop helpers. Do not run desktop setup, managed CLI or local queues there.
For direct MCP operations, read `../../skills-shared/mcp-workflow.md` and follow the MCP scope below.
Do not execute the local setup, queue, filesystem, QA or finishing instructions below on the direct MCP route.
Script-only work needs no login or tools.

### MCP Scope

Prefer Seed Audio 1.5 for standalone speech, sound effects and soundscapes. Preserve spoken words and language. Use preset TTS for an explicit voice ID. For synchronized sound on a video, select pixverse-mini-apps and follow its separate scope. Never claim forced alignment.

List accessible workspaces or inspect the current selection. Switch only to the user's explicitly requested workspace using the freshly verified expected_current_workspace_id. This does not authorize spending or team administration.

Default to Seed Audio 1.5 (`seed-audio-1-5`) for speech, narration and dialogue references when available. A requested language alone keeps this model. Put the language in the prompt. Preserve an explicit model or preset. For new narrative video, return the completed performance and its speaker and shot bindings to the video workflow under [Audio Craft](../../skills-shared/audio-craft.md).

Describe the speaker, language and delivery, put the exact spoken words in quotation marks and keep direction outside the quotation marks. For pure ambience or effects, describe the sound without dialogue. Use a single reference image or up to six ordered WAV/MP3 voice references of 2–30 seconds each, up to 15 MiB each. Refer to each voice as `@Audio 1`, `@Audio 2` and so on. Seed Audio needs no preset ID. For a requested preset use the live TTS catalog and a compatible voice ID. Preserve pronunciation and never infer word timings.

On CLI inspect `voice models`, then use `create voice --model seed-audio-1-5 --text <prompt>` with optional `--reference-audio` or `--reference-image`. For a live CLI quote, use the same inputs with `--quote-only` outside the paid queue. Local references may upload. An image without text adds a billed 44-character prompt. On MCP inspect `audio_catalog` with `kind=sound_models`, then use `create_voice` with `text` as the prompt, optional `reference_audio` or `reference_image`, and `quote_only=true` before submission. Preserve the request ID and poll `audio_status`. Standalone sound uses character pricing. Follow the live catalog for speed, volume and pitch.

When per-batch confirmation is enabled, show the runtime preflight price before
approval. If a confirmed request returns `quote_confirmation_required`, show the
new quote and wait for fresh approval. Never repeat the confirmation automatically.


When existing footage drives dialogue, voiceover, Foley, ambience, music or a full synchronized soundtrack, use [Mini Apps](../pixverse-mini-apps/SKILL.md) and `sound_effect_generator`. Never send video to standalone voice. Use the music workflow for independent songs or instrumentals.

For execution, read `../../skills-shared/execution-surface.md`. It selects the supported CLI or MCP branch, checks account and quality requirements, and preserves submission identity through delivery.

When the requested result is a new or replaced placement in an existing PixVerse website, return the completed asset and its receipt to [Web Design](../pixverse-web-design/SKILL.md) for embedding and acceptance of the revised HTML. For a standalone asset request, complete normal media delivery.

# Voiceover


## Make The Takes

- Preserve the accepted text and speaker language. Prefer Seed Audio 1.5. Use real returned IDs only for preset TTS. A stored voice ID is not evidence of voice-cloning support.
- Split at natural thought or breath boundaries. Keep continuous passages together when tone matters; one subtitle per TTS request is only useful for a deliberately timed take list.
- Use the voice model's actual supported controls for speed, emotion or style. Send the spoken text separately from nonspoken direction; do not accidentally speak labels such as “pause” unless the engine supports an established markup syntax.
- Submit via the existing paid queue contract. Measure returned duration and listen for word errors, clipped ends and unnatural pauses.
- If a time window is strict, record its bounds and actual voiced interval. Use the
  selected mode's content/duration correction; never time-stretch or cut speech to fit.
  A separately requested speed effect is an explicit edit, not a narration repair.

## Cue Example

Spoken text: “Open the lid, then press the button on the side.”
Direction: reassuring instructional delivery; a natural breath after “lid”; pronounce every action clearly. Keep this direction outside the literal TTS text when the selected model has no markup/control for it.

## Use With Video

Actual audio determines caption and edit timing. Use `../pixverse-captions/SKILL.md` when burned captions are requested. New narration over an on-camera speaker requires verified sync capability or a new native speech shot; do not silently replace the audio beneath old lip motion.

## Deliver

Provide the audio, exact spoken text, measured timing and take identifiers. Only repair failed takes. Avoid introducing a separate narration task where an accepted native video soundtrack already meets the brief.

## Execution

Read `../../skills-shared/production-brief.md` for reference roles, prompt construction and revisions.
For media execution, follow `../../skills-shared/cli-workflow.md`; load the gateway before manual
CLI commands or queue specs. Resolve the plugin root from this skill's installed path:
set `PIXVERSE_RUNTIME="<absolute-plugin-root>/scripts/pixverse-runtime"` and invoke `"${PIXVERSE_RUNTIME}"` with the documented arguments.
Prompt-only work ends with the usable plan and prompts; it needs no account or generation calls.