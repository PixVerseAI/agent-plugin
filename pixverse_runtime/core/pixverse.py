from __future__ import annotations

import hashlib
import json
import re
import shlex
import subprocess
import sys
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeoutError
from datetime import datetime
from pathlib import Path
from typing import Any

from .capabilities import load_create_capabilities
from .generation_contract import (
    INSUFFICIENT_BALANCE_CODES as INSUFFICIENT_BALANCE_CODES,
)
from .generation_contract import (
    _parse_error_payload as _parse_error_payload,
)
from .generation_contract import (
    classify_error as classify_error,
)
from .generation_contract import (
    extract_credit_cost as extract_credit_cost,
)
from .generation_contract import (
    extract_task_id as extract_task_id,
)
from .generation_contract import (
    media_type_for_kind as media_type_for_kind,
)
from .generation_contract import (
    poll_type_for_kind as poll_type_for_kind,
)
from .generation_contract import (
    result_urls as result_urls,
)
from .generation_contract import (
    stable_key as stable_key,
)
from .generation_contract import (
    terminal_from_status as terminal_from_status,
)
from .model_defaults import (
    IMAGE_DETAIL,
    IMAGE_MODEL,
    IMAGE_QUALITY,
    LEGACY_SUNBURST_MODEL,
    SECONDARY_VIDEO_MODEL,
    V7_DRAFT,
    V7_FAMILY,
    VIDEO_MODEL,
    VIDEO_QUALITY,
)
from .region import effective_pixverse_region
from .shell import CommandResult, run_json

# Retain the parser for old receipts and reconciliation only.
RETIRED_CREATE_KINDS = {"modify", "motion-control", "extend"}
RETIRED_VIDEO_MODELS = {
    "v4.5",
    "v5",
    "v5.5",
    "v5.6",
    "happyhorse-1.0",
    "sora-2",
    "sora-2-pro",
    "kling-o3-pro",
    "kling-o3-standard",
    "kling-o3-4k",
    "kling-3.0-pro",
    "kling-3.0-standard",
    "kling-3.0-4k",
    "veo-3.1-lite",
    "veo-3.1-standard",
    "veo-3.1-fast",
}
RETIRED_IMAGE_MODELS = {"seedream-4.5", "seedream-5.0-lite"}
KLING_45 = "kling-4.5-preview"
MUSE_VIDEO = "muse-video-2"
MIDJOURNEY_MODELS = {"midjourney-v8.2", "midjourney-niji-v7"}
V7_MODES = {"video", "reference", "transition"}
CREATE_KINDS = {
    "video",
    "image",
    "transition",
    "voice",
    "music",
    "upscale",
    "draft-final",
    "reference",
    "template",
}
CONCURRENCY_CODES = {429, 500041, 500042, 500044}
PROMPT_CODES = {400018, 400038}
PARAM_CODES = {400017}
DOWNLOAD_INITIAL_FEEDBACK_SECONDS = 2.0
DOWNLOAD_MAX_FEEDBACK_SECONDS = 30.0


def split_command(command: str) -> list[str]:
    argv = shlex.split(command)
    if not argv:
        raise ValueError("empty command")
    if Path(argv[0]).name != "pixverse":
        raise ValueError("PixVerse Agent Plugin queue only runs pixverse commands")
    return argv


def sound_project_args(argv: list[str]) -> dict[str, Any]:
    """Only accept the exact, immutable, already uploaded Mini App quote."""
    fields = argv[3:]
    required = {"--id", "--params", "--quoted-credits", "--quoted-pricing-version"}
    if len(fields) != 8 or set(fields[::2]) != required:
        raise ValueError(
            "Bind the sound Mini App quote with --id, --params, --quoted-credits and --quoted-pricing-version"
        )
    options = dict(zip(fields[::2], fields[1::2]))
    if (
        options["--id"] != "sound_effect_generator"
        or not re.fullmatch(r"[0-9]+", options["--quoted-credits"])
        or not re.fullmatch(r"[a-zA-Z0-9_.]+", options["--quoted-pricing-version"])
    ):
        raise ValueError("Invalid sound Mini App quote")
    args = json.loads(options["--params"])
    if not isinstance(args, dict) or args.get("model") != "seed-audio-1-5":
        raise ValueError("Use seed-audio-1-5 with the quoted sound project inputs")
    refs = args.get("reference_audio_paths", [])
    if not isinstance(refs, list) or len(refs) > 6:
        raise ValueError("Invalid audio references")
    for key in [args.get("video"), *refs]:
        if (
            not isinstance(key, str)
            or "/" not in key
            or key.startswith(("/", ".", "~"))
            or ".." in key.split("/")
            or "://" in key
            or "{{" in key
            or Path(key).is_file()
        ):
            raise ValueError("Reuse the registered media paths from miniapps quote")
    return args


def create_kind(argv: list[str]) -> str:
    normalized = _normalize_pixverse_create_globals(argv)
    if len(normalized) >= 3 and normalized[1] == "create":
        kind = normalized[2]
        if kind in CREATE_KINDS or kind in RETIRED_CREATE_KINDS:
            return kind
    if argv[1:3] == ["miniapps", "create"]:
        if _argv_option_value(argv, "--id") == "sound_effect_generator":
            sound_project_args(argv)
            return "sound_effect_generator"
        raise ValueError(
            "MiniApps creation is not supported for this app. The paid queue accepts only quoted Seed Audio sound_effect_generator projects."
        )
    raise ValueError("queued command must be `pixverse create <kind> ...`")


def preferred_video_model(argv: list[str], capabilities: dict[str, Any]) -> str:
    """Choose before submission, using the selected mode's installed contract.

    Never probe an unreleased model with a paid request. An older CLI keeps
    Seedance, whose own capability checks still run before any submission.
    """
    kind = create_kind(argv)
    if kind not in V7_MODES or effective_pixverse_region(argv[1:]) != "global":
        return SECONDARY_VIDEO_MODEL
    mode = capabilities.get("modes", {}).get(kind, {})
    if VIDEO_MODEL not in mode.get("model_ids", []):
        return SECONDARY_VIDEO_MODEL
    quality = _argv_option_value(argv, "--quality", "-q") or VIDEO_QUALITY
    params = mode.get("model_parameters", {})
    quality_spec = params.get("quality", {}).get(VIDEO_MODEL, {})
    if quality not in quality_spec.get("enum", []) or quality_spec.get("supported") is False:
        return SECONDARY_VIDEO_MODEL
    task_type = _argv_option_value(argv, "--task-type")
    if task_type and task_type not in params.get("task_type", {}).get(VIDEO_MODEL, {}).get(
        "enum", []
    ):
        return SECONDARY_VIDEO_MODEL
    candidate = [*argv, "--model", VIDEO_MODEL]
    if not _argv_option_value(argv, "--quality", "-q"):
        candidate += ["--quality", quality]
    try:
        validate_create_argv(candidate, capabilities=capabilities)
    except ValueError:
        return SECONDARY_VIDEO_MODEL
    return VIDEO_MODEL


