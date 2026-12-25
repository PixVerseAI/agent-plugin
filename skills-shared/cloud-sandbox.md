# Cloud media sandbox

Read [MCP workflow](./mcp-workflow.md) before the first service call. Apply its
account, workspace, entitlement, balance, import and paid submission checks. For a
Skill without direct MCP scope, use the installed creation Skills for each authorized
intermediate asset and apply their live capability and submission rules.

## Temporary media transfers

Prefer the owning Skill's direct MCP operation when it covers the complete
request. Without local execution, use this sandbox for required file processing
under a declared finishing route. Check the full path below before allocation.

1. Reuse verified assets in the active workspace. Otherwise import accessible
   attachments or bundled media through the host's file handoff with `import_asset`,
   or authorized public HTTPS media with `import_url`. Confirm `import_status`.
   A package path alone does not transfer bytes. If the host cannot expose the
   file, request an accessible copy or a matching registered asset.
2. Keep ordered typed IDs for model inputs. Only transfer files that need
   processing into the sandbox. Use the completed import URL or an authorized
   download from the same workspace through a supported transfer. Verify that
   the sandbox can fetch it and probe the decoded file. Never invent a URL,
   send credentials, or persist signed links. Never treat an asset ID as a path.
3. Batch adjacent edits and checks into one `sandbox_exec` where possible.
   Use `sandbox_upload` to register files **from** the sandbox for the next
   step or delivery. It does not mount host files into the sandbox. Reuse a
   completed asset ID or import a supplied copy on a later request. Skip
   project storage for disposable transfers and retain receipts for recovery.
   Preserve required editable handoffs for workflows that need them.

## Preflight the complete deliverable

Before paid generation or opening a paid sandbox, confirm the requested outputs
and the Skill's required sidecars, measurements and QA. Inspect the live tool
descriptions and schemas. Require callable account, sandbox_exec, sandbox_upload
and sandbox_close before proceeding. Check the live close schema can close the
task by session_id in the selected workspace.

- **Import inputs when needed.** Require import_asset for a host attachment that
  needs importing, or import_url for a source URL that needs importing, together
  with import_status to confirm readiness. Already usable assets in the selected
  workspace do not need importing. If a required import tool is missing, report
  the affected input as unavailable for cloud finishing.
- **Stop before spending if lifecycle or import tools are missing.** Do not
  submit paid generation for this sandbox workflow or open a session when a
  required tool is missing. Explain the missing capability or unavailable
  input and apply the direct MCP fallback below only if it can meet the request.

- **Register and deliver finished media.** Check that sandbox_upload supports
  deliver with session_id, output_path, media_type and client_request_id. The
  legacy route requires both prepare with a file declaration and complete with
  upload_id, plus sandbox_exec with upload_id and output_path for transfer.
  Confirm the route accepts the requested media type, supports polling with
  import_status if registration can be asynchronous, and has an uploaded-asset
  card or an authorized download or result link that the host can present.
- **Verify specialized processing.** Identify the capabilities required by
  the selected steps, including any desktop helper used by the Skill. Use a
  confirmed cloud equivalent that produces the required output and supports
  the same checks. For example, measured word timing requires real word
  timestamps from an authorized tool or measured input for that take, and a
  way to align them to the script and build the required timeline or anchors.
  Generic FFmpeg and Python availability does not establish those capabilities.
  Use an advertised capability, a verified runtime contract or existing
  measured data before committing to paid generation. Never substitute
  guessed timestamps or a phrase-timing draft for measured word timing.
- **Plan sidecar delivery.** Confirm a supported way to hand over each
  required file, such as a host attachment built from verified complete
  sandbox output, or an authorized file download that supports its type.
  Check whether the user accepts editable text in chat for small text
  artifacts. A checkpoint is a way to resume editing and does not provide
  a direct file download.

If a required capability is missing or unverified, use direct MCP only when
the Skill's declared direct scope satisfies the entire request. Otherwise
explain the limitation before spending and obtain agreement before proceeding
with any reduced deliverable. Recheck the plan if the connected tools or the
requested deliverable changes.

Before the first sandbox command, check the selected account and spendable balance.
Stop if the balance or applicable pricing is unknown. Explain the separate charge
for the session, including idle time. Follow the user's confirmation policy for this
charge even if all inputs already exist. For Pro MV, get separate approval of the
session maximum before opening or reopening a paid session even under `skip`,
including for preparation alone. Budget for the full session maximum (5 Credits
under the current 1 Credit per started two minutes tariff) and count it against the
remaining hard cap. Stop before opening if the live contract cannot enforce the cap,
including when the remaining budget is below the session maximum.

