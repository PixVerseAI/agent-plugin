from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterator
from concurrent.futures import Future, ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeoutError
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from typing import Any

from ..core import pixverse as creation_core
from ..core.account import AccountIdentityUnavailable, account_identity
from ..core.billing import billing_snapshot, fingerprint
from ..core.generation_contract import (
    CONCURRENCY_CODES,
    PUBLIC_FAILURE_MESSAGES,
    failure_receipt,
    final_rejected,
    review_failure,
    review_recovery,
    valid_media_id,
)
from ..core.generation_contract import (
    INSUFFICIENT_BALANCE_CODES as INSUFFICIENT_BALANCE_CODES,
)
from ..core.generation_contract import (
    _parse_error_payload as _parse_error_payload,
)
from ..core.generation_contract import (
    classify_error as classify_error,
)
from ..core.generation_contract import (
    extract_credit_cost as extract_credit_cost,
)
from ..core.generation_contract import (
    extract_task_id as extract_task_id,
)
from ..core.generation_contract import (
    media_type_for_kind as media_type_for_kind,
)
from ..core.generation_contract import (
    poll_type_for_kind as poll_type_for_kind,
)
from ..core.generation_contract import (
    result_urls as result_urls,
)
from ..core.generation_contract import (
    stable_key as stable_key,
)
from ..core.generation_contract import (
    terminal_from_status as terminal_from_status,
)
from ..core.pixverse import (
    _argv_has_option as _argv_has_option,
)
from ..core.pixverse import (
    _argv_list_option_values as _argv_list_option_values,
)
from ..core.pixverse import (
    _argv_option_value as _argv_option_value,
)
from ..core.pixverse import (
    _normalize_pixverse_create_globals as _normalize_pixverse_create_globals,
)
from ..core.pixverse import (
    _parameter_flags as _parameter_flags,
)
from ..core.pixverse import (
    _parameter_is_present as _parameter_is_present,
)
from ..core.pixverse import (
    _parameter_list_values as _parameter_list_values,
)
from ..core.pixverse import (
    _parameter_value as _parameter_value,
)
from ..core.pixverse import (
    _positive_boolean_requested as _positive_boolean_requested,
)
from ..core.pixverse import (
    _validate_integer_parameter as _validate_integer_parameter,
)
from ..core.pixverse import (
    create_kind as create_kind,
)
from ..core.pixverse import (
    ensure_async_json_args as ensure_async_json_args,
)
from ..core.pixverse import (
    split_command as split_command,
)
from ..core.region import effective_pixverse_region
from ..core.template import canvas_receipt_media
from . import shell
from .canvas_sync import CanvasSyncLockError, canvas_sync_lock
from .capabilities import load_create_capabilities
from .shell import CommandResult, run_json, which
from .state import append_jsonl, project_dir, read_jsonl, utc_now
from .template import is_canvas_template, output_media, template_detail, template_outputs

# A task in one of these classes was submitted to PixVerse and therefore billed,
# but pixverse-runtime never saw a terminal status for it. Its outcome is UNKNOWN, not failed.
# `queue reconcile` re-checks exactly these over free, read-only endpoints.
UNRESOLVED_ERROR_CLASSES = {"deadline", "deadline_unresolved"}
GENERIC_CREATE_ERRORS = {"generation_failed", "timeout", "unknown"}

# Historical manifest rows include retired operations.
CREATE_KINDS = creation_core.CREATE_KINDS | creation_core.RETIRED_CREATE_KINDS

PROMPT_CODES = {400018, 400038}
PARAM_CODES = {400017}
SUBMISSION_FEEDBACK_MIN_SECONDS = 1.0
DOWNLOAD_INITIAL_FEEDBACK_SECONDS = 2.0
DOWNLOAD_MAX_FEEDBACK_SECONDS = 30.0
QUEUE_DOWNLOAD_WORKERS = 2


@dataclass
class TaskSpec:
    id: str
    command: str
    label: str = ""
    depends_on: list[str] = field(default_factory=list)
    # A reused task carries an already generated asset from an earlier run. It is
    # never submitted again; dependents resolve `{{id.path}}` from these values.
    reuse: dict[str, Any] | None = None


REUSE_FIELDS = ("task_id", "path", "url", "cover_url", "audio_preview_url", "local_path")


def reuse_record_from_manifest(manifest: Path, task_id: str) -> dict[str, Any] | None:
    """Find the latest successful manifest row for a queue task id (free, read-only)."""
    latest: dict[str, Any] | None = None
    for row in read_jsonl(manifest):
        if str(row.get("id") or "") != task_id:
            continue
        if row.get("event") == "task.success":
            latest = row
        elif (
            row.get("event") == "task.localized"
            and latest
            and row.get("task_id") == latest.get("task_id")
            and row.get("identity") == latest.get("identity")
        ):
            latest = {**latest, **_localized_fields(row)}
    if not latest or not (latest.get("path") or latest.get("local_path") or latest.get("url")):
        return None
    record: dict[str, Any] = {
        field_name: str(latest.get(field_name) or "") for field_name in REUSE_FIELDS
    }
    if size := _receipt_size(latest):
        record["file_size_bytes"] = size
    if latest.get("identity") is not None:
        record["identity"] = latest["identity"]
    record["command"] = str(latest.get("command") or "")
    record["source_task"] = task_id
    record["completed_at"] = str(latest.get("completed_at") or latest.get("at") or "")
    record["cost_credits"] = latest.get("cost_credits")
    return record


@dataclass
class TaskState:
    spec: TaskSpec
    kind: str
    media_type: str
    command: str
    idempotency_key: str
    task_id: str = ""
    status: str = "pending"
    url: str = ""
    audio_preview_url: str = ""
    cover_url: str = ""
    path: str = ""
    local_path: str = ""
    local_preview_status: str = ""
    local_preview_error: str = ""
    error_class: str = ""
    error_message: str = ""
    submitted_at: str = ""
    completed_at: str = ""
    cost_credits: int | None = None
    cost_source: str = ""
    status_code: Any = None
    provider_info: dict[str, Any] = field(default_factory=dict)
    raw: dict[str, Any] = field(default_factory=dict)
    template: dict[str, Any] = field(default_factory=dict)
    outputs: list[dict[str, Any]] = field(default_factory=list)
    incomplete_receipt: bool = False
    file_size_bytes: int | None = None
    identity: dict[str, Any] | None = None

    def record(self) -> dict[str, Any]:
        record: dict[str, Any] = {
            "id": self.spec.id,
            "label": self.spec.label,
            "kind": self.kind,
            "media_type": self.media_type,
            "command": self.command,
            "task_id": self.task_id,
            "status": self.status,
            "url": self.url,
            **({"audio_preview_url": self.audio_preview_url} if self.audio_preview_url else {}),
            "cover_url": self.cover_url,
            "path": self.path,
            "local_path": self.local_path,
            "local_preview_status": self.local_preview_status,
            "local_preview_error": self.local_preview_error,
            "error_class": self.error_class,
            "error_message": self.error_message,
            "submitted_at": self.submitted_at,
            "completed_at": self.completed_at,
        }
        if self.identity is not None:
            record["identity"] = self.identity
        record.update(_correlation_ids(self.provider_info))
        info = self.provider_info.get("asset_info")
        size = (
            asset_size_from_info(info) if isinstance(info, dict) else None
        ) or self.file_size_bytes
        if size:
            record["file_size_bytes"] = size
        if self.template:
            record["template"] = self.template
        if self.outputs:
            record["outputs"] = self.outputs
        if self.incomplete_receipt:
            record["incomplete_receipt"] = True
        if self.cost_credits is not None:
            record["cost_credits"] = self.cost_credits
            record["cost_source"] = self.cost_source
        if self.status_code is not None:
            record["status_code"] = self.status_code
        record.update(_delivery_state(self))
        return record


def _delivery_state(state: TaskState) -> dict[str, Any]:
    """Report only observed stages. Neither a task ID nor its cost confirms settlement."""
    reason = state.error_class
    blocked = reason.startswith("upstream_") or reason in {
        "account_blocked",
        "deadline_not_submitted",
    }
    created = True if state.task_id else False if blocked else None
    action = ""
    stage = "not_requested"
    asset = "not_ready"
    if state.status == "success":
        asset = "ready" if state.path else "path_missing"
        stage = state.local_preview_status or "not_requested"
        if stage in {"download_failed", "download_timeout", "task_id_missing"}:
            stage = "failed"
            action = "retry_download"
        if not state.path:
            action = "refresh_asset_info"
    elif blocked:
        action = "recover_upstream" if reason.startswith("upstream_") else "review_preflight"
    elif state.status in {"unresolved", "running"}:
        action = "check_original_task" if state.task_id else "recover_original_request"
    elif state.status == "failed":
        action = "review_failure"
    return {
        "task_created": created,
        "review_target": "unknown",
        "generation_status": "not_submitted" if blocked else state.status,
        "asset_status": asset,
        "download_status": stage,
        "credit_status": "unknown",
        "recommended_action": action or "none",
        "retry_generation_required": False,
        **review_recovery(reason, has_id=bool(state.task_id)),
    }


class QueueIdentityUnavailable(ValueError):
    """The current CLI session could not be verified."""


class QueueIdentityMismatch(ValueError):
    """The current CLI session cannot recover this receipt."""


def _queue_identity(deadline: float | None = None, interval: float | None = None) -> dict[str, Any]:
    while deadline is None or time.monotonic() < deadline:
        try:
            snapshot = billing_snapshot(
                usage_limit=0,
                include_slots=False,
                include_model_catalogs=False,
                deadline=deadline,
                cli_shell=shell,
            )
            identity = account_identity(snapshot)
        except (AccountIdentityUnavailable, OSError, subprocess.TimeoutExpired) as exc:
            remaining = deadline - time.monotonic() if deadline is not None else 0
            if remaining <= 0 or interval is None:
                raise QueueIdentityUnavailable(
                    "Unable to verify the current CLI identity. Recheck the original session and resume the queue."
                ) from exc
            time.sleep(min(max(interval, 1.0), remaining))
        else:
            if deadline is None or time.monotonic() < deadline:
                return identity
            break
    raise QueueIdentityUnavailable(
        "Queue deadline reached before CLI identity could be verified. Resume with the original session."
    )


def _receipt_identity_issue(state: TaskState, current: dict[str, Any] | None) -> str:
    if state.identity is None:
        if (
            state.error_class == "submission_unknown"
            or str(state.provider_info.get("code")) == "500054"
        ):
            return "receipt_identity_missing"
        return ""
    if current is None:
        return "identity_unavailable"
    return "identity_mismatch" if state.identity != current else ""


def _check_queue_identity(
    states: list[TaskState], deadline: float | None = None, interval: float | None = None
) -> None:
    current = (
        _queue_identity(deadline, interval)
        if any(state.identity is not None for state in states)
        else None
    )
    for state in states:
        issue = _receipt_identity_issue(state, current)
        if issue == "receipt_identity_missing":
            raise QueueIdentityMismatch(
                "The original CLI identity is missing from this submission receipt. Retain its IDs for support."
            )
        if issue:
            raise QueueIdentityMismatch(
                "Restore the original CLI account, workspace and region before recovering this queue."
            )


def _correlation_ids(info: dict[str, Any]) -> dict[str, Any]:
    return {
        key: value
        for key in ("trace_id", "request_id")
        if (value := info.get(key)) and type(value) in (int, str) and str(value).strip()
    }


def _terminal_event(event: str, state: TaskState, **extra: Any) -> dict[str, Any]:
    """Record terminal status and recovery identifiers for the agent."""
    payload: dict[str, Any] = {"event": event, "at": utc_now(), **state.record()}
    if state.provider_info:
        payload["provider_info"] = state.provider_info
    payload.update(extra)
    return payload


def _project_audio_preview(state: TaskState, info: dict[str, Any]) -> str:
    if state.kind != "sound_effect_generator" or info.get("app_id") not in (None, state.kind):
        return ""
    if str(info.get("project_id") or info.get("id") or state.task_id) != state.task_id:
        return ""
    assets = info.get("assets")
    if isinstance(assets, list):
        for asset in assets:
            if isinstance(asset, dict) and asset.get("type") == "audio" and not asset.get("id"):
                url = asset.get("url")
                if isinstance(url, str) and url.startswith("https://"):
                    return url
    return ""


