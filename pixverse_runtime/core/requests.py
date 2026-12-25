"""Durable, independent creation requests with no production queue dependency."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from .account import VIDEO_GENERATION_KINDS, video_credit_guidance
from .account import account_identity as identity
from .billing import (
    _entitlement_issues,
    billing_snapshot,
    fingerprint,
    insufficient_balance_blocker,
    quote_argv,
)
from .capabilities import load_create_capabilities
from .generation_contract import (
    INSUFFICIENT_BALANCE_CODES,
    MEDIA_ID_ARRAYS,
    MEDIA_ID_FIELDS,
    PUBLIC_FAILURE_MESSAGES,
    _parse_error_payload,
    extract_credit_cost,
    extract_task_ids,
    failure_receipt,
    final_rejected,
    review_failure,
    review_recovery,
    valid_media_id,
)
from .model_defaults import DEFAULT_VIDEO_MODELS, LEGACY_SUNBURST_MODEL, VIDEO_QUALITY
from .pixverse import (
    _argv_option_value,
    apply_generation_defaults,
    classify_error,
    create_kind,
    ensure_async_json_args,
    ensure_local_asset,
    media_type_for_kind,
    result_urls,
    terminal_from_status,
    validate_create_argv,
    verify_v7_draft,
)
from .preferences import project_quote_confirmation_state
from .shell import run_json
from .state import repo_root, utc_now
from .template import (
    canvas_receipt_media,
    is_canvas_template,
    output_media,
    template_detail,
    template_outputs,
)


@contextmanager
def request_lock(path: Path):
    """Kernel lock releases on process exit; intent is persisted before submission."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(".lock").open("a+b") as handle:
        if os.name == "nt":
            import msvcrt

            handle.write(b"0")
            handle.flush()
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            if os.name == "nt":
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle, fcntl.LOCK_UN)


def save(path: Path, data: dict[str, Any]) -> None:
    data["updated_at"] = utc_now()
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".request-")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def receipt_path(request_id: str) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", request_id):
        raise ValueError("Request ID must contain 1–80 letters, digits, hyphens or underscores.")
    return repo_root() / "projects" / "pixverse-requests" / (request_id + ".json")


def request_argv(argv: list[str]) -> list[str]:
    if argv[:2] == ["miniapps", "create"]:
        return ["pixverse", *argv]
    return ["pixverse", "create", *argv]


def prepare(
    argv: list[str],
    request_id: str,
    *,
    accept_basic_fallback: bool = False,
    snapshot: dict | None = None,
) -> tuple[list[str], dict]:
    # Inspect all user arguments, including global options before the create mode.
    # These are managed by the durable receipt, never by an untracked caller.
    reserved = {
        "--idempotency-key",
        "--client-request-id",
        "--region",
        "--env",
        "--workspace-id",
        "--no-wait",
        "--wait",
        "--timeout",
        "--json",
        "-p",
    }
    if any(arg.split("=", 1)[0] in reserved for arg in argv):
        raise ValueError(
            "Request identity, region, workspace and output controls are managed by the runtime."
        )
    argv = apply_generation_defaults(request_argv(argv))
    if any(arg == "-" for arg in argv[2:]) or any("{{" in arg for arg in argv):
        raise ValueError(
            "Provide stable literal inputs or local files; stdin and dependency placeholders are unsupported."
        )
    kind = validate_create_argv(argv)
    if kind != "sound_effect_generator" and not load_create_capabilities().get("modes", {}).get(
        kind
    ):
        raise ValueError(
            "Create capabilities are unavailable; repair the managed CLI before generation."
        )
    # One request owns one independent creation. Explicit image batches use separate IDs.
    for i, value in enumerate(argv):
        if (
            value == "--count"
            and (i + 1 == len(argv) or argv[i + 1] != "1")
            or value.startswith("--count=")
            and value != "--count=1"
        ):
            raise ValueError("Use one request ID per image or clip; --count must be 1.")
    snapshot = (
        snapshot
        if snapshot is not None
        else billing_snapshot(usage_limit=0, include_slots=False, include_model_catalogs=False)
    )
    account = snapshot.get("account", {})
    bound_identity = (
        identity(snapshot) if kind != "voice" or account.get("authenticated") is not False else None
    )
    line = quote_argv(argv, task_id=request_id, snapshot=snapshot)
    confirmation = project_quote_confirmation_state("pixverse-requests")
    if kind == "draft-final":
        verify_v7_draft(line["params"]["video_id"], run_json)
        confirmation = {**confirmation, "requires_confirmation": True, "effective_mode": "require"}
    quote = {
        "account": account,
        "lines": [line],
        "planned_generation_tasks": 1,
        "membership_choice_required": account.get("membership_tier") == "basic"
        and not accept_basic_fallback,
        "entitlement_issues": _entitlement_issues(
            [line], account.get("membership_tier", "unknown")
        ),
        "requires_confirmation": confirmation["requires_confirmation"],
        "confirmation": confirmation,
        "basic_fallback_accepted": accept_basic_fallback,
    }
    quote["blocker"] = insufficient_balance_blocker(quote)
    if quote["blocker"] == "insufficient_balance" and kind in VIDEO_GENERATION_KINDS:
        quote["video_credit_guidance"] = video_credit_guidance(
            line, account.get("credits_total"), load_create_capabilities()
        )
    if bound_identity is not None:
        quote["identity"] = bound_identity
    return argv, quote