def apply_generation_defaults(
    argv: list[str], *, legacy_receipt: bool = False, capabilities: dict[str, Any] | None = None
) -> list[str]:
    """Materialize defaults when authoring a new queue, preserving explicit choices.

    Do not rewrite saved queues at load/run time: their commands may already have
    paid receipts or approval, and changing them would change idempotency keys.
    """
    args = list(argv)
    try:
        kind = create_kind(args)
    except ValueError:
        return args
    model = _argv_option_value(args, "--model", "-m")
    explicit_model = bool(model)
    if not model:
        if kind == "voice" and not legacy_receipt:
            model = voice_model(args)
        elif kind == "image":
            model = LEGACY_SUNBURST_MODEL if legacy_receipt else IMAGE_MODEL
        elif kind in {"video", "reference"} or (
            kind == "transition" and len(_argv_list_option_values(args, "--images")) == 2
        ):
            model = preferred_video_model(
                args, load_create_capabilities() if capabilities is None else capabilities
            )
        if model:
            args.extend(["--model", model])
    sunburst_image = kind == "image" and model in {
        LEGACY_SUNBURST_MODEL,
        IMAGE_MODEL,
    }
    if not _argv_option_value(args, "--quality", "-q"):
        if sunburst_image and (
            legacy_receipt or _argv_option_value(args, "--output-format").lower() != "gif"
        ):
            args.extend(["--quality", IMAGE_QUALITY])
        elif model == SECONDARY_VIDEO_MODEL or (model == VIDEO_MODEL and not explicit_model):
            args.extend(["--quality", VIDEO_QUALITY])
    if sunburst_image and not _argv_option_value(args, "--detail-level"):
        args.extend(["--detail-level", IMAGE_DETAIL])
    if model == KLING_45 and kind in {"video", "transition"} and not legacy_receipt:
        if not _argv_option_value(args, "--quality", "-q"):
            args.extend(["--quality", "480p"])
        if not _argv_option_value(args, "--duration", "-d"):
            args.extend(["--duration", "10"])
        if kind == "video" and not _argv_option_value(args, "--image", "--aspect-ratio"):
            args.extend(["--aspect-ratio", "16:9"])
    if model == MUSE_VIDEO and kind in {"video", "reference"} and not legacy_receipt:
        if not _argv_option_value(args, "--quality", "-q"):
            args.extend(["--quality", "720p"])
        if not _argv_option_value(args, "--duration", "-d"):
            args.extend(["--duration", "5"])
        if not _argv_option_value(args, "--aspect-ratio"):
            args.extend(["--aspect-ratio", "auto" if _muse_auto_framing(kind, args) else "16:9"])
    if model in V7_FAMILY and kind in V7_MODES and not legacy_receipt:
        images, videos, audios = _reference_counts(args)
        single_video = kind == "reference" and videos == 1
        automatic_framing = (
            bool(_argv_option_value(args, "--image", "--asset-image"))
            if kind == "video"
            else single_video or (images, videos, audios) == (1, 0, 0)
        )
        if not _argv_option_value(args, "--quality", "-q"):
            args.extend(["--quality", "480p" if model != VIDEO_MODEL else "720p"])
        if not _argv_option_value(args, "--duration", "-d"):
            args.extend(["--duration", "auto" if single_video else "5"])
        if kind != "transition" and not _argv_option_value(args, "--aspect-ratio"):
            args.extend(["--aspect-ratio", "auto" if automatic_framing else "16:9"])
    return args


def _muse_auto_framing(kind: str, argv: list[str]) -> bool:
    if kind == "video":
        return bool(_argv_option_value(argv, "--image", "--asset-image"))
    return bool(_argv_list_option_values(argv, "--videos"))


def _reference_counts(argv: list[str]) -> tuple[int, int, int]:
    return (
        len(_argv_list_option_values(argv, "--images")),
        len(_argv_list_option_values(argv, "--videos")),
        len(_argv_list_option_values(argv, "--audios")),
    )


def retired_creation_reason(kind: str, model: str) -> str:
    if kind in RETIRED_CREATE_KINDS:
        return f"pixverse create {kind} is retired and is not supported for new requests"
    if (
        (kind in {"video", "transition", "reference"} and model in RETIRED_VIDEO_MODELS)
        or (kind == "image" and model in RETIRED_IMAGE_MODELS)
        or (kind == "music" and model == "music-v1")
    ):
        return f"model {model!r} is no longer supported by pixverse create {kind}"
    return ""


def validate_queue_scope(argv: list[str]) -> None:
    """Validate queue identity independently of current generation capabilities."""
    effective_pixverse_region(argv[1:])
    if _argv_option_value(argv, "--workspace-id"):
        raise ValueError(
            "queued paid generation does not accept --workspace-id; select the intended active workspace before preflight so account, balance, submission, and reconciliation stay aligned"
        )


def voice_model(argv: list[str]) -> str:
    explicit = _argv_option_value(argv, "--model", "-m")
    if explicit:
        return explicit
    if (
        _argv_option_value(argv, "--voice-id", "--provider-voice-id")
        or effective_pixverse_region(argv[1:]) == "cn"
    ):
        return "speech-2.8-hd"
    return "seed-audio-1-5"


def validate_seed_settings(argv: list[str]) -> None:
    if effective_pixverse_region(argv[1:]) != "global":
        raise ValueError("Seed Audio requires the global region")
    if _argv_has_option(argv, "--reference-image") and _argv_has_option(argv, "--reference-audio"):
        raise ValueError("Choose one image or audio references")
    if _argv_option_value(argv, "--voice-id", "--provider-voice-id"):
        raise ValueError("Seed Audio does not support presets")
    for flag, low, high in [("--speed", -50, 100), ("--volume", -50, 100), ("--pitch", -12, 12)]:
        if _argv_has_option(argv, flag):
            raw = _argv_option_value(argv, flag)
            if not re.fullmatch(r"-?[0-9]+", raw) or not low <= int(raw) <= high:
                raise ValueError(f"{flag} must be an integer from {low} to {high}")


