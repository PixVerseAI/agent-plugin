from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

from .internal_cli import (
    INTERNAL_CLI_CHANNEL,
    ONLINE_CLI_CHANNEL,
    InternalCliArtifact,
    InternalCliError,
    active_install_root,
    active_matches_artifact,
    internal_cli_source_present,
    load_internal_cli_artifact,
)
from .state import local_data_home, plugin_root

COMPATIBILITY_PATH = Path(__file__).resolve().parents[1] / "cli-compatibility.json"


def load_cli_compatibility() -> dict[str, Any]:
    payload = json.loads(COMPATIBILITY_PATH.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or not isinstance(payload.get("pixverse_cli"), dict):
        raise RuntimeError(f"invalid PixVerse CLI compatibility contract: {COMPATIBILITY_PATH}")
    return payload


def validate_cli_compatibility(
    *, plugin_version: str | None = None, root: Path | None = None
) -> list[str]:
    """Validate the checked-in release contract without requiring npm or a CLI install."""
    payload = CLI_COMPATIBILITY
    issues: list[str] = []
    if plugin_version is not None and payload.get("plugin_version") != plugin_version:
        issues.append(
            f"compatibility plugin_version {payload.get('plugin_version')!r} does not match {plugin_version!r}"
        )
    if not re.fullmatch(r"\d+\.\d+\.\d+", PIXVERSE_CLI_MINIMUM_VERSION):
        issues.append(f"invalid minimum PixVerse CLI version: {PIXVERSE_CLI_MINIMUM_VERSION!r}")
    if not re.fullmatch(r"\s*>=\s*\d+\.\d+\.\d+\s*", PIXVERSE_CLI_NODE_REQUIREMENT):
        issues.append(f"invalid PixVerse CLI Node requirement: {PIXVERSE_CLI_NODE_REQUIREMENT!r}")
    if PIXVERSE_CLI_INSTALL_SPEC != "latest":
        issues.append(
            "install_spec must be 'latest' so bootstrap refreshes the newest compatible CLI"
        )
    if PIXVERSE_CLI_PACKAGE != "pixverse":
        issues.append(f"unexpected PixVerse CLI package: {PIXVERSE_CLI_PACKAGE!r}")
    if not re.fullmatch(r"\d+\.\d+\.\d+", PIXVERSE_CLI_CAPABILITIES_SCHEMA):
        issues.append("capabilities_schema_version must be semantic x.y.z")
    minimum = payload.get("minimum_capabilities", {})
    if not isinstance(minimum, dict):
        minimum = {}
    if not re.fullmatch(r"[0-9a-f]{64}", str(minimum.get("sha256", ""))):
        issues.append("minimum capabilities must record a SHA-256 digest")
    if not isinstance(minimum.get("command_count"), int) or minimum["command_count"] < 1:
        issues.append("minimum capabilities command_count must be a positive integer")
    if minimum.get("schema_version") != PIXVERSE_CLI_CAPABILITIES_SCHEMA:
        issues.append("minimum capabilities schema differs from the supported schema")
    reviewed = payload.get("reviewed_documents")
    if (
        not isinstance(reviewed, list)
        or not reviewed
        or not all(isinstance(item, str) for item in reviewed)
    ):
        issues.append("reviewed_documents must be a non-empty string list")
    elif root is not None:
        projected = {}
        if (root / "packages/skills/catalog.json").is_file():
            import runpy

            helper = runpy.run_path(str(root / "scripts/internal/skill_catalog.py"))
            projected = helper["workflow_files"](root, "codex")
        for relative in reviewed:
            if not (root / relative).is_file() and relative not in projected:
                issues.append(f"reviewed capability document is missing: {relative}")
    return issues


CLI_COMPATIBILITY = load_cli_compatibility()
CLI_CONTRACT = CLI_COMPATIBILITY["pixverse_cli"]
PIXVERSE_CLI_PACKAGE = str(CLI_CONTRACT["package"])
PIXVERSE_CLI_MINIMUM_VERSION = str(CLI_CONTRACT["minimum_version"])
PIXVERSE_CLI_NODE_REQUIREMENT = str(CLI_CONTRACT["node_requirement"])
PIXVERSE_CLI_INSTALL_SPEC = str(CLI_CONTRACT["install_spec"])
PIXVERSE_CLI_CAPABILITIES_SCHEMA = str(CLI_CONTRACT["capabilities_schema_version"])
PIXVERSE_INTERNAL_CLI_CAPABILITIES_SCHEMA = PIXVERSE_CLI_CAPABILITIES_SCHEMA


def pixverse_cli_runtime_root() -> Path:
    configured = os.environ.get("PIXVERSE_AGENT_CLI_RUNTIME", "").strip()
    if configured:
        return Path(configured).expanduser()
    if pixverse_cli_channel() == INTERNAL_CLI_CHANNEL:
        return local_data_home() / "runtime" / "pixverse-cli" / "internal"
    return local_data_home() / "runtime" / "pixverse-cli" / "current"


def pixverse_cli_channel() -> str:
    return ONLINE_CLI_CHANNEL


def pixverse_cli_internal_artifact() -> InternalCliArtifact | None:
    if pixverse_cli_channel() != INTERNAL_CLI_CHANNEL:
        return None
    return load_internal_cli_artifact(
        plugin_root(),
        minimum_version=PIXVERSE_CLI_MINIMUM_VERSION,
        capabilities_schema=PIXVERSE_INTERNAL_CLI_CAPABILITIES_SCHEMA,
        expected_node_requirement=PIXVERSE_CLI_NODE_REQUIREMENT,
    )


def pixverse_cli_node_requirement() -> str:
    """Return the shared Node floor for both managed CLI channels."""

    return PIXVERSE_CLI_NODE_REQUIREMENT


def pixverse_cli_source() -> str:
    return "bundled-zip" if pixverse_cli_channel() == INTERNAL_CLI_CHANNEL else "npm-latest"


def pixverse_cli_effective_install_spec() -> str:
    if pixverse_cli_channel() != INTERNAL_CLI_CHANNEL:
        return PIXVERSE_CLI_INSTALL_SPEC
    try:
        artifact = pixverse_cli_internal_artifact()
    except InternalCliError:
        return "bundled-zip-invalid"
    return artifact.version if artifact is not None else "bundled-zip-missing"


def pixverse_cli_artifact_sha256() -> str:
    try:
        artifact = pixverse_cli_internal_artifact()
    except InternalCliError:
        return ""
    return artifact.archive_sha256 if artifact is not None else ""


def pixverse_cli_active_root() -> Path:
    if pixverse_cli_channel() == INTERNAL_CLI_CHANNEL:
        return active_install_root(pixverse_cli_runtime_root())
    return pixverse_cli_runtime_root()


def pixverse_cli_executable() -> Path:
    configured = os.environ.get("PIXVERSE_AGENT_PIXVERSE_EXECUTABLE", "").strip()
    if configured:
        return Path(configured).expanduser()
    binary = "pixverse.cmd" if os.name == "nt" else "pixverse"
    if pixverse_cli_channel() == INTERNAL_CLI_CHANNEL:
        return pixverse_cli_active_root() / binary
    return pixverse_cli_active_root() / "node_modules" / ".bin" / binary


def pixverse_cli_package_root() -> Path:
    if pixverse_cli_channel() == INTERNAL_CLI_CHANNEL:
        return pixverse_cli_active_root()
    return pixverse_cli_active_root() / "node_modules" / PIXVERSE_CLI_PACKAGE


def pixverse_cli_package_json() -> Path:
    return pixverse_cli_package_root() / "package.json"


def pixverse_cli_capabilities_path() -> Path:
    return pixverse_cli_package_root() / "dist" / "capabilities.json"


def pixverse_cli_installed_version() -> str:
    try:
        payload = json.loads(pixverse_cli_package_json().read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return ""
    return str(payload.get("version") or "") if isinstance(payload, dict) else ""


def pixverse_cli_runtime_is_supported() -> bool:
    executable = pixverse_cli_executable()
    executable_ready = executable.is_file() and (os.name == "nt" or os.access(executable, os.X_OK))
    if os.environ.get("PIXVERSE_AGENT_PIXVERSE_EXECUTABLE", "").strip():
        return executable_ready
    if pixverse_cli_channel() == INTERNAL_CLI_CHANNEL:
        try:
            artifact = pixverse_cli_internal_artifact()
        except InternalCliError:
            return False
        return bool(
            artifact is not None
            and active_matches_artifact(pixverse_cli_runtime_root(), artifact)
            and executable_ready
            and pixverse_cli_version_supported(pixverse_cli_installed_version())
        )
    return executable_ready and pixverse_cli_version_supported(pixverse_cli_installed_version())


def pixverse_cli_install_argv(npm: str = "npm") -> list[str]:
    if pixverse_cli_channel() == INTERNAL_CLI_CHANNEL:
        raise RuntimeError("the internal CLI channel installs from its bundled ZIP, not npm latest")
    return [
        npm,
        "install",
        "--prefix",
        str(pixverse_cli_runtime_root()),
        "--save-exact",
        "--ignore-scripts",
        "--no-audit",
        "--no-fund",
        f"{PIXVERSE_CLI_PACKAGE}@{PIXVERSE_CLI_INSTALL_SPEC}",
    ]


def normalize_cli_version(value: str) -> str:
    match = re.search(r"(?<!\d)(\d+\.\d+\.\d+)(?!\d)", value)
    return match.group(1) if match else ""


def semver_tuple(value: str) -> tuple[int, int, int] | None:
    normalized = normalize_cli_version(value)
    if not normalized:
        return None
    return tuple(int(part) for part in normalized.split("."))  # type: ignore[return-value]


def pixverse_cli_version_at_least(value: str, minimum: str) -> bool:
    actual_tuple = semver_tuple(value)
    minimum_tuple = semver_tuple(minimum)
    return bool(
        actual_tuple is not None and minimum_tuple is not None and actual_tuple >= minimum_tuple
    )


def pixverse_cli_version_supported(value: str) -> bool:
    return pixverse_cli_version_at_least(value, PIXVERSE_CLI_MINIMUM_VERSION)
