---
name: pixverse-production
description: Internal production-depth, model-route and planning reference for existing PixVerse workflows. Read only when a selected workflow needs additional scope classification or production scaffolds.
---

# PixVerse Production

Use this when the selected public workflow needs additional production planning. It is not a mandatory router for ordinary generation.

For an explicitly selected PixVerse Canvas project or node, enter `../../skills/pixverse-canvas/SKILL.md`
before the generic production planning below. Do not load this router merely as a prerequisite for
Canvas; use its creative playbooks later only when the Canvas work actually needs them.

Apply `../../skills-shared/quality-policy.md` for image/video defaults, automatic Seedance prompt enhancement and membership choices.

## Installed Command

Before running helper commands, resolve the absolute plugin root from this `SKILL.md` path: it is two directories above this skill directory and contains `scripts/pixverse-runtime`. In every new shell session, set:

```bash
PIXVERSE_RUNTIME="<absolute-plugin-root>/scripts/pixverse-runtime"
```

Run helper commands through `"${PIXVERSE_RUNTIME}"`. Do not assume the user's current working directory is the plugin checkout, and do not bypass the installed wrapper with a module invocation.

The user-facing production workflows live under `../../skills/`. This internal reference preserves the shared planning guidance without adding another public selection step.

Read:

- `../../skills-shared/creative-orchestration.md`
- `../../skills-shared/capability-priority.md`

For a narrative production, use [Cinematic Prompt](../../skills/pixverse-cinematic-prompt/SKILL.md)
when a complete prompt is needed. Carry its latest text and approved shot
boundaries into planning. Match each shot to its references before queuing.
Keep a continuous take intact. Leave writing and local edits with the segment's
writer and preserve the selected workflow. For acted dialogue, plan Seed Audio
1.5 references before motion using [Audio Craft](../../skills-shared/audio-craft.md).
Bind completed takes by shot with `--shot-audio` in story queues.

## Default Creative Spine

Resolve account membership before selecting the spine. `route queue --membership-tier auto --preflight` and `story queue --membership-tier auto --preflight` combine this check with queue preparation; reuse their route instead of hard-coding a model first.

Apply `../../skills-shared/quality-policy.md`: GPT Image 2.6 Sunburst 2K/high (prefer 4K/high for advertising) for stills and control
assets; PixVerse V7 1080p first, then Seedance 2.6 1080p for drafts and final shots. Apply the selected model’s prompt guide
before each V7 or Seedance preflight. Alternative models are deliberate user choices.

Free/Basic and any model-entitlement rejection pause for upgrade or explicit fallback.
Only after consent use Nano Banana 2 Lite 1080p and v6 540p, preserving the production's
references and checking its reduced capability limits. Keep login/balance/approval gates.

Keep supplied references and the requested medium. Simple videos do not acquire an
extra paid board automatically; continuity work still needs separately approved control stages.
Never feed a contact sheet or panel grid as a locked opening frame. Seedance 2.6 can use
one as a semantic storyboard reference, but separate ordered shot images provide stronger
frame control. Apply the prompt-enhancement skill's storyboard/keyframe guidance.

## Dynamic Scope Classifier