def voice_quote_command(argv: list[str]) -> list[str]:
    # Pin the flag immediately after the command so no value or delimiter can consume it.
    args = _normalize_pixverse_create_globals(argv)
    if (
        args[:3] != ["pixverse", "create", "voice"]
        or "--" in args
        or any(
            a.split("=")[0] in {"--env", "--workspace-id", "--region", "--open-system"}
            for a in argv
        )
    ):
        raise ValueError("Use a standalone voice quote with the active account")
    if voice_model(args) != "seed-audio-1-5":
        raise ValueError("Voice quotes require Seed Audio")
    validate_create_argv(args)
    return [*args[:3], "--quote-only", *args[3:], *([] if "--json" in args else ["--json"])]


def validate_create_argv(argv: list[str], *, capabilities: dict[str, Any] | None = None) -> str:
    """Validate release-pinned capability walls that would otherwise spend a failed task."""
    validate_queue_scope(argv)
    argv = _normalize_pixverse_create_globals(argv)
    kind = create_kind(argv)
    if kind == "sound_effect_generator":
        if effective_pixverse_region(argv[1:]) != "global":
            raise ValueError("Seed Audio requires the global region")
        return kind
    if _argv_has_option(argv, "--quote-only"):
        raise ValueError("Do not queue read-only quotes")
    if kind == "draft-final":
        if effective_pixverse_region(argv[1:]) != "global":
            raise ValueError("V7 Draft Final requires the global region")
        options = {}
        args = iter(argv[3:])
        for arg in args:
            if arg in {"--json", "-p", "--no-wait"}:
                continue
            key, sep, value = arg.partition("=")
            if (
                key not in {"--video-id", "--quality", "--region", "--trace-id", "--timeout"}
                or key in options
            ):
                raise ValueError(f"Unexpected or repeated Draft Final option: {key}")
            options[key] = value if sep else next(args, "")
        source = options.get("--video-id", "")
        if not re.fullmatch(r"[1-9][0-9]{0,19}", source) or int(source) >= 2**64:
            raise ValueError("Draft Final requires a positive decimal --video-id")
        if options.get("--quality", "1080p") not in {"720p", "1080p", "1440p"}:
            raise ValueError("V7 Draft Final supports only 720p, 1080p or 1440p")
        create = load_create_capabilities() if capabilities is None else capabilities
        modes = create.get("modes", {})
        if kind not in modes or V7_DRAFT not in modes.get("video", {}).get("model_ids", []):
            raise ValueError("Check the installed CLI for V7 Draft Final support")
        return kind
    if kind == "upscale":
        quality = _argv_option_value(argv, "--quality", "-q")
        if quality and quality != "2160p":
            raise ValueError("PixVerse video upscale supports only --quality 2160p")
    model = _argv_option_value(argv, "--model", "-m")
    if kind == "voice":
        model = voice_model(argv)
        if model == "seed-audio-1-5":
            validate_seed_settings(argv)
        if not _argv_option_value(argv, "--text").strip() and not (
            model == "seed-audio-1-5" and _argv_option_value(argv, "--reference-image").strip()
        ):
            raise ValueError("Voice requires --text unless Seed Audio has a reference image")
    reason = retired_creation_reason(kind, model)
    if reason:
        raise ValueError(reason)
    if kind == "transition":
        frames = _argv_list_option_values(argv, "--images")
        if len(frames) != 2 or not all(frame.strip() for frame in frames):
            raise ValueError("PixVerse transition requires exactly two keyframe images")
    if capabilities is None:
        capabilities = load_create_capabilities()
    if model in {*V7_FAMILY, KLING_45} and kind in {"video", "transition"}:
        incompatible = ("--aspect-ratio", "--image") if kind == "transition" else ("--images",)
        for flag in (*incompatible, "--video", "--videos", "--audios"):
            if _argv_has_option(argv, flag):
                raise ValueError(f"{model} {kind} does not support {flag}")
    if model == KLING_45:
        if effective_pixverse_region(argv[1:]) != "global":
            raise ValueError("Kling 4.5 Preview is only supported in the global region")
        if kind not in {"video", "transition"}:
            raise ValueError("Kling 4.5 Preview supports only video and two-frame transition")
        for flag in (
            "--audio",
            "--no-audio",
            "--multi-shot",
            "--no-multi-shot",
            "--off-peak",
            "--task-type",
        ):
            if _argv_has_option(argv, flag):
                raise ValueError(f"Kling 4.5 Preview does not support {flag}")
    if model in V7_FAMILY:
        if effective_pixverse_region(argv[1:]) == "cn":
            raise ValueError("PixVerse V7 is only supported in the global region")
        if kind not in V7_MODES:
            raise ValueError("PixVerse V7 supports only video, reference and two-frame transition")
        if _argv_has_option(argv, "--no-audio"):
            raise ValueError(
                "PixVerse V7 audio is always enabled. A silent export requires local editing."
            )
        for flag in ("--multi-shot", "--no-multi-shot", "--off-peak", "--task-type"):
            if _argv_has_option(argv, flag):
                raise ValueError(f"PixVerse V7 does not support {flag}")
        if _argv_has_option(argv, "--relax-mode") or _argv_has_option(argv, "--no-relax-mode"):
            raise ValueError("PixVerse V7 does not support Relax mode")
    if model == MUSE_VIDEO:
        if effective_pixverse_region(argv[1:]) != "global":
            raise ValueError("Muse Video 2 requires the global region")
        if kind not in {"video", "reference"}:
            raise ValueError("Muse Video 2 supports only video and reference in generation queues")
        prompt = _prompt_text(argv)
        if not prompt.strip() or len(prompt) > 10000:
            raise ValueError("Muse Video 2 requires a prompt of up to 10000 characters")
        if _argv_option_value(argv, "--aspect-ratio") == "auto" and not _muse_auto_framing(
            kind, argv
        ):
            raise ValueError("Muse automatic framing requires a first frame or reference video")
        for flag in (
            "--audio",
            "--no-audio",
            "--task-type",
            "--off-peak",
            "--multi-shot",
            "--no-multi-shot",
        ):
            if _argv_has_option(argv, flag):
                raise ValueError(f"Muse Video 2 does not support {flag}")
    if model in MIDJOURNEY_MODELS:
        if effective_pixverse_region(argv[1:]) != "global":
            raise ValueError("Midjourney requires the global region")
        if len(_prompt_text(argv)) > 1024:
            raise ValueError("Midjourney accepts at most 1024 characters")
        if _argv_has_option(argv, "--seed"):
            raise ValueError("Midjourney does not support --seed")
    if model in {"seedance-2.6", "seedance-2.6-flash"}:
        flash = model == "seedance-2.6-flash"
        if kind not in {"video", "reference", "transition"}:
            raise ValueError(
                "Seedance 2.6 is supported only for video, reference, and two-frame transition generation"
            )
        for flag, message in (
            (
                "--audio",
                "Seedance 2.6 does not expose an audio toggle; omit --audio and describe the desired sound in the prompt. This does not mean the model cannot generate audio",
            ),
            (
                "--no-audio",
                "Seedance 2.6 does not expose an audio toggle; omit --no-audio and remove the audio track during local export if a silent deliverable is required",
            ),
            ("--multi-shot", "Seedance 2.6 does not support generated multi-shot mode"),
            ("--off-peak", "Seedance 2.6 does not support off-peak generation"),
        ):
            if _argv_has_option(argv, flag):
                raise ValueError(message)
        quality = _argv_option_value(argv, "--quality", "-q")
        if quality and quality not in {"720p", "1080p"}:
            if flash:
                raise ValueError("Seedance 2.6 Flash quality must be 720p or 1080p")
            mode = capabilities.get("modes", {}).get(kind, {})
            available = (
                mode.get("model_parameters", {}).get("quality", {}).get(model, {}).get("enum", [])
            )
            if quality != "2160p" or quality not in available:
                raise ValueError("Seedance 2.6 quality must be 720p, 1080p or an advertised 2160p")
        aspect_ratio = _argv_option_value(argv, "--aspect-ratio")
        if (
            aspect_ratio
            and kind in {"video", "reference"}
            and (aspect_ratio not in {"auto", "21:9", "16:9", "4:3", "1:1", "3:4", "9:16"})
        ):
            raise ValueError(f"Seedance 2.6 does not support aspect ratio {aspect_ratio}")
        duration = _argv_option_value(argv, "--duration", "-d")
        if duration and (not (kind == "reference" and duration == "auto")):
            try:
                duration_value = float(duration)
            except ValueError as exc:
                raise ValueError("Seedance 2.6 duration must be an integer from 4 to 30") from exc
            if not duration_value.is_integer() or duration_value < 4 or duration_value > 30:
                raise ValueError("Seedance 2.6 duration must be an integer from 4 to 30")
        if kind == "transition" and aspect_ratio:
            raise ValueError("Seedance 2.6 transition derives framing from the ordered images")
        if kind == "reference" and duration == "auto" and aspect_ratio and aspect_ratio != "auto":
            raise ValueError("Seedance 2.6 automatic duration requires automatic framing")
        if _argv_has_option(argv, "--task-type"):
            raise ValueError("Seedance 2.6 does not support --task-type")
        if (
            kind == "reference"
            and not _argv_list_option_values(argv, "--videos")
            and (duration == "auto" or aspect_ratio == "auto")
        ):
            raise ValueError(
                "Seedance 2.6 automatic duration or framing requires a video reference"
            )
        if kind == "reference":
            reference_limits = (
                {"--images": 10, "--videos": 5, "--audios": 5}
                if flash
                else {"--images": 30, "--videos": 10, "--audios": 10}
            )
            reference_counts = {
                option: len(_argv_list_option_values(argv, option)) for option in reference_limits
            }
            for option, limit in reference_limits.items():
                if reference_counts[option] > limit:
                    raise ValueError(
                        f"Seedance 2.6 reference accepts at most {limit} values for {option}"
                    )
        prompt = _prompt_text(argv)
        if not prompt.strip():
            raise ValueError(f"Seedance 2.6 {kind} requires --prompt")
        if len(prompt) > 15000:
            raise ValueError("Seedance 2.6 accepts at most 15000 characters")
    if kind == "music" and model == "music-v2" and _argv_has_option(argv, "--lyrics"):
        raise ValueError(
            f"{model} does not support --lyrics; choose automatic lyrics or instrumental"
        )
    if kind == "music" and (
        _argv_has_option(argv, "--no-duration-auto")
        or _argv_option_value(argv, "--duration-seconds")
    ):
        raise ValueError(
            "PixVerse music generation uses automatic duration; drop --duration-seconds / --no-duration-auto and trim, loop or fade the returned audio locally to the picture"
        )
    _validate_create_capability_argv(argv, kind=kind, model=model, capabilities=capabilities)
    return kind