def _apply_terminal(
    state: TaskState,
    info: dict[str, Any],
    terminal: str,
    error_class: str,
    error_message: str,
    *,
    deadline: float | None = None,
) -> None:
    """Fold a terminal PixVerse status payload into a task state."""
    state.status = terminal
    state.error_class = error_class
    state.error_message = error_message
    state.status_code = info.get("status_code")
    correlation = {**_correlation_ids(state.provider_info), **_correlation_ids(info)}
    state.provider_info = failure_receipt(info) if terminal == "failed" else dict(info)
    for key in ("trace_id", "request_id"):
        state.provider_info.pop(key, None)
    state.provider_info.update(correlation)
    state.completed_at = utc_now()
    if terminal != "success":
        return
    state.url, state.cover_url = result_urls(info)
    state.audio_preview_url = _project_audio_preview(state, info)
    poll_cost, poll_source = extract_credit_cost(info)
    if poll_cost is not None and state.cost_credits is None:
        state.cost_credits = poll_cost
        state.cost_source = f"task_status.{poll_source}"
    state.path = asset_path_from_info(info)
    _load_asset_details(state, deadline)


def _load_asset_details(state: TaskState, deadline: float | None) -> None:
    asset_payload = asset_info(
        state.task_id,
        state.media_type if state.kind == "template" else state.kind,
        deadline=deadline,
    )
    state.path = state.path or asset_path_from_info(asset_payload)
    asset_cost, asset_source = extract_credit_cost(asset_payload)
    if asset_cost is not None and state.cost_credits is None:
        state.cost_credits = asset_cost
        state.cost_source = f"asset_info.{asset_source}"
    if asset_payload:
        state.provider_info = {**state.provider_info, "asset_info": asset_payload}


PLACEHOLDER_RE = re.compile(r"\{\{([\w-]+)\.(url|cover_url|path|task_id)\}\}")


def canonicalize_internal_asset_placeholders(command: str) -> str:
    """Keep PixVerse-generated dependencies inside PixVerse's media store.

    A generated image URL can point at a PNG larger than the selected model's
    upload ceiling. Feeding that URL back into another create command makes the
    CLI download and re-upload its own asset, which is both unnecessary and can
    fail after the paid upstream task has completed. Internal queue references
    therefore use the provider media path. Existing queue specs that still use
    ``{{task.url}}`` are normalized at load time for backward compatibility.
    User-supplied local paths and external URLs are unaffected because they are
    not placeholders.
    """
    return re.sub(r"\{\{([\w-]+)\.url\}\}", r"{{\1.path}}", command)


def placeholder_refs(command: str) -> list[str]:
    refs: list[str] = []
    for match in PLACEHOLDER_RE.finditer(command):
        ref = match.group(1)
        if ref not in refs:
            refs.append(ref)
    return refs


def _delivery_blocked_chain(
    states: dict[str, TaskState], waiting_for_delivery: set[str]
) -> set[str]:
    waiting = set(waiting_for_delivery) | {
        state.spec.id
        for state in states.values()
        if (state.status == "pending" and _missing_delivery_placeholder(state.command, states))
        or (
            state.status == "unresolved"
            and state.error_class in {"upstream_asset_unavailable", "upstream_unresolved"}
        )
    }
    # Downstream tasks may still be waiting for an upstream path at the
    # deadline. Keep the entire blocked chain eligible for receipt replay.
    while True:
        dependents = {
            item.spec.id
            for item in states.values()
            if item.status == "pending" and any(dep in waiting for dep in item.spec.depends_on)
        }
        if dependents.issubset(waiting):
            break
        waiting.update(dependents)
    return waiting


def _missing_delivery_placeholder(command: str, states: dict[str, TaskState]) -> bool:
    # A completed worker may already have left download_jobs on the final poll.
    return any(
        dep in states and states[dep].status == "success" and not getattr(states[dep], field)
        for dep, field in PLACEHOLDER_RE.findall(command)
    )


def substitute_placeholders(command: str, states: dict[str, TaskState]) -> str:
    def replace(match: re.Match[str]) -> str:
        task_name, field = match.group(1), match.group(2)
        state = states.get(task_name)
        if state is None or state.status != "success":
            raise ValueError(f"cannot resolve placeholder {match.group(0)}")
        value = getattr(state, field)
        if not value:
            raise ValueError(f"placeholder {match.group(0)} resolved empty")
        return value

    return PLACEHOLDER_RE.sub(replace, command)


def _localized_internal_image_command(
    *,
    state: TaskState,
    states: dict[str, TaskState],
    project_path: Path,
    deadline: float | None = None,
) -> tuple[str, list[dict[str, str]]] | None:
    """Localize generated image dependencies only after a provider limit error.

    The normal route stays fast and server-side: ``{{image.path}}`` is sent as a
    PixVerse media path. If the downstream endpoint rejects that generated image
    for dimensions or payload size before returning a task id, this helper
    downloads only the affected internal image(s). PixVerse CLI already resizes
    oversized *local* image inputs to the selected model's limits, so the retry
    reuses that established path instead of duplicating image inspection logic in
    pixverse_runtime. Direct user paths and external URLs are deliberately untouched.
    """
    replacements: list[tuple[str, TaskState]] = []
    for match in PLACEHOLDER_RE.finditer(state.command):
        dependency_id, field = match.group(1), match.group(2)
        upstream = states.get(dependency_id)
        if field != "path" or upstream is None or upstream.kind != "image" or not upstream.task_id:
            continue
        if all(existing_id != dependency_id for existing_id, _ in replacements):
            replacements.append((dependency_id, upstream))
    if not replacements:
        return None

    localized = state.command
    records: list[dict[str, str]] = []
    for dependency_id, upstream in replacements:
        localized_asset = ensure_local_asset(
            project_path=project_path,
            media_type="image",
            task_id=upstream.task_id,
            identity=upstream.identity or state.identity,
            deadline=deadline,
        )
        local_file = localized_asset["local_path"]
        if not local_file:
            return None
        token = f"{{{{{dependency_id}.path}}}}"
        localized = localized.replace(token, shlex.quote(str(local_file)))
        records.append(
            {
                "dependency_id": dependency_id,
                "task_id": upstream.task_id,
                "provider_path": upstream.path,
                "local_file": str(local_file),
            }
        )

    return substitute_placeholders(localized, states), records


def read_slots() -> dict[str, int]:
    fallback = {"image": 1, "video": 1, "audio": 1, "shared_pool": 1, "shared_limit": 1}
    if not which("pixverse"):
        return fallback
    try:
        result, payload = run_json(["pixverse", "account", "slots", "--json"], timeout=20)
    except subprocess.TimeoutExpired:
        return fallback
    if not result.ok or not isinstance(payload, dict):
        return fallback
    out: dict[str, int] = {}
    shared = bool(payload.get("shared_pool"))
    out["shared_pool"] = int(shared)
    for kind in ("image", "video"):
        info = payload.get(kind)
        if isinstance(info, dict):
            if info.get("unlimited"):
                out[kind] = 4
                out[f"{kind}_limit"] = 4
            else:
                out[kind] = max(0, int(info.get("remaining", 0) or 0))
        else:
            out[kind] = 1
    out["audio"] = min(out.get("video", 1), 2) if shared else 1
    out["audio_limit"] = 2 if shared else 1
    if shared and any(f"{kind}_limit" in out for kind in ("image", "video")):
        out["shared_limit"] = 4
    return out


def _read_with_deadline(
    argv: list[str], timeout: float, deadline: float | None
) -> tuple[CommandResult, dict[str, Any]]:
    if deadline is not None:
        timeout = min(timeout, deadline - time.monotonic())
        if timeout <= 0:
            raise subprocess.TimeoutExpired(argv, 0)
    return run_json(argv, timeout=timeout)


def asset_info(task_id: str, kind: str, *, deadline: float | None = None) -> dict[str, Any]:
    try:
        result, payload = _read_with_deadline(
            ["pixverse", "asset", "info", task_id, "--type", poll_type_for_kind(kind), "--json"],
            timeout=30,
            deadline=deadline,
        )
    except subprocess.TimeoutExpired:
        return {}
    if not result.ok or not isinstance(payload, dict):
        return {}
    media_id = payload.get(f"{poll_type_for_kind(kind)}_id") or payload.get("id")
    if media_id is not None and str(media_id) != task_id:
        return {}
    return payload


def asset_path_from_info(info: dict[str, Any]) -> str:
    for key in ("video_path", "image_path", "audio_path", "path"):
        path = info.get(key)
        if not isinstance(path, str):
            continue
        value = path.strip()
        if (
            "/" in value
            and not value.startswith(("/", "~"))
            and not any(ch in value for ch in ("\\", "?", "#", "\n", "\r", "\x00"))
            and not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", value)
            and not {".", ".."}.intersection(value.split("/"))
        ):
            return value
    return ""


def _download_with_recovery(
    argv: list[str], *, identity: dict[str, Any] | None, deadline: float | None, **kwargs: Any
) -> tuple[CommandResult, dict[str, Any]]:
    """Keep the receipt destination stable and isolate failed transfers from replay."""
    # Called only on a cache miss, inside the receipt lock. A waiter may
    # have changed accounts since the original queue preflight.
    if identity is not None and _queue_identity(deadline) != identity:
        raise QueueIdentityMismatch(
            "Restore the original CLI session before downloading this receipt."
        )
    destination = kwargs["destination"]
    media = argv[argv.index("--type") + 1] if "--type" in argv else ""

    def attempt() -> tuple[CommandResult, dict[str, Any]]:
        # A hard stop can leave the downloader running after this process exits.
        # Each attempt owns a hidden directory on the same filesystem. Only
        # the parent holding the receipt lock can publish its completed file.
        with tempfile.TemporaryDirectory(dir=destination, prefix=".transfer-") as work:
            stage = Path(work)
            command = argv.copy()
            command[command.index("--dest") + 1] = str(stage)
            result, payload = _run_json_with_download_feedback(
                command, deadline=deadline, **{**kwargs, "destination": stage}
            )
            expected = kwargs.get("expected_bytes")
            if not result.ok and not (expected and interrupted(result, payload)):
                return result, payload
            if result.ok and isinstance(payload, dict) and payload.get("file"):
                # Explicit CLI receipts may use extensions that cannot be
                # inferred by scanning. Only accept this transfer's own file.
                file = (stage / str(payload["file"])).resolve()
                if not file.is_relative_to(stage) or any(
                    part.startswith(".") for part in file.relative_to(stage).parts
                ):
                    return CommandResult(argv, 1, "", "Invalid download receipt path."), {}
            else:
                file = creation_core.latest_local_asset(stage, media)
            size = file.stat().st_size if file and file.is_file() else 0
            if not file or not size or (expected and size != expected):
                return CommandResult(argv, 1, "", "Incomplete download: unexpected file size."), {}
            if identity is not None and _queue_identity(deadline) != identity:
                raise QueueIdentityMismatch(
                    "Restore the original CLI session before publishing delivery."
                )
            published = destination / file.name
            file.replace(published)
            return CommandResult(argv, 0, "", ""), {"file": str(published)}

    def interrupted(result: CommandResult, payload: dict[str, Any]) -> bool:
        return not (
            result.returncode != 1
            or identity is None
            or not re.search(
                r"\b(terminated|econnreset|socket hang up|connection reset|premature close|incomplete download|http 206)\b",
                result.stderr + " " + result.stdout,
                re.I,
            )
            or classify_error(result, payload)
            in {"membership_required", "insufficient_balance", "auth"}
            or (deadline is not None and time.monotonic() >= deadline)
        )

    result, payload = attempt()
    if not interrupted(result, payload):
        return result, payload
    if _queue_identity(deadline) != identity:
        raise QueueIdentityMismatch("Restore the original CLI session before retrying delivery.")
    return attempt()


