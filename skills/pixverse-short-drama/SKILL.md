---
name: pixverse-short-drama
description: "Short drama: develop scripted scenes with recurring characters, dialogue coverage, continuity and separately scoped generation batches."
---

# Short Drama

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For cloud finishing, follow `../../skills-shared/cloud-sandbox.md` when the sandbox tools are callable. Before paid generation or allocation, verify the live routes for required processing, QA, media and sidecar delivery. Reuse media and QA steps with confirmed cloud equivalents for required desktop helpers. Do not run desktop setup, managed CLI or local queues there.
Cloud finishing requires the sandbox tools.

## Installed Command

Before running helper commands, resolve the absolute plugin root from this `SKILL.md` path: it is two directories above this skill directory and contains `scripts/pixverse-runtime`. In every new shell session, set:

```bash
PIXVERSE_RUNTIME="<absolute-plugin-root>/scripts/pixverse-runtime"
```

Run helper commands through `"${PIXVERSE_RUNTIME}"`. Do not assume the user's current working directory is the plugin checkout, and do not bypass the installed wrapper with a module invocation.

## CLI Execution

Apply `../../skills-shared/quality-policy.md` to all generated images/videos: GPT Image 2.6 Sunburst 2K/high (prefer 4K/high for advertising),
PixVerse V7 1080p first, then Seedance 2.5 1080p with its prompt enhancement, and an explicit upgrade/fallback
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

Vertical drama is about emotional compression and a clear next-episode hook.

Read:

- `../../skills-shared/prompt-craft.md`
- `../../skills-shared/audio-craft.md`
- `../../skills-shared/model-routing.md`

## Fast Path

1. Pick one conflict and one reversal.
2. Lock 1-3 characters.
3. Write a 4-beat vertical episode:
   - hook
   - confrontation
   - reveal
   - cliffhanger
4. Use 9:16, 8-15s.
5. Use dialogue only if it can be short and readable.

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
pixverse create reference --model seedance-2.5 --quality 1080p --duration 15 --aspect-ratio 9:16 --images ./accepted-character.png --prompt "..."
```

For a shot generated from text alone:

```bash
pixverse create video --quality 1080p --duration 15 --aspect-ratio 9:16 --prompt "..."
```

Use the first compatible model for previews and final shots. Prefer PixVerse V7 1080p, then Seedance 2.5 1080p. Apply `../../skills-internal/pixverse-seedance-prompt-enhance/SKILL.md` only for Seedance. Preserve the workflow's creative controls.

For exact spoken lines, consider standalone voice plus post-editing.

## Quality Checks

- hook visible in first 2 seconds
- characters readable on mobile
- reversal lands
- cliffhanger is visual, not just explained
- no dialogue overload