def _normalize_pixverse_create_globals(argv: list[str]) -> list[str]:
    if not argv:
        return []
    command_args = [argv[0]]
    deferred: list[str] = []
    index = 1
    while index < len(argv):
        argument = argv[index]
        if argument == "--":
            command_args.extend(argv[index:])
            break
        if argument in {"--json", "-p"}:
            deferred.append(argument)
            index += 1
            continue
        if argument in {"--workspace-id", "--trace-id", "--region"}:
            deferred.append(argument)
            if index + 1 < len(argv):
                deferred.append(argv[index + 1])
            index += 2
            continue
        if any(
            (
                argument.startswith(f"{name}=")
                for name in ("--workspace-id", "--trace-id", "--region")
            )
        ):
            deferred.append(argument)
            index += 1
            continue
        command_args.append(argument)
        index += 1
    return [*command_args, *deferred]


def _parameter_flags(parameter: dict[str, Any]) -> list[str]:
    if parameter.get("flag") == "--quality":
        return ["--quality", "-q"]
    if parameter.get("flag") == "--duration":
        return ["--duration", "-d"]
    declaration = str(parameter.get("flag") or "")
    flags: list[str] = []
    for part in declaration.replace(",", "/").split("/"):
        token = part.strip().split(maxsplit=1)[0] if part.strip() else ""
        if token.startswith("-"):
            flags.append(token)
    return flags


def _parameter_is_present(argv: list[str], parameter: dict[str, Any]) -> bool:
    return any((_argv_has_option(argv, flag) for flag in _parameter_flags(parameter)))


def _parameter_value(argv: list[str], parameter: dict[str, Any]) -> str:
    flags = _parameter_flags(parameter)
    return _argv_option_value(argv, *flags) if flags else ""


