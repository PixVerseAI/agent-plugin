# MCP Workflow

Before discovery, distinguish “think of a cat video” from “make a cat video now”.
Answer ideas, ordinary prompt requests and planning in chat without account or generation tools.
For model creation and processing follow PixVerse 3D. Use `capabilities(mode="3d")`
and the connected tool schema. Pass asset IDs for processing and task IDs for
3D status, interactive preview and download. Each paid operation needs its own
quote and approved cap. Keep the same UUID for recovery. Never submit a second
job to recover a missing card. The generic image and video rules do not apply to 3D.

For a complete narrative prompt, follow Cinematic Prompt even on desktop.
Check the current workspace and account before `enhance_prompt`. Recover only
through `prompt_enhancement_status` with the original `client_request_id`.
Only released text goes back to the production workflow. Keep local edits in chat.
Respect instructions to wait. If creation intent is unclear, ask one focused question
before running tools.

Use this branch only after `execution-surface.md` selects MCP. Call the host's registered
PixVerse tools directly; never run shell commands, raw HTTP, `pixverse-runtime` or an undeclared cloud executor for direct service operations.
Host OAuth owns credentials. A manifest URL alone does not establish a callable connection.
If tools are missing, enable/connect PixVerse through the host. Authentication errors require
reconnection and an account check, never token extraction or transport fallback.
For browser or local-login handoffs, follow [Browser handoffs](./web-handoff.md).

## Scope And Live Discovery

For direct service operations, follow the selected Skill's **MCP Scope**. For declared sandbox finishing, follow [Cloud media sandbox](./cloud-sandbox.md) and the service checks below. A reduced deliverable requires user agreement. Script-only work needs no login or generation.

Tool names below describe workflow roles; resolve their actual host namespace and live schema.
Use the current tools' descriptions and input schemas for fields, types and required arguments.
Use `capabilities` for the selected image/video mode and model, `audio_catalog` for music or
voice choices, and `template` detail for selected templates. Inspect conditional requirements,
reference support and pagination. Never infer an interface from CLI flags or a remembered schema.
The live contract overrides snapshots; stop on a material mismatch. Check only tools required by
the requested outcome, rather than demanding a fixed tool inventory or count.

For an explicitly selected Canvas project or an explicit request to create one,
follow the Canvas Skill and its MCP playbook. Prefer `patch.apply` for graph edits
that preserve all intended state. Keep snapshot-only changes on `project.snapshot.save`.
Use `canvas_read` for state and batch related reads when supported. For advertised
ordinary edits use one authorized `canvas_apply` with `direct=true`. For spending,
deletion, sharing, publication and other reviewed writes use `canvas_prepare` then
`canvas_apply` with the bound approval key. Preserve the same connection,
workspace and client request ID. Canvas nodes use project preview and on-demand delivery.
The standalone submission, card and download instructions below apply outside Canvas.

Only for an explicit request to generate one new standalone still or one simple
single-shot clip, resolve routine details from the brief and defaults. Keep ads,
continuity work, batches, retries and production steps on their regular workflows.
Check only the selected mode and model. When the host allows
it, read independent capabilities and the current batch's account together. Reuse
those results for this batch while the connection, workspace and inputs are unchanged.
Preserve required imports, any available quote and the confirmation policy below.
Skip unrelated catalog searches, setup probes and planning calls.

## Quality, Account And Spending

Workspace ID 0 (or "0") means personal account mode, not zero credits. An empty
team list, workspace=null, has_workspace=false, or an omitted workspace in account
is normal in personal mode. Read personal member_type and credits.total from account;
ignore placeholder team wallet and cap fields even on older personal responses.
Missing balance is unknown, not insufficient funds. For a real team check both
the team wallet and workspace.spendable_credits for this member. Preserve the exact
decimal ID string as expected_workspace_id on supported new operations; omit only
for personal mode. For a workspace switch, require the user's explicit target. Resolve a team
from `workspace` list (or use `"0"` for personal), then read current immediately before switching.
Pass the exact target string as `workspace_id` and the observed ID as `expected_current_workspace_id`
(personal: `"0"`). If already selected, do not switch. Stop on ambiguity, missing safeguards or
workspace mismatch; never retry automatically. After switching, verify identity and balance with
`account`. Switching changes the shared selection; it does not authorize a paid submission.

Before each paid batch read `account`. Retain identity, member_type, credits, planned output
count and exact parameters. Basic/Free is member_type 0; the known paid levels are 1..11.
Unknown membership or balance stops new submissions. Paid membership alone does not prove
model entitlement. After an upgrade or account correction, refresh the account before continuing.
Use `quality-policy.md` and `mcp-errors.md`; preserve the configured defaults and prompt guidance.
Only explicit fallback consent permits a quality downgrade, with all references retained.
An entitlement or balance rejection stops remaining submissions, without transport fallback.
Audio and template choices require their actual catalog/entitlements, not an invented fallback.
A simple video with unspecified duration defaults to five seconds where the selected mode supports it. For Kling 4.5 Preview use its ten-second default.

Without a user-selected model, check live support for PixVerse V7 1080p first and
Seedance 2.6 1080p second. Preserve explicit settings and references. Resolve this
before submission. Never retry on another model after a rejection.
For each V7 generation, apply `../skills-internal/pixverse-v7-prompting/SKILL.md`
locally before preparing the request or quote. Preserve approved text and the
live schema. This review does not call `enhance_prompt`.

When a quote for one video exceeds spendable credits or the service rejects it for
insufficient credits, follow the one-video comparison in `quality-policy.md`.
Recheck the active balance and member cap. Offer one verified affordable alternative
with the trade-off, or disclose when no price is available. Respect explicit model
choices. Wait for consent and preflight again even under skip. A zero balance calls
for wallet guidance. Unresolved tasks stay on read-only recovery.

