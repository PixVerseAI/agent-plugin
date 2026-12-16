---
name: pixverse-music-video
description: "Make a simple music loop, quick dance clip or music-video teaser. For song analysis or original music video direction use PixVerse Pro MV."
---

# Music Videos

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For cloud finishing, follow `../../skills-shared/cloud-sandbox.md` when the sandbox tools are callable. Before paid generation or allocation, verify the live routes for required processing, QA, media and sidecar delivery. Reuse media and QA steps with confirmed cloud equivalents for required desktop helpers. Do not run desktop setup, managed CLI or local queues there.
Cloud finishing requires the sandbox tools.

For song analysis, a directed music video or a revision of one, continue with [Pro MV](../pixverse-pro-mv/SKILL.md). Keep simple loops and quick teasers here.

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

The music owns the edit. Visuals should have a repeatable grammar, not random pretty shots.

Read:

- `../../skills-shared/audio-craft.md`
- `../../skills-shared/cinematography.md`
- `../../skills-shared/exploration-patterns.md`
- `../../skills-shared/model-routing.md`

## Fast Path

1. Identify track mood, tempo, lyric theme, and format.
2. Choose MV mode.
3. Generate a visual board.
4. Render a 8-15s loop or teaser.
5. If music is needed, generate it as a separate asset.

## MV Modes

- **Performance:** singer/band/dancer as anchor.
- **Lyric world:** visual metaphors follow the lyrics.
- **Dance:** choreography and body motion lead.
- **Visual album:** abstract mood, texture, symbols.
- **Narrative fragment:** one emotional beat, not a full plot.
- **Loop:** seamless social visualizer.

## Prompt Anchors

Include:

- tempo feel
- color system
- performance or no-performance rule
- camera rhythm
- recurring motif
- audio relationship

## CLI Shape

Music:

```bash
pixverse create music --model music-2.6 --prompt "..." --instrumental --json
```

Default to auto-duration music. Cut, loop, fade and duck locally to the edit length.
For an explicitly requested generation target or another music model, follow the
current model contract in `../../skills-shared/audio-craft.md`; measure the returned
track before setting the picture timing.

Video:

```bash
pixverse create video --quality 1080p --duration 15 --aspect-ratio 9:16 --prompt "..."
```

Use the first compatible model for previews and final shots. Prefer PixVerse V7 1080p, then Seedance 2.5 1080p. Apply `../../skills-internal/pixverse-seedance-prompt-enhance/SKILL.md` only for Seedance. Preserve the workflow's creative controls.

## Make It Yours

Pick one visual law and hold it:

- all scenes seen through reflections
- singer never appears directly
- every cut follows a color change
- motion always moves toward camera
- lyrics become physical objects

## Quality Checks

- first frame matches track promise
- motion has rhythm
- visual motif repeats
- no random montage drift
- audio asset and video concept can actually be combined