def _parameter_list_values(argv: list[str], parameter: dict[str, Any]) -> list[str]:
    flags = _parameter_flags(parameter)
    return _argv_list_option_values(argv, flags[0]) if flags else []


def _positive_boolean_requested(argv: list[str], parameter: dict[str, Any]) -> bool:
    flags = _parameter_flags(parameter)
    positive = next((flag for flag in flags if not flag.startswith("--no-")), "")
    return bool(positive and _argv_has_option(argv, positive))


def _validate_integer_parameter(
    name: str, value: str, contract: dict[str, Any], step: int = 1
) -> None:
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"--{name.replace('_', '-')} must be an integer") from exc
    minimum = contract.get("min")
    maximum = contract.get("max")
    if isinstance(minimum, int) and parsed < minimum:
        raise ValueError(f"--{name.replace('_', '-')} must be at least {minimum}")
    if isinstance(maximum, int) and parsed > maximum:
        raise ValueError(f"--{name.replace('_', '-')} must be at most {maximum}")
    if parsed % step:
        raise ValueError(f"--{name.replace('_', '-')} must be a multiple of {step}")


def _model_parameter_contracts(
    mode: dict[str, Any],
    kind: str,
    model: str,
    parameters: dict[str, Any],
    output_format: str,
    quality: str,
    has_reference_image: bool,
) -> dict[str, dict[str, Any]]:
    def require_object(value: Any, path: str) -> dict[str, Any]:
        if not isinstance(value, dict):
            raise ValueError(f"Invalid {kind} capability: {path} must be an object")
        return value

    contracts = {}
    by_parameter = require_object(mode.get("model_parameters", {}), "model_parameters")
    for name, by_model in by_parameter.items():
        path = f"model_parameters.{name}"
        if model in require_object(by_model, path):
            contracts[name] = require_object(by_model[model], f"{path}.{model}")
    if kind != "image":
        return contracts

    for name in ("frame_count", "frame_duration_ms"):
        if name in parameters:
            contracts.setdefault(name, require_object(parameters[name], f"parameters.{name}"))

    by_model = require_object(mode.get("model_rules", {}), "model_rules")
    rules = by_model.get(model, [])
    if not isinstance(rules, list):
        raise ValueError(f"Invalid image capability: model_rules.{model} must be a list")
    options = {
        "output_format": output_format,
        "quality": quality,
        "has_reference_image": has_reference_image,
    }
    for index, rule in enumerate(rules):
        path = f"model_rules.{model}[{index}]"
        rule = require_object(rule, path)
        when = require_object(rule.get("when"), f"{path}.when")
        overrides = require_object(rule.get("parameters"), f"{path}.parameters")
        for key in options.keys() & when.keys():
            if not isinstance(when[key], type(options[key])):
                raise ValueError(f"Invalid image capability: {path}.when.{key} has an invalid type")
        applies = bool(when) and all(k in options and options[k] == v for k, v in when.items())
        for name, value in overrides.items():
            override = require_object(value, f"{path}.parameters.{name}")
            if applies:
                # The CLI accepts ordinary background and framing options but omits them
                # from GIF requests. Keep checking their original value domains.
                if output_format == "gif" and name in {"background", "aspect_ratio"}:
                    continue
                contracts[name] = {**contracts.get(name, {}), **override}
    return contracts


def _reference_overrides(
    argv: list[str], mode: dict[str, Any], model: str
) -> dict[str, dict[str, Any]]:
    """Apply the CLI's media-count and duration conditions before checking prompt and enums."""
    counts = dict(zip(("images", "videos", "audios"), _reference_counts(argv)))
    duration = _argv_option_value(argv, "--duration", "-d")

    def matches(key: str, condition: Any) -> bool:
        if key == "duration":
            if isinstance(condition, dict) and "in" in condition:
                return duration in {str(v) for v in condition["in"]}
            if not isinstance(condition, dict):
                return duration == ("auto" if condition == 0 else str(condition))
            count = int(bool(duration))
        elif key in counts and isinstance(condition, dict):
            count = counts[key]
        else:
            return False
        return (
            not condition.keys() - {"min_count", "max_count", "present"}
            and condition.get("min_count", 0) <= count <= condition.get("max_count", count)
            and condition.get("present", bool(count)) == bool(count)
        )

    overrides = {}
    for rule in mode.get("model_rules", {}).get(model, []):
        when = rule.get("when", {})
        if when and all(matches(key, value) for key, value in when.items()):
            for name, parameter in rule["parameters"].items():
                override = dict(parameter)
                if name == "duration" and "enum" in override:
                    override["enum"] = [
                        "auto" if v in (0, "0") else str(v) for v in override["enum"]
                    ]
                overrides[name] = override
    return overrides


