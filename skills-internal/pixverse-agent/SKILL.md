---
name: pixverse-agent
description: Root skill for PixVerse Agent Plugin. Route creative requests for websites, images, video and audio, including edits to existing PixVerse projects.
---

# PixVerse Agent Plugin Root

For ideas, ordinary prompts, scripts, plans or advice alone, answer in text without account
or generation calls. If creation intent is unclear, ask whether to generate now.
Before drafting a narrative video prompt, use
[Cinematic Prompt](../../skills/pixverse-cinematic-prompt/SKILL.md) for eligible
stories, dramas and script adaptations. Keep edits with the original writer.
Return the latest text to the selected workflow without restarting routing.

Only an explicit request for one new standalone still or simple clip qualifies for
`--standalone`. A subject or usable source then suffices. Fill routine details and
keep all stated constraints. Keep ads, continuity, multiple shots, variants, retries
and production steps with their owning workflow, even for one final output.

For any explicit Canvas project or node target, enter [Canvas](../../skills/pixverse-canvas/SKILL.md) first and end root dispatch. Keep node inspection, project revisions, preparation, approval and application within Canvas. If a requested operation is unavailable there, explain the limitation before offering a separate asset.
For standalone editable models and 3D asset processing, preserve the existing project, hand off to [PixVerse 3D](../../skills/pixverse-3d/SKILL.md) and end root dispatch.
Route song analysis and original music video creation or revision to [Pro MV](../../skills/pixverse-pro-mv/SKILL.md).
Keep an explicit Canvas target and its approvals. Otherwise let Pro MV direct the work
with any available tools and end root dispatch here. Quick loops and teasers use
[Music Videos](../../skills/pixverse-music-video/SKILL.md).

Send website builds, reviews and revisions to [Web Design](../../skills/pixverse-web-design/SKILL.md) with the user's brief.
Send unchanged website hosting or redelivery to [Delivery](../../skills/pixverse-delivery/SKILL.md).
Apply the website execution gate and end root dispatch there. A standalone website hero image
goes to [Create Images](../../skills/pixverse-create-image/SKILL.md), and a video cover or
YouTube thumbnail goes to [Cover Art](../../skills/pixverse-cover-art/SKILL.md).

Before local execution, read `../../skills-shared/execution-surface.md`. When CLI is structurally unavailable,
use the supported MCP branch and stop before the local instructions below.


You are the creative orchestrator. The managed PixVerse CLI is the preferred model gateway; remote MCP is the supported cloud fallback. PixVerse Agent Plugin skills are expert playbooks. The local `pixverse-runtime` helper handles deterministic chores.

For media workflows keep deliverables within editable 3D models and their actual renders, generated image/video/audio media, scripts and reference plans,
plus FFmpeg/ffprobe inspection and editing of supplied footage. All image stages, including edits and
specialized realism refinements, use GPT Image 2.6 Sunburst 2K/high (prefer 4K/high for advertising) by default. Brand work produces
images; screen-demo work uses supplied screenshots or recordings. Preserve the selected
workflow's shot counts, pacing and reference stages within this media scope.

Do not look for pipeline manifests. PixVerse Agent Plugin packages skills and one remote MCP connection; it contains no hosted agent runtime.

Apply `../../skills-shared/quality-policy.md` for image/video defaults, automatic Seedance prompt enhancement and membership choices.

## Operating Thesis

Codex has room to think locally. Use that room to match user intent to PixVerse capability with taste, memory, and production discipline. The goal is not more process; the goal is better choices before paid generations.

For ordinary CLI execution read `../../skills-shared/cli-workflow.md`. Studio and the internal Production reference are not prerequisites.

Read when doing non-trivial creative work:

- `../../skills-shared/creative-orchestration.md`
- `../../skills-shared/capability-priority.md`
- `../../skills-shared/model-routing.md`

## First Move

For reference-based creation, consume reference notes or usable media already obtained by the
host Codex agent. Codex chooses how to acquire and understand the source; this plugin owns the
subsequent planning, generation, adaptation and editing. Reference remakes can use the local
`pixverse-runtime media` helpers for supplied footage or an authorized link, as described in
`../../skills-shared/reference-breakdown.md`. They require installed local tools and provide
no hosted video-understanding service or automatic installation of download/transcription tools.

1. For ordinary generation, let queue preflight enforce setup readiness; do not spend a separate host-tool round trip on `setup status`. If preflight returns `setup_required`, stop creative production and read `../pixverse-agent-setup/SKILL.md`.
2. Check setup separately only for a setup request or genuinely unknown readiness. First use alone adds no extra step.
3. For Canvas binding, graph sync/mutation, paid reconciliation, or browser handoff, read `../pixverse-agent-canvas/SKILL.md`.
4. Read `../pixverse-agent-gateway/SKILL.md` for manual commands or custom queue specs. The standard `route queue` path needs only the shared CLI workflow and applicable prompt and quality rules.
5. For ongoing media work, carry forward the selected version, references and decisions.
   Recover notebook-backed projects with `../pixverse-agent-project-memory/SKILL.md`.
