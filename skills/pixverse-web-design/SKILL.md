---
name: pixverse-web-design
description: "Use when the user selects, @-mentions or names the PixVerse plugin and asks to design or build a website, and for follow-up edits to a previous PixVerse website even without another mention. Use also for read-only review or proofreading of an existing site, including HTML edited outside PixVerse. Build a website, landing page, portfolio or web game in the PixVerse cloud sandbox with PixVerse-generated media. Deliver one downloadable HTML file, with an optional Sites preview."
---

# PixVerse Web Design

## Execution Surface

Read `../../skills-shared/execution-surface.md` before execution. For media operations, prefer a usable managed CLI; local execution follows `../../skills-shared/cli-workflow.md`.
For redelivery or hosting of an existing verified website, use the host's file handoff or Sites tools directly. Start PixVerse preflight only when a requested build, asset recovery or generation needs it.
A new website or a revision that needs a rebuild uses the connected PixVerse cloud sandbox, including on CLI-capable hosts. For a direct edit to verified static HTML, use the host's existing files and local packager. This route needs no PixVerse CLI, account, generation or sandbox session. The normal transport rules still apply to media generation through the individual creation Skills.
For cloud finishing, follow `../../skills-shared/cloud-sandbox.md` when the sandbox tools are callable. Before paid generation or allocation, verify the live routes for required processing, QA, media and sidecar delivery. Reuse media and QA steps with confirmed cloud equivalents for required desktop helpers. Do not run desktop setup, managed CLI or local queues there.
Cloud finishing requires the sandbox tools.

First learn who the site is for and what visitors come to do, then run Hallmark → Frontend Design → Taste in order. Each stage refines the same piece of work, and the final delivery is one downloadable HTML file with production PixVerse media links.

Treat creating the media that carries the design as part of building the site. A user can describe what visitors should see or experience without naming a file or a generator. Use the installed PixVerse image, video, music or voice skill for each placement that calls for original material; each owns its generation scope and transport. Use the PixVerse cloud sandbox for a new web build or a revision that requires rebuilding from sources. A direct edit to a verified static delivery, such as changing its main button label, uses the host’s existing files, local packaging and affected browser checks. Carry that version forward without connecting an account or allocating a sandbox. When a required service or file transfer is unavailable, surface the missing step before allocation. The host handles the local handoff and optional Sites preview.

## Identify Intent

- A new build needs two signals: the user selects, @-mentions or names PixVerse, and asks for a website. Requests for only images, video or music go to the matching media capability; questions about web design get a direct answer. Follow-up edits to the same work can carry context forward without another @-mention.
- When the intent is broad, ask directly: “Who is this site mainly for? What do you most want them to do once they open it?” When a theme already exists, fill only the gaps that most affect the design, such as mood, specified assets or the core interaction. This is Hallmark's intent inquiry, and later stages reuse the answers. While waiting for a reply, review the materials already provided.
- When the brief is complete or the user says “you decide,” state the chosen direction in one sentence and continue. Keep the user's specified language, models, references, quantities, technologies and publishing scope.

## New Build: Run the Three Dependencies in Order