def _validate_create_capability_argv(
    argv: list[str], *, kind: str, model: str, capabilities: dict[str, Any] | None = None
) -> None:
    create = load_create_capabilities() if capabilities is None else capabilities
    modes = create.get("modes") if isinstance(create.get("modes"), dict) else {}
    mode = modes.get(kind) if isinstance(modes, dict) else None
    if model in {*V7_FAMILY, KLING_45, MUSE_VIDEO, *MIDJOURNEY_MODELS} and (
        not isinstance(mode, dict)
        or not isinstance(mode.get("model_ids"), list)
        or model not in mode["model_ids"]
    ):
        raise ValueError(
            f"model {model!r} is not supported by the installed CLI for pixverse create {kind}"
        )
    if not isinstance(mode, dict):
        return
    parameters = mode.get("parameters") if isinstance(mode.get("parameters"), dict) else {}
    shared = (
        create.get("shared_parameters") if isinstance(create.get("shared_parameters"), dict) else {}
    )
    refs = mode.get("parameter_refs", [])
    if not isinstance(refs, list) or not all(isinstance(name, str) for name in refs):
        raise ValueError(f"Invalid {kind} capability: parameter_refs must be a list of strings")
    parameters = {
        **{name: shared[name] for name in refs if name in shared},
        **parameters,
    }
    selected_model = model or str(mode.get("default_model") or "")
    if not model and (reason := retired_creation_reason(kind, selected_model)):
        raise ValueError(reason)
    if not model and selected_model in {*V7_FAMILY, KLING_45}:
        raise ValueError(
            "The CLI default has changed. Author a new queue with an explicit model before submission."
        )
    model_ids = mode.get("model_ids")
    if model and isinstance(model_ids, list) and (model not in model_ids):
        raise ValueError(f"model {model!r} is not supported by pixverse create {kind}")
    if (
        selected_model
        in {"minimax-h3", "minimax-h3-max", *V7_FAMILY, "seedance-2.6", "seedance-2.6-flash"}
        and kind == "video"
    ):
        aspect = _argv_option_value(argv, "--aspect-ratio")
        image = _argv_option_value(argv, "--image", "--asset-image")
        if not image and aspect == "auto":
            raise ValueError(f"{selected_model} text-to-video does not support --aspect-ratio auto")
        if image and aspect and (aspect != "auto"):
            raise ValueError(
                f"{selected_model} image-to-video forces automatic framing; omit --aspect-ratio or use auto, or choose reference mode for a fixed ratio"
            )
    overrides = {}
    if (
        kind == "video"
        and selected_model in {VIDEO_MODEL, V7_DRAFT}
        and _argv_option_value(argv, "--image").strip()
    ):
        overrides = {"prompt": {"required": False}}
    if kind == "video" and selected_model == KLING_45 and _argv_has_option(argv, "--image"):
        if (
            not _argv_option_value(argv, "--image").strip()
            or len(_argv_list_option_values(argv, "--image")) != 1
        ):
            raise ValueError("Kling 4.5 Preview image-to-video requires one --image")
        # Only the single-image variant relaxes the shared required text prompt.
        rules = mode.get("variants", {}).get("image_to_video", {}).get("rules", [])
        overrides = next(
            (rule["parameters"] for rule in rules if rule.get("when") == {"model": selected_model}),
            {},
        )
        if overrides.get("aspect_ratio", {}).get("supported") is not False:
            raise ValueError("Check the installed CLI for Kling 4.5 Preview image-to-video support")
    if kind == "reference" and selected_model in {
        *V7_FAMILY,
        MUSE_VIDEO,
        "seedance-2.5",
        "seedance-2.6",
        "seedance-2.6-flash",
    }:
        overrides = _reference_overrides(argv, mode, selected_model)
    for name, override in overrides.items():
        if name in parameters:
            parameters[name] = {**parameters[name], **override}
    for name, parameter in parameters.items():
        if not isinstance(parameter, dict):
            continue
        parameter_type = str(parameter.get("type") or "")
        present = _parameter_is_present(argv, parameter)
        values = _parameter_list_values(argv, parameter) if parameter_type == "media_list" else []
        value = (
            _parameter_value(argv, parameter)
            if parameter_type not in {"boolean", "media_list"}
            else ""
        )
        if selected_model in {*V7_FAMILY, KLING_45} and name == "prompt" and not value.strip():
            value = ""
        if parameter.get("required") is True and (
            not (present and (values or value or parameter_type == "boolean"))
        ):
            flag = _parameter_flags(parameter)[0] if _parameter_flags(parameter) else name
            raise ValueError(f"pixverse create {kind} requires {flag}")
        maximum_count = parameter.get("max_count")
        if isinstance(maximum_count, int) and len(values) > maximum_count:
            raise ValueError(f"{name} accepts at most {maximum_count} values")
        minimum_count = parameter.get("min_count")
        if isinstance(minimum_count, int) and present and (len(values) < minimum_count):
            flag = _parameter_flags(parameter)[0] if _parameter_flags(parameter) else name
            raise ValueError(f"{flag} requires at least {minimum_count} values")
        if present and parameter_type == "integer":
            _validate_integer_parameter(name, value, parameter)
    output_format = _argv_option_value(argv, "--output-format").lower() if kind == "image" else ""
    if output_format == "jpg":
        output_format = "jpeg"
    contracts = _model_parameter_contracts(
        mode,
        kind,
        selected_model,
        parameters,
        output_format,
        _argv_option_value(argv, "--quality", "-q"),
        _argv_has_option(argv, "--image") or _argv_has_option(argv, "--images"),
    )
    # A parameter may have a deny-by-default contract with model-specific opt-ins.
    for name, parameter in parameters.items():
        if isinstance(parameter, dict) and parameter.get("supported") is False:
            contracts.setdefault(name, parameter)
    for name, override in overrides.items():
        contracts[name] = {**contracts.get(name, {}), **override}
    for name, contract in contracts.items():
        parameter = parameters.get(name) or shared.get(name)
        if not isinstance(parameter, dict):
            continue
        present = _parameter_is_present(argv, parameter)
        parameter_type = str(parameter.get("type") or "")
        if contract.get("supported") is False and (
            _positive_boolean_requested(argv, parameter) if parameter_type == "boolean" else present
        ):
            flag = _parameter_flags(parameter)[0] if _parameter_flags(parameter) else name
            raise ValueError(f"{selected_model} does not support {flag} for pixverse create {kind}")
        if not present:
            continue
        if (
            kind == "image"
            and name == "seed"
            and "omitted from the request" in contract.get("description", "")
        ):
            raise ValueError(
                f"The CLI omits --seed for {selected_model}. Choose a model that supports seeds "
                "or confirm that the seed may be omitted before continuing without --seed."
            )
        values = _parameter_list_values(argv, parameter) if parameter_type == "media_list" else []
        value = (
            _parameter_value(argv, parameter)
            if parameter_type not in {"boolean", "media_list"}
            else ""
        )
        if parameter_type == "integer":
            step = 10 if output_format == "gif" and name == "frame_duration_ms" else 1
            _validate_integer_parameter(name, value, contract, step)
        allowed = contract.get("enum")
        if kind == "image" and name == "output_format":
            value = output_format
        if kind == "image" and name == "quality":
            value = {
                "1k": "1080p",
                "1.5k": "1.5k",
                "2k": "1440p",
                "3k": "1800p",
                "4k": "2160p",
                "8k": "4320p",
            }.get(value.lower(), value)
        if (
            isinstance(allowed, list)
            and value
            and (str(value) not in {str(item) for item in allowed})
        ):
            flag = _parameter_flags(parameter)[0] if _parameter_flags(parameter) else name
            raise ValueError(f"{flag}={value!r} is not supported by {selected_model}")
        maximum_count = contract.get("max_count")
        if isinstance(maximum_count, int) and (
            (maximum_count == 0 and parameter_type == "media_list") or len(values) > maximum_count
        ):
            flag = _parameter_flags(parameter)[0] if _parameter_flags(parameter) else name
            raise ValueError(f"{selected_model} accepts at most {maximum_count} values for {flag}")
    if kind == "reference":
        reference_counts = {
            name: len(_parameter_list_values(argv, parameters[name]))
            for name in ("images", "videos", "audios")
            if isinstance(parameters.get(name), dict)
        }
        if sum(reference_counts.values()) == 0:
            raise ValueError(
                "pixverse create reference requires at least one image, video, or audio reference"
            )
        metadata = mode.get("model_metadata")
        model_metadata = metadata.get(selected_model) if isinstance(metadata, dict) else None
        if (
            reference_counts.get("audios", 0)
            and (not (reference_counts.get("images", 0) or reference_counts.get("videos", 0)))
            and (selected_model != "wan-3.0")
            and not (
                isinstance(model_metadata, dict)
                and model_metadata.get("audio_only_supported") is True
            )
        ):
            raise ValueError("audio references require an image or video reference for this model")
        total_limit = (
            model_metadata.get("max_reference_items") if isinstance(model_metadata, dict) else None
        )
        if isinstance(total_limit, int) and sum(reference_counts.values()) > total_limit:
            raise ValueError(
                f"{selected_model} accepts at most {total_limit} total media references"
            )
    if kind == "transition":
        image_parameter = (
            parameters.get("images") if isinstance(parameters.get("images"), dict) else {}
        )
        image_count = len(_parameter_list_values(argv, image_parameter))
        variants = mode.get("variants") if isinstance(mode.get("variants"), dict) else {}
        variant = variants.get("two_frames")
        allowed_models = variant.get("allowed_models") if isinstance(variant, dict) else None
        if (
            selected_model
            and isinstance(allowed_models, list)
            and (selected_model not in allowed_models)
        ):
            raise ValueError(
                f"{selected_model} is not supported for a {image_count}-frame transition"
            )
        rules = mode.get("rules")
        for rule in rules if isinstance(rules, list) else []:
            if not isinstance(rule, dict) or rule.get("id") != "transition-prompt-required":
                continue
            required_models = rule.get("when", {}).get("model", {}).get("in", [])
            if selected_model in required_models:
                prompt = (
                    parameters.get("prompt") if isinstance(parameters.get("prompt"), dict) else {}
                )
                if not _parameter_value(argv, prompt):
                    raise ValueError(f"{selected_model} transition requires --prompt")


