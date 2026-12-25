from __future__ import annotations

import hashlib
import json
from typing import Any

from .shell import CommandResult

CONCURRENCY_CODES = {429, 500041, 500042, 500044}
INSUFFICIENT_BALANCE_CODES = {500043, 500090, 666666}
PROMPT_CODES = {400018, 400038}
PARAM_CODES = {400017}
MEMBERSHIP_CODES = {500067, 500072, 500323, 500342, 500934}


def media_type_for_kind(kind: str) -> str:
    if kind == "image":
        return "image"
    if kind in {"voice", "music"}:
        return "audio"
    return "video"


def poll_type_for_kind(kind: str) -> str:
    return "miniapps" if kind == "sound_effect_generator" else media_type_for_kind(kind)


def stable_key(project: str, task_id: str, command: str) -> str:
    raw = f"{project}:{task_id}:{command}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:32]


INPUT_REVISIONS = {
    "revise_description": "Revise the description and submit again.",
    "replace_image": "Replace the reference image and submit again.",
    "replace_video": "Replace the reference video and submit again.",
    "replace_audio": "Replace the reference audio and submit again.",
}

PUBLIC_FAILURE_MESSAGES = {
    **INPUT_REVISIONS,
    "submission_unknown": "Submission outcome unknown. Recover the original request or task by ID. Do not submit again.",
    "audit_reject": "Policy Violation Detected. Please modify and re-create. Revise the description or replace a reference if one was used.",
    "reference_rejected": "Please replace the reference media and try again.",
    "generation_failed": "Generation Interrupted. Try again or change the description or reference before submitting a new generation.",
}


def valid_media_id(value: Any) -> bool:
    return (
        type(value) in (str, int)
        and str(value).isascii()
        and str(value).isdecimal()
        and not str(value).startswith("0")
    )


MEDIA_ID_FIELDS = ("video_id", "image_id", "audio_id", "voice_id", "music_id")
GENERIC_ID_FIELDS = ("task_id", "id", "asset_id")
MEDIA_ID_ARRAYS = ("video_ids", "image_ids", "audio_ids", "ids")


def failure_receipt(info: dict[str, Any]) -> dict[str, Any]:
    """Keep correlation fields without exposing provider diagnostics in agent-visible output."""
    receipt = {
        key: info[key] for key in ("trace_id", "request_id", "status_code", "code") if key in info
    }

    for key in (*MEDIA_ID_FIELDS, *GENERIC_ID_FIELDS, "project_id"):
        if valid_media_id(info.get(key)):
            receipt[key] = info[key]
    for key in MEDIA_ID_ARRAYS:
        values = info.get(key)
        if isinstance(values, list):
            ids = [value for value in values if valid_media_id(value)]
            if ids:
                receipt[key] = ids
    return receipt


REVIEW_ACTIONS = {
    "text": "revise_description",
    "image": "replace_image",
    "video": "replace_video",
    "audio": "replace_audio",
}


def review_recovery(reason: str, *, has_id: bool) -> dict[str, Any]:
    if reason not in INPUT_REVISIONS and reason not in {
        "audit_reject",
        "reference_rejected",
        "submission_unknown",
    }:
        return {}
    return {
        "task_created": True if has_id else None,
        "credit_status": "unknown",
        "review_target": next(
            (key for key, value in REVIEW_ACTIONS.items() if value == reason), "unknown"
        ),
        "recommended_action": "review_existing_task" if has_id else "verify_submission",
        "retry_generation_required": False,
    }


def review_failure(info: dict[str, Any]) -> str:
    if str(info.get("code")) == "500063":
        target = info.get("review_target")
        if isinstance(target, str) and target in REVIEW_ACTIONS:
            return REVIEW_ACTIONS[target]
        for key, message in INPUT_REVISIONS.items():
            if info.get("error") == message:
                return key
    if str(info.get("code")) == "400040":
        return "reference_rejected"
    if (
        str(info.get("status_code")) in {"7", "17"}
        or str(info.get("code")) == "500063"
        or info.get("error_type") == "content_rejected"
        or str(info.get("status", "")).lower() in {"not approved", "rejected"}
    ):
        return "audit_reject"
    return ""