def _verified_receipt_file(cache: Path, media_type: str, expected_bytes: int | None) -> Path | None:
    """Called under the delivery lock, before either offline lookup or transfer."""
    while cached := creation_core.latest_local_asset(cache, media_type):
        if not expected_bytes or expected_bytes <= 0 or cached.stat().st_size == expected_bytes:
            return cached
        quarantine = Path(tempfile.mkdtemp(dir=cache, prefix=".incomplete-"))
        cached.replace(quarantine / cached.name)
    return None


def ensure_local_asset(
    *,
    task_id: str,
    media_type: str,
    project_path: Path,
    identity: dict[str, Any] | None = None,
    existing_path: str = "",
    progress: bool = False,
    label: str = "",
    expected_bytes: int | None = None,
    deadline: float | None = None,
) -> dict[str, str]:
    cache = creation_core.asset_cache_directory(project_path, media_type, task_id, identity)
    if identity is not None and cache.resolve() != cache:
        return {
            "local_path": "",
            "status": "download_failed",
            "error": "Invalid receipt cache directory.",
        }
    timeout = 300.0 if deadline is None else max(0.0, deadline - time.monotonic())
    try:
        # Serialize lookup, transfer, retry and cleanup across queue and QA processes.
        with canvas_sync_lock(cache.with_name(f".{cache.name}.delivery"), timeout_seconds=timeout):
            if expected_bytes and expected_bytes > 0:
                if existing_path:
                    existing = Path(existing_path).expanduser().resolve()
                    if (
                        (identity is not None and not existing.is_relative_to(cache))
                        or not existing.is_file()
                        or existing.stat().st_size != expected_bytes
                    ):
                        existing_path = ""
                _verified_receipt_file(cache, media_type, expected_bytes)
            return creation_core.ensure_local_asset(
                task_id=task_id,
                media_type=media_type,
                project_path=project_path,
                identity=identity,
                existing_path=existing_path,
                progress=progress,
                label=label,
                expected_bytes=expected_bytes,
                download_with_feedback=partial(
                    _download_with_recovery, identity=identity, deadline=deadline
                ),
            )
    except (QueueIdentityMismatch, QueueIdentityUnavailable) as exc:
        status = (
            "download_timeout"
            if deadline is not None and time.monotonic() >= deadline
            else "download_failed"
        )
        return {"local_path": "", "status": status, "error": str(exc)}
    except CanvasSyncLockError:
        return {
            "local_path": "",
            "status": "download_timeout",
            "error": "Another delivery is still using this receipt.",
        }


def localize_bound_ledger_asset(
    item: dict[str, Any], *, project_path: Path, media_type: str
) -> dict[str, str]:
    """Use this receipt's cached file offline, or verify its CLI session before downloading."""
    state = _state_from_manifest_row(item)
    if (
        not isinstance(state.identity, dict)
        or not {"account", "workspace", "region"} <= state.identity.keys()
    ):
        return {
            "local_path": "",
            "status": "download_failed",
            "error": "The original queue receipt has an incomplete identity.",
        }
    if state.kind == "sound_effect_generator":
        media_type = "miniapps"
    cache = creation_core.asset_cache_directory(
        project_path, media_type, state.task_id, state.identity
    )
    if cache.resolve() != cache:
        return {
            "local_path": "",
            "status": "download_failed",
            "error": "Invalid receipt cache directory.",
        }
    expected_bytes = asset_size_from_info(item)
    try:
        cached = None
        if cache.is_dir():
            with canvas_sync_lock(cache.with_name(f".{cache.name}.delivery"), timeout_seconds=300):
                cached = _verified_receipt_file(cache, media_type, expected_bytes)
    except CanvasSyncLockError:
        return {
            "local_path": "",
            "status": "download_timeout",
            "error": "Another delivery is still using this receipt.",
        }
    if cached is not None:
        return {"local_path": str(cached), "status": "ready", "error": ""}
    try:
        _check_queue_identity([state])
    except (QueueIdentityUnavailable, QueueIdentityMismatch) as exc:
        return {"local_path": "", "status": "download_failed", "error": str(exc)}
    return ensure_local_asset(
        project_path=project_path,
        media_type=media_type,
        task_id=state.task_id,
        identity=state.identity,
        expected_bytes=expected_bytes,
        label=str(item.get("role") or state.spec.id),
        progress=True,
    )


def asset_size_from_info(info: dict[str, Any]) -> int | None:
    for key in ("file_size_bytes", "size_bytes", "content_length", "file_size", "size"):
        value = info.get(key)
        if isinstance(value, bool):
            continue
        if isinstance(value, int) and value > 0:
            return value
        if isinstance(value, str) and value.isdigit() and int(value) > 0:
            return int(value)
    return None


def _defer_preview(state: TaskState) -> None:
    state.local_path = ""
    state.local_preview_status = "download_timeout"
    state.local_preview_error = "Queue deadline reached. Resume to download this generated asset."


def _localize_successful_state(
    state: TaskState,
    *,
    project_path: Path,
    progress: bool,
    deadline: float | None = None,
) -> None:
    if state.status != "success":
        return
    if deadline is not None and time.monotonic() >= deadline:
        _defer_preview(state)
        return
    try:
        _check_queue_identity([state], deadline)
    except (QueueIdentityUnavailable, QueueIdentityMismatch) as exc:
        if deadline is not None and time.monotonic() >= deadline:
            _defer_preview(state)
            return
        state.local_path = ""
        state.local_preview_status = "download_failed"
        state.local_preview_error = str(exc)
        return
    if state.outputs:
        _refresh_template_outputs(
            state, project_path=project_path, progress=progress, deadline=deadline
        )
        return
    if not state.path and state.task_id:
        _load_asset_details(state, deadline)
    _emit_progress(
        progress,
        f"{state.spec.id} generated successfully; downloading the {state.media_type} for a local Codex preview.",
    )
    # Legacy reuse can point outside the current project. Forward the
    # candidate to the locked size check without declaring it delivered.
    existing = state.local_path
    reuse = state.spec.reuse
    if (
        not existing
        and state.file_size_bytes
        and state.identity is None
        and reuse
        and reuse.get("identity") is None
        and state.task_id == reuse.get("task_id")
    ):
        existing = str(reuse.get("local_path") or "")
    localized = ensure_local_asset(
        task_id=state.task_id,
        media_type="miniapps" if state.kind == "sound_effect_generator" else state.media_type,
        project_path=project_path,
        existing_path=existing,
        identity=state.identity,
        deadline=deadline,
        progress=progress,
        label=state.spec.label or state.spec.id,
        expected_bytes=asset_size_from_info(
            state.provider_info.get("asset_info")
            if isinstance(state.provider_info.get("asset_info"), dict)
            else {}
        )
        or state.file_size_bytes,
    )
    state.local_path = localized["local_path"]
    state.local_preview_status = localized["status"]
    state.local_preview_error = localized["error"]
    if state.local_path:
        _emit_progress(
            progress,
            f"Local preview ready for {state.spec.label or state.spec.id}: {state.local_path}",
        )
    else:
        _emit_progress(
            progress,
            f"{state.spec.id} succeeded, but its local preview is unavailable "
            f"({state.local_preview_status}). The provider asset was not regenerated.",
        )


