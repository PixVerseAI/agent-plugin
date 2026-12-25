---
name: pixverse-creative-routing
description: "Resolve overlapping or unclear PixVerse workflows. Prioritize Cinematic Prompt for narrative video writing. Standalone images and ordinary clips go directly to their creation Skills."
---

# PixVerse Creative Routing

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For direct MCP operations, read `../../skills-shared/mcp-workflow.md` and follow the MCP scope below.
Do not execute the local setup, queue, filesystem, QA or finishing instructions below on the direct MCP route.
Script-only work needs no login or tools.

### MCP Scope

Select the installed workflow for the requested deliverable and supplied assets. Reuse accepted character references and hand the brief to the selected workflow. Routing alone requires no account, quote, generation or sandbox; execution follows the selected workflow contract.

For new narrative video with dialogue, route the approved lines through
[Audio Craft](../../skills-shared/audio-craft.md) for Seed Audio 1.5 performance
references before video generation. Keep the generated video soundtrack.

For generated sound synchronized to existing footage, use `pixverse-mini-apps` → `sound_effect_generator` with Seed Audio 1.5. It can supply dialogue, effects, ambience and music together. For independent narration or effects prefer Seed Audio 1.5 in `pixverse-create-voice`. Keep independent songs and instrumentals in the music workflow.

On a host without a desktop, continue into the chosen Skill using its direct
MCP or declared cloud finishing route. Check the actual required operations
before recommending desktop setup. Routing itself never opens a sandbox.

## Start from the requested result

Use the conversation and supplied media. A short request can be complete.
Check the requested result and writing needs first. Choose a production workflow
only if the user wants media.

1. Identify what the user wants **now**. “Think of a cat video” asks for an idea.
   “Write a prompt to generate a cat video” asks for text. Answer both without account
   checks or generation. Respect “show me the plan first” and “don't generate yet”.
   If creation intent is unclear, ask once before any paid work. A reference, a named
   model or a detailed scene description alone does not authorize generation.
2. Before drafting or taking a simple clip shortcut, use
   [Cinematic Prompt](../pixverse-cinematic-prompt/SKILL.md) for a story,
   narrative short, drama or script adaptation needing a complete video prompt.
   Follow its exclusions and keep local edits with the original writer. Use a
   ready prompt unchanged. Prompt-only requests end with text. Return to the
   selected project for production, without repeating this writing step.
3. Keep the selected workflow, Canvas target or clearly matching specialist. Ads,
   multi-shot stories, continuity work and batches retain their production steps
   even when only one final file is requested.
4. For an explicit request like “Make a six-second clip of a cat watching the rain”,
   or a clear follow-up authorizing one standalone still or simple clip,
   go straight to [Create Images](../pixverse-create-image/SKILL.md) or
   [Create Videos](../pixverse-create-video/SKILL.md). A reference image can
   supply the subject. A style word like “cinematic” does not require a storyboard.
5. If the result is genuinely unclear, ask one focused question about the missing choice,
   such as “A still or a moving clip?” If the result is clear but the production workflow
   is uncertain, use the selection rules below.

Preserve stated constraints. Let the chosen workflow fill optional settings and ordinary
creative details. Do not request a full brief, offer a menu of models, or ask for prompt
approval by default. Preserve required creative decisions, spending limits and confirmations.

## Choose the requested workflow

Choose one primary workflow from the requested deliverable, the supplied materials, and what must remain consistent. Load that Skill and continue the authorized work. Routing alone needs no account lookup, quote, generation, or sandbox.

This Skill and its [additional workflows](./references/other-workflows.md) own scene-to-workflow selection. Entry Skills refer unresolved requests here instead of maintaining another scene map. An already selected or clearly matching specialist stays primary; its image, video, or asset subtasks return to it without restarting routing. Check a specific deliverable in the additional workflows before treating it as a generic story, ad, or image.

- For an explicitly selected Canvas project, enter [Canvas](../pixverse-canvas/SKILL.md) and retain its first-confirmation path.
- For editable 3D objects, complex asset reconstruction, GLB previews, retopology or animation of a model, use [PixVerse 3D](../pixverse-3d/SKILL.md). Keep requests for a 3D-looking still or clip with the image or video workflow.
- For song analysis or an original music video, follow [Pro MV](../pixverse-pro-mv/SKILL.md), even for a single passage. Keep quick loops and teasers in [Music Videos](../pixverse-music-video/SKILL.md).
- Treat websites as their own deliverable. A new PixVerse web build requires PixVerse selection or mention plus a website request; follow-up changes to that site retain context. Use the website rows below to distinguish a new build, revision, read-only review, hosting, and redelivery. A web-design question alone needs an answer, not a build.
- For script-only work, use [Video Script](../pixverse-video-script/SKILL.md) or the selected production Skill's script-only branch. Deliver text without generating media.
- Preserve the requested medium, subject, references, style, model, duration, aspect ratio, count, and chapter or shot scope. A character name, "cinematic" style, 9:16 framing, or the first clip alone does not establish a multi-stage production or test intent.

## Reuse existing character assets

