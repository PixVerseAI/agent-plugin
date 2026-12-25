---
name: pixverse-video-restyle
description: "Restyle existing footage while keeping motion and cuts. Edit clothing or its color, grade footage, stylize or recast directly. For repeated looks, offer a reusable green-screen mannequin reference. Also handle explicit mannequin and identity-neutral performance requests."
---

# Video Restyle

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For cloud finishing, follow `../../skills-shared/cloud-sandbox.md` when the sandbox tools are callable. Before paid generation or allocation, verify the live routes for required processing, QA, media and sidecar delivery. Reuse media and QA steps with confirmed cloud equivalents for required desktop helpers. Do not run desktop setup, managed CLI or local queues there.
Cloud finishing requires the sandbox tools.

When this workflow generates images or video, apply `../../skills-shared/quality-policy.md`:
GPT Image 2.6 Sunburst 2K/high for images (prefer 4K/high for advertising), PixVerse V7 1080p first for video, then Seedance 2.6 1080p with its prompt enhancement,
and a stopped upgrade/fallback choice for Free/Basic or model-entitlement rejection.

Keep what moves; change how it looks. A restyle preserves the source's duration, motion,
performance, camera and cuts while replacing its style, setting, wardrobe, medium or the
subject's appearance. It is not a remake and not a new clip that merely resembles the source.

## Without local execution

Keep the source choice below. For plates and casting follow the
[cloud procedure](./references/mannequin.md#cloud-processing). For ordinary
restyles send compatible references through [Create Video](../pixverse-create-video/SKILL.md)
and use the [cloud sandbox](../../skills-shared/cloud-sandbox.md) for required
media processing and comparison. For grades alone use the editor or sandbox.
Skip desktop commands and queues on this route.

## Installed Command

Before running helper commands, resolve the absolute plugin root from this `./SKILL.md` path: it is two directories above this skill directory and contains `scripts/pixverse-runtime`. In every new shell session, set:

```bash
PIXVERSE_RUNTIME="<absolute-plugin-root>/scripts/pixverse-runtime"
```

Run helper commands through `"${PIXVERSE_RUNTIME}"`. Do not assume the user's current working directory is the plugin checkout, and do not bypass the installed wrapper with a module invocation.

## Mannequin Plates Or Direct Restyle

Choose the source before preparing any generation. Use the conversation and
accepted project assets, including prior answers about future versions.

- **Direct edit.** For a single result such as a garment swap, clothing recolor,
  color grade or one style treatment, work directly from the original footage.
  Skip the batch question and the mannequin pass. Multiple shots in one
  deliverable still count as one result. Preserve the face, set and other
  protected details. Use local grading when it suffices.
- **Open-ended replacement.** If the user wants a new cast, wardrobe, setting or look
  and reuse is unclear, ask once in their language before spending:
  “Is this a one-off, or will you reuse this performance for several looks
  or future replacements?” A one-off continues directly below.
- **Repeated replacements or multiple styles.** If the same performance will
  drive several versions and the original appearance and set can be replaced,
  recommend one reusable green-screen mannequin video. Explain that making
  it adds a paid pass, potentially one task per shot, and each new look still
  needs its own render. Ask whether to use that approach or edit the original
  directly. Wait for the choice before adding a pass, even under automatic
  execution. If declined, use the original for each version. Keep color-only
  batches and edits requiring the original face or location on the direct route.
- **Requested or accepted plate.** For an explicit mannequin request, an
  approved reusable plate, or a request to neutralize people and scenery while
  retaining movement, follow [Video to Mannequin](./references/mannequin.md).
  Reuse a matching accepted plate first. Stop at the plate when that is the
  requested output. For a cutout that keeps the actual person or needs alpha,
  check supported matting tools instead. Clarify which result is wanted if
  “green screen” or “de-identify” is ambiguous.

For a batch, record the chosen source before preparing variants. Use
[Video Variants](../pixverse-video-variants/SKILL.md) for existing project
assets. Keep the requested count and order. Never chain one look into the next.

## Decide What Survives

Inspect the source once with `"${PIXVERSE_RUNTIME}" media probe` and a contact sheet (`media tile
--every 1`). Record duration, aspect, cut times, visible text, speech and which elements are
protected. Write a change sheet: one target change per output, protected elements, and the
acceptance checks. Distinguish:

- **Local grade, crop, retime, overlay**: `../pixverse-video-editing/SKILL.md`, no generation.
- **Look/world/wardrobe/medium change with the same motion**: the generative routes below.
- **Different person doing the same performance**: identity replacement, also below, with a
  supplied or accepted reference person.
- **Motion transferred onto a new character**: check for an explicitly supported motion
  reference. If unavailable, explain the limitation and agree on a new plan before spending.

Explain which route is possible before spending; a candidate route is not proof of exact
preservation. Read `./references/routes.md` for the current capability walls.

## Generate

Compose the queue through the gateway. Check PixVerse V7 first for the exact edit controls. If unavailable, use Seedance 2.6
`create reference` with the source in `--videos`, `--duration auto`,
`--aspect-ratio auto`, `--quality 1080p`, plus identity/style references in `--images`.
Write the prompt as a preservation contract: what the model must keep (every movement,
gesture, cut, framing, timing, untargeted text), then the one change, then the render style
(`../../skills-shared/prompt-kits.md` for wording). Each direct edit binds the original footage. For approved
plate-based versions, bind the same accepted plate to every look. For long sources split by scene with `media cut` and rejoin.

The CLI has no Seedance audio toggle. Plan to restore the original audio at export when
speech or music must survive; changed lip motion can invalidate reuse of original speech.

## Compare And Deliver

Compare source and result on the same contact-sheet grid (`media tile --every 0.5` over the
difficult motions, cut boundaries and text moments). Check full duration, motion fidelity,
identity or style consistency across cuts, and that untargeted text survived. Restore the
soundtrack with FFmpeg when authorized. Report any preservation failure honestly instead of
calling a similar-looking clip a restyle. Repair only the rejected version; accepted outputs
stay. Keep the selected source available for subsequent batches.

## Execution

Read `../../skills-shared/production-brief.md` for reference roles, prompt construction and revisions.
For media execution, follow `../../skills-shared/cli-workflow.md`; load the gateway before manual
CLI commands or queue specs. Local media, script, timeline and graphics commands spend no credits.
Prompt-only work ends with the usable plan and prompts; it needs no account or generation calls.