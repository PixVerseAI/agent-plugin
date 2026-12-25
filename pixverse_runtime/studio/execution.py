"""Validate the packaged remote contract and model its surface decision.

Pure policy helpers for package/acceptance checks; no executor, HTTP client or agent runtime.
Cloud agents follow the equivalent execution-surface and mcp-workflow playbooks directly.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable
from urllib.parse import urlsplit

from ..core.pixverse import RETIRED_CREATE_KINDS

CREATE_OPERATIONS = {
    "image": {"account", "capabilities", "create_image", "generation_status"},
    "video": {"account", "capabilities", "create_video", "generation_status"},
    "voice": {"account", "audio_catalog", "create_voice", "audio_status"},
    "music": {"account", "audio_catalog", "create_music", "audio_status"},
    "music.analyze": {"account", "analyze_music", "music_analysis_status"},
    "template": {"account", "template", "create_template_media", "generation_status"},
    "compose.render": {"account", "edit_video", "edit_status", "render_edit"},
}
# Model operations are connected services. Opening or recovering a model
# does not require a creation entitlement or an interactive card.
MODEL_OPERATIONS = {
    "3d": {
        "account",
        "workspace",
        "capabilities",
        "create_3d",
        "generation_status",
    },
    "3d.import_status": {"import_status"},
    "3d.status": {"generation_status"},
    "3d.preview": {"render_media"},
    "3d.card": {"render_media"},
    "3d.download": {"download_media"},
    "3d.library": {"studio_assets", "studio_asset_detail"},
}
VIDEO_OPERATIONS = {
    "video",
    "first_frame_video",
    "multi_reference_video",
    "reference",
    "transition",
    "edit",
    "upscale",
    "last_frame_video",
}
IMAGE_OPERATIONS = {"image", "image_reference"}
SUPPORTED_OPERATIONS = IMAGE_OPERATIONS | VIDEO_OPERATIONS | set(CREATE_OPERATIONS)


def choose_surface(
    *,
    cli_state: str,
    skill: str,
    available_tools: Iterable[str],
    catalog: dict,
    operation: str | None = None,
    canvas_mode: str | None = None,
    verified_non_deleting_edit: bool = False,
    canvas_may_charge: bool = True,
    planning_only: bool = False,
    in_flight: str | None = None,
    import_kind: str | None = None,
    import_media_type: str = "3d",
    glb_import_ref: str | None = None,
    approved_link_ref: str | None = None,
    verified_glb_routes: Iterable[str] = (),
    verified_model_render: bool = False,
    model_card_supported: bool = False,
    editable_static_site: bool = False,
    verified_website: bool = False,
    verified_standalone_html: bool = False,
    server_rendered_site: bool = False,
    website_launch_mode: str | None = None,
    verified_editable_source: bool = False,
    editing_verified_extraction: bool = False,
    verified_hosting_requirements: bool = False,
    website_hosting_required: bool = False,
    verified_runnable_archive: bool = False,
    authorized_website_deployment: bool = False,
    verified_deployment_source: bool = False,
    host_capabilities: Iterable[str] = (),
    hard_budget: bool = False,
    verified_budget_cap: bool = False,
) -> dict[str, str]:
    """Model the documented gate using evidence supplied by the host, never guessed."""
    if cli_state not in {"usable", "recoverable", "unavailable", "unknown"}:
        raise ValueError("invalid CLI evidence state")
    if in_flight is not None:
        if in_flight not in {"cli", "mcp"}:
            raise ValueError("invalid in-flight transport")
        return {"surface": in_flight, "action": "recover", "reason": "preserve_submission"}
    if operation in RETIRED_CREATE_KINDS:
        return {"surface": "host", "action": "stop", "reason": "retired_operation"}
    if skill == "pixverse-delivery" and operation in {"website.edit_static", "website.rebuild"}:
        skill = "pixverse-web-design"
    entry = next((s for s in catalog["skills"] if s["name"] == skill), {})
    if website_launch_mode is None and server_rendered_site:
        website_launch_mode = "server"
    if website_launch_mode not in {None, "file", "http", "server"} or (
        server_rendered_site and website_launch_mode != "server"
    ):
        raise ValueError("Choose one website launch mode: file, http or server")
    policy = entry.get("mcp")
    if planning_only or (policy and policy["operation"] == "chat"):
        return {"surface": "chat", "action": "plan", "reason": "no_media_required"}
    available_tools = set(available_tools)
    model_scope = policy and policy["operation"] == "3d"
    if model_scope and operation is None:
        return {"surface": "host", "action": "check", "reason": "need_model_operation"}
    if operation in MODEL_OPERATIONS or operation == "3d.import":
        if not model_scope:
            return {"surface": "mcp", "action": "stop", "reason": "unsupported_skill_operation"}
        if (
            operation == "3d.preview"
            and verified_model_render
            and import_kind is None
            and (not model_card_supported or "render_media" not in available_tools)
        ):
            return {"surface": "host", "action": "execute", "reason": "verified_model_render"}
        if operation in {"3d.card", "3d.preview"} and not model_card_supported:
            return {"surface": "host", "action": "check", "reason": "need_supported_model_card"}
        required = set(MODEL_OPERATIONS.get(operation, ()))
        if operation == "3d.import" or import_kind is not None:
            imports = {
                "attachment": "import_asset",
                "url": "import_url",
                "picker": "open_3d_upload",
                "sandbox": "sandbox_upload",
            }
            if operation not in {"3d", "3d.import"} or import_kind not in imports:
                return {"surface": "mcp", "action": "stop", "reason": "unsupported_model_import"}
            route = imports[import_kind]
            if import_media_type == "image" and import_kind == "picker":
                # Interactive selection returns a registered reference, not an import job.
                route = "open_creation_workspace"
            elif import_media_type == "image" and import_kind in {"url", "attachment"}:
                pass  # Reference images use the ordinary media contract.
            elif import_media_type != "3d":
                return {"surface": "mcp", "action": "stop", "reason": "unsupported_model_import"}
            elif route in available_tools:
                if route not in verified_glb_routes:
                    return {"surface": "host", "action": "check", "reason": "verify_glb_support"}
                # Host evidence binds consent to this file revision or picker session.
                if (
                    not glb_import_ref
                    or not glb_import_ref.strip()
                    or approved_link_ref != glb_import_ref
                ):
                    return {"surface": "host", "action": "confirm", "reason": "glb_link_consent"}
            required |= {"workspace", "capabilities", route}
            if route != "open_creation_workspace":
                required.add("import_status")
        if not required.issubset(available_tools):
            return {"surface": "mcp", "action": "connect", "reason": "missing_callable_tools"}
        return {"surface": "mcp", "action": "execute", "reason": "supported_model_operation"}
    if model_scope and not operation.startswith("workspace."):
        return {"surface": "host", "action": "check", "reason": "select_creation_skill"}
    # Only full narrative writing uses the connected service. Local revisions stay in chat.
    prompt_scope = policy and policy["operation"] == "prompt.enhance"
    if operation in {"prompt.enhance", "prompt.status"}:
        if not prompt_scope or (operation == "prompt.status" and import_kind is not None):
            return {"surface": "mcp", "action": "stop", "reason": "unsupported_skill_operation"}
        required = {"prompt_enhancement_status"}
        if operation == "prompt.enhance":
            required |= {"account", "workspace", "enhance_prompt"}
            if import_kind is not None:
                imports = {
                    "attachment": "import_asset",
                    "url": "import_url",
                    "studio": "studio_upload",
                }
                if import_kind not in imports:
                    raise ValueError("invalid reference import kind")
                required |= {imports[import_kind], "import_status"}
        if not required.issubset(available_tools):
            return {"surface": "mcp", "action": "connect", "reason": "missing_callable_tools"}
        return {"surface": "mcp", "action": "execute", "reason": "supported_prompt_operation"}
    if prompt_scope:
        return {"surface": "chat", "action": "plan", "reason": "no_media_required"}
    # Pro MV directs creation. Only the owning Skill selects a generation transport.
    analysis_scope = policy and policy["operation"] == "music.analyze"
    if analysis_scope:
        if operation is None:
            return {"surface": "host", "action": "check", "reason": "need_mv_operation"}
        if operation in SUPPORTED_OPERATIONS and operation != "music.analyze":
            return {"surface": "host", "action": "check", "reason": "select_creation_skill"}
    if operation is None:
        if entry.get("requires_cloud_build"):
            return {"surface": "host", "action": "check", "reason": "need_website_operation"}
        operation = "canvas" if skill == "pixverse-canvas" else "image"
    # Callers may supply single-pass iterators; all gates share one evidence set.
    host_capabilities = set(host_capabilities)
    website_work = skill in {"pixverse-delivery", "pixverse-web-design"} and (
        operation.startswith("website.")
        or (operation == "sandbox.finish" and entry.get("requires_cloud_build"))
    )
    if website_work and operation == "website.audit":
        if not {"file_read", "site_packager"}.issubset(host_capabilities):
            return {"surface": "host", "action": "check", "reason": "need_website_audit_inputs"}
        return {"surface": "host", "action": "execute", "reason": "read_only_website_audit"}
    if website_work and website_launch_mode is None:
        return {"surface": "host", "action": "check", "reason": "need_website_launch_mode"}
    if website_work and website_launch_mode != "file":
        return {"surface": "host", "action": "check", "reason": "need_standalone_html"}
    if website_work and website_hosting_required:
        needed = {"hosting", "isolated_preview"}
        if not verified_hosting_requirements or not needed.issubset(host_capabilities):
            return {"surface": "host", "action": "check", "reason": "need_hosted_action_support"}
    if skill in {"pixverse-delivery", "pixverse-web-design"} and operation in {
        "website.reissue",
        "website.host",
    }:
        if not verified_website:
            return {"surface": "host", "action": "check", "reason": "need_verified_website"}
        if not verified_standalone_html:
            return {"surface": "host", "action": "check", "reason": "need_standalone_html"}
        if operation == "website.host" and not authorized_website_deployment:
            return {"surface": "host", "action": "check", "reason": "need_website_deployment_trust"}
        if operation == "website.host" and not verified_deployment_source:
            return {
                "surface": "host",
                "action": "check",
                "reason": "need_verified_deployment_source",
            }
        if operation == "website.host" and not verified_hosting_requirements:
            return {"surface": "host", "action": "check", "reason": "need_hosted_action_support"}
        # A verified, accessible link to the matching package also satisfies file handoff.
        needed = {"file_handoff"}
        if operation == "website.host":
            needed.update({"hosting", "isolated_preview"})
        if not needed.issubset(host_capabilities):
            return {
                "surface": "host",
                "action": "check",
                "reason": "need_website_handoff_capabilities",
            }
        return {"surface": "host", "action": "execute", "reason": "reuse_verified_website"}
    if operation in {"website.edit_static", "website.rebuild"} and entry.get(
        "requires_cloud_build"
    ):
        if not verified_website:
            return {"surface": "host", "action": "check", "reason": "need_verified_website"}
        if operation == "website.rebuild":
            if not verified_editable_source:
                return {
                    "surface": "host",
                    "action": "check",
                    "reason": "need_verified_parent_source",
                }
            # A source rebuild needs cloud finishing after verifying its parent.
            operation = "sandbox.finish"
        else:
            if not editable_static_site:
                return {"surface": "host", "action": "check", "reason": "need_editable_static_site"}
            if not (editing_verified_extraction or verified_editable_source):
                return {"surface": "host", "action": "check", "reason": "need_verified_edit_input"}
            if not {
                "file_edit",
                "site_packager",
                "file_handoff",
                "isolated_preview",
                "file_url_preview",
            }.issubset(host_capabilities):
                return {
                    "surface": "host",
                    "action": "check",
                    "reason": "need_static_edit_capabilities",
                }
            return {"surface": "host", "action": "execute", "reason": "verified_static_site"}
    if entry.get("requires_cloud_build") and operation != "sandbox.finish":
        return {"surface": "chat", "action": "check", "reason": "select_website_or_media_workflow"}
    cloud_build = operation == "sandbox.finish" and entry.get("requires_cloud_build")
    # Analysis is a connected service on every host, independent of media generation.
    if operation == "music.analyze" and not analysis_scope:
        return {"surface": "mcp", "action": "stop", "reason": "unsupported_skill_operation"}
    mcp_only = (
        cloud_build
        or model_scope
        or (analysis_scope and (operation == "music.analyze" or operation.startswith("workspace.")))
    )
    if not mcp_only and cli_state in {"usable", "recoverable"}:
        return {
            "surface": "cli",
            "action": "execute" if cli_state == "usable" else "repair",
            "reason": "cli_first",
        }
    if not mcp_only and cli_state == "unknown":
        return {"surface": "undetermined", "action": "check", "reason": "need_structural_evidence"}
    import_tools = set()
    if operation == "music.analyze" and import_kind == "studio":
        import_tools = {"studio_upload", "import_status"}
    elif import_kind is not None:
        if import_kind not in {"attachment", "url"}:
            raise ValueError("invalid reference import kind")
        import_tools = {
            "import_status",
            "import_asset" if import_kind == "attachment" else "import_url",
        }
    if operation == "sandbox.finish" and entry.get("sandbox_finishing"):
        required = {"account", "sandbox_exec", "sandbox_upload", "sandbox_close"} | import_tools
        if required.issubset(available_tools):
            needed = {
                "cloud_output_transfer",
                "site_packager",
                "file_handoff",
                "isolated_preview",
                "file_url_preview",
            }
            if cloud_build and not needed.issubset(host_capabilities):
                return {
                    "surface": "host",
                    "action": "check",
                    "reason": "need_website_delivery_capabilities",
                }
            return {"surface": "mcp", "action": "execute", "reason": "sandbox_finishing"}
        return {"surface": "mcp", "action": "connect", "reason": "missing_callable_tools"}
    if policy is None:
        return {"surface": "mcp", "action": "stop", "reason": "unsupported_skill"}
    if (
        operation in {"workspace.list", "workspace.current", "workspace.switch"}
        and policy["operation"] in catalog["workspace_scope"]["operations"]
    ):
        required = {"workspace", "account"} if operation == "workspace.switch" else {"workspace"}
        if not required.issubset(available_tools):
            return {"surface": "mcp", "action": "connect", "reason": "missing_callable_tools"}
        return {"surface": "mcp", "action": "execute", "reason": "supported_workspace_operation"}
    if policy["operation"] == "mini-apps":
        if operation == "mini-apps.catalog" and import_kind is None:
            required = {"mini_app_catalog"}
        elif operation == "mini-apps":
            required = {
                "account",
                "mini_app_catalog",
                "mini_app_quote",
                "create_mini_app",
                "mini_app_status",
            } | import_tools
        else:
            return {"surface": "mcp", "action": "stop", "reason": "unsupported_skill_operation"}
        if not required.issubset(available_tools):
            return {"surface": "mcp", "action": "connect", "reason": "missing_callable_tools"}
        return {"surface": "mcp", "action": "execute", "reason": "supported_mini_app_tools"}
    if policy["operation"] == "account.read":
        if operation not in {"workspace.current", "account.read"} or import_kind is not None:
            return {"surface": "mcp", "action": "stop", "reason": "unsupported_skill_operation"}
        required = {"workspace"} if operation == "workspace.current" else {"workspace", "account"}
        if not required.issubset(available_tools):
            return {"surface": "mcp", "action": "connect", "reason": "missing_callable_tools"}
        return {"surface": "mcp", "action": "execute", "reason": "read_only_diagnostics"}
    if policy["operation"] == "canvas":
        if operation not in {"canvas", "canvas.read", "canvas.edit", "canvas.write"}:
            return {"surface": "mcp", "action": "stop", "reason": "unsupported_skill_operation"}
        required = {"canvas_read", "workspace"} | import_tools
        if operation == "canvas.edit":
            required.add("canvas_apply")
            # Only live evidence for this action and payload permits skipping review.
            direct = canvas_mode == "direct" or (
                canvas_mode == "non_deleting_edit" and verified_non_deleting_edit is True
            )
            if not direct:
                required.add("canvas_prepare")
        elif operation != "canvas.read":
            if hard_budget and canvas_may_charge is not False and verified_budget_cap is not True:
                return {"surface": "mcp", "action": "stop", "reason": "unverified_budget_cap"}
            required |= {"canvas_prepare", "canvas_apply", "account"}
        elif import_kind is not None:
            return {"surface": "mcp", "action": "stop", "reason": "unsupported_skill_operation"}
        if not required.issubset(available_tools):
            return {"surface": "mcp", "action": "connect", "reason": "missing_callable_tools"}
        return {"surface": "mcp", "action": "execute", "reason": "supported_canvas_operation"}
    if policy["operation"] == "discover":
        return {"surface": "chat", "action": "discover", "reason": "supported_cloud_catalog"}
    if operation not in SUPPORTED_OPERATIONS:
        return {"surface": "mcp", "action": "stop", "reason": "unsupported_operation"}
    # These are local queue operation aliases, not a remote MCP parameter catalog.
    kind = (
        "video"
        if operation in VIDEO_OPERATIONS
        else "image"
        if operation in IMAGE_OPERATIONS
        else operation
    )
    if kind != policy["operation"]:
        return {"surface": "mcp", "action": "stop", "reason": "unsupported_skill_operation"}
    required = set(CREATE_OPERATIONS[kind])
    required |= import_tools
    if not required.issubset(set(available_tools)):
        return {"surface": "mcp", "action": "connect", "reason": "missing_callable_tools"}
    return {"surface": "mcp", "action": "execute", "reason": "supported_cloud_outcome"}


def membership_gate(member_type: object, *, fallback_consented: bool = False) -> str:
    """Mirror backend numeric levels; never reuse the CLI's label-only heuristics."""
    if (
        isinstance(member_type, bool)
        or not isinstance(member_type, int)
        or member_type not in range(12)
    ):
        return "unknown"
    if member_type == 0:
        return "fallback" if fallback_consented else "upgrade_or_consent"
    return "server_entitlement_required"


