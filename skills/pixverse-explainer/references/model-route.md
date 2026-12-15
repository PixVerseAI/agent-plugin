# Faceless Video Model Route

| Layer | Default | Command shape |
| --- | --- | --- |
| Style key, cast, stages, props | GPT Image 2.6 Sunburst 2K/high | `pixverse create image --model gpt-image-2.6-sunburst --quality 1440p --detail-level high --aspect-ratio <ar> [--images <style-key> …] --prompt <file>` |
| Animated blocks | PixVerse V7 first, then Seedance 2.5, 1080p, 10s | `pixverse create reference --quality 1080p --duration 10 --aspect-ratio <16:9 or 9:16> --images <stage> <cast…> <props…> --prompt <file>` |
| Narration | speech-2.8-hd, one locked voice, speed 0.95–1.05 | `pixverse create voice --model speech-2.8-hd --voice-id <id> --language <code> --speed 1.0 --text <file>` |

For advertising image assets, prefer `--quality 2160p` (4K) with the same high detail;
keep the video parameters unchanged and preserve explicit user choices.

"GPT Image 2.6 Sunburst 2K/high" means `--quality 1440p --detail-level high`; its aspect ratios are
1:1, 16:9, 9:16, 4:3, 3:4, 3:2, 2:3, 2:1, 1:2 and 21:9. These follow the shared defaults
in `../../../skills-shared/quality-policy.md`; its membership, balance and confirmation gates apply unchanged. An explicit user model
choice wins. Recheck `"${PIXVERSE_RUNTIME}" pixverse capabilities create <mode> --model <id> --json`
when a parameter is not already established in this task.

Compose the queue with explicit `queue write` / `queue append` commands so every block
carries its own references and prompt file; pass earlier PixVerse outputs by provider
`path` (`{{style-key.path}}`). The filled block template is already the finished
video prompt. Keep its shot grid, timings and wording if enhancing for Seedance.

Use current quotes for the selected model and each required block. Do not use
past Seedance charges to price V7. If the first block is unaffordable, compare
compatible options and ask before changing the plan. Do not assume a paid retry.

## Gemini Omni Flash (on request)

`gemini-omni-flash` works with the same block template: `create reference`, 720p only
in the observed contract, explicit 3–10s duration, `16:9` or `9:16`, at most 5 images
and 1 video, no `--audio`, `--no-audio`, `--task-type` or `--off-peak` flags. Compact
the block's references into five images during planning. Report 720p as 720p.

## Audio

Blocks ask for diegetic foley only. Narration is generated separately and mixed in the
edit; inspect each clip's own audio and drop any stray speech or music before mixing.

## Comparing workflows

For a same-provider skill comparison hold video model, resolution, duration, aspect,
image model and voice constant and let each workflow author its own script and prompts.
Keep installed skill text, public showcase films and actual generation receipts
distinct when describing what was tested.
