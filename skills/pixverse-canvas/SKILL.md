---
name: pixverse-canvas
description: "PixVerse Canvas: create, open, continue or edit a visual project with connected image/video nodes, references, graph tools, media edits, groups, toolbox content and editor documents. Use for an explicitly selected Canvas workflow."
---

# PixVerse Canvas

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For direct MCP operations, read `../../skills-shared/mcp-workflow.md` and follow the MCP scope below.
Do not execute the local setup, queue, filesystem, QA or finishing instructions below on the direct MCP route.
Script-only work needs no login or tools.

### MCP Scope

Use canvas_read, canvas_prepare and canvas_apply to control an explicitly selected PixVerse Canvas project or create a new one only on explicit user request. Never create a project implicitly. Batch related reads. Prefer patch.apply for lossless graph edits. Use canvas_apply with direct=true for advertised ordinary edits. Use canvas_prepare before spending, deletion, sharing, publication and other reviewed writes. Discover missing actions and node schemas. Bind reviews to the exact workspace, project, revision, inputs and request ID. Follow the Canvas playbook for authorization, recovery and on-demand delivery.

List accessible workspaces or inspect the current selection. Switch only to the user's explicitly requested workspace using the freshly verified expected_current_workspace_id. This does not authorize spending or team administration.

When this workflow generates images or video, apply `../../skills-shared/quality-policy.md`:
GPT Image 2.6 Sunburst 2K/high for images (prefer 4K/high for advertising), PixVerse V7 1080p first for video, then Seedance 2.6 1080p with its prompt enhancement,
and a stopped upgrade/fallback choice for Free/Basic or model-entitlement rejection.


Use this public entry to go directly into the Canvas workflow. Studio is not a prerequisite.

On a host without local execution, go directly to the **Connected Canvas** section of the
canonical playbook linked below. Start with `workspace` current and `canvas_read` actions.
Skip desktop setup and local project files. Use the same connection for recovery.

## Installed Command (CLI only)

Before running helper commands, resolve the absolute plugin root from this `SKILL.md` path: it is two
directories above this skill directory and contains `scripts/pixverse-runtime`. In each new shell
session, set:

```bash
PIXVERSE_RUNTIME="<absolute-plugin-root>/scripts/pixverse-runtime"
```

Run helpers through `"${PIXVERSE_RUNTIME}"`, preserving the user's working directory. Do not assume the current
directory is the plugin checkout or bypass the installed wrapper with a module invocation.

## Direct Canvas Route

1. Confirm that Canvas is the intended work target from the user's request or selected-project
   continuation. An ambient browser tab or an old `.canvas-project.json` alone does not select this
   route. An explicit non-Canvas request keeps its ordinary workflow.
2. Read `../../skills-internal/pixverse-agent-canvas/SKILL.md` immediately. It is the single canonical
   operating contract; follow it for binding, early browser handoff, graph operations, paid-work
   authorization, cloud preview, recovery, and delivery. This entry does not define a second workflow.
3. Before the first browser action, read `../../skills-shared/web-handoff.md`. Use the host's current
   top-level Computer Use/CUA entrypoint when exposed, follow the documentation returned by its first
   call, and apply the Codex IAB-only handoff and unavailable-browser fallback. With a resolved project,
   make the early browser handoff the first visible milestone, not a final delivery step.

Do not load Studio, Production, Delivery, or the full internal root merely to reach Canvas. Load other
playbooks only for a concrete need identified by the canonical Canvas contract. If that contract is
already loaded in this turn, continue from it without repeating initialization or browser handoff.

The canonical **Cloud Preview And On-Demand Delivery** rules override ordinary queue/local defaults
only for this selected Canvas target. Opening or inspecting a project is not permission to mutate or
generate; creating media still follows the canonical preflight and effective confirmation policy.