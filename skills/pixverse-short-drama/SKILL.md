---
name: pixverse-short-drama
description: "Produce an explicit short drama or continue scripted scenes across episodes. Preserve cast, dialogue and continuity. Delegate narrative prompt writing and its follow-up edits to Cinematic Prompt."
---

# Short Drama

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For cloud finishing, follow `../../skills-shared/cloud-sandbox.md` when the sandbox tools are callable. Before paid generation or allocation, verify the live routes for required processing, QA, media and sidecar delivery. Reuse media and QA steps with confirmed cloud equivalents for required desktop helpers. Do not run desktop setup, managed CLI or local queues there.
Cloud finishing requires the sandbox tools.

## Scope and continuity

Use this workflow for an explicit short drama or a scripted scene that needs
continuity across scenes or episodes. A standalone story with dialogue alone
can stay with its current production workflow. For a script alone, use
[Video Script](../pixverse-video-script/SKILL.md) and stop at the text.

1. Identify the requested scene or episode. Carry over the accepted cast,
   wardrobe, props, location, relationships, last action and exact lines by
   speaker. Keep the selected project, references and Canvas target.
2. Before writing, use [Cinematic Prompt](../pixverse-cinematic-prompt/SKILL.md)
   for an eligible new segment or a full rewrite. Pass the original brief and
   continuity facts without drafting an episode first. Respect its exclusions,
   including audio and video references, even on direct invocation.
3. Keep edits to a segment written by Cinematic Prompt with that Skill. For
   other local edits keep the original writer. Use the latest accepted version
   for production. Do not rewrite it again, change the format or impose an
   ending. If only the prompt was requested, deliver it and stop.
4. Check the final state against the next approved scene. Flag a mismatch
   without rewriting it. Generate only the requested scope under the existing
   media workflow. Preserve submitted task IDs.

## Installed Command

Before running helper commands, resolve the absolute plugin root from this `SKILL.md` path: it is two directories above this skill directory and contains `scripts/pixverse-runtime`. In every new shell session, set:

```bash
PIXVERSE_RUNTIME="<absolute-plugin-root>/scripts/pixverse-runtime"
```

Run helper commands through `"${PIXVERSE_RUNTIME}"`. Do not assume the user's current working directory is the plugin checkout, and do not bypass the installed wrapper with a module invocation.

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

Read:

- `../../skills-shared/prompt-craft.md`
- `../../skills-shared/audio-craft.md`
- `../../skills-shared/model-routing.md`

## Optional vertical episode format

For an open brief that specifically calls for a fast vertical serial, consider
one conflict, one reversal and one to three characters. A hook, confrontation,
reveal and cliffhanger can fit 8–15 seconds in 9:16. Use these suggestions only
when compatible with the brief, before drafting. Preserve requested pacing,
runtime, framing, dialogue and open endings. A 30-second landscape episode
stays 30 seconds and landscape.

## Genres

- revenge reveal
- CEO romance power flip
- family betrayal
- rebirth/second chance
- hidden identity
- contract marriage
- workplace humiliation reversal

## Character Rules

For a series, apply [character-asset reuse](../pixverse-creative-routing/SKILL.md#reuse-existing-character-assets).
Reuse suitable supplied or accepted character references and continue the episode. Invoke
Character Sheet only for requested asset creation/revision or a concrete missing input
within the authorized scope, then return its references to this workflow. Consistency
alone does not require another sheet or a repeated character-selection step.

## CLI Shape

For an episode with character references, bind the accepted images as identity and
wardrobe inputs for the relevant shot. For example:

```bash
pixverse create reference --model seedance-2.6 --quality 1080p --duration 15 --aspect-ratio 9:16 --images ./accepted-character.png --prompt "..."
```

For a shot generated from text alone:

```bash
pixverse create video --quality 1080p --duration 15 --aspect-ratio 9:16 --prompt "..."
```

Use the first compatible model for previews and final shots. Prefer PixVerse V7 1080p, then Seedance 2.6 1080p. Apply `../../skills-internal/pixverse-seedance-prompt-enhance/SKILL.md` only for Seedance. Preserve the workflow's creative controls.

For acted lines, follow [Audio Craft](../../skills-shared/audio-craft.md) before
motion. Prefer Seed Audio 1.5 dialogue references with the approved cast images
and keep the native video soundtrack through the edit.

## Quality Checks

- Preserve character identity, wardrobe, prop state and the previous scene's exit.
- Check each line against its speaker, wording, language and order.
- Respect the approved timing, framing and ending.
- For a requested cliffhanger format, check that the hook and reversal read
  visually and the dialogue fits the available time.