def final_rejected(payload: dict[str, Any], *, has_receipt: bool) -> bool:
    # A returned output may already be billable even when stderr reports rejection.
    if has_receipt or payload.get("error_type") == "submission_unknown":
        return False
    return bool(review_failure(payload)) or str(payload.get("code")) in {
        str(code)
        for code in INSUFFICIENT_BALANCE_CODES | MEMBERSHIP_CODES | PARAM_CODES | PROMPT_CODES
    }


def classify_error(result: CommandResult, payload: dict[str, Any] | None = None) -> str:
    if result.returncode == 7:
        return "concurrency"
    payload = payload or {}
    if not payload:
        payload = _parse_error_payload(result)
    if rejection := review_failure(payload):
        return rejection
    if str(payload.get("code")) == "500054" or payload.get("error_type") == "submission_unknown":
        return "submission_unknown"
    text = f"{result.stderr}\n{result.stdout}\n{json.dumps(payload, ensure_ascii=False)}".lower()
    if (
        "width and height between 300 and 6000" in text
        or "no larger than 30mb" in text
        or ("image dimensions" in text and "6000" in text)
    ):
        return "reference_input_invalid"
    if "file too large" in text or "payload too large" in text or "max: 10mb" in text:
        return "input_too_large"
    code = payload.get("code")
    if isinstance(code, str) and code.isdigit():
        code = int(code)
    if code in CONCURRENCY_CODES:
        return "concurrency"
    if code in INSUFFICIENT_BALANCE_CODES:
        return "insufficient_balance"
    if code in PROMPT_CODES:
        return "prompt_invalid"
    if code in PARAM_CODES:
        return "param_invalid"
    if code in MEMBERSHIP_CODES:
        return "membership_required"
    if any(
        (
            phrase in text
            for phrase in (
                "membership required",
                "subscription required",
                "upgrade your plan",
                "upgrade plan",
                "not available for current plan",
                "not available on your plan",
                "insufficient entitlement",
                "user rights insufficient",
                "\u6743\u76ca\u4e0d\u8db3",
                "\u4f1a\u5458\u6743\u76ca",
                "\u9700\u8981\u4f1a\u5458",
            )
        )
    ):
        return "membership_required"
    if "auth" in text or "login" in text:
        return "auth"
    if "quota" in text or "concurrent" in text or "over limit" in text:
        return "concurrency"
    if (
        "credit" in text
        or "balance" in text
        or "\u79ef\u5206\u4e0d\u8db3" in text
        or "\u4f59\u989d\u4e0d\u8db3" in text
    ):
        return "insufficient_balance"
    if "voice is required" in text or "duration_seconds is reserved" in text:
        return "param_invalid"
    if "timeout" in text:
        return "timeout"
    return "generation_failed" if result.returncode == 5 else "unknown"


