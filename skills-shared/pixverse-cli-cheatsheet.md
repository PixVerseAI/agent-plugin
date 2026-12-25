# PixVerse CLI Cheatsheet

Use this for command syntax. Read `./pixverse-cli-contract.md` for the current managed
runtime and execution rules, or `./pixverse-cli-models.md` for model alternatives.
`"${PIXVERSE_RUNTIME}" pixverse capabilities create <mode> --model <id> --json` is authoritative
for Create parameters and needs neither login nor network. Canvas discovery is live
and authenticated: `"${PIXVERSE_RUNTIME}" pixverse capabilities canvas --json`. Use command
`--help` or `"${PIXVERSE_RUNTIME}" doctor` for command/setup detail.

Apply `./quality-policy.md` for creative defaults, V7 and Seedance prompt preparation and membership choices.

## Agent Rules

## Setup

```bash
"${PIXVERSE_RUNTIME}" setup status
"${PIXVERSE_RUNTIME}" doctor
"${PIXVERSE_RUNTIME}" bootstrap --yes
# Only when login is needed; a version upgrade does not require reauthorization.
"${PIXVERSE_RUNTIME}" pixverse auth login --json
"${PIXVERSE_RUNTIME}" pixverse auth status --json
"${PIXVERSE_RUNTIME}" doctor
```

`bootstrap --yes` installs or refreshes `pixverse@latest` in the plugin-owned runtime and accepts any version meeting the minimum reported by doctor. Do not use `npm install -g pixverse` for this plugin.

## Creation Command Fragments

For a one-off paid task, wrap the command fragment first:

```bash
"${PIXVERSE_RUNTIME}" route queue projects/<slug>/queue.json --project <slug> --kind <image|video> --membership-tier auto --prompt "..." --preflight --format markdown
```

For an explicitly approved board-to-video shot whose board does not need an intermediate selection:

```bash
"${PIXVERSE_RUNTIME}" route queue projects/<slug>/queue.json --project <slug> --kind video --intent final --mode board-to-video --board-prompt <board-prompt-or-file> --prompt <video-prompt-or-file> --preflight --format markdown
```

For long prompts, save a prompt file first and pass the file path to `--prompt`:

```bash
"${PIXVERSE_RUNTIME}" project prompt <slug> hero-video --kind video --text "..."
"${PIXVERSE_RUNTIME}" queue write projects/<slug>/queue.json --project <slug> --id hero -- pixverse create reference --model seedance-2.6 --quality 1080p --images ./hero.png --prompt projects/<slug>/prompts/hero-video.txt
```

For a dependent task, append it after the task it references. PixVerse-generated assets must stay inside the provider media store via `{{board.path}}`; do not feed their public URLs back into PixVerse, because that downloads and re-uploads the file and can hit the model’s upload limit. Direct user assets can still be local paths or external URLs. Placeholders are also treated as dependencies, and legacy internal `.url` placeholders are normalized to `.path` when loaded. The queue does not probe every internal reference before submission: only an explicit, pre-submission PixVerse image-limit error causes the generated image to be cached locally and retried once through the CLI's built-in local-image resize path.

```bash
"${PIXVERSE_RUNTIME}" queue append projects/<slug>/queue.json --id film --label "Reference film" --preflight --format markdown -- pixverse create reference --images "{{board.path}}" --prompt "..."
"${PIXVERSE_RUNTIME}" queue graph projects/<slug>/queue.json
```

The following `pixverse create ...` lines are queue `cmd` fragments or the command after `--` in `queue write` / `queue append`. Do not run these fragments directly for paid generation.

