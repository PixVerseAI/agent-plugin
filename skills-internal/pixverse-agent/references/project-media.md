# Reuse an existing take

Use the local runtime for project records and the selected CLI for supported remote
operations. Check installed command help before using extended options. Keep account,
region, workspace, project ID and the last accepted edit version together.

## Find the original

- Start with `project media SLUG --query TAKE` for the local manifest. For an explicit
  Canvas project use `project media SLUG --project-id ID` to read the usage view. Save the
  full JSON once. Add `--since PREVIOUS.json` for a conditional read and compact changes.
  Retain the last full baseline. A filtered list or a delta cannot replace it.
  When the caller cannot be verified, keep local receipts separate from online
  usage. A matching media ID alone cannot establish ownership.
- For an older CLI or when prompts are needed, pass a saved full graph as `--graph FILE`.
  Use the authorized original node for prompt details omitted from the usage view.
  Preserve declared reference order. Edges alone cannot prove the prompt order.
- Attach only this project's Saved exports using repeated `--assets FILE`. Keep the
  same filters and folders between comparisons. For a usage view without upload IDs,
  the runtime may read one matching graph to resolve exact paths against complete
  upload rows. Keep names and paths out of identity guesses. Never label a partial page as complete.
  Report missing sources and incomplete compositions. Check every occurrence before
  replacing a source. For a single trim, select its composition, track and segment ID.
- With extended CLI support, use `pixverse saved items FOLDER --type all --source all --all-pages --json`.
  For live Canvas joins, add `--with-identity` when listed by `saved items --help`.
  Keep folder membership separate when the export or session lacks an account fingerprint.
  For audio, use `--type audio`. Outside Saved, query each needed asset type explicitly
  with `pixverse asset list --type audio --source all --all-pages --json`. Older clients
  require separate create and upload reads. Do not attach an entire account to one project.
- An existing uploaded sound can be added with `pixverse saved add ID --type audio --source upload --folder FOLDER --json`.
  Remove only its membership with `saved remove` and the same flags. Check each result
  and verify unconfirmed changes by reading the folder. Do not delete the asset.
- For requested renames, preview `pixverse asset rename --batch FILE --json`. Use an array
  of objects with quoted `id`, `name`, `type`, `source` and optional `platform`. Compare
  the preview with the requested names before adding `--apply`. Inspect every result.
  Partial writes are possible. Reread uncertain rows before considering another write.

## Compare and trim

Use only selected local files already available in the project. Never download a
cloud preview automatically. A recipe uses a constant integer frame rate and exclusive
out points. Take file paths are relative to the local project. Keep source media intact.

```json
{
  "fps": 24, "project_id": "project", "base_edit_version": 19, "node_id": "scene",
  "takes": [
    {"node_id": "C", "local_path": "takes/C.mp4", "frames": 360, "prompt": "Insert"},
    {"node_id": "A", "local_path": "takes/A.mp4", "frames": 360, "prompt": "Performance"}
  ],
  "selections": [
    {"id": "14", "node_id": "C", "in": 11, "out": 43, "volume": 0},
    {"id": "15", "node_id": "A", "in": 64, "out": 276},
    {"id": "16", "node_id": "C", "in": 310, "out": 337, "volume": 0}
  ]
}
```

1. Run `project compare SLUG recipe.json --output review.html` for a local review page.
   Use action frames to align up to eight takes. Loop a line, switch Listen during
   playback, edit the in and out frames of individual selected clips and check the
   total picture frames before export. Play source range auditions that occurrence
   without the other tracks. Keep the HTML with its relative media files.
2. Use `project cut SLUG selections.json --trim 16 325` to print an editable Canvas patch.
   Replace the sample IDs and version with the selected project and accepted graph version.
   This prints a complete track recipe. Preserve every existing segment and stem when
   targeting an existing composition. Never apply a partial recipe over an existing edit.
   Preview or apply through the guarded Canvas workflow. Reopen and compare sources,
   clip boundaries, timeline and gain. Render only under the normal paid plan.
3. For a separate sound selection use `type: audio`, a unique `id`, a `track` name and
   program frame `at`. Use zero picture gain when replacing that take's sound. Canvas
   needs an independent audio source. Set the take's `audio_node_id` only when it is the
   same recording with matching time origin. Local edits can use video sound directly.
4. For an explicitly local edit add `--local-dir NEW_DIR` to the cut command. Adjust
   `canvas.width` and `canvas.height` to the intended output. The default is 1920 by
   1080. Render with `timeline render NEW_DIR/timeline.json --plan NEW_DIR/plan.json --to preview.mp4`.

## Recover without reshooting

Read the generation, asset and download fields separately. When a path is missing,
refresh metadata by the original ID. Resume the same queue and receipt for interrupted
delivery. Successful tasks stay successful. Check the identity and any pending paid
downstream work before continuing. For an ambiguous submission, reconcile it first.
For a known rejection, preserve the IDs and inspect other accepted takes. Offer the
specific public input revision when available. Obtain consent for a paid replacement.
Only task-specific billing evidence can establish a refund.
