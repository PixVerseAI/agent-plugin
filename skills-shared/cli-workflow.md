# CLI Workflow Contract

Check the requested action before setup. “Think of a cat video” needs an idea,
and “write a prompt to generate a cat video” needs text. Answer without account
lookup or generation. Respect requests to wait or review first. If creation intent
is unclear, ask one focused question before any execution. Use prior context when
the user clearly says to make the agreed result now.

Before local execution, read `./execution-surface.md`. When CLI is structurally unavailable,
use the supported MCP branch and stop before the local instructions below.


Use this compact contract with the selected public workflow. Studio and Production
are not prerequisites. Resolve the absolute plugin root from the installed Skill path:
two directories above the Skill directory. In each shell session set
`PIXVERSE_RUNTIME="<absolute-plugin-root>/scripts/pixverse-runtime"` and invoke
`"${PIXVERSE_RUNTIME}"` from the user's working directory. Do not assume the current
directory is the plugin checkout.

Read `./quality-policy.md` for every image/video route. Before V7 queue composition,
apply `../skills-internal/pixverse-v7-prompting/SKILL.md`. Before Seedance 2.6 queue composition,
apply `../skills-internal/pixverse-seedance-prompt-enhance/SKILL.md` to the actual prompt.
Check the actual submitted text with [prompt budgets](./prompt-budgets.md), preserving
the selected recipe's complete shot plan when compacting repeated wording.

## Simple Image Or Video In One Call

Use `--standalone` only for an explicit request to generate one new standalone still
or one simple single-shot clip. Exclude ads, multi-shot stories, continuity work,
sets, edits, retries, Canvas and steps within a larger production, even if a step
produces one file. Follow the owning workflow and `./cli-workflow-details.md` for
those queues. Keep the normal preflight and submission checks.

When the subject or source is clear, compose the prompt now. Preserve explicit wording, model, format, timing,
sound and references. Use established defaults for omitted settings and infer routine
framing or lighting. Ask only about a missing required input or a choice that changes
the deliverable, scope or authorization. Never silently add a paid image, storyboard
or extra variant to a video request.

Give one short progress update in the user's language describing the result and count.
Follow **Paid Work And Recovery** below. For an authorized, supported default route,
use one execution call once the model and prompt are ready. For video, pass
`--prepared-model` with the exact model used to prepare the prompt. If the model
is unknown, use `route recommend` with the same inputs first. Apply the selected model’s
prompt guide, preserving verbatim prompts. If the route
changes, `prompt_preparation_required` returns the route before writing or spending.
Recheck the brief and prepare for that model. An explicitly named model that differs
from the recommendation needs an explicit-model queue, never an automatic substitution.

```bash
"${PIXVERSE_RUNTIME}" route queue projects/<slug>/queue.json --project <slug> --kind video --prepared-model <model-id> --membership-tier auto --prompt "..." --standalone --preflight --run-if-allowed --format markdown
```

- For a still use `--kind image` and omit `--prepared-model`. Pass requested `--aspect-ratio` and video `--duration`. Use `--intent draft` for a
  requested preview. Default to GPT Image 2.6 Sunburst 2K/high for images and the first compatible video model, PixVerse V7 1080p then Seedance 2.6 1080p.
  Resolve incompatible settings before running the command. Keep explicit model choices. Never switch after an account or balance rejection.
- For image references, repeat `--reference` in the intended order. For a video with
  an exact opening image, use `--mode video` with one `--reference`. For two ordered
  endpoints use `--mode transition`. A V7 transition may omit `--prompt` while retaining
  both frames and the prepared model. A subject or style reference alone uses the
  default reference mode. Use the relevant specialist for unsupported inputs, complex
  production or required control stages.
- Use a new queue path for new work. The command handles setup readiness, account,
  membership, balance and confirmation policy. Skip separate project initialization,
  setup status, doctor, account info, redundant route recommendation, model lists, dry runs and
  quotes for this supported path. Preserve required desktop account pairing.
- If preflight passes and execution starts, keep the same session through submission,
  polling and download. Never follow it with a second `queue run`. Poll the host session
  at 20–30 seconds and provide meaningful updates within 45 seconds.
- If approval is required, show the prepared batch once and wait. After approval run
  `"${PIXVERSE_RUNTIME}" queue run projects/<slug>/queue.json --confirmed` on that same
  queue. If the user only wants a preflight, omit `--run-if-allowed` and stop there.
  An account, entitlement or balance blocker needs its own recovery before execution.
  A positive balance does not establish the price or guarantee that a limit will be
  met. If a spending cap cannot be verified, stop before submission.

If an explicit model is outside the automatic route helper's supported choices,
read `./model-routing.md` and `./pixverse-cli-contract.md`, inspect
that model's offline contract, and use `queue write`. The automatic defaults must
not replace a requested H3 Max, Kling 4K, Seedream or other supported model.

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

The one-call target excludes required Skill reads, setup recovery and host-session waits.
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