def confirm_bound_quote(path: Path, quote: dict, *, confirmed: bool, batch: str) -> bool:
    """Bind --confirmed to the last displayed plan. Never store prompt or file contents."""
    lines = quote.get("lines", [])
    voices = [
        (line["id"], line["voice_input_digest"], line["pre_generation_credits"])
        for line in lines
        if line.get("voice_input_digest")
    ]
    finals = [
        (line["id"], line["params"]["video_id"], line["params"]["quality"])
        for line in lines
        if line.get("kind") == "draft-final" and line.get("count")
    ]
    if not voices and not finals and not path.exists():
        return confirmed
    binding = [
        batch,
        quote.get("identity") or quote.get("preflight_identity") or identity(quote),
        quote.get("approved_submission_keys"),
        voices,
    ]
    if finals:
        binding.append(finals)
    digest = hashlib.sha256(json.dumps(binding, sort_keys=True).encode()).hexdigest()
    if confirmed and path.is_file():
        if json.loads(path.read_text(encoding="utf-8")).get("digest") == digest:
            path.unlink()
            return True
    path.parent.mkdir(parents=True, exist_ok=True)
    save(path, {"digest": digest})
    return False


def create(
    argv: list[str],
    request_id: str,
    *,
    preflight: bool = False,
    confirmed: bool = False,
    accept_basic_fallback: bool = False,
) -> dict:
    path = receipt_path(request_id)
    with request_lock(path):
        if path.exists():
            record = json.loads(path.read_text(encoding="utf-8"))
            supplied = request_argv(argv)
            bound = record["argv"]
            # Older receipts store the effective command, including the original model.
            # Rebuild omitted defaults in their original order for fingerprint comparison.
            bound_model = _argv_option_value(bound, "--model", "-m")
            # A capability refresh may change the default in either direction.
            # Rebuild the saved invocation without reselecting its model.
            original = supplied
            supplied_model = _argv_option_value(supplied, "--model", "-m")
            if bound_model in (*DEFAULT_VIDEO_MODELS, "seedance-2.5") and not supplied_model:
                original = [*supplied, "--model", bound_model]
            # Seedance 2.5 also defaulted to 1080p when explicitly selected.
            if (
                bound_model == "seedance-2.5"
                or (bound_model == "pixverse-v7" and not supplied_model)
            ) and not _argv_option_value(supplied, "--quality", "-q"):
                original = [*original, "--quality", VIDEO_QUALITY]
            matches = supplied == bound or apply_generation_defaults(original) == bound
            if not matches and bound_model == "pixverse-v7":
                matches = apply_generation_defaults(original, legacy_receipt=True) == bound
            if not matches and bound_model == LEGACY_SUNBURST_MODEL:
                matches = apply_generation_defaults(supplied, legacy_receipt=True) == bound
            snapshot = billing_snapshot(
                usage_limit=0, include_slots=False, include_model_catalogs=False
            )
            if (
                not matches
                or record["fingerprint"] != fingerprint(bound)
                or record["identity"] != identity(snapshot)
            ):
                raise ValueError(
                    "Request ID belongs to different arguments, files, account, workspace or region; do not resubmit it."
                )
            return record
        argv, quote = prepare(argv, request_id, accept_basic_fallback=accept_basic_fallback)
        digest = fingerprint(argv)
        voice_digest = quote["lines"][0].get("voice_input_digest")
        if voice_digest and voice_digest != digest:
            raise ValueError("Voice inputs changed since pricing. Obtain a fresh quote.")
        if not quote["blocker"] and quote["requires_confirmation"]:
            confirmed = confirm_bound_quote(
                path.with_suffix(".quote.json"),
                quote,
                confirmed=confirmed and not preflight,
                batch=digest,
            )
        if preflight or quote["blocker"] or quote["requires_confirmation"] and not confirmed:
            return {
                "status": "preflight",
                "generation_started": False,
                "request_id": request_id,
                "quote": quote,
                "error": quote["blocker"]
                or (
                    "quote_confirmation_required"
                    if quote["requires_confirmation"] and not confirmed
                    else ""
                ),
            }
        if (
            create_kind(argv) == "draft-final"
            and identity(
                billing_snapshot(usage_limit=0, include_slots=False, include_model_catalogs=False)
            )
            != quote["identity"]
        ):
            raise ValueError("Draft Final account or workspace changed. Obtain a fresh quote.")
        if voice_digest:
            current = billing_snapshot(
                usage_limit=0, include_slots=False, include_model_catalogs=False
            )
            if identity(current) != quote["identity"] or fingerprint(argv) != voice_digest:
                return {
                    "status": "preflight",
                    "generation_started": False,
                    "request_id": request_id,
                    "error": "voice_preflight_changed",
                    "message": "Voice inputs, account, workspace or region changed. Run a fresh preflight before submitting.",
                }
        kind = create_kind(argv)
        detail = template_detail(argv) if kind == "template" else {}
        record = {
            "request_id": request_id,
            "fingerprint": digest,
            "identity": quote["identity"],
            "argv": argv,
            "quote": quote,
            "status": "unresolved",
            "outputs": [],
            "created_at": utc_now(),
        }
        # Atomic write before ANY paid call. A crash or timeout must never produce a new attempt.
        save(path, record)
        key = hashlib.sha256(
            json.dumps([quote["identity"], request_id, digest], sort_keys=True).encode()
        ).hexdigest()[:32]
        record["client_request_id"] = key
        args = (
            argv + ["--json", "--no-wait"]
            if is_canvas_template(detail)
            else ensure_async_json_args(argv, key)
        )
        save(path, record)
        try:
            result, payload = run_json(args, timeout=90)
        except (subprocess.TimeoutExpired, OSError) as exc:
            record["error"] = "submission_unknown"
            record.update(review_recovery(record["error"], has_id=False))
            record["message"] = str(exc)
            save(path, record)
            return record
        if not result.ok:
            payload = _parse_error_payload(result, payload)
        record["response"] = payload
        outputs, complete = template_outputs(payload) if is_canvas_template(detail) else ([], True)
        outputs = [
            {"task_id": str(item["media_id"]), "media_type": item["media_type"]} for item in outputs
        ]
        receipt = payload if result.ok else failure_receipt(payload)
        media_type = output_media(detail) if kind == "template" else media_type_for_kind(kind)
        if is_canvas_template(detail):
            media_type = canvas_receipt_media(payload, detail)
        ids = extract_task_ids(receipt, media_type if kind == "template" and media_type else kind)
        if not outputs and media_type:
            outputs = [{"task_id": value, "media_type": media_type} for value in ids]
        record["outputs"] = outputs
        record["status"] = "running" if outputs and result.ok and complete else "unresolved"
        record["incomplete_receipt"] = not complete
        if (
            kind == "draft-final"
            and (not result.ok or not outputs)
            and not final_rejected(payload, has_receipt=bool(outputs))
        ):
            record["error"] = "submission_unknown"
            record.update(review_recovery(record["error"], has_id=bool(outputs)))
            record["message"] = PUBLIC_FAILURE_MESSAGES[record["error"]]
            record["response"] = failure_receipt(payload)
        elif not result.ok:
            record["error"] = classify_error(result, payload)
            if kind == "draft-final" and not outputs:
                record["status"] = "failed"
            record.update(review_recovery(record["error"], has_id=bool(outputs or ids)))
            if (
                record["error"] == "insufficient_balance"
                and kind in VIDEO_GENERATION_KINDS
                and not ids
                and not outputs
                and str(payload.get("code")) in {str(code) for code in INSUFFICIENT_BALANCE_CODES}
            ):
                record["status"] = "failed"
                credits = None
                try:
                    refreshed = billing_snapshot(
                        usage_limit=0, include_slots=False, include_model_catalogs=False
                    )
                    if identity(refreshed) == record["identity"]:
                        credits = refreshed["account"].get("credits_total")
                except (ValueError, OSError, subprocess.TimeoutExpired):
                    pass
                record["video_credit_guidance"] = video_credit_guidance(
                    quote["lines"][0],
                    credits,
                    load_create_capabilities(),
                )
            record["message"] = PUBLIC_FAILURE_MESSAGES.get(
                record["error"], result.stderr or result.stdout
            )
            if (
                not outputs
                and not ids
                and (review_failure(payload) or record["error"] == "generation_failed")
            ):
                record["status"] = "failed"
                record["incomplete_receipt"] = False
            if record["error"] in PUBLIC_FAILURE_MESSAGES:
                record["response"] = receipt
        save(path, record)
        return record