def read_task_specs(path: Path) -> tuple[str, list[TaskSpec]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    project = str(payload.get("project") or path.stem)
    tasks_raw = payload.get("tasks")
    if not isinstance(tasks_raw, list) or not tasks_raw:
        raise ValueError("queue spec must contain a non-empty `tasks` list")
    tasks: list[TaskSpec] = []
    seen: set[str] = set()
    for idx, item in enumerate(tasks_raw, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"tasks[{idx}] must be an object")
        task_id = str(item.get("id") or f"task-{idx}")
        if task_id in seen:
            raise ValueError(f"duplicate task id: {task_id}")
        seen.add(task_id)
        reuse_raw = item.get("reuse")
        reuse: dict[str, Any] | None = None
        if reuse_raw is not None:
            if not isinstance(reuse_raw, dict):
                raise ValueError(f"task {task_id} reuse must be an object")
            reuse = {key: str(reuse_raw.get(key) or "") for key in REUSE_FIELDS}
            if reuse_raw.get("identity") is not None:
                reuse["identity"] = reuse_raw["identity"]
            if size := _receipt_size(reuse_raw):
                reuse["file_size_bytes"] = size
            reuse["source_task"] = str(reuse_raw.get("source_task") or task_id)
            reuse["project"] = str(reuse_raw.get("project") or "")
            if not reuse["task_id"] or not (reuse["path"] or reuse["local_path"] or reuse["url"]):
                raise ValueError(
                    f"task {task_id} reuse needs task_id and one of path/local_path/url "
                    "(use `queue append --reuse <project>:<task-id>` to fill them from a manifest)"
                )
        command = canonicalize_internal_asset_placeholders(
            str(
                item.get("cmd") or item.get("command") or (reuse_raw or {}).get("command") or ""
            ).strip()
        )
        if not command:
            raise ValueError(f"task {task_id} missing command")
        try:
            argv = split_command(command)
            creation_core.validate_queue_scope(argv)
            create_kind(argv)
        except ValueError as exc:
            raise ValueError(f"task {task_id} invalid command: {exc}") from exc
        deps = item.get("depends_on") or []
        if isinstance(deps, str):
            deps = [deps]
        deps = [str(dep) for dep in deps]
        if reuse is None:
            for ref in placeholder_refs(command):
                if ref not in deps:
                    deps.append(ref)
        tasks.append(
            TaskSpec(
                id=task_id,
                command=command,
                label=str(item.get("label") or task_id),
                depends_on=deps,
                reuse=reuse,
            )
        )
    for task in tasks:
        for dep in task.depends_on:
            if dep not in seen:
                raise ValueError(f"task {task.id} depends on unknown task {dep}")
    return project, tasks


def load_task_specs(path: Path) -> tuple[str, list[TaskSpec]]:
    project, specs = read_task_specs(path)
    _prepare_queue_states(project, specs, None)
    return project, specs


def load_quote_states(path: Path) -> tuple[str, dict[str, TaskState]]:
    project, specs = read_task_specs(path)
    states, _ = _prepare_queue_states(project, specs, project_dir(project) / "manifest.jsonl")
    return project, states


def _prepare_queue_states(
    project: str, specs: list[TaskSpec], manifest: Path | None, deadline: float | None = None
) -> tuple[dict[str, TaskState], dict[str, int]]:
    states: dict[str, TaskState] = {}
    for spec in specs:
        kind = create_kind(split_command(spec.command))
        states[spec.id] = TaskState(
            spec=spec,
            kind=kind,
            media_type=media_type_for_kind(kind),
            command=spec.command,
            idempotency_key=stable_key(project, spec.id, spec.command),
            identity=(spec.reuse or {}).get("identity"),
        )
    # Receipt matching uses the original command. Current create capabilities
    # apply only to work that could actually reach a new paid submission.
    restored = _restore_queue_states_from_manifest(states, manifest, deadline) if manifest else {}
    for state in states.values():
        if state.status == "pending" and not state.spec.reuse:
            try:
                args = split_command(state.command)
                validate_create_argv(args)
                if (
                    state.kind == "voice"
                    and creation_core.voice_model(args) == "seed-audio-1-5"
                    and PLACEHOLDER_RE.search(state.command)
                ):
                    raise ValueError(
                        "Seed Audio requires resolved inputs before pricing. Finish dependencies first and use their literal values."
                    )
            except ValueError as exc:
                raise ValueError(f"task {state.spec.id} invalid command: {exc}") from exc
    return states, restored


def _normalized_queue_events(rows: list[dict[str, Any]]) -> Iterator[dict[str, Any]]:
    """Interpret historical creation errors on read. Keep the original journal intact."""
    for row in rows:
        # Submission failures recorded the business code in status_code and
        # left submitted_at empty. Polling records the matched task's status
        # code instead. A completed status check must never be reopened.
        if row.get("event") != "task.failed" or row.get("submitted_at") or row.get("reconciled"):
            yield row
            continue
        provider = row.get("provider_info")
        provider = provider if isinstance(provider, dict) else {}
        status_code = row.get("status_code")
        ambiguous_code = (
            str(status_code if status_code is not None else provider.get("code")) == "500054"
        )
        task_id = row.get("task_id")
        safe = failure_receipt(provider)
        # Older Final submissions could lose the output ID when stderr carried
        # a business error. Only recover submission receipts, never polled failures.
        final_video = row.get("kind") == "draft-final" and bool(
            safe.get("video_id") or safe.get("video_ids")
        )
        if not final_video and (
            (valid_media_id(task_id) and str(status_code) != "500054") or review_failure(provider)
        ):
            yield row
            continue
        # Older journals could promote a generic error ID above a typed media ID.
        identifiers = {**safe, "task_id": task_id} if valid_media_id(task_id) else safe
        task_id = extract_task_id(identifiers, str(row.get("kind") or "")) or safe.get("asset_id")
        uncertain_final = (
            row.get("kind") == "draft-final"
            and (final_video or row.get("error_class") in GENERIC_CREATE_ERRORS)
            and not final_rejected(provider, has_receipt=final_video)
        )
        if (
            not ambiguous_code
            and not uncertain_final
            and not (
                task_id
                and row.get("error_class") in GENERIC_CREATE_ERRORS
                and status_code == provider.get("code")
            )
        ):
            yield row
            continue
        yield {
            **row,
            "event": "task.unresolved",
            "status": "unresolved",
            "error_class": "submission_unknown",
            "error_message": PUBLIC_FAILURE_MESSAGES["submission_unknown"],
            "task_id": str(task_id or ""),
            "identity": row.get("identity"),
            "provider_info": {**safe, "code": 500054} if ambiguous_code else safe,
        }


def _queue_replay_rows(
    states: dict[str, TaskState], manifest: Path, deadline: float | None
) -> Iterator[tuple[TaskState, dict[str, Any]]]:
    """Select one session's receipts per unchanged command before merging any fields."""
    matched = []
    scopes: dict[str, set[str]] = {}
    for row in _normalized_queue_events(read_jsonl(manifest)):
        state = states.get(str(row.get("id") or ""))
        event = row.get("event")
        if state is None or event not in {
            "task.intent",
            "task.not_accepted",
            "task.submitted",
            "task.outputs",
            "task.unresolved",
            "task.failed",
            "task.success",
            "task.localized",
        }:
            continue
        identity = row.get("identity")
        reuse = state.spec.reuse
        if (
            reuse
            and reuse.get("identity") is not None
            and (identity != reuse["identity"] or str(row.get("task_id") or "") != reuse["task_id"])
        ):
            continue
        command = str(row.get("command") or "").strip()
        if row.get("event") == "task.localized" and not command:
            # QA can add a local path without repeating the generation command.
            matched.append((state, row))
        elif command and canonicalize_internal_asset_placeholders(command) == state.command:
            matched.append((state, row))
            if row.get("event") in {
                "task.intent",
                "task.not_accepted",
                "task.submitted",
                "task.outputs",
                "task.unresolved",
                "task.failed",
                "task.success",
            }:
                scopes.setdefault(state.spec.id, set()).add(json.dumps(identity, sort_keys=True))

    ambiguous = {key: values for key, values in scopes.items() if len(values) > 1}
    current = None
    if ambiguous:
        try:
            current = _queue_identity(deadline)
        except QueueIdentityUnavailable:
            pass
        scope = json.dumps(current, sort_keys=True)
        for spec_id, bindings in ambiguous.items():
            if current is None or scope not in bindings:
                state = states[spec_id]
                state.status = "unresolved"
                state.error_class = "receipt_identity_ambiguous"
                state.error_message = (
                    "Multiple sessions have receipts for this command. Restore an original CLI "
                    "account, workspace and region, then run queue reconcile for this project."
                )
    for state, row in matched:
        if state.spec.id in ambiguous and (current is None or row.get("identity") != current):
            continue
        yield state, row


def _receipt_size(row: dict[str, Any]) -> int | None:
    provider = row.get("provider_info")
    info = provider.get("asset_info") if isinstance(provider, dict) else None
    return asset_size_from_info({"file_size_bytes": row.get("file_size_bytes")}) or (
        asset_size_from_info(info) if isinstance(info, dict) else None
    )


def _localized_fields(row: dict[str, Any]) -> dict[str, Any]:
    values: dict[str, Any] = {
        key: str(row[key] or "")
        for key in ("local_path", "local_preview_status", "local_preview_error")
        if key in row
    }
    if size := _receipt_size(row):
        values["file_size_bytes"] = size
    if row.get("path"):
        values["path"] = str(row["path"])
    if isinstance(row.get("cost_credits"), int):
        values.update(
            cost_credits=row["cost_credits"], cost_source=str(row.get("cost_source") or "manifest")
        )
    return values


def _output_key(row: dict[str, Any]) -> tuple[str, str]:
    return str(row.get("task_id") or ""), str(row.get("media_type") or row.get("kind") or "")


def _restore_queue_states_from_manifest(
    states: dict[str, TaskState], manifest: Path, deadline: float | None = None
) -> dict[str, int]:
    """Resume an unchanged queue without recreating completed audio or media.

    Video and image commands have provider idempotency keys, but current voice
    and music commands only expose a client request id. A host crash followed by
    an unchanged queue rerun could therefore create duplicate paid audio. Reuse
    exact successful commands and resume exact in-flight commands from the
    append-only manifest before considering any new submission.
    """
    counts = {"success": 0, "running": 0, "unresolved": 0, "failed": 0}
    for state, row in _queue_replay_rows(states, manifest, deadline):
        event = str(row.get("event") or "")
        row_command = str(row.get("command") or "").strip()
        if (
            event == "task.localized"
            and state.status == "success"
            and str(row.get("task_id") or "") == state.task_id
            and row.get("identity") == state.identity
        ):
            for key, value in _localized_fields(row).items():
                setattr(state, key, value)
            if state.outputs and isinstance(row.get("outputs"), list):
                localized = {
                    _output_key(child): child for child in row["outputs"] if isinstance(child, dict)
                }
                for child in state.outputs:
                    child.update(_localized_fields(localized.get(_output_key(child), {})))
            continue
        if event == "task.localized" or (state.status == "success" and event != "task.success"):
            continue

        if "identity" in row:
            state.identity = row["identity"]
        for key in ("trace_id", "request_id"):
            value = row.get(key) or (row.get("provider_info") or {}).get(key)
            if value:
                state.provider_info[key] = value
        if state.kind == "template":
            state.media_type = str(row.get("media_type") or state.media_type)
            state.template = row.get("template") or state.template
            state.outputs = row.get("outputs") or state.outputs
            state.incomplete_receipt = bool(row.get("incomplete_receipt", state.incomplete_receipt))

        if str((row.get("provider_info") or {}).get("code")) == "500054":
            state.provider_info["code"] = 500054
        if event == "task.success":
            state.status = "success"
            state.error_class = ""
            state.error_message = ""
            state.provider_info.pop("code", None)
            state.file_size_bytes = _receipt_size(row)
            state.task_id = str(row.get("task_id") or "")
            state.url = str(row.get("url") or "")
            state.audio_preview_url = str(
                row.get("audio_preview_url")
                or _project_audio_preview(state, row.get("provider_info") or {})
            )
            state.cover_url = str(row.get("cover_url") or "")
            state.path = str(row.get("path") or "")
            state.local_path = str(row.get("local_path") or "")
            state.local_preview_status = str(row.get("local_preview_status") or "")
            state.local_preview_error = str(row.get("local_preview_error") or "")
            state.submitted_at = str(row.get("submitted_at") or "")
            state.completed_at = str(row.get("completed_at") or "")
            state.status_code = row.get("status_code")
            if isinstance(row.get("cost_credits"), int):
                state.cost_credits = int(row["cost_credits"])
                state.cost_source = str(row.get("cost_source") or "manifest")
            continue

        task_id = str(row.get("task_id") or "")
        if event == "task.intent" and not state.task_id:
            state.status = "unresolved"
            state.error_class = "submit_started_unknown"
            state.error_message = "Submission started. Recover the original receipt before considering another paid attempt."
        elif event == "task.not_accepted" and state.error_class == "submit_started_unknown":
            state.status = "pending"
            state.error_class = ""
            state.error_message = ""
        elif event in {"task.submitted", "task.outputs"} and task_id:
            state.status = "running"
            state.error_class = ""
            state.error_message = ""
            state.task_id = task_id
            state.submitted_at = str(row.get("submitted_at") or row.get("at") or "")
        elif event == "task.unresolved":
            state.task_id = task_id
            state.error_class = str(row.get("error_class") or "")
            state.error_message = str(row.get("error_message") or "")
            manual_recovery = (
                _receipt_identity_issue(state, state.identity) == "receipt_identity_missing"
            )
            state.status = "running" if task_id and not manual_recovery else "unresolved"
        elif event == "task.failed":
            # Older manifests recorded an unsubmitted dependent as terminal.
            if not task_id and row.get("error_class") in {
                "upstream_unresolved",
                "upstream_asset_unavailable",
            }:
                continue
            if row_command == state.command:
                # A genuine failure for the exact command is terminal.
                state.status = "failed"
                state.task_id = task_id
                state.status_code = row.get("status_code")
                state.error_class = str(row.get("error_class") or "")
                state.error_message = str(row.get("error_message") or "")
                state.completed_at = str(row.get("completed_at") or row.get("at") or "")
            else:
                # Historic URL transport was canonicalized to media path. That
                # is a materially repaired command, so do not keep an earlier
                # URL submission or failure alive in the new run.
                state.status = "pending"
                state.task_id = ""
                state.error_class = ""
                state.error_message = ""

    for state in states.values():
        status = state.status
        if status in counts:
            counts[status] += 1
    return counts


def _apply_reused_states(states: dict[str, TaskState], manifest: Path) -> list[str]:
    """Mark reused tasks successful from their recorded asset instead of submitting them."""
    applied: list[str] = []
    for state in states.values():
        reuse = state.spec.reuse
        if not reuse or state.status == "success":
            continue
        state.status = "success"
        state.identity = reuse.get("identity")
        state.file_size_bytes = _receipt_size(reuse)
        state.task_id = str(reuse.get("task_id") or "")
        state.url = str(reuse.get("url") or "")
        state.audio_preview_url = str(reuse.get("audio_preview_url") or "")
        state.cover_url = str(reuse.get("cover_url") or "")
        state.path = str(reuse.get("path") or "")
        local_path = str(reuse.get("local_path") or "")
        if (
            state.identity is None
            and not state.file_size_bytes
            and local_path
            and Path(local_path).is_file()
        ):
            state.local_path = local_path
            state.local_preview_status = "ready"
        state.cost_credits = 0
        state.cost_source = "reused"
        state.completed_at = utc_now()
        state.provider_info = {"reused_from": {k: v for k, v in reuse.items() if v}}
        append_jsonl(manifest, _terminal_event("task.success", state, reused=True))
        applied.append(state.spec.id)
    return applied


def _emit_progress(enabled: bool, message: str) -> None:
    if enabled:
        print(f"[pixverse-agent] {message}", file=sys.stderr, flush=True)


def _run_json_with_wait_feedback(
    argv: list[str],
    *,
    timeout: float,
    progress: bool,
    feedback_interval: float,
    message: str,
) -> tuple[CommandResult, dict[str, Any]]:
    """Keep a slow provider submission conversational without retrying it."""
    interval = max(SUBMISSION_FEEDBACK_MIN_SECONDS, min(feedback_interval, 30.0))
    with ThreadPoolExecutor(
        max_workers=1, thread_name_prefix="pixverse-runtime-submit"
    ) as executor:
        future = executor.submit(run_json, argv, timeout)
        while True:
            try:
                return future.result(timeout=interval)
            except FutureTimeoutError:
                _emit_progress(progress, message)


def _run_json_with_download_feedback(
    argv: list[str],
    *,
    timeout: float,
    progress: bool,
    destination: Path,
    label: str,
    expected_bytes: int | None = None,
    deadline: float | None = None,
) -> tuple[CommandResult, dict[str, Any]]:
    """Keep local delivery responsive without spamming long downloads.

    Fast downloads return immediately. For slower ones, sample byte growth in
    the task-specific destination, estimate recent throughput, and adapt the
    next heartbeat from a quick initial response to a 30-second large-file cap.
    """
    started = time.monotonic()
    last_sample_at = started
    last_bytes = _downloaded_bytes(destination)
    smoothed_rate = 0.0
    feedback_interval = DOWNLOAD_INITIAL_FEEDBACK_SECONDS
    with ThreadPoolExecutor(
        max_workers=1, thread_name_prefix="pixverse-runtime-download"
    ) as executor:
        future = executor.submit(_read_with_deadline, argv, timeout, deadline)
        while True:
            try:
                return future.result(timeout=feedback_interval)
            except FutureTimeoutError:
                now = time.monotonic()
                downloaded = _downloaded_bytes(destination)
                sample_seconds = max(0.001, now - last_sample_at)
                instant_rate = max(0, downloaded - last_bytes) / sample_seconds
                if instant_rate > 0:
                    smoothed_rate = (
                        instant_rate
                        if smoothed_rate <= 0
                        else smoothed_rate * 0.4 + instant_rate * 0.6
                    )
                elif smoothed_rate > 0:
                    smoothed_rate *= 0.5
                elapsed = now - started
                _emit_progress(
                    progress,
                    _download_feedback_message(
                        label=label,
                        downloaded_bytes=downloaded,
                        bytes_per_second=smoothed_rate,
                        expected_bytes=expected_bytes,
                        elapsed_seconds=elapsed,
                    ),
                )
                feedback_interval = _next_download_feedback_interval(
                    elapsed_seconds=elapsed,
                    downloaded_bytes=downloaded,
                    bytes_per_second=smoothed_rate,
                )
                last_sample_at = now
                last_bytes = downloaded


def _downloaded_bytes(destination: Path) -> int:
    if not destination.is_dir():
        return 0
    total = 0
    for path in destination.rglob("*"):
        if any(part.startswith(".") for part in path.relative_to(destination).parts):
            continue
        try:
            if path.is_file():
                total += path.stat().st_size
        except OSError:
            continue
    return total


def _next_download_feedback_interval(
    *,
    elapsed_seconds: float,
    downloaded_bytes: int,
    bytes_per_second: float,
) -> float:
    mib = 1024 * 1024
    if downloaded_bytes >= 256 * mib:
        return DOWNLOAD_MAX_FEEDBACK_SECONDS
    if downloaded_bytes >= 64 * mib:
        return 20.0
    if bytes_per_second >= 8 * mib:
        return 15.0
    if bytes_per_second >= 1 * mib:
        return 10.0
    if bytes_per_second > 0:
        return 5.0
    if elapsed_seconds < 5:
        return 3.0
    if elapsed_seconds < 15:
        return 5.0
    if elapsed_seconds < 35:
        return 10.0
    return DOWNLOAD_MAX_FEEDBACK_SECONDS


def _download_feedback_message(
    *,
    label: str,
    downloaded_bytes: int,
    bytes_per_second: float,
    expected_bytes: int | None,
    elapsed_seconds: float,
) -> str:
    details: list[str] = []
    if downloaded_bytes > 0:
        details.append(f"downloaded {_format_bytes(downloaded_bytes)}")
    if expected_bytes and expected_bytes > 0:
        percent = min(100.0, downloaded_bytes / expected_bytes * 100)
        details.append(f"{percent:.0f}%")
    if bytes_per_second > 0:
        details.append(f"recent speed {_format_bytes(bytes_per_second)}/s")
    if expected_bytes and expected_bytes > downloaded_bytes and bytes_per_second > 0:
        eta = (expected_bytes - downloaded_bytes) / bytes_per_second
        details.append(f"ETA {_format_elapsed(eta)}")
    progress_text = ", ".join(details) if details else "waiting for local file data"
    return (
        f"Still downloading the local preview for {label}: {progress_text}; "
        f"elapsed {_format_elapsed(elapsed_seconds)}. Generation is complete and no regeneration was submitted."
    )


def _format_bytes(value: float | int) -> str:
    amount = float(max(0, value))
    for unit in ("B", "KiB", "MiB", "GiB"):
        if amount < 1024 or unit == "GiB":
            return f"{amount:.1f} {unit}" if unit != "B" else f"{amount:.0f} {unit}"
        amount /= 1024
    return f"{amount:.1f} GiB"


def _refresh_template_outputs(
    state: TaskState,
    *,
    project_path: Path,
    progress: bool,
    deadline: float | None = None,
) -> None:
    """Poll every typed receipt without submitting, preserving partial successes."""
    children: list[TaskState] = []
    for row in state.outputs:
        child = _state_from_manifest_row(row)
        child.identity = state.identity
        child.status = str(row.get("status") or "running")
        for name in (
            "url",
            "cover_url",
            "path",
            "local_path",
            "local_preview_status",
            "local_preview_error",
            "error_message",
            "completed_at",
            "cost_source",
        ):
            setattr(child, name, str(row.get(name) or ""))
        child.cost_credits = row.get("cost_credits")
        child.status_code = row.get("status_code")
        child.provider_info = dict(row.get("provider_info") or {})
        children.append(child)
    for media_type in ("image", "video"):
        group = [
            child
            for child in children
            if child.media_type == media_type and child.status not in {"success", "failed"}
        ]
        if not group:
            continue
        try:
            result, payload = _read_with_deadline(
                [
                    "pixverse",
                    "task",
                    "status",
                    "--ids",
                    ",".join(child.task_id for child in group),
                    "--type",
                    media_type,
                    "--json",
                ],
                timeout=40,
                deadline=deadline,
            )
        except subprocess.TimeoutExpired:
            continue
        if not result.ok or not isinstance(payload, dict):
            continue
        for child in group:
            info = payload.get(child.task_id)
            if not isinstance(info, dict):
                continue
            terminal, error_class, message = terminal_from_status(info)
            if terminal:
                _apply_terminal(child, info, terminal, error_class, message, deadline=deadline)
    for child in children:
        if child.status == "success":
            try:
                _localize_successful_state(
                    child, project_path=project_path, progress=progress, deadline=deadline
                )
            except Exception as exc:
                child.local_preview_status = "download_failed"
                child.local_preview_error = str(exc)
    state.outputs = [
        {
            **child.record(),
            **({"provider_info": child.provider_info} if child.provider_info else {}),
        }
        for child in children
    ]
    primary = children[0]
    state.media_type = primary.media_type
    for name in (
        "url",
        "cover_url",
        "path",
        "local_path",
        "local_preview_status",
        "local_preview_error",
    ):
        setattr(state, name, getattr(primary, name))
    if any(child.status not in {"success", "failed"} for child in children):
        state.status = "running"
    elif state.incomplete_receipt:
        state.status = "unresolved"
        state.error_class = "template_receipt_incomplete"
        state.error_message = "Known outputs recovered; other submission outputs may be missing. Do not resubmit automatically."
    elif any(child.status == "failed" for child in children):
        state.status = "failed"
        failed = next(child for child in children if child.status == "failed")
        state.error_class = failed.error_class
        state.error_message = failed.error_message
    else:
        state.status = "success"
        state.error_class = ""
        state.error_message = ""
    if state.status != "running":
        state.completed_at = utc_now()
    if all(child.cost_credits is not None for child in children) and not state.incomplete_receipt:
        state.cost_credits = sum(child.cost_credits for child in children)
        state.cost_source = "template_outputs"


def _resolve_states(
    states: list[TaskState],
    *,
    manifest: Path,
    project_path: Path,
    progress: bool = False,
) -> list[TaskState]:
    """Re-check already-submitted tasks once, over free read-only endpoints.

    A submitted task has already been billed. Whatever pixverse-runtime thinks, its outcome is
    unknown -- never "failed" -- until PixVerse itself reports a terminal status.
    Every recovered result is APPENDED to the manifest; no existing line is ever
    rewritten. Tasks still running are listed in `pending-reconcile.jsonl`.

    Returns the states that are still not terminal.
    """
    still_open: list[TaskState] = []
    by_type: dict[str, list[TaskState]] = {}
    for state in states:
        if state.outputs:
            _refresh_template_outputs(state, project_path=project_path, progress=progress)
            append_jsonl(manifest, _terminal_event(f"task.{state.status}", state))
            if state.status not in {"success", "failed"}:
                state.status = "unresolved"
                append_jsonl(manifest, _terminal_event("task.unresolved", state))
                still_open.append(state)
            continue
        if state.task_id:
            by_type.setdefault(
                "miniapps" if state.kind == "sound_effect_generator" else state.media_type, []
            ).append(state)

    for poll_type, group in by_type.items():
        ids = ",".join(state.task_id for state in group)
        try:
            result, payload = run_json(
                ["pixverse", "task", "status", "--ids", ids, "--type", poll_type, "--json"],
                timeout=40,
            )
        except subprocess.TimeoutExpired:
            _emit_progress(
                progress,
                f"Status re-check timed out for {ids}; keeping the billed task(s) unresolved for later reconcile.",
            )
            still_open.extend(group)
            continue
        if not result.ok or not isinstance(payload, dict):
            still_open.extend(group)
            continue
        by_id = {state.task_id: state for state in group}
        for task_id, info in payload.items():
            state = by_id.get(str(task_id))
            if state is None or not isinstance(info, dict):
                continue
            terminal, error_class, error_message = terminal_from_status(info)
            if terminal is None:
                continue
            previous = state.error_class or "orphan"
            _apply_terminal(state, info, terminal, error_class, error_message)
            if terminal == "success":
                _localize_successful_state(
                    state,
                    project_path=project_path,
                    progress=progress,
                )
            append_jsonl(
                manifest,
                _terminal_event(
                    f"task.{terminal}",
                    state,
                    reconciled=True,
                    reconciled_from=previous,
                ),
            )
            _emit_progress(
                progress,
                f"{state.spec.id} re-checked after the deadline: PixVerse reports {terminal} "
                f"(task {state.task_id}).",
            )
        still_open.extend(state for state in group if state.status not in {"success", "failed"})

    _record_pending_reconcile(still_open, project_path)
    return still_open


def _record_pending_reconcile(states: list[TaskState], project_path: Path) -> None:
    for state in states:
        append_jsonl(
            project_path / "pending-reconcile.jsonl",
            {
                "at": utc_now(),
                "id": state.spec.id,
                "task_id": state.task_id,
                "kind": state.kind,
                "media_type": state.media_type,
                "status": "unresolved",
                "error_class": state.error_class or "deadline_unresolved",
                "note": (
                    "The submitted task has no confirmed final result. "
                    "Re-check later with `pixverse-runtime queue reconcile "
                    "<project-slug>`, which is free and read-only."
                ),
            },
        )


def _state_from_manifest_row(row: dict[str, Any]) -> TaskState:
    """Rebuild a minimal TaskState from an append-only manifest event."""
    kind = str(row.get("kind") or "")
    if kind not in CREATE_KINDS and kind != "sound_effect_generator":
        kind = "video"
    command = str(row.get("command") or "")
    return TaskState(
        spec=TaskSpec(
            id=str(row.get("id") or ""),
            command=command,
            label=str(row.get("label") or ""),
        ),
        kind=kind,
        media_type=str(row.get("media_type") or media_type_for_kind(kind)),
        command=command,
        idempotency_key="",
        task_id=str(row.get("task_id") or ""),
        file_size_bytes=_receipt_size(row),
        status="unresolved",
        error_class=str(row.get("error_class") or ""),
        submitted_at=str(row.get("submitted_at") or ""),
        identity=row.get("identity"),
        provider_info={**failure_receipt(row.get("provider_info") or {}), **_correlation_ids(row)},
        template=row.get("template") or {},
        outputs=row.get("outputs") or [],
        incomplete_receipt=bool(row.get("incomplete_receipt")),
    )


def unresolved_manifest_entries(manifest: Path) -> list[dict[str, Any]]:
    return unresolved_queue_rows(read_jsonl(manifest))


def unresolved_queue_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return open submissions, including attempts interrupted before a receipt was saved."""
    latest: dict[tuple[str, str, str], dict[str, Any]] = {}
    terminal: set[tuple[str, str, str]] = set()
    scopes: dict[tuple[str, str], set[str]] = {}
    awaiting_receipt: dict[tuple[str, str, str], dict[str, Any]] = {}
    for row in _normalized_queue_events(rows):
        event = str(row.get("event") or "")
        spec_id = str(row.get("id") or "")
        task_id = str(row.get("task_id") or "")
        if not spec_id or not event.startswith("task.") or event == "task.localized":
            continue
        scope = json.dumps(row.get("identity"), sort_keys=True)
        attempt = (spec_id, str(row.get("command") or ""), scope)
        if not task_id:
            if event in {"task.intent", "task.unresolved"}:
                awaiting_receipt[attempt] = row
            elif event in {"task.not_accepted", "task.failed", "task.success"}:
                awaiting_receipt.pop(attempt, None)
            continue
        awaiting_receipt.pop(attempt, None)
        pair = (spec_id, task_id)
        known = scopes.setdefault(pair, set())
        if event == "task.progress" and row.get("identity") is None and known:
            # Older progress-only rows did not identify the session.
            if len(known) != 1:
                continue
            scope = next(iter(known))
            row = {**row, "identity": latest[(spec_id, task_id, scope)].get("identity")}
        known.add(scope)
        key = (spec_id, task_id, scope)
        latest.setdefault(key, {}).update(row)
        if event == "task.success" or (
            event == "task.failed" and row.get("error_class") not in UNRESOLVED_ERROR_CLASSES
        ):
            terminal.add(key)
    return [row for key, row in latest.items() if key not in terminal] + list(
        awaiting_receipt.values()
    )


def reconcile_project(*, project_path: Path, dry_run: bool = False) -> dict[str, Any]:
    """Recover billed-but-unrecorded tasks for a project. Free and read-only.

    Fixes both the deadline mis-accounting and the orphaned-task path (a queue
    process that died before its tasks finished).
    """
    manifest = project_path / "manifest.jsonl"
    candidates = [_state_from_manifest_row(row) for row in unresolved_manifest_entries(manifest)]
    try:
        current = (
            _queue_identity()
            if not dry_run
            and any(state.identity is not None and state.task_id for state in candidates)
            else None
        )
    except QueueIdentityUnavailable:
        current = None
    eligible = []
    deferred = []
    for state in candidates:
        issue = _receipt_identity_issue(state, state.identity if dry_run else current)
        if not state.task_id:
            issue = "receipt_task_id_missing"
        if issue:
            deferred.append(
                {
                    "id": state.spec.id,
                    "task_id": state.task_id,
                    "reason": issue,
                    "required_identity": state.identity,
                    **_correlation_ids(state.provider_info),
                }
            )
        else:
            eligible.append(state)
    checked = [
        {
            "id": state.spec.id,
            "task_id": state.task_id,
            "error_class": state.error_class or "orphan",
        }
        for state in eligible
    ]
    if dry_run:
        return {
            "dry_run": True,
            "checked": checked,
            "recovered": [],
            "confirmed_failed": [],
            "still_pending": checked + deferred,
        }
    _resolve_states(eligible, manifest=manifest, project_path=project_path)
    return {
        "dry_run": False,
        "checked": checked,
        "recovered": [
            {
                "id": state.spec.id,
                "task_id": state.task_id,
                "url": state.url,
                **(
                    {"audio_preview_url": state.audio_preview_url}
                    if state.audio_preview_url
                    else {}
                ),
                "path": state.path,
                "local_path": state.local_path,
                "local_preview_status": state.local_preview_status,
                **({"outputs": state.outputs} if state.outputs else {}),
            }
            for state in eligible
            if state.status == "success"
        ],
        "confirmed_failed": [
            {
                "id": state.spec.id,
                "task_id": state.task_id,
                "error_class": state.error_class,
                **({"outputs": state.outputs} if state.outputs else {}),
            }
            for state in eligible
            if state.status == "failed"
        ],
        "still_pending": deferred
        + [
            {
                "id": state.spec.id,
                "task_id": state.task_id,
                **({"outputs": state.outputs} if state.outputs else {}),
            }
            for state in eligible
            if state.status not in {"success", "failed"}
        ],
    }


def run_queue(
    *,
    spec_path: Path,
    project_path: Path,
    dry_run: bool = False,
    approved_submission_keys: set[str] | None = None,
    preflight_identity: dict[str, Any] | None = None,
    voice_inputs: dict[str, str] | None = None,
    poll_interval: float = 15.0,
    status_interval: float = 30.0,
    deadline_seconds: float = 25 * 60,
    progress: bool = True,
) -> list[dict[str, Any]]:
    # Downloading completed media must not prevent filling free generation
    # slots or checking other paid tasks. Keep local delivery bounded and let
    # the queue's main thread own manifest writes and the final result.
    with ThreadPoolExecutor(
        max_workers=QUEUE_DOWNLOAD_WORKERS, thread_name_prefix="pixverse-runtime-local-preview"
    ) as download_executor:
        return _run_queue(
            spec_path=spec_path,
            project_path=project_path,
            download_executor=download_executor,
            dry_run=dry_run,
            approved_submission_keys=approved_submission_keys,
            preflight_identity=preflight_identity,
            voice_inputs=voice_inputs,
            poll_interval=poll_interval,
            status_interval=status_interval,
            deadline_seconds=deadline_seconds,
            progress=progress,
        )


def _run_queue(
    *,
    spec_path: Path,
    project_path: Path,
    download_executor: ThreadPoolExecutor,
    dry_run: bool = False,
    approved_submission_keys: set[str] | None = None,
    preflight_identity: dict[str, Any] | None = None,
    voice_inputs: dict[str, str] | None = None,
    poll_interval: float = 15.0,
    status_interval: float = 30.0,
    deadline_seconds: float = 25 * 60,
    progress: bool = True,
) -> list[dict[str, Any]]:
    project, specs = read_task_specs(spec_path)
    manifest = project_path / "manifest.jsonl"
    deadline = time.monotonic() + deadline_seconds
    states, restored = _prepare_queue_states(
        project, specs, manifest if not dry_run else None, deadline
    )
    if dry_run:
        return [state.record() | {"status": "dry_run"} for state in states.values()]

    # A receipt or spec might change after a recovery quote. Never promote a
    # previously read-only item to a new paid submission without a fresh quote.
    if approved_submission_keys is not None:
        for state in states.values():
            if (
                state.status == "pending"
                and not state.spec.reuse
                and state.idempotency_key not in approved_submission_keys
            ):
                raise ValueError("Queue or receipts changed since preflight; obtain a fresh quote")

    # Verify restored work before an independent pending item can be submitted.
    def pause_for_identity(exc: QueueIdentityUnavailable) -> list[dict[str, Any]]:
        for state in states.values():
            if state.status == "running":
                state.status = "unresolved"
                state.error_class = "identity_unavailable"
                state.error_message = str(exc)
                append_jsonl(manifest, _terminal_event("task.unresolved", state))
        return [state.record() for state in states.values()]

    try:
        _check_queue_identity(
            [
                state
                for state in states.values()
                if state.status in {"running", "success"} or state.spec.reuse
            ],
            deadline,
            poll_interval,
        )
    except QueueIdentityUnavailable as exc:
        return pause_for_identity(exc)
    reused_ids = _apply_reused_states(states, manifest)
    for state in states.values():
        if state.kind == "template" and state.status == "pending":
            state.template = template_detail(split_command(state.command))
            state.media_type = output_media(state.template)
    if reused_ids:
        _emit_progress(
            progress,
            f"Reusing {len(reused_ids)} accepted asset(s) without new generation: {', '.join(reused_ids)}.",
        )

    for state in states.values():
        if state.status != "success":
            continue
        previous_localization = _localized_fields(state.record()), state.outputs
        _localize_successful_state(
            state,
            deadline=deadline,
            project_path=project_path,
            progress=progress,
        )
        if (_localized_fields(state.record()), state.outputs) != previous_localization:
            append_jsonl(
                manifest,
                {"event": "task.localized", "at": utc_now(), **state.record()},
            )

    _emit_progress(
        progress,
        f"Queue ready: {len(states)} task(s), polling every {poll_interval:g}s, deadline {deadline_seconds:g}s.",
    )
    restored_total = sum(restored.values())
    if restored_total:
        _emit_progress(
            progress,
            "Recovered unchanged queue state from the project manifest: "
            f"{restored['success']} ready, {restored['running']} still running, "
            f"{restored['unresolved']} unresolved, {restored['failed']} failed; "
            "no duplicate submissions were made for those tasks.",
        )
    progress_cache: dict[str, str] = {}
    periodic_cache: dict[str, tuple[str, float]] = {}
    task_progress_signatures: dict[str, str] = {}
    submitted_monotonic: dict[str, float] = {}

    def progress_once(key: str, message: str) -> None:
        if progress_cache.get(key) == message:
            return
        progress_cache[key] = message
        _emit_progress(progress, message)

    def progress_periodic(key: str, signature: str, message: str) -> None:
        now = time.monotonic()
        previous = periodic_cache.get(key)
        interval = max(status_interval, poll_interval, 1.0)
        if previous is None or previous[0] != signature or now - previous[1] >= interval:
            periodic_cache[key] = (signature, now)
            _emit_progress(progress, message)

    download_jobs: dict[str, Future[None]] = {}
    waiting_for_delivery: set[str] = set()

    def collect_downloads(*, wait: bool = False) -> None:
        for spec_id, future in list(download_jobs.items()):
            if not wait and not future.done():
                continue
            state = states[spec_id]
            try:
                if wait and time.monotonic() >= deadline and future.cancel():
                    _defer_preview(state)
                else:
                    # Running downloads use the same absolute deadline at subprocess launch.
                    # Join their cleanup before publishing the final state or releasing the pool.
                    future.result()
            except Exception as exc:
                # Delivery failures never change the provider's successful
                # generation or authorize a new paid attempt.
                state.local_preview_status = "download_failed"
                state.local_preview_error = str(exc)
                _emit_progress(
                    progress, f"{spec_id} generated successfully, but local delivery failed: {exc}"
                )
            append_jsonl(manifest, _terminal_event("task.success", state))
            del download_jobs[spec_id]
            finished = sum(
                item.status in {"success", "failed", "unresolved"} for item in states.values()
            )
            preview = "is ready" if state.local_path else "has no usable local preview yet"
            progress_once(
                f"success:{spec_id}",
                f"{spec_id} completed successfully — {state.spec.label or spec_id} {preview} "
                f"({finished}/{len(states)} generated or terminal).",
            )

    def stop_pending_for_account_failure() -> None:
        blocker = next(
            (
                item
                for item in states.values()
                if item.error_class in {"membership_required", "auth", "insufficient_balance"}
            ),
            None,
        )
        if blocker is None:
            return
        for pending in states.values():
            if pending.status != "pending":
                continue
            pending.status = "failed"
            pending.error_class = "account_blocked"
            pending.error_message = f"Not submitted: {blocker.spec.id} reported {blocker.error_class}. Wait for the user's account/route choice and a fresh preflight."
            pending.completed_at = utc_now()
            append_jsonl(manifest, _terminal_event("task.failed", pending))
        progress_once(
            "account-blocked",
            "Insufficient credits. Keep existing task IDs and check the active balance before offering alternatives. Do not retry."
            if blocker.error_class == "insufficient_balance"
            else "Account access stopped new submissions. Keep existing task IDs; show the subscription link and wait for upgrade or explicit fallback choice.",
        )

    pending_reference: TaskState | None = None
    while time.monotonic() < deadline:
        collect_downloads()
        stop_pending_for_account_failure()
        progressed = False
        # Capacity only affects new submissions. Polling an existing paid task
        # (or waiting for its dependent input) needs no account-slots request.
        ready_to_submit = any(
            state.status == "pending"
            and all(states[dep].status == "success" for dep in state.spec.depends_on)
            for state in states.values()
        )
        slots = read_slots() if ready_to_submit else {}
        inflight_by_type: dict[str, int] = {"image": 0, "video": 0, "audio": 0}
        for state in states.values():
            if state.status == "running":
                for output in state.outputs or [
                    {"media_type": state.media_type, "status": "running"}
                ]:
                    if output.get("status") not in {"success", "failed"}:
                        media = output["media_type"]
                        inflight_by_type[media] = inflight_by_type.get(media, 0) + 1

        # `remaining` already excludes work occupying the account's slots.
        # Treat it as a budget for NEW submissions, not a total inflight limit.
        # Only the explicit local safeguards (unknown/unlimited capacity and
        # audio) need to subtract this queue's known inflight tasks.
        submission_budget = {
            kind: max(0, slots.get(kind, 0)) for kind in ("image", "video", "audio")
        }
        for kind in submission_budget:
            local_limit = slots.get(f"{kind}_limit")
            if local_limit is not None:
                submission_budget[kind] = min(
                    submission_budget[kind], max(0, local_limit - inflight_by_type[kind])
                )
        shared_pool = bool(slots.get("shared_pool"))
        shared_budget = min(slots.get("image", 0), slots.get("video", 0))
        if "shared_limit" in slots:
            shared_budget = min(
                shared_budget, max(0, slots["shared_limit"] - sum(inflight_by_type.values()))
            )

        for state in states.values():
            if state.status != "pending":
                continue
            if any(states[dep].status != "success" for dep in state.spec.depends_on):
                blocking_statuses = {states[dep].status for dep in state.spec.depends_on}
                if blocking_statuses & {"failed", "unresolved"}:
                    temporary = "failed" not in blocking_statuses
                    state.status = "unresolved" if temporary else "failed"
                    state.error_class = "upstream_unresolved" if temporary else "upstream_failed"
                    state.completed_at = utc_now()
                    event = "task.blocked" if temporary else "task.failed"
                    append_jsonl(manifest, _terminal_event(event, state))
                    progress_once(
                        f"failed:{state.spec.id}",
                        f"{state.spec.id} was not submitted because an upstream task did not finish safely.",
                    )
                    progressed = True
                continue
            available = submission_budget[state.media_type]
            if shared_pool:
                available = min(available, shared_budget)
            if available <= 0:
                progress_once(
                    f"slot:{state.spec.id}",
                    f"{state.spec.id} is waiting for a {state.media_type} slot "
                    f"({inflight_by_type.get(state.media_type, 0)} awaiting status, {available} available"
                    f"{' in the shared pool' if shared_pool else ''}).",
                )
                continue
            waiting_for_delivery.discard(state.spec.id)
            try:
                resolved = substitute_placeholders(state.command, states)
            except ValueError as exc:
                # A successful provider task may still be resolving its metadata in
                # the download worker. Do not race that read or poison queue replay.
                if any(dep in download_jobs for dep in state.spec.depends_on):
                    waiting_for_delivery.add(state.spec.id)
                    continue
                state.status = "unresolved"
                state.error_class = "upstream_asset_unavailable"
                state.error_message = str(exc)
                state.completed_at = utc_now()
                append_jsonl(manifest, _terminal_event("task.blocked", state))
                progress_once(
                    f"failed:{state.spec.id}",
                    f"{state.spec.id} was not submitted because its upstream PixVerse media path is unavailable.",
                )
                progressed = True
                continue
            canvas_template = is_canvas_template(state.template)
            argv = (
                split_command(resolved) + ["--json", "--no-wait"]
                if canvas_template
                else ensure_async_json_args(split_command(resolved), state.idempotency_key)
            )
            try:
                current_identity = _queue_identity(
                    deadline,
                    poll_interval
                    if any(item.status == "running" for item in states.values())
                    else None,
                )
            except QueueIdentityUnavailable as exc:
                collect_downloads(wait=True)
                state.error_message = str(exc)
                return pause_for_identity(exc)
            if (
                voice_inputs
                and state.spec.id in voice_inputs
                and fingerprint(split_command(resolved)) != voice_inputs[state.spec.id]
            ):
                raise ValueError("Voice inputs changed since pricing. Obtain a fresh quote.")
            if preflight_identity is not None and preflight_identity != current_identity:
                raise QueueIdentityMismatch(
                    "Account, workspace or region changed since preflight. Run a fresh preflight."
                )
            if state.identity is not None and state.identity != current_identity:
                raise QueueIdentityMismatch(
                    "Restore the original CLI account, workspace and region before resuming this queue."
                )
            if any(
                states[dep].identity is not None and states[dep].identity != current_identity
                for dep in state.spec.depends_on
            ):
                raise QueueIdentityMismatch(
                    "Restore the original CLI account, workspace and region of the queue dependencies."
                )
            state.identity = current_identity
            if effective_pixverse_region(argv) != state.identity["region"]:
                raise ValueError(
                    "Set PIXVERSE_REGION for the whole queue so submission and recovery use the same region."
                )
            append_jsonl(manifest, _terminal_event("task.intent", state))
            progress_once(
                f"submit:{state.spec.id}",
                f"Submitting {state.spec.id} ({state.media_type}): {state.spec.label or state.spec.id}.",
            )
            try:
                result, payload = _run_json_with_wait_feedback(
                    argv,
                    timeout=90,
                    progress=progress,
                    feedback_interval=status_interval,
                    message=(
                        f"Still submitting {state.spec.id}; PixVerse has not returned a task id yet. "
                        "The request is still in flight and no duplicate retry has been sent."
                    ),
                )
            except subprocess.TimeoutExpired:
                state.status = "unresolved"
                state.error_class = "submit_timeout_unknown"
                state.error_message = (
                    "PixVerse CLI did not return a task id before the submission timeout. "
                    "The request may have reached the provider, so pixverse-runtime did not retry or claim that no credits were spent."
                )
                state.completed_at = utc_now()
                append_jsonl(manifest, _terminal_event("task.unresolved", state))
                progress_once(
                    f"unresolved:{state.spec.id}",
                    f"{state.spec.id} submission outcome is unknown; no task id returned and no duplicate retry was sent.",
                )
                progressed = True
                continue
            if not result.ok:
                payload = _parse_error_payload(result, payload)
            receipt_id = extract_task_id(
                payload if result.ok else failure_receipt(payload), state.kind
            )
            grouped_template = canvas_template
            if state.kind == "template" and not canvas_template and result.ok:
                for media in ("image", "video"):
                    ids = payload.get(f"{media}_ids")
                    if isinstance(ids, list):
                        payload = {
                            **payload,
                            "outputs": [
                                {"media_id": media_id, "media_type": media} for media_id in ids
                            ],
                        }
                        grouped_template = True
                        break
            if grouped_template:
                receipts, complete = template_outputs(payload)
                if receipts:
                    state.outputs = [
                        {
                            "id": f"{state.spec.id}-output-{index}",
                            "kind": item["media_type"],
                            "media_type": item["media_type"],
                            "task_id": str(item["media_id"]),
                            "status": "running",
                            "command": state.command,
                        }
                        for index, item in enumerate(receipts, 1)
                    ]
                    state.task_id = state.outputs[0]["task_id"]
                    state.status = "running"
                    state.submitted_at = utc_now()
                    state.incomplete_receipt = not complete or not result.ok
                    state.provider_info = payload
                    if not result.ok:
                        state.error_class = classify_error(result, payload)
                        if state.error_class in PUBLIC_FAILURE_MESSAGES:
                            state.provider_info = failure_receipt(payload)
                    append_jsonl(manifest, _terminal_event("task.submitted", state))
                    stop_pending_for_account_failure()
                    submission_budget["image"] = submission_budget["video"] = 0
                    if shared_pool:
                        shared_budget = 0
                    progressed = True
                    continue
                terminal_failure = (
                    review_failure(payload)
                    or classify_error(result, payload) == "generation_failed"
                ) and not receipt_id
                if result.ok or (
                    not terminal_failure
                    and classify_error(result, payload)
                    not in {
                        "concurrency",
                        "auth",
                        "membership_required",
                        "insufficient_balance",
                        "param_invalid",
                    }
                    and result.returncode != 6
                ):
                    state.status = "unresolved"
                    state.error_class = "template_submission_unknown"
                    media = canvas_receipt_media(payload, state.template)
                    state.incomplete_receipt = True
                    if receipt_id and media in ("image", "video"):
                        state.task_id = receipt_id
                        state.media_type = media
                        state.outputs = [
                            {
                                "id": f"{state.spec.id}-output-1",
                                "kind": media,
                                "media_type": media,
                                "task_id": receipt_id,
                                "status": "running",
                                "command": state.command,
                            }
                        ]
                    state.error_message = "Template submission may have created media; no complete receipt returned. Do not resubmit automatically."
                    state.provider_info = failure_receipt(payload) if not result.ok else payload
                    append_jsonl(manifest, _terminal_event("task.unresolved", state))
                    progressed = True
                    continue
            if not result.ok:
                state.error_class = classify_error(result, payload)
                if state.kind == "draft-final" and not final_rejected(
                    payload, has_receipt=bool(receipt_id)
                ):
                    state.error_class = "submission_unknown"
                # Do not inspect every reference up front. Only a definite
                # pre-submission image-limit rejection activates this fallback,
                # and only for generated image placeholders with a known task id.
                # The retry is safe because the rejected response contained no
                # provider task id; a distinct key prevents a cached rejection
                # from shadowing the repaired local-input request.
                if (
                    state.error_class
                    in {
                        "reference_input_invalid",
                        "input_too_large",
                    }
                    and not receipt_id
                ):
                    append_jsonl(manifest, _terminal_event("task.not_accepted", state))
                    localized = _localized_internal_image_command(
                        state=state,
                        states=states,
                        project_path=project_path,
                        deadline=deadline,
                    )
                    if localized is None and time.monotonic() >= deadline:
                        # The server explicitly declined the first request. Its retry
                        # has no intent yet; keep that journal entry recoverable.
                        pending_reference = state
                        state.error_class = ""
                        state.error_message = "Queue deadline reached during reference download. Resume to submit the corrected request."
                        break
                    if localized is not None:
                        localized_command, localized_assets = localized
                        try:
                            _check_queue_identity([state], deadline)
                        except QueueIdentityUnavailable as exc:
                            collect_downloads(wait=True)
                            state.error_class = ""
                            state.error_message = str(exc)
                            return pause_for_identity(exc)
                        append_jsonl(
                            manifest,
                            {
                                "event": "task.reference_fallback",
                                "at": utc_now(),
                                **state.record(),
                                "trigger_error_class": state.error_class,
                                "localized_assets": localized_assets,
                                "note": (
                                    "The provider rejected an internal media path before task submission. "
                                    "pixverse-runtime localized the generated image and retried once through PixVerse "
                                    "CLI's built-in local-image resize path."
                                ),
                            },
                        )
                        progress_once(
                            f"reference-fallback:{state.spec.id}",
                            f"{state.spec.id} hit a reference-image limit before submission; "
                            "localized the internal image and retrying once through the CLI's safe resize path.",
                        )
                        retry_key = stable_key(
                            project,
                            state.spec.id,
                            f"{state.command}:localized-reference-fallback:v1",
                        )
                        retry_argv = ensure_async_json_args(
                            split_command(localized_command),
                            retry_key,
                        )
                        append_jsonl(manifest, _terminal_event("task.intent", state))
                        try:
                            result, payload = _run_json_with_wait_feedback(
                                retry_argv,
                                timeout=90,
                                progress=progress,
                                feedback_interval=status_interval,
                                message=(
                                    f"Still submitting the repaired {state.spec.id} request; "
                                    "no further retry will be sent without a provider result."
                                ),
                            )
                        except subprocess.TimeoutExpired:
                            state.status = "unresolved"
                            state.error_class = "submit_timeout_unknown"
                            state.error_message = (
                                "The one-time localized-reference retry did not return a task id before "
                                "the submission timeout. It may have reached PixVerse, so pixverse-runtime did not retry again."
                            )
                            state.completed_at = utc_now()
                            append_jsonl(manifest, _terminal_event("task.unresolved", state))
                            progress_once(
                                f"unresolved:{state.spec.id}",
                                f"{state.spec.id} localized-reference retry outcome is unknown; no duplicate retry was sent.",
                            )
                            progressed = True
                            continue
                        if not result.ok:
                            payload = _parse_error_payload(result, payload)
                            receipt_id = extract_task_id(failure_receipt(payload), state.kind)
                        state.error_class = "" if result.ok else classify_error(result, payload)
                if not result.ok:
                    if state.error_class == "concurrency":
                        code = str(payload.get("code"))
                        definite_limit = result.returncode == 7 or code in {
                            str(value) for value in CONCURRENCY_CODES
                        }
                        if (
                            state.kind == "draft-final"
                            or receipt_id
                            or not definite_limit
                            or code == "500054"
                        ):
                            state.error_class = "submission_unknown"
                    if state.error_class == "concurrency":
                        append_jsonl(manifest, _terminal_event("task.not_accepted", state))
                        # A definite full-pool response invalidates this pass's
                        # capacity snapshot. Do not probe every pending task;
                        # poll existing work, then obtain fresh capacity.
                        submission_budget[state.media_type] = 0
                        progress_once(
                            f"concurrency:{state.spec.id}",
                            f"{state.spec.id} hit a PixVerse concurrency response; waiting instead of resubmitting.",
                        )
                        if shared_pool:
                            shared_budget = 0
                            break
                        continue
                    if receipt_id and state.error_class in GENERIC_CREATE_ERRORS:
                        state.error_class = "submission_unknown"
                    state.status = (
                        "unresolved"
                        if state.error_class == "submission_unknown"
                        or (receipt_id and state.error_class == "insufficient_balance")
                        else "failed"
                    )
                    if (
                        state.status == "unresolved"
                        or state.kind == "sound_effect_generator"
                        or (receipt_id and review_failure(payload))
                    ):
                        state.task_id = receipt_id or ""
                    state.error_message = PUBLIC_FAILURE_MESSAGES.get(
                        state.error_class, result.stderr or result.stdout
                    )
                    state.completed_at = utc_now()
                    state.provider_info = payload if isinstance(payload, dict) else {}
                    if state.error_class in PUBLIC_FAILURE_MESSAGES:
                        state.provider_info = failure_receipt(state.provider_info)
                    state.status_code = state.provider_info.get("code")
                    append_jsonl(manifest, _terminal_event(f"task.{state.status}", state))
                    progress_once(
                        f"{state.status}:{state.spec.id}",
                        f"{state.spec.id} {state.status}: {state.error_class}.",
                    )
                    stop_pending_for_account_failure()
                    progressed = True
                    continue
            task_id = extract_task_id(payload, state.kind)
            if not task_id:
                state.status = "unresolved"
                state.error_class = "submission_unknown"
                state.error_message = PUBLIC_FAILURE_MESSAGES["submission_unknown"]
                state.completed_at = utc_now()
                state.provider_info = failure_receipt(payload)
                append_jsonl(manifest, _terminal_event("task.unresolved", state))
                progress_once(
                    f"unresolved:{state.spec.id}",
                    f"{state.spec.id} returned no task ID. Retain the original receipt and check the submission before retrying.",
                )
                progressed = True
                continue
            state.task_id = task_id
            state.status = "running"
            state.submitted_at = utc_now()
            submitted_monotonic[state.spec.id] = time.monotonic()
            state.raw = payload
            state.provider_info = _correlation_ids(payload)
            state.error_class = ""
            state.error_message = ""
            state.cost_credits, source = extract_credit_cost(payload)
            state.cost_source = f"submit.{source}" if source else ""
            inflight_by_type[state.media_type] = inflight_by_type.get(state.media_type, 0) + 1
            submission_budget[state.media_type] -= 1
            if shared_pool:
                shared_budget -= 1
            append_jsonl(manifest, {"event": "task.submitted", "at": utc_now(), **state.record()})
            progress_once(
                f"submitted:{state.spec.id}", f"Submitted {state.spec.id}: task {state.task_id}."
            )
            progressed = True

        running = [state for state in states.values() if state.status == "running"]
        if running:
            try:
                _check_queue_identity(running, deadline, poll_interval)
            except QueueIdentityUnavailable as exc:
                collect_downloads(wait=True)
                return pause_for_identity(exc)
            by_type: dict[str, list[TaskState]] = {}
            for state in running:
                if state.outputs:
                    _refresh_template_outputs(
                        state, project_path=project_path, progress=progress, deadline=deadline
                    )
                    event = "task.outputs" if state.status == "running" else f"task.{state.status}"
                    append_jsonl(manifest, _terminal_event(event, state))
                    progressed = True
                    continue
                by_type.setdefault(
                    "miniapps" if state.kind == "sound_effect_generator" else state.media_type, []
                ).append(state)
            for poll_type, group in by_type.items():
                ids = ",".join(state.task_id for state in group)
                progress_once(
                    f"poll:{poll_type}:{ids}", f"Polling {len(group)} {poll_type} task(s): {ids}."
                )
                try:
                    result, payload = run_json(
                        ["pixverse", "task", "status", "--ids", ids, "--type", poll_type, "--json"],
                        timeout=40,
                    )
                except subprocess.TimeoutExpired:
                    progress_once(
                        f"poll-timeout:{poll_type}:{ids}",
                        f"Status check timed out for {ids}; the paid task stays running and will be checked again.",
                    )
                    continue
                if not result.ok or not isinstance(payload, dict):
                    continue
                by_id = {state.task_id: state for state in group}
                for task_id, info in payload.items():
                    if not isinstance(info, dict):
                        continue
                    state = by_id.get(str(task_id))
                    if state is None:
                        continue
                    terminal, error_class, error_message = terminal_from_status(info)
                    if terminal is None:
                        status_text = str(
                            info.get("status") or info.get("status_code") or "running"
                        )
                        percent = info.get("progress_percent")
                        percent_suffix = f", {percent}%" if percent not in (None, "") else ""
                        code = info.get("status_code")
                        code_suffix = f", code {code}" if code not in (None, "") else ""
                        elapsed = _format_elapsed(
                            time.monotonic()
                            - submitted_monotonic.get(state.spec.id, time.monotonic())
                        )
                        signature = f"{status_text}:{code}:{percent}"
                        # Provider state is often unchanged across dozens of polls.
                        # Emit and persist only real state/percent changes; the aggregate
                        # studio heartbeat owns elapsed-time reassurance.
                        if task_progress_signatures.get(state.spec.id) != signature:
                            task_progress_signatures[state.spec.id] = signature
                            _emit_progress(
                                progress,
                                f"{state.spec.id} still {status_text}{percent_suffix}{code_suffix}; "
                                f"elapsed {elapsed}; task {state.task_id}.",
                            )
                            append_jsonl(
                                manifest,
                                {
                                    "event": "task.progress",
                                    **({"identity": state.identity} if state.identity else {}),
                                    "at": utc_now(),
                                    "id": state.spec.id,
                                    "task_id": state.task_id,
                                    "status": info.get("status"),
                                    "status_code": info.get("status_code"),
                                    "progress_percent": info.get("progress_percent"),
                                },
                            )
                        continue
                    _apply_terminal(
                        state, info, terminal, error_class, error_message, deadline=deadline
                    )
                    if terminal == "success":
                        state.local_preview_status = "downloading"
                        download_jobs[state.spec.id] = download_executor.submit(
                            _localize_successful_state,
                            state,
                            deadline=deadline,
                            project_path=project_path,
                            progress=progress,
                        )
                    else:
                        progress_once(
                            f"failed:{state.spec.id}", f"{state.spec.id} failed: {error_class}."
                        )
                        append_jsonl(manifest, _terminal_event(f"task.{terminal}", state))
                    progressed = True

        collect_downloads()
        status_counts = {
            status: sum(state.status == status for state in states.values())
            for status in ("success", "failed", "unresolved", "running", "pending")
        }
        active_labels = [
            state.spec.label or state.spec.id
            for state in states.values()
            if state.status == "running"
        ][:3]
        local_ready = sum(state.local_preview_status == "ready" for state in states.values())
        heartbeat_signature = ":".join(
            f"{task_id}={state.status}:{state.local_preview_status}"
            for task_id, state in states.items()
        )
        active_text = ", ".join(active_labels) if active_labels else "none"
        progress_periodic(
            "queue-heartbeat",
            heartbeat_signature,
            "Studio heartbeat: "
            f"{status_counts['success']}/{len(states)} generated, {local_ready} local previews ready, "
            f"{len(download_jobs)} downloading or queued for download, "
            f"{status_counts['running']} awaiting provider status, {status_counts['pending']} waiting, "
            f"{status_counts['failed']} failed, {status_counts['unresolved']} unresolved; active: {active_text}.",
        )

        if all(state.status in {"success", "failed", "unresolved"} for state in states.values()):
            collect_downloads(wait=True)
            _emit_progress(
                progress,
                f"Queue finished — {status_counts['success']}/{len(states)} asset task(s) ready, "
                f"{status_counts['failed']} failed, {status_counts['unresolved']} unresolved.",
            )
            return [state.record() for state in states.values()]
        # A submission is progress, but does not justify immediately polling
        # the same still-running job again. Advance ready dependencies now;
        # otherwise let the normal polling interval elapse.
        can_advance_pending = any(
            state.status == "pending"
            and all(
                states[dep].status not in {"pending", "running"} for dep in state.spec.depends_on
            )
            for state in states.values()
        )
        if not progressed or not can_advance_pending:
            time.sleep(min(max(poll_interval, 1.0), max(0.0, deadline - time.monotonic())))

    unresolved: list[TaskState] = []
    waiting = _delivery_blocked_chain(states, waiting_for_delivery)
    for state in states.values():
        if state is pending_reference or state.status in {"success", "failed", "unresolved"}:
            continue
        state.completed_at = utc_now()
        if not state.task_id:
            if state.spec.id in waiting:
                state.status = "unresolved"
                state.error_class = "upstream_asset_unavailable"
                state.error_message = "Queue deadline reached while waiting for upstream delivery. Resume the same queue."
                append_jsonl(manifest, _terminal_event("task.blocked", state))
                continue
            # Never submitted: no PixVerse task exists and nothing was billed.
            state.status = "failed"
            state.error_class = "deadline_not_submitted"
            state.error_message = (
                "Queue deadline reached before this task was submitted. "
                "No PixVerse task was created and no credits were spent."
            )
            append_jsonl(manifest, _terminal_event("task.failed", state))
            progress_once(
                f"deadline:{state.spec.id}",
                f"{state.spec.id} was never submitted before the queue deadline; no credits were spent.",
            )
            continue
        # Submitted means billed. Outcome unknown, not failed.
        state.status = "unresolved"
        state.error_class = "deadline_unresolved"
        state.error_message = (
            "Queue deadline reached while PixVerse was still working on this task. "
            "The outcome and credit settlement are unknown. Recover the original task ID."
        )
        append_jsonl(manifest, _terminal_event("task.unresolved", state))
        unresolved.append(state)
    _record_pending_reconcile(unresolved, project_path)
    collect_downloads(wait=True)
    _emit_progress(progress, "Queue finished at deadline.")
    return [state.record() for state in states.values()]


def _format_elapsed(seconds: float) -> str:
    seconds = max(0, int(seconds))
    minutes, remainder = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}h{minutes:02d}m{remainder:02d}s"
    if minutes:
        return f"{minutes}m{remainder:02d}s"
    return f"{remainder}s"


def apply_generation_defaults(argv: list[str]) -> list[str]:
    # Studio can use a bundled capability manifest different from the public CLI.
    return creation_core.apply_generation_defaults(argv, capabilities=load_create_capabilities())


def validate_create_argv(argv: list[str]) -> str:
    return creation_core.validate_create_argv(argv, capabilities=load_create_capabilities())