```bash
pixverse create image --model gpt-image-2.6-sunburst --quality 1440p --detail-level high --aspect-ratio 9:16 --prompt "..."
pixverse create video --quality 1080p --duration 15 --aspect-ratio 9:16 --prompt "..."
pixverse create video --quality 1080p --duration 20 --aspect-ratio 9:16 --prompt "..."
pixverse create video --model flux-3.0 --quality 1080p --duration 10 --aspect-ratio 2:1 --audio --prompt "..."
pixverse create reference --model wan-3.0 --quality 1080p --duration auto --audios ./voice.wav --prompt "Animate to the supplied speech..."
pixverse create video --model seedance-2.6 --quality 1080p --image ./frame.png --prompt "slow push-in..."
pixverse create reference --model v6 --quality 540p --images ./char.png ./prop.png --audio --prompt "@image1 holds @image2... This video should not generate any music, background music, score, melody, rhythmic bed, or trailer-style musical hit. Only generate synchronized sound effects and environmental ambience for what is visible in the shot."
pixverse create transition --model seedance-2.6 --quality 1080p --images ./first.png ./last.png --prompt "..."
pixverse create transition --model pixverse-v7 --quality 1080p --images ./first.png ./last.png
pixverse create video --model kling-4.5-preview --image ./first.png
pixverse create transition --model kling-4.5-preview --quality 480p --duration 10 --images ./first.png ./last.png
pixverse create reference --model seedance-2.6 --quality 1080p --videos <video_id> --duration 5 --aspect-ratio auto --prompt "continue..."
pixverse create reference --model seedance-2.6 --quality 1080p --videos <video_id> --duration auto --aspect-ratio auto --prompt "change..."
pixverse create upscale --video <video_id> --quality 2160p
pixverse create voice --model seed-audio-1-5 --text 'Calm English voice. Say “Welcome home.”'
pixverse voice presets --model speech-2.8-hd --language zh --json
"${PIXVERSE_RUNTIME}" subtitles clean projects/<slug>/prompts/narration.srt projects/<slug>/prompts/narration.clean.srt
"${PIXVERSE_RUNTIME}" subtitles inspect projects/<slug>/prompts/narration.clean.srt
"${PIXVERSE_RUNTIME}" subtitles style --format force-style
"${PIXVERSE_RUNTIME}" subtitles voice-queue projects/<slug>/prompts/narration.clean.srt projects/<slug>/voice-queue.json --project <slug> --segments-dir projects/<slug>/prompts/tts-segments --model seed-audio-1-5 --language zh
pixverse create voice --model speech-2.8-hd --voice-id <preset_voice_id> --text "..."
pixverse create voice --model speech-2.8-hd --voice-id <preset_voice_id> --text ./projects/<slug>/prompts/narration.txt
pixverse music models --json
pixverse create music --model music-2.6 --prompt "..." --instrumental
pixverse create music --model lyria-3-pro-preview --prompt "Instrumental cue inspired by these references" --image ./mood-1.png ./mood-2.png --instrumental
```

Lyria 3 Pro supports image references, instrumental mode, and auto lyrics; put lyric-like instructions in `--prompt` because Lyria does not support a separate `--lyrics` value.

## Project Slugs, Deadlines, And Idempotency

Three rules that have each already cost real credits. Read them before any large batch.

### `--project` takes a slug, not a path

```bash
"${PIXVERSE_RUNTIME}" queue run projects/<slug>/queue.json --project projects/<slug>   # WRONG
"${PIXVERSE_RUNTIME}" queue run projects/<slug>/queue.json --project <slug>            # right
"${PIXVERSE_RUNTIME}" queue run projects/<slug>/queue.json                             # better: let the spec say
```

A path-like `--project` is now rejected. It used to be folded into a slug, so `--project projects/foo`
silently wrote to `projects/projects-foo/` -- a parallel project tree nobody looks in. Four completed,
billed videos (1152 credits) were stranded there. `--project` may also no longer contradict the
`project` field inside the spec.

The `projects/` tree is resolved by walking **up from the current working directory** to the nearest
`.git` / `pyproject.toml` / `README.md`. Run pixverse-runtime from a different directory and the same slug lands in
a different tree. `queue run` echoes `project_path` and `repo_root` -- read them; do not assume.

### `--deadline-seconds` is one clock for the whole queue

It is **not** a per-task timeout. It is a single wall-clock budget for the entire batch, evaluated once
before polling starts. Default **1500s (25 min)**. When it expires, every unfinished task is done being
waited on -- however many are left.

Set it explicitly for anything large:

```
--deadline-seconds = ceil(tasks / video-concurrency-slots) * 900 + 600
```

**Measured anchor:** a 44-task v04 batch took **5047s of wall clock (84 minutes)** -- 3.4x the default.
Run that batch on the default and the tail of the queue is guaranteed to be abandoned mid-flight.

Hitting the deadline says nothing about any individual task. A task that was already submitted has
already been **billed**, and PixVerse keeps working on it after pixverse-runtime stops watching. Such tasks are now
recorded as `deadline_unresolved` (outcome unknown) and listed in `pending-reconcile.jsonl`
for a free status check with `queue reconcile`. Only tasks that were never submitted -- which cost nothing -- are
recorded as failed (`deadline_not_submitted`).

### Recovering tasks the queue lost track of

```bash
"${PIXVERSE_RUNTIME}" queue reconcile <slug> --dry-run   # list what would be re-checked
"${PIXVERSE_RUNTIME}" queue reconcile <slug>             # re-check and append recovered results
```