def _argv_option_value(argv: list[str], *names: str) -> str:
    for index, value in enumerate(argv):
        if value in names:
            return argv[index + 1] if index + 1 < len(argv) else ""
        for name in names:
            if value.startswith(f"{name}="):
                return value.split("=", 1)[1]
    return ""


def _prompt_text(argv: list[str]) -> str:
    """Match CLI resolveTextInput for files without consuming stdin or rewriting argv."""
    value = _argv_option_value(argv, "--prompt")
    if value == "-":
        return value
    try:
        path = Path(value)
        if path.is_file():
            # Node trims UTF-8 file input (including BOM) and preserves interior CRLF.
            text = path.read_bytes().decode("utf-8", errors="replace")
            return text.strip(
                "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005"
                "\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
            )
    except (OSError, ValueError):
        # Long literal prompts and inaccessible paths remain literal CLI arguments.
        pass
    return value


def _argv_has_option(argv: list[str], name: str) -> bool:
    return any((value == name or value.startswith(f"{name}=") for value in argv))


def _argv_list_option_values(argv: list[str], name: str) -> list[str]:
    values: list[str] = []
    for index, token in enumerate(argv):
        if token.startswith(f"{name}="):
            values.append(token.split("=", 1)[1])
        elif token != name:
            continue
        index += 1
        while index < len(argv) and not argv[index].startswith("-"):
            values.append(argv[index])
            index += 1
    return values


def _draft_unexpired(expires: Any) -> bool:
    if type(expires) is int:
        return expires > time.time()
    if not isinstance(expires, str):
        return False
    match = re.fullmatch(
        r"([0-9]{4}-[0-9]{2}-[0-9]{2}[Tt][0-9]{2}:[0-9]{2}:[0-9]{2})"
        r"(?:\.([0-9]+))?([Zz]|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])",
        expires,
    )
    if not match:
        return False
    seconds, fraction, offset = match.groups()
    # Python 3.9 accepts only three or six fractional digits and a numeric offset.
    micros = (fraction or "")[:6].ljust(6, "0")
    zone = "+00:00" if offset.upper() == "Z" else offset
    try:
        return datetime.fromisoformat(f"{seconds}.{micros}{zone}").timestamp() > time.time()
    except (ValueError, OverflowError, OSError):
        return False


def verify_v7_draft(source: str, query: Any) -> None:
    result, payload = query(
        ["pixverse", "task", "status", source, "--type", "video", "--json"], timeout=30
    )
    info = payload if result.ok and isinstance(payload, dict) else {}
    draft = info.get("video_draft")
    expires = draft.get("expires_at") if isinstance(draft, dict) else None
    if not (
        str(info.get("id")) == source
        and info.get("type") == "video"
        and info.get("model") in (VIDEO_MODEL, V7_DRAFT)
        and terminal_from_status(info)[0] == "success"
        and _draft_unexpired(expires)
        and draft.get("stage") == "draft"
        and draft.get("can_create_final") is True
    ):
        raise ValueError("An eligible, unexpired V7 Draft in the current workspace is required")


def ensure_async_json_args(argv: list[str], key: str) -> list[str]:
    if argv[1:3] == ["miniapps", "create"]:
        sound_project_args(argv)
        return [*argv, "--json", "--no-wait"]
    out = list(argv)
    if "--json" not in out and "-p" not in out:
        out.append("--json")
    if "--no-wait" not in out:
        out.append("--no-wait")
    try:
        kind = create_kind(out)
    except ValueError:
        kind = ""
    if kind in {"voice", "music"}:
        if "--client-request-id" not in out:
            out.extend(["--client-request-id", key])
    elif kind != "draft-final" and "--idempotency-key" not in out:
        out.extend(["--idempotency-key", key])
    return out


def asset_info(task_id: str, kind: str) -> dict[str, Any]:
    try:
        (result, payload) = run_json(
            ["pixverse", "asset", "info", task_id, "--type", poll_type_for_kind(kind), "--json"],
            timeout=30,
        )
    except subprocess.TimeoutExpired:
        return {}
    if not result.ok or not isinstance(payload, dict):
        return {}
    return payload