def validate_mcp_contract(root: Path) -> list[str]:
    issues: list[str] = []
    try:
        config = json.loads((root / ".mcp.json").read_text())
        if set(config) != {"mcpServers"} or set(config["mcpServers"]) != {"pixverse"}:
            issues.append("exactly one PixVerse server is required")
        server = config["mcpServers"]["pixverse"]
        if set(server) != {"type", "url"} or server["type"] != "http":
            issues.append("remote config may contain only HTTP type and URL, never credentials")
        url = urlsplit(server["url"])
        if (
            url.scheme != "https"
            or not url.hostname
            or url.path != "/mcp"
            or url.username
            or url.password
            or url.query
            or url.fragment
        ):
            issues.append(
                "endpoint must be an absolute HTTPS /mcp URL without credentials or API prefix"
            )
        if server["url"] != "https://mcp.pixverse.ai/mcp":
            issues.append("release connection must use the production PixVerse endpoint")
        if (root / "skills-shared/mcp-capabilities.json").exists():
            issues.append("obsolete packaged MCP capability snapshot")
        entries = list((root / "skills").glob("*/SKILL.md"))
        if not entries:
            issues.append("missing installed Skills")
        for path in entries:
            body = path.read_text()
            skill = path.parent.name
            gate = body.find("## Execution Surface")
            if gate < 0 or gate > body.find("\n# ") + 160:
                issues.append(f"{skill}: execution gate must precede workflow instructions")
            if "../../skills-shared/execution-surface.md" not in body:
                issues.append(f"{skill}: missing execution surface contract")
            blocked = (
                "**Desktop required: do not activate this production skill in MCP mode.**" in body
            )
            supported = "### MCP Scope\n" in body
            sandbox_only = "Cloud finishing requires the sandbox tools." in body
            if sum((supported, blocked, sandbox_only)) != 1:
                issues.append(f"{skill}: expected exactly one MCP scope classification")
            if supported and "../../skills-shared/mcp-workflow.md" not in body:
                issues.append(f"{skill}: missing common MCP workflow")
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        issues.append(f"invalid MCP contract: {exc}")
    return issues