Before adding character-asset work, use the supplied and previously selected references for the current chapter or shots. Check only whether they provide the identity, wardrobe, style, and views actually needed; do not add a standalone QA stage merely to route the task.

- When references are sufficient, pass their actual files or IDs and roles into the requested image/video or owning production workflow. Treat accepted assets as completed inputs. A recurring character or a request for continuity is not a request for another sheet, three-view set, or redesign.
- Create or revise assets when the user requests that deliverable, or when a specific required identity/view is missing or incompatible and the asset work is within the authorized scope. Identify that gap; create only what is needed. Do not overwrite or regenerate usable assets to match an internal template.
- Missing access is a recovery problem: try to recover the existing asset or ask for the missing input instead of treating it as permission to generate a replacement.
- A film or episode remains owned by its production workflow. Character Sheet is a bounded asset subtask when needed, then returns the resulting references to the parent. Do not restart completed character stages or ask for the same selection again.

## Match the scene and carry its prompt priorities

| Evidence in the request | Primary workflow | Prompt priorities and boundary |
|---|---|---|
| A requested new or revised character sheet, costume reference, or turnaround; or a concrete missing asset covered by the authorized production scope | [Character Sheet](../pixverse-character-sheet/SKILL.md) | Preserve identity, anatomy, wardrobe, proportions, view consistency, and reference roles. For a requested sheet, use the layout for the subject and requested views. For one missing view, carry forward the accepted references and produce just that view. |
| Existing suitable character references supplied for more images, shots, or episodes | Continue the requested image/video or already selected production workflow | Reuse those references and preserve identity and wardrobe. Apply the reuse rules above; do not route to Character Sheet solely because a character recurs. |
| A portrait, avatar, or single character image without an asset-sheet requirement | [Create Images](../pixverse-create-image/SKILL.md) | Preserve the requested composition and finish. Do not turn an ordinary portrait into a multi-view sheet. |
| Explicit short drama or scripted continuity across scenes or episodes | [Short Drama](../pixverse-short-drama/SKILL.md) | Keep the cast, relationships and exact lines. Delegate eligible prompt writing to [Cinematic Prompt](../pixverse-cinematic-prompt/SKILL.md) once. Limit production to the requested scope. |
| A standalone narrative scene or a connected visual story | [Cinematic Prompt](../pixverse-cinematic-prompt/SKILL.md) for eligible writing, then [Create Videos](../pixverse-create-video/SKILL.md) for requested generation | Preserve the latest prompt, timing, shots and reference roles. For separately generated shots, follow [Production](../../skills-internal/pixverse-production/SKILL.md) for the ordered queue and [Video Editing](../pixverse-video-editing/SKILL.md) for assembly. Keep a single continuous shot intact. |
| A product-led commercial with product fidelity and planned camera work | [Product Video](../pixverse-product-video/SKILL.md) | Lock product appearance, packaging, protected logos/text, selling points, and purposeful camera work. A still ad stays with the appropriate image workflow. |
| A hook-first phone demo of one product feature, viral UGC or a selfie-style social sales clip | [Viral UGC](../pixverse-viral-ugc/SKILL.md) | Open on visible proof. Compare hooks in text, produce one cut by default. A trend adjective alone does not change workflows. |
| A creator-led social ad, extended review, or multi-step product demonstration | [UGC Video](../pixverse-ugc-video/SKILL.md) | Emphasize a credible performance, clear hook, natural demonstration, and spoken timing. Preserve deliberately informal aesthetics. |
| Requested independent variations of a supplied ad | [Ad Variants](../pixverse-ad-variants/SKILL.md) | Separate each intended change from protected performance, timing, text, and audio. Bind each variant to the accepted source and preserve the requested count. |
| Character-driven animation with acted story beats or dialogue | [Create Videos](../pixverse-create-video/SKILL.md) for a standalone scene or [Short Drama](../pixverse-short-drama/SKILL.md) for an ongoing dramatic episode | Apply the same narrative writing rule. Reuse accepted character and world references. Dialogue alone does not require episodic structure. |
| Narration-led animated explanation, documentary, history, or picture story | [Explainer](../pixverse-explainer/SKILL.md) | Follow its narration-to-visible-action, style, roster, timing, and block-prompt recipe. "Animation" alone does not select this workflow. |
| Beat-led typography, graphic choreography, or abstract motion | [Motion Design](../pixverse-motion-design/SKILL.md) | Preserve musical timing, exact text, graphic hierarchy, and motion design. Do not add a dramatic cast or narrative pipeline. |
| Change an outfit, recolor clothing, grade, stylize or recast footage | [Video Restyle](../pixverse-video-restyle/SKILL.md) | Edit the original directly for a single look or local detail. For open-ended replacements ask once about repeated use. |
| Reuse one performance across looks, make green-screen mannequins or neutralize visible identities and scenery | [Video Restyle](../pixverse-video-restyle/SKILL.md) | Offer one shared plate for suitable batches. Reuse an accepted plate. Distinguish a cutout retaining the person from mannequin replacement. |
| Trim, reorder, reframe, retime, caption, or mix supplied footage | [Video Editing](../pixverse-video-editing/SKILL.md); [Captions](../pixverse-captions/SKILL.md) for a caption-only request | Reuse footage and preserve the requested edit and timing. Route a requested generative look change to [Video Restyle](../pixverse-video-restyle/SKILL.md). Uploaded footage by itself is not an edit request. |
| A working website, landing page, portfolio, interactive page, or browser game with PixVerse selected | [Web Design](../pixverse-web-design/SKILL.md) | Establish the audience, main action, information hierarchy, responsive layout, and media placements. Follow Hallmark -> Frontend Design -> Taste, carrying the same brief through all three stages. Use its supported new-build path and deliver the verified standalone HTML; only publish when requested. |
| Changes to an existing PixVerse website: copy, layout, style, interaction, or media replacement | [Web Design](../pixverse-web-design/SKILL.md), revision path | Resume the current version, preserve intervening edits and unchanged media, and change only the requested scope. Verified static HTML edits use the host's files and packager; use a cloud rebuild only when needed. A new site-wide direction can return to Hallmark. |
| Review, proofread, or check an existing website without requesting changes | [Web Design](../pixverse-web-design/SKILL.md), read-only review | Inspect the current HTML and report findings, including files edited outside PixVerse. Do not rewrite, rebuild, regenerate assets, or publish as part of a review-only request. |
| Host, publish, resend, or hand over an existing verified website unchanged | [Delivery](../pixverse-delivery/SKILL.md), website delivery path | Reuse the matching verified HTML. For hosting, verify the intended target, audience, permissions, and primary action with the supported host tools. Do not reopen design, regenerate media, or allocate a build sandbox solely for unchanged delivery. |
| A standalone website cover or hero image, versus replacing a placement inside a site | [Create Images](../pixverse-create-image/SKILL.md) for the standalone image; [Web Design](../pixverse-web-design/SKILL.md) for the site revision | A standalone image request ends with that image. For a site placement, the media Skill supplies the asset and receipt, then Web Design embeds it and verifies the revised HTML. Do not stop at an unconnected media file. |
| Recover, export, package, or hand over an existing result | [Delivery](../pixverse-delivery/SKILL.md) | Reuse the actual project and available files. Do not regenerate or rough-cut an already completed film. Do not promise a native editor project without a supported export. |

