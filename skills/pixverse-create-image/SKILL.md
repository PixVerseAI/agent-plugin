---
name: pixverse-create-image
description: "Image generation: create or edit a still image with PixVerse, preserving requested references, model and format. Use for a direct image deliverable."
---

# Create Images

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For cloud finishing, follow `../../skills-shared/cloud-sandbox.md` when the sandbox tools are callable. Before paid generation or allocation, verify the live routes for required processing, QA, media and sidecar delivery. Reuse media and QA steps with confirmed cloud equivalents for required desktop helpers. Do not run desktop setup, managed CLI or local queues there.
For direct MCP operations, read `../../skills-shared/mcp-workflow.md` and follow the MCP scope below.
Do not execute the local setup, queue, filesystem, QA or finishing instructions below on the direct MCP route.
Script-only work needs no login or tools.

### MCP Scope

Generate or revise still images with owned identity references. Query live capabilities, check the account, submit each agreed composition and deliver every output. Preserve requested text without guaranteeing exact typography or pixel layout.

List accessible workspaces or inspect the current selection. Switch only to the user's explicitly requested workspace using the freshly verified expected_current_workspace_id. This does not authorize spending or team administration.

Preserve the requested subject, reference roles, layout and format. Describe the visible result clearly. For still images, explicitly select `gpt-image-2.6-sunburst` at `1440p` with `high` detail; for advertising images, prefer `2160p` (4K) with the same detail. For GIFs, preserve a requested supported frame size. If no size was requested, use the selected interface’s GIF default. Preserve explicit user parameters; do not rely on tool-schema defaults. Use separate requests for independent compositions; do not introduce video tasks.

For explicitly requested Midjourney V8.2 (`midjourney-v8.2`) or Niji V7 (`midjourney-niji-v7`), check the global catalog. Use a prompt of up to 1,024 Unicode characters without embedded command flags, up to four reference images, 1080p and a fixed ratio. Use the available raw, stylize (0–1000) and variety (0–100) controls. Omit seed. Verify separate operation support before offering a variation or upscale. For Nano Banana 3, Krea 2/3 or Kling Image 4.0, read the exact model's quality, reference and background options before submission.

For execution, read `../../skills-shared/execution-surface.md`. It selects the supported CLI or MCP branch, checks account and quality requirements, and preserves submission identity through delivery.

When the requested result is a new or replaced placement in an existing PixVerse website, return the completed asset and its receipt to [Web Design](../pixverse-web-design/SKILL.md) for embedding and acceptance of the revised HTML. For a standalone asset request, complete normal media delivery.

# Create Images

Answer requests for ideas or prompts in text. If creation intent is unclear, ask
before account lookup or generation. Once the user asks to make an image, compose
the prompt from the brief, choosing ordinary lighting and framing where unspecified.
Keep a standalone still or an edit here. An explicit sheet or turnaround
request goes directly to [Character Sheet](../pixverse-character-sheet/SKILL.md).
Supplied character references alone do not request another sheet.
Use [Creative Routing](../pixverse-creative-routing/SKILL.md) only when the owner
is unclear. When another Skill selected this step, reuse its references, keep its recipe
and return the result to it.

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

Use image generation for standalone stills and as a control layer before video.

For one explicitly requested new standalone still, use the shared contract's
one-call `route queue` with `--standalone`. Omit it for edits, boards, sets and
production steps. Bind a supplied subject or style image with `--reference`.
Read `../../skills-shared/prompt-craft.md` for complex composition
or prompt repair; read `../../skills-shared/model-routing.md` for a custom model,
unfamiliar parameters or route comparison. The supported default needs neither lookup.
Read `../../skills-shared/capability-priority.md` when the image is part of a video pipeline.

For reference roles, image edits and reusable product/brand inputs, read
`../../skills-shared/extended-capabilities.md` before composing the request.

## Common Outputs

- visual territory boards
- product hero stills
- storyboard sheets
- character sheets
- item/prop references
- locked logo/title/final-frame plates
- posters, KVs, book covers, album covers
- game/UI mock screens

## Default Command

Use this default for ordinary final stills, previews and intermediate control art:

```bash
pixverse create image --model gpt-image-2.6-sunburst --quality 1440p --detail-level high --aspect-ratio <ratio> --prompt "..."
```

Here `1440p` is the CLI's 2K tier, while `high` controls rendering detail. For advertising
images, including ad posters, campaign KVs, product hero/banner images and ad control
plates, prefer `--quality 2160p` (4K); keep `--detail-level high` and all other requested
parameters unchanged. Pass `--quality 2160p` to an image `route queue`, or set it explicitly
in a manual image queue. Do not reduce control boards to 1080p/medium. Respect an explicit
user override and use the shared capability/fallback rules if 4K is unavailable.

For a GIF, use an interface that exposes GIF output and its supported frame sizes.
Omit the size when the user leaves it unspecified.

Free/Basic or model-entitlement failure pauses for the subscription/fallback choice in
`../../skills-shared/quality-policy.md`. Only after the user accepts fallback:

```bash
pixverse create image --model gemini-3.1-flash-lite --quality 1080p --aspect-ratio <ratio> --prompt "..."
```

Nano Banana 2 Lite does not accept GPT's detail-level flag. Other image families remain
available when explicitly selected; verify their own supported parameters. Read
`../../skills-shared/pixverse-cli-models.md` for Flare/Sunburst's expanded detail/ratio
choices and Seedream's model-specific quality and reference limits. Use a manual
queue for explicit models outside the automatic route helper's image families.

Use uploaded images with `--image` or `--images` when they define the subject, product, character, logo, or layout.

## Image Before Video

Use suitable supplied or accepted images for the controls below. Consider generating
a still first only when a required control is missing and the user has authorized it.

- subject identity matters
- product packaging matters
- text/logo must land exactly enough to inspect
- the user wants multiple concepts
- video would be expensive to explore blindly
- a storyboard frame, title card, final packshot, UI plate, or character sheet will control later video

## Video Control Roles

Label stills by role before using them downstream:

- identity/product anchor
- storyboard opening frame
- style reference
- exact text/logo/UI plate
- prop/wardrobe/vehicle sheet
- negative example or rejected route

Do not send an asset sheet as an I2V opening frame when a proper storyboard frame is needed; generate or choose the shot frame first.

## QA When Requested

Standalone images deliver directly after generation and download, with no automatic visual inspection or QA command. If the user requests review or a specialized workflow explicitly requires an anchor check, assess only the requested fit, crop, subject, text or logo constraints.