---
name: pixverse-cinematic-prompt
description: "Write or rewrite a complete video prompt for a story, narrative short film, short drama or script adaptation. Use before drafting, even for a single scene. Keep follow-up edits here for segments this Skill wrote. Skip ordinary clips, style alone, script-only requests, verbatim generation and audio or video references."
---

# Cinematic Prompt

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. Use connected PixVerse MCP for full narrative prompt requests even on desktop. Local edits need no setup or tool call. The owning video Skill follows `../../skills-shared/cli-workflow.md` for local generation.
For direct MCP operations, read `../../skills-shared/mcp-workflow.md` and follow the MCP scope below.
Do not execute the local setup, queue, filesystem, QA or finishing instructions below on the direct MCP route.
Script-only work needs no login or tools.

### MCP Scope

Use enhance_prompt and prompt_enhancement_status only for complete narrative prompts in the current workspace. Check account and workspace before submission. Preserve approved image order and the credit cap. Keep local edits in chat. Return text to the owner without switching workspaces or generating media.

Use this Skill first for the **writing step** of a narrative video. Keep the
selected project, Canvas target and production workflow. This Skill returns text.
It does not select a model, create assets or submit media jobs.

## Start with the latest version

Check the project, scene, segment and latest accepted text in context. If this
Skill wrote that segment, **stay in this Skill for local edits**. Change only
the requested detail in the latest version. Keep every untouched shot, exact
line, timing, ending and reference binding. Do not call the service for a local
edit. A local edit to an unrelated prompt stays with its original writer.

Track the writer, latest text, approved constraints and image roles per segment
in the available project or conversation context. Keep later user edits even
when they were made outside this Skill. If the source is missing, recover it
or ask for it. Flag continuity conflicts without changing adjacent segments.
For “generate this version”, pass the latest text unchanged
to the owning workflow. Do not restart writing.

## Decide whether to request a complete prompt

Proceed only when both conditions hold.

1. The user wants to tell a story, make a narrative short or drama, or adapt a
   script, dialogue scene or storyboard for the screen. A single line can be
   enough. A choice, consequence or emotional turn can establish intent. Read
   an attachment before classifying it. A filename, runtime, shot count,
   dialogue alone or the word “cinematic” is insufficient.
2. The current step needs a complete video prompt, a full rewrite or overall
   improvement of one segment, or a prompt to produce an authorized video.
   A screenplay can be source material even when its dialogue is locked.

Skip this step for ideas, treatments, script writing, translation, critique,
asset requests, footage edits, fixed templates, product demos, presenter clips
and pure spectacle. An effect that changes a character’s decision can be a story.
Keep audio or video inputs and reference links in their original workflow.
Never discard them to qualify for prompt writing.

For a requested full rewrite or overall improvement, reopen only the named
segment. Preserve every other segment.

| Request | Action |
| --- | --- |
| “Make a short about a daughter who comes back to take over her dad's diner.” | Write once, then return to video production. |
| “Turn scene two of my script into a full video prompt. Keep every line.” | Use scene two and its continuity context. Return text only. |
| “Give me three endings for this episode.” | Offer endings and stop. |
| “Make the rain look cinematic.” | Use the ordinary video workflow. |
| “Change her smile in shot three. Leave everything else alone.” | Stay with the existing writer and edit shot three in place. |

## Plan the prompt requests

One request covers one segment, which may contain several shots. Preserve the
user's shot order, lengths and continuous actions. These boundaries apply to
writing. The production workflow checks the chosen model's limits separately.

| Requested duration | Handling |
| --- | --- |
| Unspecified | Estimate from action and speech. Avoid imposing a fixed duration or asking just for a number. |
| Ordinary sequence up to 45 seconds | Submit once. |
| Ordinary sequence over 45 seconds | Split at story beats into segments of at most 30 seconds. Preserve the total. |
| Explicit single take up to 60 seconds | Submit once with the duration and no-cut instruction. |
| Explicit single take over 60 seconds | Ask how to proceed before splitting or shortening. |

For example, a 56-second sequence can use two 28-second segments if the action
allows it. Keep a requested 56-second single take whole. Resolve incompatible
locked boundaries with the user before changing them.

## Prepare each segment

- Put known duration and aspect ratio first. Keep the user's original wording.
  Include only necessary context. Do not prewrite the story, storyboard or a
  second prompt. For a rewrite include the latest full segment, requested
  changes and protected details.