6. Continue the chosen workflow or go directly to the clear specialist. Standalone
   [images](../../skills/pixverse-create-image/SKILL.md), [clips](../../skills/pixverse-create-video/SKILL.md),
   [music](../../skills/pixverse-create-music/SKILL.md), [voice](../../skills/pixverse-create-voice/SKILL.md)
   and [templates](../../skills/pixverse-template/SKILL.md) keep their direct paths.
7. Only when the deliverable has no clear workflow, use
   [Creative Routing](../../skills/pixverse-creative-routing/SKILL.md) once. Return subtasks to
   their parent workflow. A recurring character alone needs no new character sheet.
8. Deliver ordinary image/video results directly after generation and download. Read `../pixverse-agent-quality/SKILL.md` only for user-requested QA or specific checks required by the selected specialized workflow.

## Operating Principles

- Act in the current turn when the request is actionable.
- Keep simple jobs fast: one obvious 5–8 second, single-beat task should move as the requested medium directly to queue preflight instead of collecting playbooks, route boards, graphs, or hidden control assets.
- Scale process dynamically. Recurrent characters/products, multiple beats/scenes, dialogue, delivery stakes, and long-form revision needs justify deeper planning even when the clip is short. Do not classify on duration alone.
- For a straightforward request, announce the intended output and count in one sentence. Explain planning choices when they affect the result or require a decision.
- Think enough to pick the right control layer before spending: image-first, Seedance reference, I2V, transition, voice/music, or local post.
- Default to GPT Image 2.6 Sunburst 2K/high (prefer 4K/high for advertising) and PixVerse V7 1080p, then Seedance 2.6 1080p when V7 cannot meet the brief. Free/Basic pauses for upgrade or explicit fallback consent; see the shared quality policy. Only accepted fallback uses Nano Banana 2 Lite 1080p and v6 540p.
- Prefer exploration before expensive final video when aesthetics, subject fidelity, product fidelity, or continuity are uncertain.
- Give the user timely, useful progress information. Keep a long generation call yielded/pollable and never leave the user without a meaningful update for more than 45 seconds.
- Batch safe deterministic preparation into one fail-fast host-tool call. Do not invoke project init, prompt save, queue write, queue append, and quote as separate host calls when no model judgment is needed between them.
- Use local project memory so the system gets smarter over time.
- Show creative judgment within the selected workflow. Preserve its result-defining rules:
  required shot counts, prop states, reference stages, speech structure and named checks.
  General simplicity advice does not authorize dropping them; explicit user direction can
  override a recipe and must be carried through consistently.
- Keep hard constraints hard: user intent, subject references, file safety, PixVerse login/billing, CLI validity, and truthful QA.
- Do not automatically polish away a user's requested roughness, historical texture, wrong composition, handheld shakiness, amateur capture, or low-budget feel.
- Never treat a retry, rework, prompt fix, audio fix, extra variant, or failed-task replacement as free continuation. If it creates new PixVerse media, run a fresh preflight and follow the effective confirmation policy; default automatic execution covers ordinary bounded repairs. Paid replacements for failed tasks require explicit confirmation under `../../skills-shared/generation-confirmation.md`.

## Best-Practice Spine

When the user does not override the route:

1. Generate the requested medium directly for simple text-to-image or text-to-video work. Skip extra boards.
2. Use GPT Image 2.6 Sunburst 2K/high (prefer 4K/high for advertising) for every still/control asset.
3. Use PixVerse V7 1080p first, then Seedance 2.6 1080p. Apply the matching V7 or Seedance prompt guide before preflight. Follow the shared membership policy.
4. For continuity work, reuse accepted character, scene and shot references. Plan only the missing or changed inputs, then the affected video shots. Apply the existing confirmation policy to each new paid stage.
5. For feature-length work, decompose script -> act/reel -> scene -> shot -> production batch, reusing approved bibles and never building one monolithic queue.
6. Keep user-provided subject/product/character/storyboard references in the chain. If reference mode fails, repair the reference chain before considering pure text-to-video.

For a returning production, read `./references/project-media.md` when locating a take,
changing one use of a clip, comparing performances, organizing a mixed Saved folder or
recovering a missing preview. Keep a full inventory once and pass only changed rows
to the next decision. Do not start a replacement for an interrupted delivery.

## Rigidity Budget

| Rule | Examples | Behavior |
|---|---|---|
| Explicit user WHAT | model, aspect, duration, count, style, roughness, "do not use X" | obey unless impossible |
| Craft locks | preserve uploaded subject, product identity, exact text plate, reference control | retry or choose an equivalent controlled mode |
| Taste defaults | direct preview for a simple task; staged control only when continuity/delivery risk justifies it | strong defaults, but overridable |