Prepare each authorized asset before the processing step that needs it. Alternate
generation and measurement when a later prompt depends on an earlier result.
For example, measure narration pauses in the sandbox before submitting timed shots.
Before a long generation wait, retain measurements and asset IDs, checkpoint any
needed editable files, and close the current session. Resume with existing assets
and a fresh session only after recalculating the remaining budget and applying the
same preflight and confirmation rules. For independent intermediate requests, use generate_batch and generate_batch_status when advertised. Preserve approval and workspace boundaries, stable request IDs and individual results. Recover pending items instead of resubmitting the batch. Intermediate batch results do not need cards.
Translate desktop FFmpeg, ffprobe and Python operations into sandbox commands. Verify required binaries, fonts and filters. Stage only authorized inputs and keep credentials in the service. Canvas graph operations require Canvas integration. Pass the selected
workspace ID for writes. Batch downloads, edits and final validation in one
sandbox_exec command when there is no decision between stages. Use a fresh UUID per command and keep it for retries. Concurrent chats may
each open a sandbox. Omit session_id for the first command and
reuse its session_id for subsequent work under $HOME. If state is
running, wait poll_after_seconds before polling without command. On completed,
check result.exit_code. The session expires after ten minutes.

When sandbox_upload advertises deliver, send action deliver, session_id,
absolute output_path, media_type and a new stable client_request_id.
The service measures the file, uploads it and registers the asset. For running
deliveries wait poll_after_seconds and repeat the identical deliver arguments.
When import.status is completed, show the final asset once with render_media,
source=uploaded, the correct type and exact import.asset.asset_id, when the
tool advertises uploaded asset support. Card failure is a presentation issue;
keep the original asset and never regenerate or redeliver to repair it. Before closing,
retain the registered asset ID and, if card display is unavailable, resolve an authorized
download or result link using the live tools. If neither is available, report that the
asset was registered but user delivery is incomplete, and return its asset ID. For a pending
import.operation_id use import_status. On a failed import report the error.
For uncertain transfer or completion with an upload_id, recover the existing
upload with complete. Never re-render to check status.

## Deliver sidecars before close

Deliver required captions, timing JSON, and other sidecars through the verified
route before closing. For a small editable text file, sandbox_exec can return its
complete text for a supported host file attachment or for copyable delivery if
the user agreed. Check that the output is untruncated and complete, and preserve
the original format and timing. For larger or binary files, use a supported
authorized file handoff. Treat a checkpoint ID as a project recovery reference.
If a planned handoff fails, report the missing files and any available recovery
reference. Do not report the complete deliverable as delivered.

When sandbox_upload advertises save_project, keep editable files under
$HOME/project. Before closing a task with reusable work, call save_project
with session_id, expected_workspace_id, a fresh client_request_id and an
explicit files list relative to that directory. Inspect the project tree with
sandbox_exec to choose files. Include a meaningful project_name if supported. Select the edit timeline,
subtitles, render script, a manifest of stable asset IDs and relative paths,
and unique edited stems or overlays that would take work to recreate. Save
only the files needed for another edit. Exclude downloaded source media,
delivered final exports, previews, frames, caches, dependencies, logs,
credentials and signed URLs. Skip a checkpoint for disposable work. A bundle
accepts up to 64 files and 64 MiB including archive overhead. Repeat identical
arguments when running. Return the checkpoint_id and expires_at with delivery. The recovery window is
30 days from save. Restoring alone leaves the expiry unchanged.
For a later revision, check the live sandbox_upload schema for restore_project
before opening a paid session. If the checkpoint ID is unknown, locate it with
sandbox_projects before opening. If the action is unavailable or the checkpoint
cannot be identified, explain the limitation and stop before allocation. Match by project name, files and expiry; ask the
user which project they mean if ambiguous. Open a fresh sandbox, then use
sandbox_upload action restore_project with the selected checkpoint ID,
a fresh client_request_id and an empty $HOME/project. Reacquire original
assets by ID. Checkpoint failure should be reported separately from a successful
final delivery. On cancellation save only when the user requested a handoff.

Reuse the current sandbox for consecutive processing steps. Each session’s billable duration
includes idle time and has a fixed ten-minute deadline. Use the settled receipt for the actual charge.
After delivering the requested assets, or on cancellation or terminal failure,
call sandbox_close with the same session_id and expected_workspace_id before
reporting completion. Finish any in-flight sandbox operation first. Retry a
busy close after the operation finishes. If closing is pending, the backend
retries settlement; repeat close with the same session to recover the receipt.
Report charged_credits only after settlement. Start a new sandbox for the next
task. No further sandbox files can be accessed after closure.

For older servers that only advertise prepare and complete, include the exact
final file size in the rendering command's output. Prepare the upload, execute
the returned upload_id with sandbox_exec, then complete and check import_status.