def _parse_error_payload(
    result: CommandResult, receipt: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Combine stdout receipt identifiers with the structured stderr business error."""
    merged = dict(receipt or {})
    for raw in (result.stdout, result.stderr):
        text = raw.strip()
        if not text.startswith("{"):
            continue
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict):
            for key, value in payload.items():
                if key in {"code", "error", "error_type", "status_code", "review_target"}:
                    merged[key] = value
                elif key in (*MEDIA_ID_FIELDS, *GENERIC_ID_FIELDS, "project_id"):
                    if valid_media_id(value) and not valid_media_id(merged.get(key)):
                        merged[key] = value
                elif key in MEDIA_ID_ARRAYS and isinstance(value, list):
                    prior = merged.get(key)
                    values = (prior if isinstance(prior, list) else []) + value
                    merged[key] = list(
                        dict.fromkeys(item for item in values if valid_media_id(item))
                    )
                else:
                    merged.setdefault(key, value)
    return merged


def terminal_from_status(info: dict[str, Any]) -> tuple[str | None, str, str]:
    status = str(info.get("status") or "").lower()
    status_code = info.get("status_code")
    if rejection := review_failure(info):
        return ("failed", rejection, PUBLIC_FAILURE_MESSAGES[rejection])
    if status in {"completed", "success", "succeeded"}:
        return ("success", "", "")
    if str(status_code) == "8" or status in {"failed", "error", "rejected", "not approved"}:
        blob = " ".join(
            (
                str(info.get(key) or "")
                for key in ("error", "error_message", "message", "code", "status")
            )
        )
        code = info.get("code")
        if isinstance(code, str) and code.isdigit():
            code = int(code)
        lowered = blob.lower()
        if code in MEMBERSHIP_CODES or any(
            (
                phrase in lowered
                for phrase in (
                    "membership required",
                    "subscription required",
                    "upgrade your plan",
                    "upgrade plan",
                    "not available for current plan",
                    "not available on your plan",
                    "insufficient entitlement",
                    "\u6743\u76ca\u4e0d\u8db3",
                    "\u4f1a\u5458\u6743\u76ca",
                    "\u9700\u8981\u4f1a\u5458",
                )
            )
        ):
            return ("failed", "membership_required", blob.strip())
        if "not approved" in lowered:
            return ("failed", "audit_reject", PUBLIC_FAILURE_MESSAGES["audit_reject"])
        if (
            code in INSUFFICIENT_BALANCE_CODES
            or "insufficient balance" in lowered
            or "insufficient credit" in lowered
            or "\u79ef\u5206\u4e0d\u8db3" in lowered
            or "\u4f59\u989d\u4e0d\u8db3" in lowered
        ):
            return ("failed", "insufficient_balance", blob.strip())
        if "auth" in lowered or "login" in lowered or "\u767b\u5f55" in lowered:
            return ("failed", "auth", blob.strip())
        return ("failed", "generation_failed", PUBLIC_FAILURE_MESSAGES["generation_failed"])
    return (None, "", "")


def result_urls(info: dict[str, Any]) -> tuple[str, str]:
    url = str(
        info.get("video_url")
        or info.get("image_url")
        or info.get("audio_url")
        or info.get("url")
        or ""
    )
    cover = str(info.get("cover_url") or info.get("thumbnail_url") or "")
    return (url, cover)


def extract_task_ids(payload: dict[str, Any], kind: str) -> list[str]:
    """Prefer output-specific IDs. Generic task or batch IDs are fallbacks only."""
    if kind == "sound_effect_generator":
        value = payload.get("project_id")
        return [str(value)] if valid_media_id(value) else []
    media = media_type_for_kind(kind)
    # Ordinary templates can return the other visual media type. Preserve the original
    # typed receipt spelling on success; failure_receipt validates untrusted error IDs.
    for family in dict.fromkeys((media, "video", "image", "audio", "voice", "music")):
        candidates = [payload.get(f"{family}_id")]
        batch = payload.get(f"{family}_ids")
        if isinstance(batch, list):
            candidates.extend(batch)
        ids = [
            str(value)
            for value in candidates
            if valid_media_id(value) or isinstance(value, str) and value.strip()
        ]
        if ids:
            return list(dict.fromkeys(ids))
    generic_batch = payload.get("ids")
    if isinstance(generic_batch, list):
        ids = [str(value) for value in generic_batch if valid_media_id(value)]
        if ids:
            return list(dict.fromkeys(ids))
    for key in ("task_id", "id"):
        if valid_media_id(payload.get(key)):
            return [str(payload[key])]
    return []


def extract_task_id(payload: dict[str, Any], kind: str) -> str | None:
    return next(iter(extract_task_ids(payload, kind)), None)


def extract_credit_cost(payload: dict[str, Any]) -> tuple[int | None, str]:
    candidates = (
        ("cost_credits", "cost_credits"),
        ("credits", "credits"),
        ("credit", "credit"),
        ("consume_credits", "consume_credits"),
        ("used_credits", "used_credits"),
    )
    for key, source in candidates:
        value = payload.get(key)
        if isinstance(value, bool):
            continue
        if isinstance(value, int) and value >= 0:
            return (value, source)
        if isinstance(value, float) and value >= 0 and value.is_integer():
            return (int(value), source)
        if isinstance(value, str) and value.isdigit():
            return (int(value), source)
    return (None, "")
