---
name: pixverse-character-sheet
description: "Character design: create reusable character sheets, expressions, turnarounds and identity references for consistent scenes, animation or episodic video."
---

# Character Sheets

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For cloud finishing, follow `../../skills-shared/cloud-sandbox.md` when the sandbox tools are callable. Before paid generation or allocation, verify the live routes for required processing, QA, media and sidecar delivery. Reuse media and QA steps with confirmed cloud equivalents for required desktop helpers. Do not run desktop setup, managed CLI or local queues there.
For direct MCP operations, read `../../skills-shared/mcp-workflow.md` and follow the MCP scope below.
Do not execute the local setup, queue, filesystem, QA or finishing instructions below on the direct MCP route.
Script-only work needs no login or tools.

### MCP Scope

Generate character sheets and views from shared identity references. No sheet slicing, exact layout, file assembly or continuity guarantees.

List accessible workspaces or inspect the current selection. Switch only to the user's explicitly requested workspace using the freshly verified expected_current_workspace_id. This does not authorize spending or team administration.

## Recognize the subject and choose the layout

When another workflow needs continuity, pass back suitable existing files or IDs with
their reference roles. If it needs one missing view, use the accepted identity reference
to create just that view within the authorized scope and return it to the owning workflow.

For a requested sheet or turnaround, choose the layout from the subject, medium and views:

- Resolve the creative brief before account checks or generation. Follow the user's
  requested medium even when the reference uses a different medium.
- For an ordinary human requested in photographic/live-action style, use **photoreal
  three-view wardrobe** by default.
- For illustration, anime, stylized 3D, creatures, or characters defined by a mask or
  exoskeleton, use **general five-view design**. Preserve actual anatomy and attached
  equipment; a photoreal creature still uses this branch and remains nonhuman.
- Honor requested views. A photoreal human explicitly requested in five views uses
  **photoreal five-view**; do not change the ordinary three-view default.
- If a human could plausibly take either style and the conversation has not resolved
  it, ask one structured question (or present numbered choices if unavailable) in the user's language, offering “2D/3D character
  design” and “Photoreal human”. Wait for the answer. Reuse prior answers; if the user
  requests both, produce both relevant layouts without asking again.
- For a prompt-only request, return the selected English prompt and stop.
- For props, retain the original prop brief: front/side/top views, materials, scale,
  logo/mark placement, wear and immutable details. Do not apply a human wardrobe
  template to an object. Adapt a general five-view layout only when those views
  are explicitly requested and meaningful for the subject.

## Use the matching PE

| Mode | Full English source translation | Executable template |
|---|---|---|
| `general-five` | [general-five.full.en.md](./references/general-five.full.en.md) | [general-five.compact.en.md](./references/general-five.compact.en.md) |
| `photo-three` | [photo-three.full.en.md](./references/photo-three.full.en.md) | [photo-three.compact.en.md](./references/photo-three.compact.en.md) |
| `photo-five` | [photo-five.full.en.md](./references/photo-five.full.en.md) | [photo-five.compact.en.md](./references/photo-five.compact.en.md) |

Read the matching full translation and executable template when using a mode.
The compact templates remove repetition to respect the current Sunburst 5,000-character
submission precaution; the full translations remain the semantic source. Keep all
mode-critical geometry, color targets and lighting in executable prompts.

- General/photoreal five views: 72% bodies + 28% close-ups; front, true left side,
  rear, front head/shoulders, matching-direction left profile; #7A7C7D gray with only
  the documented #636566–#8C8E8F overall variation; 5200K frontal-overhead softbox at
  about 40 degrees. Preserve source art style, intrinsic colors and anatomical sides.
- Photoreal three views: three equal independent columns centered at 1/6, 1/2, 5/6;
  front portrait, front outfit with the ENTIRE head AND neck removed, rear full body;
  preserve the specified portrait/body size percentages and full-body alignment.
  Uniform final-image #626767 background, upper front-right neutral soft light,
  rear-left soft cast shadows and complete neckline construction.
- The five-view document permits a restrained global background gradient. Do not
  carry over the earlier all-flat/no-gradient repair prompt into that branch.
  Do not transfer source-background halos or lighting into either branch.
- Photoreal five-view person selection and physically connected prop restrictions
  belong to that template; preserve them when this mode is requested.

## References and prose inputs

Read [references/identity.md](./references/identity.md) when maintaining an identity.
Use accepted source images as actual generation references, with their roles recorded.
The source determines identity/wardrobe/style, while the selected PE determines layout
and studio. Existing sheets depict repeated views of one identity, not multiple people.
For a requested style conversion, replace every source-style or rendering-preservation
clause in the assembled prompt with the requested target medium. Retain identity, anatomy,
wardrobe, props, view count and layout constraints. A three-view human PE must not humanize a creature or object.

For a requested chapter, treat the prose as source material. Separate chapter evidence
from invented appearance, and retain established character references for comparisons.
Do not import identities or plot details from later chapters without authorization.

Read the selected compact template directly and add the user's subject and reference roles.
After all edits, count the characters in the exact prompt to be submitted, including the
subject, reference roles, spaces and line breaks. Apply the route limit from
`../../skills-shared/prompt-budgets.md` (5,000 characters for Sunburst, or a smaller
documented limit). If over budget, condense repeated wording and recount. Preserve
the user's identity, references and requested views; if the constraints still do not fit,
pause before submission and clarify priorities. Prompt-only work needs no account,
command execution or image generation. For image requests on MCP, use the
declared image scope and the shared MCP workflow. Use the CLI workflow below only when the execution gate selected the managed CLI.

## Installed Command

Before running helper commands, resolve the absolute plugin root from this `./SKILL.md` path: it is two directories above this skill directory and contains `scripts/pixverse-runtime`. In every new shell session, set:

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
preflight and delivery contract; use that contract for Canvas delivery.

For ordinary creation or editing, read `../../skills-shared/cli-workflow.md` before
executing this workflow. It contains the existing account-aware routing, paid-work
confirmation, progress, preview and project-handoff rules. Studio and Production are
not prerequisites. The shared account, confirmation and direct-medium rules govern the
examples and defaults below. Read the gateway only when writing manual CLI commands or queue specs.


Read:

- `../../skills-shared/extended-capabilities.md#reference-information`
- `../../skills-shared/prompt-craft.md`

Read `./references/identity.md` for accepted reference images, supported view evidence
and consistent identity, wardrobe and scene roles across generated shots.

## Quality Checks

- all views describe the same character/item
- no extra unwanted characters
- face and outfit are stable enough
- sheet is useful as future reference
- memory maps name -> task id, absolute local path, provider URL, and role