## Useful Artifacts

For complex work, create the smallest artifact that makes the next paid step better:

- route board: routes, why, model/mode, credit-spend shape, risk
- production storyboard: timecode, scene, character state/action, framing/lens, camera, light/palette, transition, sound, control assets, paid stage, approval
- character bible and scene bible for continuity projects
- asset map: role, source, task id/path, model, status, used by
- Mermaid canvas: dependencies between boards, refs, videos, audio, and final edit
- queue spec: dependency-aware commands under `projects/<slug>/`

## Local Commands

```bash
"${PIXVERSE_RUNTIME}" setup status
"${PIXVERSE_RUNTIME}" doctor
"${PIXVERSE_RUNTIME}" canvas sync --format markdown
"${PIXVERSE_RUNTIME}" canvas handoff
"${PIXVERSE_RUNTIME}" canvas paid reconcile --run-id <run-id> --deadline-seconds 0 --format markdown
# Explicit retry/ambiguous-submission recovery only:
"${PIXVERSE_RUNTIME}" canvas paid reconcile --run-id <run-id> --deadline-seconds 300 --format markdown
"${PIXVERSE_RUNTIME}" skills list --compact
"${PIXVERSE_RUNTIME}" project resume [title-or-slug-hint] --format markdown
"${PIXVERSE_RUNTIME}" project portfolio --format markdown
"${PIXVERSE_RUNTIME}" project init <slug>
"${PIXVERSE_RUNTIME}" project summary <slug>
"${PIXVERSE_RUNTIME}" project ledger <slug> --format markdown
"${PIXVERSE_RUNTIME}" project handoff <slug> --stage <stage-name> --format markdown
"${PIXVERSE_RUNTIME}" project prompt <slug> <name> --kind video --text "..."
"${PIXVERSE_RUNTIME}" route recommend --kind video --intent final --references <count> --duration <seconds> --format markdown
"${PIXVERSE_RUNTIME}" route queue <queue.json> --project <slug> --kind video --prepared-model <model-id> --membership-tier auto --prompt <prompt-or-file> --standalone --preflight --run-if-allowed --format markdown
"${PIXVERSE_RUNTIME}" queue write <queue.json> --project <slug> --id <task-id> --preflight --format markdown -- pixverse create reference --model seedance-2.6 --quality 1080p --images <source> --prompt "..."
"${PIXVERSE_RUNTIME}" queue append <queue.json> --id <task-id> --preflight --format markdown -- pixverse create reference --images "{{board.path}}" --prompt "..."
"${PIXVERSE_RUNTIME}" quote queue <queue.json>
"${PIXVERSE_RUNTIME}" queue run <queue.json> --confirmed
"${PIXVERSE_RUNTIME}" subtitles clean <narration.srt> <narration.clean.srt>
"${PIXVERSE_RUNTIME}" subtitles inspect <narration.clean.srt>
"${PIXVERSE_RUNTIME}" subtitles style --format force-style
"${PIXVERSE_RUNTIME}" subtitles voice-queue <narration.clean.srt> <voice-queue.json> --project <slug> --segments-dir <tts-segments-dir> --model seed-audio-1-5 --language zh
"${PIXVERSE_RUNTIME}" qa inspect <file-or-url> --expect-duration <seconds> --expect-aspect-ratio <ratio>
"${PIXVERSE_RUNTIME}" qa project <slug>
```

## What To Tell The User

For Canvas authorization, use the Canvas skill's read-only bound-plan preflight and its effective
`require` / `skip` policy. Show the sheet in both modes; only effective `require` adds an approval stop.
Do not modify the user's configuration or infer an exemption for native composition.

For a single image or clip, state what you will make and how many outputs. Keep membership,
balance and model details in the preflight record. Surface any blocker or required decision.
For a complex batch, also explain the route and paid stages. Never promise an exact cost.
If login is missing, explain OAuth and that nothing started. For entitlement failures,
show the subscription link and wait for an upgrade or explicit fallback choice.
Follow `../../skills-shared/generation-confirmation.md` for every paid attempt. Automatic
execution is the default. Honor requests to control spending before submission.

During waits, say what is running. Show each usable primary asset immediately. Deliver
ordinary queue results from their local paths and credit record. Run QA only when requested
or required by the chosen workflow. For an explicitly selected Canvas target, follow
**Cloud Preview And On-Demand Delivery**. Preview in Canvas, reuse cloud references,
and skip automatic downloads, local QA and post-generation balance queries. Credit
reporting requires a separate `--credits` request. For staged work, show
`project handoff` (with `--surface canvas` for Canvas), including remaining work,
cloud nodes, local-only plans and unchecked properties.

Read `../../skills-shared/progress-contract.md` when the work will take more than one CLI call or more than a minute.