For overlapping categories, choose by the governing action: a narrated explanation with animated characters remains an Explainer; a recurring animated drama follows Short Drama; trimming an existing ad is Video Editing; a product landing page is Web Design, even when it contains advertising media. Keep the selected specialist's detailed PE authoritative.

For a large film or unresolved production depth, consult [Production](../../skills-internal/pixverse-production/SKILL.md) only after choosing the owning workflow. Preserve the requested length and scope. For other deliverables, read the additional workflows reference without returning to Studio. If neither source resolves the request, clarify the missing deliverable instead of looping between routers. Production receives the selected owner and only plans its remaining work.

## Consider a matching Mini App

When a request matches a bounded Mini App task, consult [Mini Apps](../pixverse-mini-apps/SKILL.md) before composing an equivalent custom pipeline. Keep an explicitly chosen workflow and any constraints the App cannot preserve.

Useful candidates include one product photo plus selling points for Ad Master, a set of product images/clips for Promo Mix, a reference ad plus replacement product for Product Video Remix, or a specific removal, region edit, resize, lip-sync, or storyboard operation. These are candidates, not promises that an App can create the requested result.

Let the Mini Apps Skill inspect the live catalog, required materials, model options, and supported execution surface. Preserve its quote, submission, polling, and recovery protocol. An App name is not proof of availability or exact source preservation; a grid storyboard is not a reusable character sheet. Do not force generic image/video model defaults onto an App's own contract.

If an App cannot meet the required inputs, preservation, output, or execution conditions, use a suitable supported specialist workflow within the existing authorization, or explain the limitation. Do not bypass the runtime's Mini Apps creation restriction or switch transport solely because a CLI operation is unsupported.

## Hand off the brief and continue

Pass the selected Skill the requested output and scope, references with their roles, immutable properties, intended changes, and already completed or selected assets. Include test/final purpose only when established; do not infer it from clip order or format.

Use the scene's prompt priorities above to select and fill the specialist's own PE. Preserve existing character-sheet templates, Explainer block prompts, source-preserving ad instructions, the Hallmark / Frontend Design / Taste web-design handoffs, and other task-specific recipes rather than replacing them with a generic cinematic prompt.

Before execution, follow [Execution Surface](../../skills-shared/execution-surface.md) and the selected Skill's CLI, MCP, Canvas, or cloud-finishing contract. Model choice and paid execution remain governed by [Model Routing](../../skills-shared/model-routing.md), [Quality Policy](../../skills-shared/quality-policy.md), and [Generation Confirmation](../../skills-shared/generation-confirmation.md). This Skill introduces no new model defaults or approval gates.

If a route explanation helps, give one short sentence in the user's language and proceed when authorized. Load only the chosen workflow and the references it needs. Do not stop at a recommendation when the user asked for execution; a recommendation-only request stops before paid work. Add control assets, variants, additional chapters, or finishing only when required by the requested deliverable and covered by its authorization.