def asset_cache_directory(
    project_path: Path, media_type: str, task_id: str, identity: dict[str, Any] | None
) -> Path:
    """Keep bound assets outside the directory tree searched by legacy lookups."""
    root = (project_path / "assets").resolve()
    if identity is not None:
        scope = [identity[key] for key in ("region", "account", "workspace")]
        digest = hashlib.sha256(json.dumps(scope, separators=(",", ":")).encode()).hexdigest()
        root = root / "by-identity" / digest
    directory = {
        "image": "images",
        "video": "videos",
        "audio": "audio",
        "miniapps": "miniapps",
    }.get(media_type, "media")
    name = re.sub(r"[^A-Za-z0-9._-]+", "-", task_id).strip("-.") or "unknown-task"
    destination = root / directory / name
    return destination if identity is not None else destination.resolve()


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
    download_with_feedback: Callable[..., tuple[CommandResult, dict[str, Any]]] | None = None,
) -> dict[str, str]:
    """Download a generated asset to a stable project-local preview path.

    PixVerse status and asset-info payloads expose public URLs and provider media
    paths, neither of which Codex can reliably render inline. Keep those provider
    values for audit and queue dependencies, but always give user-facing preview
    and project QA a real local file. A task-specific directory also makes this
    operation idempotent when a queue is resumed or reconciled.
    """
    normalized_type = media_type if media_type in {"image", "video", "audio", "miniapps"} else ""
    destination = asset_cache_directory(project_path, normalized_type, task_id, identity)
    if identity is not None and destination.resolve() != destination:
        return {
            "local_path": "",
            "status": "download_failed",
            "error": "The cache directory does not belong to the original receipt.",
        }
    if existing_path:
        existing = Path(existing_path).expanduser().resolve()
        if (identity is None or existing.is_relative_to(destination)) and _usable_local_file(
            existing
        ):
            return {"local_path": str(existing), "status": "ready", "error": ""}

    cached = latest_local_asset(destination, normalized_type)
    if cached is not None:
        return {"local_path": str(cached), "status": "ready", "error": ""}
    if not task_id:
        return {
            "local_path": "",
            "status": "task_id_missing",
            "error": "Cannot download a generated asset without its PixVerse task id.",
        }
    destination.mkdir(parents=True, exist_ok=True)
    argv = ["pixverse", "asset", "download", task_id]
    if normalized_type:
        argv.extend(["--type", normalized_type])
    argv.extend(["--dest", str(destination), "--json"])
    try:
        download = download_with_feedback or _run_json_with_download_feedback
        result, payload = download(
            argv,
            timeout=5 * 60,
            progress=progress,
            destination=destination,
            label=label or task_id,
            expected_bytes=expected_bytes,
        )
    except subprocess.TimeoutExpired:
        return {
            "local_path": "",
            "status": "download_timeout",
            "error": "Local preview download timed out; the generated provider asset is unchanged.",
        }
    raw_file = str(payload.get("file") or "") if isinstance(payload, dict) else ""
    candidates: list[Path] = []
    if raw_file:
        reported = Path(raw_file).expanduser()
        candidates.append(reported)
        if not reported.is_absolute():
            candidates.append(destination / reported)
    candidates.extend(
        (path for path in [latest_local_asset(destination, normalized_type)] if path is not None)
    )
    downloaded = next(
        (
            path.resolve()
            for path in candidates
            if _usable_local_file(path)
            and (identity is None or path.resolve().is_relative_to(destination))
        ),
        None,
    )
    if result.ok and downloaded is not None:
        return {"local_path": str(downloaded), "status": "ready", "error": ""}
    return {
        "local_path": "",
        "status": "download_failed",
        "error": result.stderr
        or result.stdout
        or "PixVerse asset download returned no local file.",
    }


def latest_local_asset(destination: Path, media_type: str = "") -> Path | None:
    if not destination.is_dir():
        return None
    suffixes = {
        "image": {".gif", ".jpeg", ".jpg", ".png", ".webp"},
        "video": {".m4v", ".mov", ".mp4", ".webm"},
        "miniapps": {".mp4", ".mov"},
        "audio": {".aac", ".flac", ".m4a", ".mp3", ".ogg", ".wav"},
    }.get(media_type, set())
    candidates = sorted(
        (
            path
            for path in destination.rglob("*")
            if not any(part.startswith(".") for part in path.relative_to(destination).parts)
            and (not suffixes or path.suffix.lower() in suffixes)
            and _usable_local_file(path)
            and path.resolve().is_relative_to(destination)
        ),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    return candidates[0].resolve() if candidates else None


def _usable_local_file(path: Path) -> bool:
    try:
        return path.is_file() and path.stat().st_size > 0
    except OSError:
        return False


def _emit_progress(enabled: bool, message: str) -> None:
    if enabled:
        print(f"[pixverse-agent] {message}", file=sys.stderr, flush=True)


def _run_json_with_download_feedback(
    argv: list[str],
    *,
    timeout: float,
    progress: bool,
    destination: Path,
    label: str,
    expected_bytes: int | None = None,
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
        future = executor.submit(run_json, argv, timeout)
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
        try:
            if path.is_file():
                total += path.stat().st_size
        except OSError:
            continue
    return total


def _next_download_feedback_interval(
    *, elapsed_seconds: float, downloaded_bytes: int, bytes_per_second: float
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
    if expected_bytes and expected_bytes > downloaded_bytes and (bytes_per_second > 0):
        eta = (expected_bytes - downloaded_bytes) / bytes_per_second
        details.append(f"ETA {_format_elapsed(eta)}")
    progress_text = ", ".join(details) if details else "waiting for local file data"
    return f"Still downloading the local preview for {label}: {progress_text}; elapsed {_format_elapsed(elapsed_seconds)}. Generation is complete and no regeneration was submitted."


def _format_bytes(value: float | int) -> str:
    amount = float(max(0, value))
    for unit in ("B", "KiB", "MiB", "GiB"):
        if amount < 1024 or unit == "GiB":
            return f"{amount:.1f} {unit}" if unit != "B" else f"{amount:.0f} {unit}"
        amount /= 1024
    return f"{amount:.1f} GiB"


def _format_elapsed(seconds: float) -> str:
    seconds = max(0, int(seconds))
    (minutes, remainder) = divmod(seconds, 60)
    (hours, minutes) = divmod(minutes, 60)
    if hours:
        return f"{hours}h{minutes:02d}m{remainder:02d}s"
    if minutes:
        return f"{minutes}m{remainder:02d}s"
    return f"{remainder}s"