Free and read-only; spends no credits. Use it after a deadline, a crash, or a Ctrl-C. It re-checks every
task that was submitted but never reached a terminal state and **appends** any recovered success to the
manifest. It never rewrites an existing line. Do not conclude a video is lost until you have run it.

### Idempotency: reruns are free, edits are not

pixverse-runtime injects `idempotency-key = sha256("<spec project>:<task id>:<command>")[:32]`. PixVerse dedupes on
that key.

- **Rerunning the same spec unchanged after a deadline or crash does not charge you again** -- the key
  matches and the original task is returned.
- **Changing one character of the prompt changes the key, and that is a new paid generation.** So is
  renaming the task id or the project. Retry first, edit second -- never both at once, or you pay for a
  new task and cannot tell which change mattered.

## Status And Assets

```bash
pixverse task status --ids 123,456 --type video --json
pixverse task status 123 456 --type video --json
pixverse task wait 123 --type video --json
pixverse asset info 123 --type video --json
pixverse asset download 123 --type video --dest ./projects/<slug>/assets/videos
pixverse asset list --type image --json
pixverse account usage --type used --limit 20 --json
```

For invoices, map usage `video_id` to generated task ids and sum all matching `credits` rows. A single task can have more than one usage row, and `asset info` may omit or under-specify cost.

## Useful Defaults

| Need | Good starting point |
|---|---|
| Explicitly accepted image fallback | `gemini-3.1-flash-lite`, `1080p` |
| Explicitly accepted video fallback | `v6`, `540p` |
| Intermediate video-control board | `gpt-image-2.6-sunburst`, `1440p` (2K), `detail-level=high` |
| General final still | `gpt-image-2.6-sunburst`, `1440p`, `detail-level=high` |
| Alternate final still | Nano Banana 2 / Pro, `1440p` |
| Advertising images and ad control plates | Prefer `gpt-image-2.6-sunburst`, `2160p` (4K), `detail-level=high`; preserve explicit user choices |
| Explicit high-resolution delivery | `2160p` when requested; general non-ad control boards remain `1440p` |
| Fast video draft / preview | PixVerse V7 1080p, then Seedance 2.6 1080p |
| Serious reference-heavy video | PixVerse V7 1080p, then Seedance 2.6 1080p |
| 16–30s / automatic duration-framing / 10–30 image references | Check PixVerse V7 first, then Seedance 2.6 at 1080p. Preserve sound intent. |
| Product / brand / automotive hero | GPT Image 2.6 Sunburst board (2K/high normally; prefer 4K/high for advertising) -> first compatible reference model |
| Broad native alternative after user choice | `v6`, capability-checked quality |
| Vertical social | `9:16` |
| Product / UI / poster boards | image first, then video from selected board |
| Character consistency | reference mode with explicit identity anchors |
| Film/trailer synced SFX/ambience | Seedance 2.6 uses prompt sound directions without an audio flag; specialized sound QA only when required |
| Voiceover | Prefer `seed-audio-1-5`. Use preset TTS when a specific voice ID is requested. |
| BGM | `music-2.6` instrumental unless lyrics matter; assume auto-duration, trim/fade/loop locally |

## Failure Classes

| Signal | Agent response |
|---|---|
| auth/login error | Run `pixverse auth login --json`, open its emitted URL in Codex IAB, and do not retry blindly |
| membership/entitlement required | Do not rewrite the prompt or retry; show the subscription link and wait for upgrade or explicit v6 540p / Nano Banana 2 Lite fallback consent, then re-preflight |
| insufficient balance | Stop paid generation and explain where it stopped |
| concurrency/queue | Wait, poll slots, retry later |
| CLI exit code `7` | Concurrency limit; wait for a slot and retry the same intent |
| prompt too long | Shorten prompt, keep identity locks |
| parameter invalid | Fix flags/model compatibility |
| moderation/rejected | Offer a revision or replacement reference and wait for the user’s choice |
| timeout | Check task status and asset library before declaring lost |
| `submit_timeout_unknown` | No task id returned, but the request may have reached PixVerse. Do not retry automatically; inspect account usage/assets and the recorded idempotency key before spending again |
| `deadline_unresolved` | Submitted and billed; outcome unknown, NOT failed. Run `queue reconcile <slug>` before retrying, or you pay twice |
| `deadline_not_submitted` | Never submitted, so never billed. Safe to rerun the same spec |
| generation_failed with a reference stack | Suspect an input image, not the prompt. Bisect the stack by removing one image at a time; change nothing else |

For template discovery, preview selection and creation, use
`../skills/pixverse-template/SKILL.md`. Templates own their models and settings;
the queue retains all typed output receipts for recovery and local delivery.