1. Read [Handoffs Between the Three Design Stages](references/design-skills.md) and open the bundled Hallmark, Frontend Design and Taste guides. Apply their design guidance within the PixVerse workflow. Sketch locally. Skip upstream provider setup, external image generation, stock downloads and persistent host hooks, even if a provider key or hook-capable host is available. Use the selected PixVerse account and its normal preflight for generated media.
2. Before choosing a visual style or coding, assess every meaningful section or state against the user's brief. Follow [the section media plan](references/design-skills.md#lay-out-the-page-before-production). When seeing a subject, watching a change or hearing a cue advances the visitor's goal, plan a placement and record the need for PixVerse production when suitable material is unavailable. Keep functional controls and exact data native.
3. Before opening a sandbox or submitting generation, read [Cloud Execution and Media](references/web-media.md) and [Local Delivery and Sites](references/delivery.md), and confirm the cloud can produce and return the files this job needs. If the user requires a hosted website, verify the intended hosting runtime, access scope and support for the primary action before any paid build or media order. If unavailable, obtain agreement on a different deliverable before spending.
4. Select applicable checks from [Website acceptance](references/acceptance.md#first-delivery) while planning. Once Hallmark identifies the main action, initialize Taste's gate before creating any page, using the command in the handoff guide. Initialization records the intended checks. Frontend Design checks provisional placement frames at desktop and phone widths. After delivery preflight, these layout checks and applicable cost confirmation, submit the media orders and implement the page. Taste opens the staged web root and records each required browser observation in the private ledger before packaging. After moving the final HTML alone to a fresh directory, Taste repeats the applicable checks on the delivered bytes. Return defects to the stage that owns the fix.

| Order | Primary design responsibility | Handoff |
|---|---|---|
| 1 · Hallmark | Compose the page before production code or media orders. Draw desktop and phone wireframes showing the main visual, real headings, actions and their reading order. Record what each section must communicate and choose generation, reuse or a native interface. | Two inspectable views of the same design and the placement IDs drawn on them. |
| 2 · Frontend Design | Build the agreed arrangement using provisional frames at the intended sizes. Review both widths, then turn those frames into PixVerse briefs and bind the accepted files to their components. | A runnable layout with its intended hierarchy, responsive order and media triggers. |
| 3 · Taste | Test the staged build and populate the placement ledger before packaging. Reopen the standalone file and compare it with both wireframes. Check the focal point, reading order and the relationship between each action and its visual response, then inspect individual media files in context. | Screenshots or playback evidence at both widths and a retest of any repaired placements. |

For each planned placement, share the desktop and phone wireframes or link an inspectable sketch. Carry the plan into delivery and package every new site with `package_site.py --new-site`, including text-only work. Use one direct-open file for every design. Before spending, agree on a client-side scope if any primary action needs a backend. Continue from a sufficiently clear brief. Pause for design approval when the user requests it.

Choose PixVerse's image, video, music or voice capability according to each placement. When you need other assets such as ambient sound or sound effects, first check what the plugin currently supports. Update the asset manifest as you build, recording purpose, trigger, duration or dimensions, loading behavior and filename. The front end controls playback, sync and interaction.

Keep the same placement ID from design through generation, implementation and review. Carry unfilled placements forward until they are connected or the agreed scope changes. A standalone cover request ends with the image. A cover requested as part of a site is complete when it appears in that site.

Deliver one finished piece by default. Share only the verified .html file. Open it from disk with access to the declared production media and verify its media and key actions. Keep editable sources, the ledger and evidence private. While media is still rendering, keep polling; when you hit a real blocker, explain what is missing, and leave switching models, swapping assets or reducing scope to the user. For an online preview, check hosting support for every required service and verify the primary action at the hosted URL. Communicate any limitation before offering a partial preview.

## Review or resume the current HTML

For a review, proofread or check-only request, select `website.audit` and follow [read-only review](references/acceptance.md#read-only-review). Inspect the current file and return findings. For local edits and media replacements, resolve the current file first and compare its digest with the last accepted record. Preserve intervening edits. Continue from the current bytes using the [revision instructions](references/acceptance.md#revisions).

## Revising an Existing Site

Open the [revision acceptance instructions](references/acceptance.md#revisions) for an edit to this site, including a short follow-up without a plugin mention. Resolve the parent and the affected components from the existing handoff; ask only when the reference is ambiguous. Before any paid replacement-media order, apply [media revision preflight](references/web-media.md#check-the-delivery-path-before-spending): verify that the selected creation route can transfer the actual original output files, at the required types and sizes, into the host's local edit and packaging workspace. A rendered media card alone is not file-transfer evidence. Confirm affected preview and final handoff capabilities before spending. A verified static replacement uses this route without allocating a sandbox. Take the shortest path for each type of feedback:

| Feedback type | Shortest path | Retest focus |
|---|---|---|
| Copy or content | Edit the corresponding text directly | Labels, accessible names, line wrapping on narrow screens |
| Replace a single image, video, music track or voice | Prefer wiring in the replacement file the user provides; if generation is needed, call only the relevant PixVerse capability. Update that placement and the manifest | Whichever of cropping, trigger, duration, and audio-track or caption sync is affected |
| Add, remove, move or resize a media placement | Update the affected section in the desktop and phone wireframes. Frontend Design adjusts the composition and playback logic, then Taste checks the rendered result | Relative scale, adjacent text and controls, responsive order, loading and playback |
| Layout, responsiveness or usability | Taste checks on-device or narrow-screen rendering and fixes the target area | Touch, focus, common widths and existing functionality |
| Visual style | Frontend Design adjusts styles and affected assets; Taste reviews | Existing states and actions remain clear in the new look |
| Interaction, flow or rules | For local changes, first update the existing behavior agreements, then hand off to Frontend Design to implement and retest. When the site-wide direction or visitor goal changes, re-scope from Hallmark, then continue through the next two stages | Main paths, error recovery and existing functionality |
| Publishing or deployment | Reuse the verified build and go through only the Sites delivery flow | Project identity, access scope, deployment status and URL |

Resolve the parent version and verify its digest before editing. Follow [recovery from a delivered site](references/delivery.md#recover-a-delivered-site) for HTML-only or legacy ZIP inputs. Preserve unchanged media and previous versions. [Build and test the child HTML](references/delivery.md#package-and-test-the-deliverable), then return that file. Optional hosting serves the identical HTML.