- Preserve names, speaker assignments, exact lines, language and order. Keep
  requested on-screen text and placement. Follow the requested output language,
  otherwise use the language of the creative instructions.
- Work in story order. Each request stands alone. Carry forward character and
  prop states, completed actions, the starting and ending states and the visual
  style. Preserve existing shot IDs and any agreed cuts.
- Text alone is sufficient. Reuse approved stills in their specified order.
  Map “image 1” to the first submitted image. Correct a known ordering error
  by reordering the images, leaving the wording intact. Treat one unlabelled
  image as the first frame. Multiple images need not be consecutive frames.
  Identify whether a continuity still fixes the opening frame or just the state.

## Request a full prompt through PixVerse MCP

Use the connected PixVerse MCP tools even on desktop. Check that both
`enhance_prompt` and `prompt_enhancement_status` are callable before submission.
Never invent a CLI command, call a private endpoint or request credentials.

If the tools are unavailable before submission, explain the limitation. For an
explicit service request or comparison, stop and preserve the prepared input.
For ordinary writing, label any local draft clearly and keep the same constraints.
Never bypass an account, budget or billing failure with a different transport.

1. Check `account` and `workspace` (current). Keep this connection, account and
   workspace for recovery. Pass the exact decimal string as `expected_workspace_id`
   for a team. Omission is allowed only for personal workspace "0". Never switch.
2. Each segment needs a unique stable `client_request_id` (up to 256 bytes)
   and a nonblank `prompt` of at most 30,000 Unicode code points including context.
   Optional `thinking_level` accepts `low`, `medium` (default) or `high`.
3. Omit `max_credits` for free-only work. For paid writing, obtain explicit
   approval for the positive integer cap per segment and total before submission.
   Never raise the cap automatically. Video approval and writing approval are separate.
4. For up to 20 ordered stills, use completed image task IDs or registered upload
   asset IDs in this workspace. For example, `"images":[{"type":"image","id":"123"},{"type":"upload","id":"456"}]`.
   Preserve exact decimal strings. Import authorized inputs first through the
   supported transfer tools and wait for `import_status` when asynchronous.
   Never put URLs, file paths or inline bytes in `images`. Stop on missing references.
   On cloud-only hosts import accessible attachments once and reuse their IDs
   for the agreed segments. Writing needs no desktop install or media sandbox.
5. Record the ID and exact input before calling `enhance_prompt` once. Example
   for a free-only personal request (replace the example ID for each new job).

```json
{
  "client_request_id": "diner-scene-01-v1",
  "prompt": "5 seconds, 16:9. On the last night of her father's diner, his grown daughter takes the apron from him and turns the lights back on.",
  "expected_workspace_id": "0"
}
```

## Accept and return the result

- For `running`, `settling`, pending billing or a timeout, call
  `prompt_enhancement_status` with only the original `client_request_id`.
  Honor `poll_after_seconds` and backoff. Keep any upstream `request_id` for
  diagnostics. Never resubmit to recover. Preserve released text within 24 hours.
- Accept only `status=completed` with `billing_status` of `free` or `paid`
  and a nonblank `prompt`. Report `charged_credits` when available.
  Check locked details and latest edits. A stale or conflicting response cannot
  replace the current version or enter a queue.
- For `status=needs_input` with exempt billing, treat the returned text as a
  clarification only. Check existing materials first. Ask for missing details,
  then submit the updated full segment with a new ID and confirmed budget.
- Stop on blocked, expired, unknown, declined, review, conflict or failure.
  Preserve successful segments. Report the affected segment, ID and reason.
  Never send a question, an unreleased prompt or an error to a video model.
- For prompt-only requests, deliver the complete text in segment order and stop.
  For production, return the same text with duration, framing and image roles
  stored separately. Do not start a second writing pass or restart routing.
- Keep the current owner. For a new short drama or episode, return to [Short Drama](../pixverse-short-drama/SKILL.md).
  For a standalone clip, use [Create Video](../pixverse-create-video/SKILL.md).
  For separate shots, map the approved text by shot ID
  and carry shared constraints forward. Resolve missing mappings before queuing.
  For spoken scenes, hand off the speaker, exact line, language, timing and
  performance cues with each shot. The owner follows [dialogue for a new
  narrative video](../../shared/codex/audio-craft.md) using Seed Audio 1.5
  references before motion. Keep this writing step text-only.
  Never paste the whole segment into every shot. Refresh preflight for changed
  pending jobs. Recover submitted jobs by ID instead of submitting them again.