def _repair_legacy_output_ids(record: dict) -> None:
    """Old merged creation errors could persist both an unrelated generic ID and the media batch."""
    response = record.get("response")
    if not isinstance(response, dict) or type(response.get("id")) not in (str, int):
        return
    if not (
        record.get("submission_error")
        or (record.get("status") in {"unresolved", "running"} and record.get("error"))
    ):
        return
    argv = record.get("argv") or []
    if len(argv) < 3 or argv[1] != "create" or argv[2] == "template":
        return
    media = media_type_for_kind(argv[2])
    batch = response.get(f"{media}_ids")
    if (
        not isinstance(batch, list)
        or not batch
        or not all(valid_media_id(value) for value in batch)
    ):
        return
    typed = {str(value) for value in batch}
    if valid_media_id(response.get(f"{media}_id")):
        typed.add(str(response[f"{media}_id"]))
    outputs = record.get("outputs") or []
    if not all(isinstance(item, dict) and item.get("media_type") == media for item in outputs):
        return
    stored = {str(item.get("task_id", "")) for item in outputs}
    extra = stored - typed
    # The old extractor selected a generic id before appending the typed batch.
    # Other receipt shapes can identify additional legitimate outputs.
    other_fields = (set(MEDIA_ID_ARRAYS) | set(MEDIA_ID_FIELDS) | {"outputs", "valid_outputs"}) - {
        f"{media}_ids",
        f"{media}_id",
    }
    if (
        typed <= stored
        and extra == {str(response["id"])}
        and not any(response.get(key) for key in other_fields)
    ):
        record["outputs"] = [item for item in outputs if str(item.get("task_id")) in typed]


