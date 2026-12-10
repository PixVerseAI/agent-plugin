# CLI Workflow Contract

Before local execution, read `./execution-surface.md`. When CLI is structurally unavailable,
use the supported MCP branch and stop before the local instructions below.


Use this compact contract with the selected public workflow. Studio and Production
are not prerequisites. Resolve the absolute plugin root from the installed Skill path:
two directories above the Skill directory. In each shell session set
`PIXVERSE_RUNTIME="<absolute-plugin-root>/scripts/pixverse-runtime"` and invoke
`"${PIXVERSE_RUNTIME}"` from the user's working directory. Do not assume the current
directory is the plugin checkout.

Read `./quality-policy.md` for every image/video route. Before Seedance 2.5 queue composition,
apply `../skills-internal/pixverse-seedance-prompt-enhance/SKILL.md` to the actual prompt.
Check the actual submitted text with [prompt budgets](./prompt-budgets.md), preserving
the selected recipe's complete shot plan when compacting repeated wording.

## Simple Image Or Video: Two Execution Calls

Use one direct requested-medium task for a simple, single-beat prompt. Never silently
add a paid image, storyboard or extra variant to a video request. Preserve explicit
model, aspect, duration, count and reference choices. Exact subject/product locks or
multiple scenes need the relevant production workflow and `./cli-workflow-details.md`.

If an explicit model is outside the automatic route helper's supported choices,
read `./model-routing.md` and `./pixverse-cli-contract.md`, inspect
that model's offline contract, and use `queue write`. The automatic defaults must
not replace a requested H3 Max, Kling 4K, Seedream or other supported model.

1. Prepare and preflight in one fail-fast host tool call:

   ```bash
   "${PIXVERSE_RUNTIME}" route queue projects/<slug>/queue.json --project <slug> --kind <image|video> --membership-tier auto --prompt "..." --preflight --format markdown
   ```

   Add `--intent draft` for a requested quick preview; use `--intent final` for a final
   still or high-fidelity result. Account-aware routing prepares GPT Image 2.6 Sunburst
   2K/high or Seedance 2.5 1080p. For advertising images, prefer adding `--quality 2160p`
   to `route queue --kind image`; retain high detail and explicit user choices.
   Free/Basic pauses for the upgrade/fallback choice; it never silently downgrades. It already checks setup,
   login, membership and balance. Do not separately call setup status, doctor, account
   info, route recommend, model lists or capabilities for a supported default route.
   Add `--reference` for each supplied anchor; do not silently discard references.

2. Briefly state the planned work and continue automatically under the default policy.
   Keep model/parameters, prompt preview, queue path and balance in the preflight record;
   it is not an exact price estimate. Only effective `require` asks for batch approval.
   Before submitting, follow **Paid Work And Recovery** below. Then run one long-lived call:

   ```bash
   "${PIXVERSE_RUNTIME}" queue run projects/<slug>/queue.json
   ```

   Keep the same command session alive while the CLI submits, groups status checks,
   downloads and reconciles credits. Do not run task status or ledger queries beside it.
   Yield/poll the host session at 20–30 seconds; give meaningful updates within 45 seconds.
   A slow submission remains in flight: never launch a duplicate request.

## Deliver Directly

Show each absolute `local_path` as soon as stderr says `Local preview ready` or the
final JSON returns it. Deliver ordinary images and single video clips from those local
files. Trust the generated result: do not load quality playbooks, open images for
inspection, sample frames, run `qa project` / `qa inspect`, or wait for a quality report
by default. Do not route through Delivery merely to finish an ordinary generation.

Use the returned result and ledger for a short recap. Generation success and file
delivery are not a claim that visual quality, exact resolution or audio was verified.
Do not invent checks or regenerate for speculative flaws. A reported generation or
download error still needs truthful handling. Credit reconciliation stays in the
running command; no extra QA/ledger query or handoff command is needed for this simple path.

This targets two execution calls, plus needed skill reads and host-session waits.
QA remains available when the user requests it or a specialized workflow explicitly
requires named checks. In that case read `../skills-internal/pixverse-agent-quality/SKILL.md`
and perform those checks only. For multi-stage production or a requested handoff,
batch `"${PIXVERSE_RUNTIME}" project handoff <slug> --stage <stage-name> --format markdown` with the
relevant stage work; do not add a compulsory completion stage to simple generation.

## Paid Work And Recovery

Use [generation confirmation](./generation-confirmation.md) for automatic generation
and the optional per-batch confirmation preference.

- Preflight every paid batch. For ordinary batches and bounded repairs under effective
  `skip`, give a brief progress update and proceed with the agreed deliverable.
- For a paid replacement of a confirmed failed task, wait for the user to choose the
  retry or revision before submitting, including under `skip`. Use `--run-if-allowed`
  for a replacement only after that choice.
- If the user asks to confirm spending or control cost, record project `require` before
  the next submission. Under effective `require`, obtain approval for the prepared
  batch and pass `--confirmed` to `queue run`. Under `skip`, an explicitly chosen
  replacement runs with the ordinary queue command. Offer “Allow future generation”
  to restore automatic execution. Apply the effective project or global preference.
- For ordinary batches, `--run-if-allowed` may combine preflight and execution under
  the automatic policy. It preserves setup, balance and effective confirmation checks.
- On `authentication_required`, read `./web-handoff.md`, run
  `"${PIXVERSE_RUNTIME}" pixverse auth login --json`, open the emitted URL in Codex IAB, then doctor.
  If an authenticated MCP connection is present, first use [MCP CLI login](./mcp-cli-login.md)
  to repair the isolated matching account without copying credentials.
- On `membership_route_required` / `membership_required`, do not retry or rewrite the
  prompt blindly. Stop, show the clickable subscription link and wait for upgrade or
  explicit fallback choice. Follow `./quality-policy.md`; then show a fresh preflight.
  Read `./web-handoff.md` before subscription or workspace browser handoff.
- Unknown submission results remain unresolved; recover by task ID, never resubmit
  blindly. If a requested download fails, retry the free download with `"${PIXVERSE_RUNTIME}" pixverse asset download <task-id>
  --type <image|video> --dest <project-assets-dir>`; do not run QA or regenerate to repair delivery.

## Read More Only When Needed

- Explicit Canvas project/node: `../skills-internal/pixverse-agent-canvas/SKILL.md`
  governs bound approval and cloud preview. A directory binding alone does not select
  Canvas. Do not apply automatic queue downloads, local QA or credit reporting there.
- Multi-stage production, complex control, batches, custom models or uncertain routes:
  `./cli-workflow-details.md`, then the relevant expert references. For manual CLI
  commands or queue specs, read `../skills-internal/pixverse-agent-gateway/SKILL.md`.
- Continuation: `"${PIXVERSE_RUNTIME}" project resume [hint] --format markdown` first. Use portfolio
  only for ambiguity. Read `../skills-internal/pixverse-agent-project-memory/SKILL.md`
  when decisions, references, preferences or rejections should carry forward.
- Generated media and project state belong under `projects/`. `route queue` already
  persists the queue and route intent; simple tasks need no separate project-init stage.


## Failed generations

Use the creation panel's public failure title and next action when available. For a confirmed input error, identify the actionable field or reference. For an unapproved generation, offer to revise the affected shot or replace a supplied reference. Never reveal provider messages, review categories or rules, speculate about an infringement, or infer refunds from a balance. For an unexplained failure offer a fresh submission or revision. Preserve completed shots, pause dependent work and ask before submitting a replacement. For an unknown status, timeout or preview error, recover the existing task by ID without generating again.
