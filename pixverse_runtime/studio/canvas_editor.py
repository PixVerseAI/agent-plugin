"""Offline contracts for the optional native Canvas editor commands."""

from __future__ import annotations

from typing import Any

EDITOR_CONTRACTS: dict[str, dict[str, Any]] = {}


def _register(family, names, options, arguments, effect, destructive, project_scoped):
    for name in names.split():
        policy = "read"
        if effect:
            policy = "non_atomic"
            if family in {"tool", "media"}:
                policy = "editor"
            elif (family, name) in {("document", "export"), ("clipboard", "group.download")}:
                policy = "local_output"
            elif family == "document" and name == "save":
                policy = "edit_version"
        EDITOR_CONTRACTS[f"pixverse canvas {family} {name}"] = {
            "options": frozenset(options),
            "descriptions": options,
            "args": arguments,
            "effect": effect,
            "destructive": destructive,
            "project_scoped": project_scoped,
            "policy": policy,
        }


TOOL_RUN_OPTIONS = {
    "--dry-run": "Validate without creating a node or starting a task",
    "--expected-patch-key <key>": "Require the exact patch reviewed with --dry-run",
    "--json": "Output as JSON",
    "--model <id>": "Tool model, when required by the schema",
    "--node-id <id>": "New result node ID, also used for recovery",
    "--params <json>": "Tool parameters as JSON, a file path, or - for stdin | default: {}",
    "--project-id <id>": "Canvas project ID",
    "--source-node-id <id>": "Ready source media node ID. Optional for supported text-only modes",
}
_register(
    "tool",
    "run",
    TOOL_RUN_OPTIONS,
    {
        "tool": "Tool node type from Canvas capabilities",
        "id?": "Canvas project ID (or use --project-id)",
    },
    "mutates_cli_or_remote_state",
    False,
    True,
)
ACTION_OPTIONS = {
    "--json": "Output as JSON",
    "--params <json>": "Request as JSON, a file path, or - for stdin | default: {}",
}
_register(
    "action",
    "project.public.detail publish.detail publish.list category.list model.list toolbox.list "
    "toolbox.detail toolbox.category.list toolbox.tag.list project.list file.download "
    "skill.list skill.detail",
    ACTION_OPTIONS,
    None,
    "",
    False,
    False,
)
_register(
    "action",
    "toolbox.create toolbox.publish toolbox.update toolbox.batch.move toolbox.batch.tag.update "
    "toolbox.usage toolbox.category.create toolbox.category.rename toolbox.category.move "
    "toolbox.tag.create toolbox.tag.update project.share.copy",
    ACTION_OPTIONS,
    None,
    "mutates_cli_or_remote_state",
    False,
    False,
)
_register(
    "action",
    "toolbox.delete toolbox.batch.delete toolbox.category.delete toolbox.tag.delete",
    ACTION_OPTIONS,
    None,
    "destructive_remote_or_local_change",
    True,
    False,
)
_register(
    "action",
    "share.create publish.create project.copy template.create project.cover.update "
    "project.update image.batch-generate image.multi-angle image.lighting image.smart-generate "
    "image.mood-adjust image.intell-erase image.story-board image.schedule-story-board "
    "image.expand image.redraw image.media-enhancement image.remove-background "
    "video.batch-generate video.compose video.compose-to-node video.clip video.frame video.crop "
    "video.cut video.upscale video.depth-map video.analyze video.extract-audio "
    "video.segment-reshoot 3d.batch-generate storyboard-table.batch-generate group.execute "
    "group.execute.cancel group.cancel node.history.apply team.node.lock team.node.renew team.node.unlock "
    "agent.session agent.message agent.respond agent.cancel",
    ACTION_OPTIONS,
    None,
    "mutates_cli_or_remote_state",
    False,
    True,
)
_register(
    "action",
    "template.validate project.detail project.credits.summary project.credits.members "
    "project.credits.records node.history.list team.project.member.list agent.skills "
    "agent.messages",
    ACTION_OPTIONS,
    None,
    "",
    False,
    True,
)
_register(
    "action",
    "project.delete project.snapshot.save",
    ACTION_OPTIONS,
    None,
    "destructive_remote_or_local_change",
    True,
    True,
)
IMAGE_OPTIONS = {
    "--json": "option",
    "--node-id <id>": "Fresh result ID or tile ID prefix",
    "--params <json>": "JSON, file path or - for stdin",
    "--source-node-id <id>": "option",
}
_register(
    "image",
    "crop rotate-mirror annotation quick-split",
    IMAGE_OPTIONS,
    {"project": "required"},
    "mutates_cli_or_remote_state",
    False,
    True,
)
MEDIA_OPTIONS = {
    "--dry-run": "Preview node IDs and request without writing",
    "--expected-key <key>": "Require the reviewed plan",
    "--json": "option",
    "--node-id <id>": "New target ID or multi-cut prefix",
    "--params <json>": "Editor parameters as JSON, file path or -",
    "--reference-node-ids <ids>": "Ordered, comma-separated additional source IDs",
    "--source-node-id <id>": "option",
}
_register(
    "media",
    "image.redraw image.intell-erase image.mood-adjust video.crop video.cut video.analyze "
    "video.segment-reshoot image.smart-generate image.story-board image.schedule-story-board",
    MEDIA_OPTIONS,
    {"project": "required"},
    "mutates_cli_or_remote_state",
    False,
    True,
)
DOCUMENT_GET_OPTIONS = {"--json": "option", "--node-id <id>": "option"}
_register(
    "document",
    "get",
    DOCUMENT_GET_OPTIONS,
    {"project": "required"},
    "",
    False,
    True,
)
DOCUMENT_SAVE_OPTIONS = {
    "--document <json>": "Complete document as JSON, file path or -",
    "--edit-version <version>": "option",
    "--json": "option",
    "--kind <kind>": "video_editor, storyboard_table or 3d_desk",
    "--node-id <id>": "option",
}
_register(
    "document",
    "save",
    DOCUMENT_SAVE_OPTIONS,
    {"project": "required"},
    "mutates_cli_or_remote_state",
    False,
    True,
)
DOCUMENT_EXPORT_OPTIONS = {
    "--camera <id>": "Director camera ID",
    "--format <format>": "mp4, mp3, png or webm",
    "--frame <number>": "Timeline frame for PNG export | default: 0",
    "--json": "option",
    "--node-id <id>": "option",
    "--output <path>": "New output file",
}
_register(
    "document",
    "export",
    DOCUMENT_EXPORT_OPTIONS,
    {"project": "required"},
    "mutates_cli_or_remote_state",
    False,
    True,
)
CLIPBOARD_OPTIONS = {
    "--json": "option",
    "--params <json>": "node_ids for group/storyboard/capture; output directory for "
    "download; tool_id for apply",
}
_register(
    "clipboard",
    "group.copy group.download storyboard.images storyboard.videos toolbox.capture toolbox.apply",
    CLIPBOARD_OPTIONS,
    {"project": "required"},
    "mutates_cli_or_remote_state",
    False,
    True,
)