def follow(request_id: str, *, download: bool = False) -> dict:
    path = receipt_path(request_id)
    with request_lock(path):
        record = json.loads(path.read_text(encoding="utf-8"))
        snapshot = billing_snapshot(
            usage_limit=0, include_slots=False, include_model_catalogs=False
        )
        if identity(snapshot) != record["identity"]:
            raise ValueError(
                "Restore the original CLI account, workspace and region before recovery."
            )
        _repair_legacy_output_ids(record)
        if not record["outputs"] and record["status"] == "failed":
            return record
        if not record["outputs"]:
            record["recovery"] = (
                "Submission outcome unknown. Retain this receipt and request ID. Inspect the original account receipt or contact support; never create a replacement automatically."
            )
            return record
        for output in record["outputs"]:
            if record["status"] == "unresolved":
                output.setdefault("status", "unresolved")
            task_id = str(output.get("task_id") or output.get("id") or "")
            media = str(output.get("media_type") or output.get("type") or "")
            if not task_id or media not in {"image", "video", "audio"}:
                raise ValueError(
                    "Incomplete submission receipt; recover the original output IDs before continuing."
                )
            project = (record.get("argv") or [])[1:3] == ["miniapps", "create"]
            poll_type = "miniapps" if project else media
            result, payload = run_json(
                ["pixverse", "task", "status", "--ids", task_id, "--type", poll_type, "--json"],
                timeout=30,
            )
            if not result.ok:
                output["status_error"] = result.stderr or result.stdout
                continue
            items = payload.get("tasks", payload.get("results", []))
            info = (
                next(
                    (
                        item
                        for item in items
                        if isinstance(item, dict)
                        and str(item.get("id") or item.get("task_id") or item.get(f"{media}_id"))
                        == task_id
                    ),
                    {},
                )
                if isinstance(items, list)
                else {}
            )
            if not info and isinstance(payload.get(task_id), dict):
                info = payload[task_id]
            if (
                not info
                and str(payload.get("id") or payload.get("task_id") or payload.get(f"{media}_id"))
                == task_id
            ):
                info = payload
            if not info:
                output["status_error"] = (
                    "No matching task in status response; retain the previous receipt."
                )
                continue
            output.pop("video_draft", None)
            output.pop("status_error", None)
            terminal, error, message = terminal_from_status(info)
            if terminal is None and (
                str(info.get("status", "")).lower().startswith("unknown")
                or (info.get("error") and not info.get("status"))
            ):
                output.update(
                    status="unresolved",
                    error="status_unknown",
                    message="Recheck the existing task by ID. Do not submit a replacement.",
                )
                continue
            output.update(status=terminal or "running", error=error, message=message)
            if terminal == "failed" and error in PUBLIC_FAILURE_MESSAGES:
                output.update(review_recovery(error, has_id=True))
                for field in ("url", "cover_url", "delivery", "assets"):
                    output.pop(field, None)
                if project and isinstance(record.get("response"), dict):
                    record["response"] = failure_receipt(record["response"])
            if terminal == "success":
                output["url"], output["cover_url"] = result_urls(info)
                draft = info.get("video_draft")
                if media == "video" and isinstance(draft, dict):
                    output["video_draft"] = {
                        key: draft[key]
                        for key in (
                            "stage",
                            "expires_at",
                            "validity_days",
                            "can_create_final",
                            "source_draft_video_id",
                            "final_video_ids",
                            "latest_final_video_id",
                        )
                        if key in draft
                    }
                if project:
                    output["assets"] = info.get("assets", [])
                credits, source = extract_credit_cost(info)
                if credits is not None:
                    output["cost_credits"] = credits
                    output["cost_source"] = source
                if download:
                    output["delivery"] = ensure_local_asset(
                        task_id=task_id,
                        media_type=poll_type,
                        project_path=path.parent,
                        identity=record["identity"],
                        existing_path=output.get("delivery", {}).get("local_path", ""),
                    )
        previous_status = record["status"]
        statuses = {item.get("status") for item in record["outputs"]}
        record["status"] = (
            "success"
            if statuses == {"success"}
            else "failed"
            if statuses <= {"success", "failed"}
            else "running"
        )
        if record.get("incomplete_receipt") or "unresolved" in statuses:
            record["status"] = "unresolved"
        elif record["status"] in {"success", "failed"}:
            if (
                record.get("error")
                and "submission_error" not in record
                and (
                    previous_status not in {"success", "failed"}
                    or record["error"] == "submission_unknown"
                )
            ):
                record["submission_error"] = record.pop("error")
                record["submission_message"] = record.pop("message", "")
            if record["status"] == "success" and record.get("recommended_action") in {
                "review_existing_task",
                "verify_submission",
            }:
                record.update(task_created=True, recommended_action="none", review_target="unknown")
            if record["status"] == "failed":
                failed = next(item for item in record["outputs"] if item.get("status") == "failed")
                cause = failed.get("error") or "generation_failed"
                record.update(review_recovery(cause, has_id=True))
                record.update(
                    error=cause,
                    message=failed.get("message")
                    or PUBLIC_FAILURE_MESSAGES.get(
                        cause, PUBLIC_FAILURE_MESSAGES["generation_failed"]
                    ),
                )
                if (
                    cause == "insufficient_balance"
                    and create_kind(record["argv"]) in VIDEO_GENERATION_KINDS
                ):
                    record["video_credit_guidance"] = video_credit_guidance(
                        record["quote"]["lines"][0],
                        snapshot["account"].get("credits_total"),
                        load_create_capabilities(),
                    )
            else:
                record.pop("error", None)
                record.pop("message", None)
        save(path, record)
        return record