Use a live generation quote when the selected operation exposes one. For generation without a live quote, state scope and planned generation count, then proceed
under default skip. A paid replacement for a confirmed failed task requires the user’s explicit choice even under skip. Honor a request to confirm each batch; obtain approval before submitting
under require. A hard generation spending ceiling cannot be guaranteed without a quote: stop
rather than promise it fits. Conversation memory does not set persistent project/global preferences.

## References And Submission

Preserve every supplied reference, its type, order and intended role. Use existing authorized IDs in the selected workspace or
import authorized media through the host's available import tools. Follow their live input schema;
never fabricate attachment download URLs, pass local paths as cloud assets, expose signed source
URLs or fetch private networks. If the host provides no usable handoff, request an accessible source.
Wait for import completion and retain the owned asset ID before submitting dependent generation.
A failed import stops dependents. Importing media does not establish model reference support.

Where the connected service supports team workspaces, use the current member's identity
and only team assets authorized by that service. Shared visibility does not grant permission
to rename, delete, hide, cancel or retry another member's work. Keep the exact workspace
shown during selection. For team creation, import or editing, pass the verified
expected_workspace_id even when optional; if the tool lacks the field, stop.
Workspace selection may be shared across chats, Web and CLI. On a mismatch,
stop and review the selected workspace; never switch automatically, copy media into a
personal space, or change the author identity to bypass a denial. Recover existing tasks
with their original IDs and workspace, without submitting a new generation.


Create a stable unique client_request_id per intended submission and retain its exact arguments
before calling the matching creation tool. Preserve the agreed scope and output count; default to
one output unless the user requests more. Separate compositions need separate prompts/submissions.
Keep ALL returned task IDs, media types, request identities, trace IDs and cost receipts.
Keep IDs as exact strings. Never round IDs through JavaScript Number or confuse owned asset IDs,
generation IDs and editing operation IDs. Deliver every template output, including mixed media.

Immediately after submission returns task IDs, call render_media once for every unique image,
video or audio task on MCP Apps hosts, before waiting for completion. This includes every template output.
Show the accepted task immediately; the same card automatically updates to completion or failure.

## Waiting And Recovery

Keep the original connection, account, region and request identity through recovery. Prefer
read-only generation_status with string IDs, or audio_status for audio, whenever task IDs exist.
Honor the live tools' wait and recovery limits. Queued/processing states are not failures.
Provide progress at least every 45 seconds. At a host deadline, give a pending receipt and resume
existing IDs later. Terminal failures stop dependent tasks.

For an uncertain submission, retain its key and exact payload. Do not change keys, create another
task or assume indefinite idempotency. Use only recovery/replay behavior explicitly supported by
the live tool contract, within its stated validity window; otherwise stop and report uncertainty.
Audio history can help find an owned result, but similar text/model/time alone does not prove identity.
Do not invent a lookup-by-request-key tool. An intentional retry of a terminal failure is a new
paid batch. Obtain the user’s explicit choice before submitting it, even under skip. Preserve the account and scope. Count each accepted receipt once.

## Delivery

This is the plugin's presentation policy: on MCP Apps hosts, live cards are required.
The service's neutral tool descriptions do not relax this plugin's live-card requirement.
Invoke the registered render_media tool; the host renders the tool's registered UI resource.
Do not construct an iframe, execute widget HTML or fabricate local paths.
Keep one card per accepted task; status polling must not create duplicate cards.
A successful status response or a URL does not replace a working card. If the renderer is
unavailable or the host cannot load its UI, explain the actual limitation and use the result URL.
Do not infer lack of UI support merely because the renderer was not called.
Recover a missing card read-only; never regenerate to repair display or download failures.

Use download_media for requested file delivery or expired-link recovery. It returns a temporary
URL, not an automatic local download. Preserve completed outputs through delivery failures.
Only claim properties actually observed; codecs, exact timing, caption sync and local files remain
not_checked without evidence. No automatic shell QA or post-generation balance query is required.

## Template Input Discovery

Before collecting template materials, read `template` detail and its `input_requirements`.
Explain required versus optional media, editable versus required text, slot order and
constraints. For unclear slot names, use the live `example_slot` detail option to inspect
the corresponding input example image; do not infer image contents from its URL.
If unavailable, report that limitation rather than guessing. Examples never become
user inputs automatically. Required images precede optional references in `images` for
ordinary effects; Canvas uses `input_fields` order and `text_values`. Preserve defaults
without asking the user to rewrite them. Follow the template Skill's material checklist.

## Codex Host And Editing Guidance

The direct MCP scope above governs direct service operations. A selected Skill
with declared cloud finishing uses [Cloud media sandbox](./cloud-sandbox.md)
for remote media processing. Its creation Skills govern authorized intermediate
assets, and the same account, balance, import and confirmation rules above apply.
The sandbox guide defines the card exception for explicit intermediate batches.

When local execution is available, follow [MCP CLI login](./mcp-cli-login.md) for optional
device delegation through authorize_cli. This is desktop infrastructure, not a cloud media
workflow or a prerequisite for generation. Never request a redemption secret or host token in chat.

For a Skill with an editing MCP scope, follow [MCP editing](./mcp-editing.md).
Bounded timeline finishing and supplied timed captions use editing operation IDs and render_edit,
not generation IDs or render_media. Generated assets may feed an authorized editing workflow;
for complex media post-production follow [Cloud media sandbox](./cloud-sandbox.md) when available.