def paid_editor_path(path: str) -> bool:
    if path not in EDITOR_CONTRACTS:
        return False
    _, _, family, name = path.split()
    return family in {"media", "tool"} or (
        family == "action"
        and (
            name.startswith(("image.", "video.", "3d.", "storyboard-table."))
            or name == "group.execute"
        )
    )


MEDIA_PARAMETER_HELP = {
    "image.redraw": "Editor parameters as JSON, file path or -. Fields: prompt, quality, model, regions",
    "image.intell-erase": "Editor parameters as JSON, file path or -. Fields: model, quality, aspect_ratio, detail_level",
    "image.mood-adjust": "Editor parameters as JSON, file path or -. Fields: target_emotion, model, quality, aspect_ratio, detail_level",
    "video.crop": "Editor parameters as JSON, file path or -. Fields: crop_width, crop_height, crop_x, crop_y",
    "video.cut": "Editor parameters as JSON, file path or -. Fields: cuts (cuts: [{begin_ms, end_ms}])",
    "video.analyze": "Editor parameters as JSON, file path or -. Fields: model",
    "video.segment-reshoot": "Editor parameters as JSON, file path or -. Fields: model, prompt, audio, quality",
    "image.smart-generate": "Editor parameters as JSON, file path or -. Fields: model, quality, aspect_ratio, detail_level, generation",
    "image.story-board": "Editor parameters as JSON, file path or -. Fields: prompt, model, quality, aspect_ratio, detail_level",
    "image.schedule-story-board": "Editor parameters as JSON, file path or -. Fields: prompt, model, quality, aspect_ratio, detail_level",
}
