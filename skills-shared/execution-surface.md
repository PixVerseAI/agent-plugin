# Choose The Execution Surface

For team billing guidance and connected MCP membership gates, apply
`./chat-membership.md` before any personal subscription or recharge guidance below.

Apply this gate before local setup, paid work, filesystem assumptions or Canvas handoffs.
For website execution, select the operation from the user's requested outcome: new build
(`sandbox.finish`), revision (`website.edit_static` or `website.rebuild`), unchanged
hosting (`website.host`) or redelivery (`website.reissue`). A clear hosting or redelivery
request takes its independent reuse branch without a rebuild or another intent question.
Resolve an unknown operation from the conversation, asking only if it remains ambiguous.
Confirm direct-file support using a sample file URL in the isolated preview. Only
`file_url_preview` verifies the launch mode of the shareable HTML. An HTTP preview
can be used during development;
missing evidence is a check, not an assumption of direct-file support. When hosting is
required in the brief, verify the hosting capability and primary action before paid work.
Unsupported required hosting needs an agreed scope change before a local-only build.
Use actual callable tools and known host capabilities; never infer CLI availability from
"web", "mobile", a browser user agent, an installed skill, or a tool-name substring alone.
The same ChatGPT conversation can have a local executor, a cloud sandbox or only MCP.

| Evidence | Action |
|---|---|
| Reviewing or proofreading the current HTML (website.audit) | Use host file read and the installed packager in read-only audit mode. Inspect the current bytes even if their digest changed. Use an isolated file-URL browser for behavioral checks, reporting unavailable cases as unverified. |
| Returning a verified website or hosting it as delivered | Reissue the digest-matched standalone HTML. Verify source trust, target, audience and deployment authorization before optional static hosting. Convert older multi-file inputs through Web Design before handoff. |
| Editing a verified static website directly with host file, packaging and preview tools | Edit a copy of the digest-matched HTML or its verified source. Package and preview a new standalone file. Use website.rebuild when matching editable sources require a cloud rebuild. |
| The selected Skill explicitly requires cloud execution for the web build | Verify the path from the sandbox to the host for the actual output types and sizes, including the final standalone HTML. Verified byte-identical sources held by the host can fulfill that part of the transfer. Separately verify local packaging, isolated preview and final file handoff. Once those checks pass, use the connected PixVerse sandbox for the build. Apply the normal transport rules to each separate media-generation operation. |
| Cinematic Prompt full writing and recovery | Use connected PixVerse MCP even on desktop. Submit with `enhance_prompt` and recover with `prompt_enhancement_status`. Local edits stay in chat. Return the accepted text unchanged to the production owner. |
| PixVerse 3D modeling, asset imports, processing, preview and delivery | Assess host capabilities first. Use connected MCP for PixVerse 3D even on desktop. Preserve existing assets. No CLI setup for these operations. |
| Pro MV music analysis (`music.analyze`) and its source transfer | Use connected PixVerse MCP on desktop and mobile even with a usable CLI. No CLI probe or local setup is required. Route separate media generation through its own creation Skill. |
| Managed plugin CLI works on a host with supported shell/runtime | Use CLI and the selected skill's existing local contract, even if MCP is connected. |
| Local host can run the managed wrapper but needs login or normal bootstrap/repair | Keep CLI; follow setup. Authentication, low balance, model rejection and generation failures are not transport failures. |
| No shell/executor is available, or the host demonstrably cannot run the managed CLI/runtime | Use callable PixVerse MCP tools for supported outcomes. Do not install a desktop stack in a cloud sandbox. |
| Readiness is genuinely unknown on a host with a permitted shell | Resolve the installed wrapper and use ordinary read-only readiness/preflight once. A nonexistent plugin path, unsupported runtime that cannot be repaired, or unavailable executor is structural evidence. Avoid repeated probes. |
| A submission is in flight, has IDs, or its acceptance is uncertain | Preserve its original transport and request identity. Recover status; do not switch transport or regenerate. |
| No usable CLI and no callable PixVerse MCP tools | Explain that the PixVerse connection must be installed/enabled and signed in. Do not pretend a URL in a manifest is a callable tool. Planning and script-only work can proceed. |

A sandbox Python tool alone does not establish usable CLI: it must have supported runtime,
network, the installed wrapper and a durable authorized account. Never upload CLI credentials
to another executor or copy desktop tokens into chat. Host OAuth owns MCP credentials.
A user prohibition on a transport also takes precedence; do not bypass it by switching.

Once selected, keep the transport for the batch. A structural failure before submission
may choose MCP, after preserving all requested parameters and rechecking cloud scope.
Missing CLI capability for a particular operation does not make the CLI unavailable.

## Desktop Account Continuity

When an authenticated MCP connection and local executor are both available, read
[mcp-cli-login.md](./mcp-cli-login.md) before a new CLI login or first paid desktop batch.
Use its isolated profile, compare account identity and reuse a valid matching login.
A prior in-flight submission keeps its original account and credentials for recovery.
Device authorization keeps CLI work on its selected transport. Music analysis stays on MCP.

## Cloud Scope And Skill Activation

For media post-production, follow [Cloud media sandbox](./cloud-sandbox.md) when the selected Skill declares cloud finishing and the required tools are callable. Generate assets through the connected MCP and apply the Skill's normal creative and QA steps to the sandbox files. Without these tools, follow the direct MCP scope in the selected Skill. Ask before reducing the deliverable. For an explicit Canvas project use the Canvas Skill. When local execution is structurally unavailable, discover the requested action through `canvas_read`. Use one `canvas_apply` with `direct=true` for advertised ordinary edits. Other writes require `canvas_prepare` followed by `canvas_apply`. Keep Canvas on its selected connection. Desktop setup retains its own requirements.

A static plugin manifest cannot dynamically unregister skills per conversation. Inspect the connected tools before promising a workflow.

## Media uploads

CLI JPEG, PNG and WebP uploads allow up to 20 MiB and 4096 px per side after compression. V6 uses 5 MiB and 1920 px per side. Apply the selected model to image inputs, including first frames, transitions and template slots. The CLI video upload limit defaults to 200 MiB per file. The service validates video dimensions. Follow the installed CLI or live MCP limits when they differ. Keep existing provider references and honor stricter slot requirements.
