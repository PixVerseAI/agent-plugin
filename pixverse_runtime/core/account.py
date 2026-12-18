from __future__ import annotations

import hashlib
from typing import Any

from .model_defaults import FALLBACK_IMAGE_MODEL
from .region import effective_pixverse_region

BASIC_MEMBERSHIP_LABELS = {"free", "basic", "starter", "guest"}
VIDEO_GENERATION_KINDS = {"video", "reference", "transition", "extend", "modify", "motion-control"}


class AccountIdentityUnavailable(ValueError):
    """Account info did not identify an authenticated CLI session."""


def account_identity(snapshot: dict) -> dict:
    account = snapshot.get("account", {})
    if account.get("authenticated") is not True or not account.get("account_fingerprint"):
        raise AccountIdentityUnavailable(
            "Authenticated account identity is required; sign in and refresh account info."
        )
    return {
        "transport": "cli",
        "region": effective_pixverse_region([]),
        "account": account["account_fingerprint"],
        "workspace": account.get("workspace_id"),
    }


def _account_summary(payload: Any, auth_payload: Any = None) -> dict[str, Any]:
    payload = payload if isinstance(payload, dict) else {}
    auth_payload = auth_payload if isinstance(auth_payload, dict) else {}
    credits = payload.get("credits")
    credit_total = None
    if isinstance(credits, dict) and isinstance(credits.get("total"), int):
        credit_total = credits["total"]
    elif isinstance(payload.get("credits"), int):
        credit_total = payload["credits"]
    workspace = payload.get("workspace") if isinstance(payload.get("workspace"), dict) else {}
    member_label = (
        workspace.get("memberLabel")
        or payload.get("memberLabel")
        or auth_payload.get("memberType")
        or ""
    )
    member_type = (
        workspace.get("memberType")
        if workspace.get("memberType") is not None
        else payload.get("memberType")
    )
    authenticated: bool | None
    if "authenticated" in auth_payload:
        authenticated = bool(auth_payload.get("authenticated"))
    elif payload:
        authenticated = True
    else:
        authenticated = None
    return {
        "authenticated": authenticated,
        "account_fingerprint": _account_fingerprint(payload),
        "member_type": member_type,
        "member_label": member_label,
        "membership_tier": membership_tier(member_label, member_type),
        "credits_total": credit_total,
        "workspace_id": workspace.get("workspaceId"),
        "workspace_name": workspace.get("name"),
    }


def membership_tier(member_label: object, member_type: object = None) -> str:
    label = str(member_label or "").strip().lower()
    normalized_label = label.replace("-", " ").replace("_", " ")
    first_label_token = normalized_label.split(maxsplit=1)[0] if normalized_label else ""
    if label in {"0", "10"} or first_label_token in BASIC_MEMBERSHIP_LABELS:
        return "basic"
    if label:
        return "premium"
    if member_type in {0, 10, "0", "10"}:
        return "basic"
    return "unknown"


def _account_fingerprint(payload: dict[str, Any]) -> str:
    stable_value = payload.get("accountId") or payload.get("userId") or payload.get("email")
    if stable_value in (None, ""):
        return ""
    return hashlib.sha256(f"pixverse-account:{stable_value}".encode("utf-8")).hexdigest()[:20]


def _entitlement_issues(lines: list[dict[str, Any]], membership: str) -> list[dict[str, str]]:
    if membership != "basic":
        return []
    issues: list[dict[str, str]] = []
    for item in lines:
        kind = str(item.get("kind") or "")
        model = str(item.get("model") or "")
        if model == "seed-audio-1-5":
            issues.append(
                {
                    "task": str(item.get("id") or ""),
                    "kind": kind,
                    "model": model,
                    "required_model": model,
                    "message": "Seed Audio requires Standard or higher.",
                }
            )
        elif kind == "template":
            issues.append(
                {
                    "task": str(item.get("id") or ""),
                    "kind": kind,
                    "model": model,
                    "required_model": "template-defined",
                    "message": "Template settings cannot be replaced by the Basic fallback. Upgrade or explicitly choose a separate fallback creation route.",
                }
            )
        elif kind == "image" and model != FALLBACK_IMAGE_MODEL:
            issues.append(
                {
                    "task": str(item.get("id") or ""),
                    "kind": kind,
                    "model": model,
                    "required_model": FALLBACK_IMAGE_MODEL,
                    "message": "Basic/Free image fallback uses Nano Banana 2 Lite at 1080p after explicit consent.",
                }
            )
        elif kind in {"video", "reference", "transition"} and model != "v6":
            issues.append(
                {
                    "task": str(item.get("id") or ""),
                    "kind": kind,
                    "model": model,
                    "required_model": "v6",
                    "message": "Basic/Free video generation should use PixVerse v6.",
                }
            )
    return issues


