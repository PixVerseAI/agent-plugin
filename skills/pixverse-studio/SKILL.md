---
name: pixverse-studio
description: "Discover PixVerse capabilities or resolve an unclear deliverable. Keep explicit Canvas and website workflows. A request for one image or a simple clip goes directly to the creation Skill."
---

# PixVerse Studio

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For direct MCP operations, read `../../skills-shared/mcp-workflow.md` and follow the MCP scope below.
Do not execute the local setup, queue, filesystem, QA or finishing instructions below on the direct MCP route.
Script-only work needs no login or tools.

### MCP Scope

Help choose the installed workflow for the requested deliverable. Refer website builds and revisions to Web Design and standalone website images to Create Images. Check the selected workflow for the required finishing environment.

List accessible workspaces or inspect the current selection. Switch only to the user's explicitly requested workspace using the freshly verified expected_current_workspace_id. This does not authorize spending or team administration.

When this workflow generates images or video, apply `../../skills-shared/quality-policy.md`:
GPT Image 2.6 Sunburst 2K/high for images (prefer 4K/high for advertising), PixVerse V7 1080p first for video, then Seedance 2.6 1080p with its prompt enhancement,
and a stopped upgrade/fallback choice for Free/Basic or model-entitlement rejection.


On cloud-only hosts, hand authorized production to the matching Skill with
the original inputs, accepted asset IDs and requested output. Use its direct
MCP steps and declared sandbox processing where needed. Discovery alone
requires no upload or sandbox. For requested connection diagnostics use
[Setup](../pixverse-setup/SKILL.md).

Answer brainstorming, advice and ordinary prompt requests in text without account checks.
If it is unclear whether the user wants media created now, ask one focused question.
For story, drama or script adaptation requests, use
[Cinematic Prompt](../pixverse-cinematic-prompt/SKILL.md) when a complete video
prompt is needed or the user is revising a segment it wrote. Keep the project
and return to the selected workflow. Skip writing for a ready prompt.

For an explicit request to create one standalone still or simple clip with a clear
subject or source, go directly to [Create Images](../pixverse-create-image/SKILL.md)
or [Create Videos](../pixverse-create-video/SKILL.md). Pass through the
brief and references without another intake step. Keep production steps, batches
and revisions with their owning workflow.

For unresolved website, character, narrative, advertising, animation or existing-footage briefs,
use [Creative Routing](../pixverse-creative-routing/SKILL.md) to choose the owning workflow
and its prompt priorities. Skip this extra selection when the workflow is already clear.
Explicit Canvas and website requests keep their direct paths below.

## Installed Command

Before running helper commands, resolve the absolute plugin root from this `SKILL.md` path: it is two directories above this skill directory and contains `scripts/pixverse-runtime`. In every new shell session, set:

```bash
PIXVERSE_RUNTIME="<absolute-plugin-root>/scripts/pixverse-runtime"
```

Run helper commands through `"${PIXVERSE_RUNTIME}"`. Do not assume the user's current working directory is the plugin checkout, and do not bypass the installed wrapper with a module invocation.

For template/effect discovery or creation from a selected template, use
`../pixverse-template/SKILL.md` directly.

For standalone models, GLB uploads, mesh editing, rigging or a real model preview, use [PixVerse 3D](../pixverse-3d/SKILL.md).
For choosing or using a PixVerse Mini App, use [PixVerse Mini Apps](../pixverse-mini-apps/SKILL.md).

## First Move

Route by the requested deliverable. With PixVerse selected, a working website, interactive page or playable browser game goes directly to [Web Design](../pixverse-web-design/SKILL.md). Hand it the existing brief; Hallmark asks any remaining intent questions once. For review or proofreading route the current file to Web Design in read-only mode. A request to insert or replace media in a website stays with Web Design through acceptance of the updated HTML. A request for a standalone website cover or hero image goes directly to [Create Images](../pixverse-create-image/SKILL.md). For a revision, recover the existing site's version and follow Web Design's revision path. An explicit PixVerse Canvas project still uses the Canvas path below.

Canvas first-confirmation fast path:

1. If the user asks to create, open, continue, inspect, edit, sync, or generate in a PixVerse Canvas
   project or shared Agent/Web editor, read `../../skills-internal/pixverse-agent-canvas/SKILL.md` and
   execute its early browser handoff before ordinary preparation. Merely starting a new Codex task is
   not Canvas intent and does not open a browser automatically. This route short-circuits generic
   production routing until the first useful paid confirmation: keep only this Studio entrypoint, the
   Canvas playbook, and `web-handoff.md` on that critical path. Do not also expand production,
   gateway, project-memory, creative-orchestration, or their references unless an unresolved blocker
   or a field needed by that first batch cannot be handled by the Canvas playbook itself. Load those
   playbooks after confirmation or at the later stage that actually needs them.
   Continue to use the Canvas playbook's **Cloud Preview And On-Demand Delivery** contract after
   confirmation. It overrides this entrypoint's queue/local defaults: preview in Canvas, reuse cloud
   references, and do not automatically download, run local QA, or query post-generation credits.
   A directory binding alone never activates that policy. On the direct MCP route use the
   Canvas Skill and its project readback and receipt recovery. For local Canvas continuation use
   `project resume [hint] --surface canvas --format markdown`; use the same explicit surface on
   portfolio and handoff. No local media is required for cloud delivery.
2. For ordinary generation, read the clear or already selected workflow directly. Use
   Creative Routing only when its owner is unresolved.
   Let the chosen workflow apply its execution surface and preflight once.
3. For setup, login or dependency problems, use `../pixverse-setup/SKILL.md`.
4. For project recovery, inspection or file delivery, use `../pixverse-delivery/SKILL.md`.

## Existing Workflows

[Creative Routing](../pixverse-creative-routing/SKILL.md) and its
[additional workflows](../pixverse-creative-routing/references/other-workflows.md)
maintain the shared selection rules. Read them only when the requested workflow is
unresolved. A clear or already selected workflow continues directly; keep the website,
Canvas, setup, and recovery fast paths above.

For unresolved production depth, model-route comparison, or production scaffolds, read
`../../skills-internal/pixverse-production/SKILL.md` only when that guidance is needed.
Read `../../skills-shared/web-handoff.md` before OAuth, subscription, workspace-management
or Canvas browser work.

Existing projects can be recovered in one call:

```bash
"${PIXVERSE_RUNTIME}" project resume [title-or-slug-hint] --format markdown
```

Use `project portfolio` only if several projects may match. For Canvas resume/portfolio/handoff,
select `--surface canvas`; its **Cloud Preview And On-Demand Delivery** contract overrides
ordinary queue/local defaults. A directory binding alone does not activate Canvas.

Prompt enhancement also runs automatically before Seedance 2.6 generation.