Choose the least elaborate chain that still clears the quality bar. Duration is evidence, not the only rule.
Apply [character-asset reuse](../../skills/pixverse-creative-routing/SKILL.md#reuse-existing-character-assets)
before adding control work: accepted references satisfy completed identity stages. Reuse
available assets and create only required missing or explicitly revised inputs.

| Job shape | Default production depth |
|---|---|
| 5–8s, one shot/beat, no continuity or exact-identity lock | one direct video preview |
| short but exact product/character/first-frame fidelity matters | reuse suitable control assets, fill only necessary authorized gaps, then one video |
| 20–90s, recurring character, multiple scenes, dialogue, branded delivery, animation, trailer, or clear revision cycle | film bible, character/scene/look locks, detailed shot table, individual storyboard frames, then video by planned stage |
| episodic or feature-length work such as a 90-minute film | script/version lock, act/reel/scene breakdown, character and scene bibles, mood/look development, scene-level storyboards/animatics, then independently quoted scene or reel batches |

Explain the classification in one or two sentences so the user can see why the proposed chain is proportionate. A 30-second pig-themed animation is a real continuity project: establish the pig character, scene language, and per-shot boards before motion. A 30-second abstract background may still be a simple direct or split-video job.

For serious work, the production storyboard must include timecode, scene, character state/action, framing/lens, camera path, lighting/palette, transition, dialogue/SFX/music cue, control assets, paid stage, and approval status, plus character and scene bibles and a Mermaid timeline.

For a non-obvious route, get the compact default before building the queue:

```bash
"${PIXVERSE_RUNTIME}" route recommend --kind image --intent final --format markdown
"${PIXVERSE_RUNTIME}" route recommend --kind video --intent final --references <count> --duration <seconds> --format markdown
"${PIXVERSE_RUNTIME}" route queue projects/<slug>/queue.json --project <slug> --kind video --intent final --mode board-to-video --board-prompt <board-prompt-or-file> --prompt <video-prompt-or-file> --preflight --format markdown
```

Use `route queue` only when the chain can run without a visual selection checkpoint. If model comparison or board selection matters, generate the boards first and inspect them before video.

For a designed 20–60 second story whose character/scene locks and individual shot boards are already approved, compose the ordered account-compatible shots in one call:

```bash
"${PIXVERSE_RUNTIME}" story queue projects/<slug>/story.json --project <slug> --shot <shot-1-prompt-or-file> --shot <shot-2-prompt-or-file> --shot <shot-3-prompt-or-file> --shot-reference <shot-1-board> --shot-reference <shot-2-board> --shot-reference <shot-3-board> --reference <character-or-world-lock> --target-duration 30 --music-prompt <instrumental-score-prompt-or-file> --audio --preflight --format markdown
```

## Media Router

- still image, visual board, poster, key visual, product still, UI still: `../../skills/pixverse-create-image/SKILL.md`
- moving image, text-to-video, image-to-video, reference, transition, upscale: `../../skills/pixverse-create-video/SKILL.md`
- music, songs, BGM: `../../skills/pixverse-create-music/SKILL.md`
- voice and narration: `../../skills/pixverse-create-voice/SKILL.md`
- standalone SFX: consult `../../skills-shared/extended-capabilities.md` for actual support
- mixing or audio overlay on footage: `../../skills/pixverse-video-editing/SKILL.md`

Read `../pixverse-agent-gateway/SKILL.md` before writing PixVerse CLI commands or queue specs.

## When To Think More

Use extra local reasoning for ambiguous, high-value, multi-asset, or style-sensitive work:

- compare 2-4 routes before paid generation
- build a storyboard table or asset map
- decide whether image-first, reference, transition or local post is the right control layer
- record decisions, rejected routes, and selected assets in project memory

Useful scaffolds:

```bash
"${PIXVERSE_RUNTIME}" project scaffold <slug> route-board
"${PIXVERSE_RUNTIME}" project scaffold <slug> storyboard-table
"${PIXVERSE_RUNTIME}" project scaffold <slug> character-bible
"${PIXVERSE_RUNTIME}" project scaffold <slug> scene-bible
"${PIXVERSE_RUNTIME}" project scaffold <slug> workflow-profile
"${PIXVERSE_RUNTIME}" project scaffold <slug> production-canvas
"${PIXVERSE_RUNTIME}" project handoff <slug> --stage storyboard --format markdown
```

Skip that overhead for an obvious one-shot request.

## Production Playbooks

Keep the already selected public workflow primary. Scene-to-workflow rules live in
[Creative Routing](../../skills/pixverse-creative-routing/SKILL.md) and its
[additional workflows](../../skills/pixverse-creative-routing/references/other-workflows.md).
Consult them only if no owner is established; when Creative Routing sent the job here,
plan the remaining work for that owner instead of routing back.

## Entry Point Rule

Expose existing user-result workflows directly under `../../skills/`. Keep model/CLI mechanics,
project memory and QA references internal. A mode or style that shares one workflow contract
belongs in that workflow's references, not another routing layer.