def insufficient_balance_blocker(quote: dict[str, Any]) -> str:
    account = quote.get("account") if isinstance(quote.get("account"), dict) else {}
    if "authenticated" in account and account.get("authenticated") is False:
        return "authentication_required"
    if quote.get("entitlement_issues") or quote.get("membership_choice_required"):
        return "membership_route_required"
    if account.get("authenticated") is True and account.get("membership_tier") == "unknown":
        return "membership_unknown"
    balance = account.get("credits_total")
    if isinstance(balance, int) and balance <= 0:
        return "insufficient_balance"
    # The managed CLI usually has no price before submission. Never infer a
    # minimum from previous runs, model names or an unrelated batch total.
    required = 0
    for line in quote.get("lines", []):
        if line.get("reused") or line.get("restored"):
            continue
        if line.get("has_enough_credits") is False:
            return "insufficient_balance"
        price = line.get("pre_generation_credits")
        if (
            line.get("kind") in VIDEO_GENERATION_KINDS | {"sound_effect_generator", "voice"}
            and line.get("count") == 1
            and type(price) is int
            and type(balance) is int
            and price >= 0
        ):
            required += price
            if required > balance:
                return "insufficient_balance"
    return "balance_unknown" if balance is None else ""


def video_credit_guidance(
    line: dict[str, Any], balance: object, capabilities: dict[str, Any]
) -> dict[str, Any]:
    """Offer a comparison, never a retry. Capability metadata is not a price list."""
    result: dict[str, Any] = {
        "user_choice_required": True,
        "fresh_quote_required": True,
        "auto_retry": False,
    }
    if type(balance) is int and balance <= 0:
        return {
            **result,
            "message": "No credits remain for paid video. Check the active workspace balance before offering another paid option.",
        }
    if type(balance) is not int:
        return {
            **result,
            "message": "Refresh the active workspace balance and check the cost of one video before suggesting an alternative. Do not retry.",
        }
    result["available_credits"] = balance
    price = line.get("pre_generation_credits")
    if type(price) is int and price > balance:
        result.update(required_credits=price, shortfall_credits=price - balance)
    model = line.get("model")
    mode = capabilities.get("modes", {}).get(line.get("kind"), {})
    params = line.get("params") or {}
    current = str(params.get("quality") or "")
    qualities = mode.get("model_parameters", {}).get("quality", {}).get(model, {})
    # Keep the exact shot, references, model and timing. Only offer a lower
    # resolution listed for this mode, and require a new quote and consent.
    if model in mode.get("model_ids", []) and qualities.get("supported") is not False:
        levels = ("2160p", "1440p", "1080p", "720p", "540p", "480p", "360p")
        if current in levels:
            for quality in levels[levels.index(current) + 1 :]:
                if quality in qualities.get("enum", []):
                    result["candidate"] = {"model": model, "quality": quality}
                    break
    option = result.get("candidate")
    alternative = "Check compatible lower-cost settings for the same shot. "
    if option:
        alternative = f"Check {model} at {option['quality']} instead of {current} for the same shot. Explain the loss of detail. "
    elif model in mode.get("model_ids", []):
        # Some modes have a fixed resolution. Offer a preview only when the
        # duration is explicitly adjustable and the original length is known.
        duration = str(params.get("duration") or "")
        limits = mode.get("model_parameters", {}).get("duration", {}).get(model, {})
        if duration.isdecimal() and limits.get("supported") is not False:
            shorter = [
                int(value)
                for value in limits.get("enum", [])
                if str(value).isdecimal() and 0 < int(value) < int(duration)
            ]
            if shorter:
                seconds = max(shorter)
                result["candidate"] = {"model": model, "duration": seconds}
                alternative = f"Check a shorter {seconds}-second preview instead of {duration} seconds. Explain what would be cut. "
    result["message"] = (
        "Insufficient credits for one video. Compare live prices within the current workspace first. "
        + alternative
        + "If no quote is available, savings and affordability are unverified. Ask before changing any settings. Do not auto-retry."
    )
    return result
