"""Project-scoped media inventory and ordered, non-destructive cut lists."""

from __future__ import annotations

import argparse
import hashlib
import json
import shlex
import subprocess
from pathlib import Path
from typing import Any

from . import media
from .state import read_jsonl
from .timeline import PLAN_FORMAT, TIMELINE_FORMAT


def add_commands(sub: Any) -> None:
    index = sub.add_parser(
        "media", help="Find project assets and individual uses in a graph or usage export."
    )
    index.add_argument("slug")
    index.add_argument(
        "--graph", type=Path, help="Canvas graph, checkpoint or graph get --view usage JSON."
    )
    index.add_argument(
        "--project-id", help="Read usage for this explicit project or verify --graph belongs to it."
    )
    index.add_argument(
        "--assets",
        type=Path,
        action="append",
        default=[],
        help="Project folder items or a project inventory JSON. Repeat for each folder.",
    )
    index.add_argument("--query", default="")
    index.add_argument(
        "--since", type=Path, help="Previous full project media JSON for a compact difference."
    )
    compare = sub.add_parser(
        "compare", help="Build a local take comparison page without uploading media."
    )
    compare.add_argument("slug")
    compare.add_argument("recipe", type=Path)
    compare.add_argument("--output", required=True, type=Path)
    cut = sub.add_parser(
        "cut", help="Convert frame selections to a Canvas patch or a local editable timeline."
    )
    cut.add_argument("slug")
    cut.add_argument("recipe", type=Path)
    cut.add_argument(
        "--local-dir",
        type=Path,
        help="Write local timeline and plan files instead of printing a Canvas patch.",
    )
    cut.add_argument(
        "--trim",
        nargs=2,
        metavar=("SEGMENT_ID", "OUT_FRAME"),
        help="Change just one exclusive out point in this export.",
    )


def _rows(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list) or any(not isinstance(item, dict) for item in value):
        raise ValueError("Expected an array of objects.")
    return value


def _read(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected an object in {path.name}.")
    return data


def _identifier(value: Any) -> str:
    return str(value).strip() if type(value) in (str, int) else ""


def _digest(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def _queue_assets(project: Path):
    for row in read_jsonl(project / "manifest.jsonl"):
        outputs = row.get("outputs")
        if row.get("event") == "task.failed":
            if not isinstance(outputs, list) or not outputs:
                continue
        elif row.get("event") not in {"task.success", "task.localized"}:
            continue
        for item in outputs or [row]:
            if (
                not isinstance(item, dict)
                or item.get("status", "" if outputs else "success") != "success"
                or not item.get("task_id")
            ):
                continue
            try:
                words = shlex.split(str(item.get("command") or ""))
            except ValueError:
                words = []
            prompt = next(
                (words[i + 1] for i, arg in enumerate(words[:-1]) if arg == "--prompt"), ""
            )
            yield {
                "asset_id": item["task_id"],
                "type": item.get("media_type") or item.get("kind"),
                "name": item.get("label") or item.get("id"),
                **({"local_path": item["local_path"]} if "local_path" in item else {}),
                "source": "create",
                "prompt": prompt,
                "identity": row.get("identity"),
            }


def needs_upload_lookup(usage: dict[str, Any]) -> bool:
    return any(
        row.get("source") == "asset"
        and not row.get("asset_id")
        and row.get("source_status") == "ready"
        for row in _rows(usage.get("sources", []))
    )


def _node_object(obj: dict, field: str, node_id: str) -> dict:
    value = obj.get(field)
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError(f"Expected an object for {field} at Canvas node {node_id}.")
    return value


def _upload_path(node: dict[str, Any]) -> str:
    if (
        node.get("action_type") == "upload"
        and node.get("source_type") == "asset"
        and node.get("result_access_status") == "available"
    ):
        path = _node_object(node, "data", node["node_id"]).get("file_path")
        if isinstance(path, str) and path and path == path.strip() and "://" not in path:
            return path
    return ""


def _inventory_account(*objects: dict[str, Any]) -> str:
    accounts = set()
    for obj in objects:
        identity = obj.get("identity") or {}
        if not isinstance(identity, dict):
            raise ValueError("Invalid inventory identity.")
        for scope in (obj, identity):
            for field in ("account", "account_id"):
                if scope.get(field) is not None:
                    accounts.add(_identifier(scope[field]))
    if len(accounts) > 1 or "" in accounts:
        raise ValueError("Conflicting account in project inputs.")
    return next(iter(accounts), "")


def _validate_canvas_scope(obj: dict[str, Any], scope: dict[str, str], key: str) -> None:
    identity = obj.get("identity") or {}
    if not isinstance(identity, dict):
        raise ValueError("Invalid Canvas source identity.")
    for field, expected in scope.items():
        for claim in (
            obj.get(field),
            identity.get(field),
            identity.get("workspace") if field == "workspace_id" else None,
        ):
            if claim is not None and (not expected or _identifier(claim) != expected):
                raise ValueError(f"Conflicting {field} for Canvas source {key}.")


def validate_region(region: str, *documents: dict[str, Any]) -> str:
    claims = {_identifier(region)}
    for doc in documents:
        identity = doc.get("identity") or {}
        if not isinstance(identity, dict):
            raise ValueError("Invalid Canvas identity.")
        claims.update((_identifier(doc.get("region")), _identifier(identity.get("region"))))
    claims.discard("")
    if len(claims) > 1:
        raise ValueError("Conflicting region in project inputs.")
    return next(iter(claims), "")


def attach_upload_paths(usage: dict[str, Any], graph: dict[str, Any], *, region: str = "") -> None:
    region = validate_region(region, usage, graph)
    # Older usage views omit upload IDs. Match a second read only if both the
    # project and each candidate source are still at the observed revision.
    for key in ("project_id", "workspace_id", "edit_version"):
        if not _identifier(usage.get(key)) or _identifier(usage[key]) != _identifier(
            graph.get(key)
        ):
            raise ValueError(
                "The Canvas snapshot changed. Refresh project media before joining uploads."
            )
    expected = {field: _identifier(usage[field]) for field in ("project_id", "workspace_id")}
    expected["region"] = region
    for document in (usage, graph):
        _validate_canvas_scope(document, expected, "snapshot")
    account = _inventory_account(usage, graph)
    if account:
        usage["account_id"] = account
    by_id = {n["node_id"]: n for n in _rows(graph.get("nodes", []))}
    for row in _rows(usage.get("sources", [])):
        if (
            row.get("source") != "asset"
            or row.get("asset_id")
            or row.get("source_status") != "ready"
        ):
            continue
        node = by_id.get(row["node_id"])
        data = _node_object(node, "data", row["node_id"]) if node else {}
        if (
            not node
            or row.get("edit_version") is None
            or node.get("edit_version") != row["edit_version"]
            or data.get("content_type") != row["media_type"]
        ):
            raise ValueError(
                "The Canvas source changed. Refresh project media before joining uploads."
            )
        for obj in (row, node, data):
            _validate_canvas_scope(obj, expected, row["node_id"])
        account = _inventory_account(usage, row, node, data)
        if account:
            row["account_id"] = account
        row["_upload_path"] = _upload_path(node)


def _matches_current_take(row: dict, item: dict, use: dict, compact: bool) -> bool | None:
    """None means the reference alone cannot certify this take."""
    if use.get("source_status") not in (None, "ready"):
        return False
    if compact:
        if row.get("source_status") not in (None, "ready"):
            return False
        return True if use.get("source_status") == "ready" else None
    node, data = row["_scope_claims"]
    if node.get("result_access_status") == "locked":
        return False
    material = use["_binding"]
    if material.get("source_projection") == "redacted":
        return False
    paths = {_identifier(material.get(k)) for k in ("file_path", "path")} - {""}
    if paths and paths != {_identifier(data.get("file_path"))}:
        return False
    asset = _identifier(material.get("asset_id"))
    if asset and asset != _identifier(item.get("asset_id")):
        return bool(
            paths and not row.get("asset_id") and asset == row["node_id"] and not asset.isdigit()
        )
    if not paths and not asset:
        fields = ("url", "h264_mp4_720p_url")
        links = {material[k] for k in fields if isinstance(material.get(k), str) and material[k]}
        current = {data[k] for k in fields if isinstance(data.get(k), str) and data[k]}
        if not links or not current:
            return None
        return links.issubset(current)
    return True


def _graph_rows(graph: dict[str, Any]):
    if graph.get("schema_version") == "canvas_graph_usage.v1":
        return _rows(graph.get("sources", [])), _rows(graph.get("occurrences"))
    nodes = graph.get("nodes")
    if isinstance(nodes, dict):
        nodes = list(nodes.values())
    sources = []
    uses = []
    for node in _rows(nodes):
        key = _identifier(node.get("node_id"))
        if not key:
            raise ValueError("Canvas node without an ID.")
        data = _node_object(node, "data", key)
        params = _node_object(data, "params", key) or _node_object(node, "payload", key)
        extra = _node_object(data, "extra", key)
        node_type = (
            node.get("node_type")
            or _node_object(node, "info", key).get("node_type")
            or extra.get("node_type")
            or data.get("content_type")
        )
        if node_type == "video_compose":
            for t, track in enumerate(_rows(params.get("tracks", []))):
                for i, segment in enumerate(_rows(track.get("segments", []))):
                    material = _node_object(segment, "material", key)
                    uses.append(
                        {
                            "composition_node_id": key,
                            "track_index": t,
                            "track_id": track.get("id"),
                            "segment_index": i,
                            "segment_id": segment.get("id"),
                            "track_type": track.get("type"),
                            "source_node_id": material.get("node_id"),
                            "_binding": material,
                            "clip": segment.get("clip"),
                            "timeline": segment.get("timeline"),
                            "volume": segment.get("volume", track.get("volume", 1)),
                        }
                    )
            continue
        kind = data.get("content_type") or node.get("content_type")
        if kind not in {"audio", "video", "image"}:
            continue
        action = node.get("action_type") or data.get("action_type")
        source = {"upload": "upload", "generate": "create", "create": "create"}.get(
            action, data.get("source_type") or node.get("source_type")
        )
        sources.append(
            {
                "_scope_claims": (node, data),
                "node_id": key,
                "media_type": kind,
                "asset_id": data.get("asset_id")
                or data.get(f"{kind}_id")
                or extra.get("asset_id")
                or node.get("asset_id"),
                "title": node.get("title") or data.get("title") or data.get("name"),
                "prompt": data.get("prompt") or params.get("prompt"),
                "reference_node_ids": node.get("depends_on") or extra.get("depends_on") or [],
                "source": source,
                **({"account_id": account} if (account := _inventory_account(node, data)) else {}),
                "_upload_path": _upload_path(node),
            }
        )
    return sources, uses


def manifest_revision(project: Path) -> str:
    manifest = project / "manifest.jsonl"
    digest = hashlib.sha256()
    if manifest.exists():
        with manifest.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
    return digest.hexdigest()


def _usage_upload_key(graph: dict[str, Any], node: dict[str, Any]) -> str:
    # Only the usage projection confirms an upload's library ID for this scope.
    # A node carrying separate identity claims cannot inherit the graph's scope.
    asset = node.get("asset_id")
    kind = node.get("media_type")
    scope_fields = {"identity", "account", "account_id", "region", "workspace_id", "project_id"}
    media_types = {"image": 0, "video": 1, "audio": 2}
    if (
        graph.get("schema_version") != "canvas_graph_usage.v1"
        or not _identifier(graph.get("project_id"))
        or not _identifier(graph.get("workspace_id"))
        or scope_fields.intersection(node)
        or node.get("source_status") != "ready"
        or node.get("source") not in (None, "upload", "asset")
        or type(node.get("asset_source")) is not int
        or node["asset_source"] != 0
        or kind not in media_types
        or node.get("asset_type", media_types[kind]) != media_types[kind]
        or not isinstance(asset, str)
        or not (asset.isascii() and asset.isdecimal() and len(asset) <= 20)
        or asset.startswith("0")
        or int(asset) >= 2**64
    ):
        return ""
    return _digest(
        [graph["project_id"], graph["workspace_id"], graph.get("region"), "upload", kind, asset]
    )


def _read_folder(path: Path) -> dict[str, Any]:
    document = _read(path)
    # The Saved CLI passes library metadata through. In this envelope
    # account_id identifies the uploader, not the signed-in folder reader.
    # A created Mini App's project_id is also its media ID, not a Canvas ID.
    if (
        "folder_id" in document
        and "folder_label" in document
        and isinstance(document.get("sources"), list)
    ):
        for row in _rows(document.get("items")):
            if _identifier(row.get("account_id")).isdecimal():
                row.pop("account_id")
            if (
                row.get("type") == "miniapps"
                and row.get("source") == "create"
                and _identifier(row.get("project_id"))
                and _identifier(row.get("project_id")) == _identifier(row.get("id"))
            ):
                row.pop("project_id")
    return document


def local_inventory(project: Path) -> tuple[str, list[dict[str, Any]]]:
    return manifest_revision(project), list(_queue_assets(project))


def media_index(project: Path, args: argparse.Namespace) -> dict[str, Any]:
    graph = _read(args.graph) if args.graph else getattr(args, "usage", {})
    previous = _read(args.since) if args.since else {}
    files = [_read_folder(path) for path in args.assets]
    local_revision, local_items = getattr(args, "local_inventory", None) or local_inventory(project)
    # Collect every explicit claim before building either lookup index.
    documents = [graph, previous, *files]
    records = [row for doc in files for row in _rows(doc.get("items"))]
    scopes = []
    for row in [*documents, *records]:
        identity = row.get("identity", {})
        if not isinstance(identity, dict):
            raise ValueError("Invalid asset identity.")
        scopes.extend((row, identity, {"workspace_id": identity.get("workspace")}))
    # Offline inventories may infer a scope from receipts. A live read has
    # its own scope, even when the local project spans several workspaces.
    live = getattr(args, "live_account", None)
    if live is None:
        for item in local_items:
            identity = item.get("identity") or {}
            if not isinstance(identity, dict):
                raise ValueError("Invalid asset identity.")
            scopes.append(
                {"region": identity.get("region"), "workspace_id": identity.get("workspace")}
            )

    def scope(field: str, expected: str = "") -> str:
        values = {_identifier(v.get(field)) for v in scopes} | {_identifier(expected)}
        values.discard("")
        if len(values) > 1:
            raise ValueError(f"Conflicting {field} in project inputs.")
        return next(iter(values), "")

    # None denotes an offline inventory. An empty string denotes a live
    # read without verified ownership.
    account = _inventory_account(graph, previous, *files, {"account": live or None})
    # Unscoped historical exports may contain separate rows for multiple accounts.
    # Preserve them individually and never infer a common owner in that case.
    row_accounts = {_inventory_account(row) for row in records}
    if live is None:
        row_accounts.update(_inventory_account(row) for row in local_items)
    row_accounts.discard("")
    if account and row_accounts - {account}:
        raise ValueError("Conflicting account in project inputs.")
    if live is None and not account and len(row_accounts) == 1:
        account = next(iter(row_accounts))
    if live == "":
        account = _inventory_account(graph)
    project_id = scope("project_id", args.project_id)
    workspace = scope("workspace_id")
    region = scope("region")
    expected_scope = {"project_id": project_id, "workspace_id": workspace, "region": region}
    for row in records:
        _validate_canvas_scope(row, expected_scope, "folder item")
    for doc in documents:
        _validate_canvas_scope({"identity": doc.get("identity", {})}, expected_scope, "export")
    if (args.graph or args.project_id) and (not graph.get("project_id") or not project_id):
        raise ValueError("Expected a project-scoped Canvas export.")
    if args.since and (
        previous.get("schema_version") != "pixverse.project_media.v1"
        or previous.get("project") != project.name
        or previous.get("project_id") != project_id
        or previous.get("filtered")
        or previous.get("delta")
    ):
        raise ValueError("Use an unfiltered full inventory for this project as the baseline.")
    coverage = {
        "canvas": bool(graph),
        "folders": sorted(
            _identifier(doc.get("folder_id") or doc.get("folder_label") or doc.get("folder_name"))
            + "|"
            + _identifier(doc.get("type"))
            + "|"
            + _identifier(doc.get("source"))
            for doc in files
        ),
    }
    if previous and previous.get("coverage") != coverage:
        raise ValueError("Supply the same project and folder filters as the baseline.")
    if graph.get("unchanged") is True:
        if (
            not previous.get("revision")
            or previous["revision"] != graph.get("revision")
            or files
            or previous.get("manifest_revision") != local_revision
            or (
                local_items
                and live is not None
                and (not live or previous.get("account_id") != live)
            )
        ):
            raise ValueError(
                "Unchanged usage requires the matching baseline and no new folder inputs."
            )
        return {
            "project_id": project_id,
            "revision": previous["revision"],
            "unchanged": True,
            "scope": "canvas_usage",
            "items": [],
            "removed": [],
        }
    entries: dict[tuple[str, ...], dict[str, Any]] = {}
    warnings = [
        f"Incomplete composition {key}. Check the graph before replacing a source."
        for key in graph.get("incomplete_composition_ids") or []
    ]

    # A missing owner must never turn a shared asset ID into a live join.
    unverified: dict[tuple[str, ...], dict[str, Any]] = {}

    def asset_key(row: dict[str, Any], *, detached: bool = False) -> tuple[str, ...]:
        identity = row.get("identity") or {}
        owner = _inventory_account(row)
        kind = _identifier(row.get("media_type") or row.get("type"))
        asset = _identifier(row.get("id") or row.get("asset_id"))
        source = _identifier(row.get("source"))
        if (
            not asset
            or kind not in {"video", "image", "audio", "miniapps"}
            or source not in {"create", "upload"}
        ):
            raise ValueError(
                "Every project asset needs a string ID, media type and create/upload source."
            )
        row_region = _identifier(identity.get("region") or row.get("region"))
        row_workspace = _identifier(
            identity.get("workspace", identity.get("workspace_id", row.get("workspace_id")))
        )
        if not detached and (
            (region and row_region and region != row_region)
            or (workspace and row_workspace and workspace != row_workspace)
        ):
            raise ValueError("Asset identity does not match the selected workspace and region.")
        platform = _identifier(row.get("platform")).lower()
        return (
            row_region if detached else row_region or region,
            row_workspace if detached else row_workspace or workspace,
            owner if detached else owner or account,
            source,
            "app" if platform == "app" and source == "create" else "web",
            kind,
            asset,
        )

    owners: dict[tuple[str, ...], set[tuple[str, ...]]] = {}
    if live is None:
        for row in [*local_items, *records]:
            key = asset_key(row)
            if key[2]:
                owners.setdefault(key[:2] + key[3:], set()).add(key)

    # Neither a Saved file nor the baseline can supply missing live identity.
    live_scope = (_identifier(graph.get("region")), _identifier(graph.get("workspace_id")), live)

    def add(
        row: dict[str, Any], folder: str = "", *, separate: str = "", local: bool = False
    ) -> None:
        key = asset_key(row, detached=local and live is not None)
        if local and live is not None and (not all(live_scope) or key[:3] != live_scope):
            separate = "local"
        source, kind, asset = key[3], key[5], key[6]
        if separate:
            key = (*key, separate, folder)
        elif not key[2]:
            candidates = owners.get(key[:2] + key[3:], set())
            if len(candidates) == 1:
                key = next(iter(candidates))
            elif len(candidates) > 1:
                warnings.append(
                    f"Multiple account matches for {asset}. Keep folder membership separate."
                )
        item = (unverified if separate else entries).setdefault(
            key,
            {
                "key": _digest(key),
                "asset_id": asset,
                "type": kind,
                "source": source,
                "region": key[0],
                "workspace_id": key[1],
                "platform": key[4],
                "folders": [],
                "nodes": [],
                "uses": [],
            },
        )
        if "local_path" in row:
            item["local_path"] = row["local_path"] or ""
        for field in ("name", "prompt", "reference_node_ids", "node_id"):
            if row.get(field):
                item[field] = row[field]
        if (
            display := row.get("asset_display_name")
            or row.get("display_name")
            or row.get("asset_name")
        ):
            item["name"] = display
        if folder and folder not in item["folders"]:
            item["folders"].append(folder)

    upload_ids: dict[tuple[str, str], set[str]] = {}
    for row in local_items:
        add(row, local=True)
    for document in files:
        for row in _rows(document.get("items")):
            separate = live is not None and (not live or not _inventory_account(document, row))
            if (
                not separate
                and row.get("source") == "upload"
                and row.get("path")
                and document.get("complete") is True
            ):
                asset_id = _identifier(row.get("id") or row.get("asset_id"))
                media_type = _identifier(row.get("media_type") or row.get("type"))
                upload_ids.setdefault((media_type, str(row["path"])), set()).add(asset_id)
            add(
                row,
                _identifier(
                    document.get("folder_name")
                    or document.get("folder_label")
                    or document.get("folder_id")
                ),
                separate="saved" if separate else "",
            )
    items = [*entries.values(), *unverified.values()]
    if unverified:
        warnings.append(
            "The account, workspace or region could not be matched. Keeping unverified records separate from Canvas."
        )
    graph_items: dict[str, dict[str, Any]] = {}
    by_node = {}
    source_rows = {}
    sources, uses = _graph_rows(graph) if graph else ([], [])
    for node in sources:
        key = _identifier(node.get("node_id"))
        if entries:
            expected = {"project_id": project_id, "workspace_id": workspace, "region": region}
            _validate_canvas_scope(node, expected, key)
            if graph.get("schema_version") != "canvas_graph_usage.v1":
                for claim in node["_scope_claims"]:
                    _validate_canvas_scope(claim, expected, key)
        node_account = _inventory_account(node)
        if node_account and (account or entries) and node_account != account:
            raise ValueError(f"Conflicting account for Canvas source {key}.")
        asset = _identifier(node.get("asset_id"))
        kind = node.get("media_type")
        source_type = node.get("source")
        if type(node.get("asset_source")) is int and node["asset_source"] in (0, 1):
            source_type = "upload" if node["asset_source"] == 0 else "create"
        if not asset and node.get("_upload_path") and files:
            ids = upload_ids.get((kind, node["_upload_path"]), set())
            if len(ids) == 1:
                asset = next(iter(ids))
                source_type = "upload"
            elif len(ids) > 1:
                warnings.append(
                    f"Ambiguous uploaded asset for {key}. Verify this source before replacement."
                )
        if not key or key in by_node:
            raise ValueError("Missing or duplicate source node ID.")
        matches = [
            row
            for identity_key, row in entries.items()
            if live != ""
            and (not account or identity_key[2] == account)
            and row["type"] == kind
            and (not workspace or row["workspace_id"] == workspace)
            and (not region or row["region"] == region)
            and (row.get("node_id") == key or (asset and row["asset_id"] == asset))
            and (not asset or row["asset_id"] == asset)
            and (source_type not in {"create", "upload"} or row["source"] == source_type)
        ]
        if len(matches) == 1:
            item = matches[0]
        else:
            if len(matches) > 1:
                warnings.append(
                    f"Ambiguous asset for {key}. Resolve the source and workspace before replacing it."
                )
            upload_key = _usage_upload_key(graph, node) if not matches else ""
            item_key = upload_key or _digest([project_id, key])
            item = graph_items.setdefault(
                item_key,
                {
                    "key": item_key,
                    "asset_id": asset,
                    "source": source_type or "unknown",
                    "type": kind,
                    "folders": [],
                    "nodes": [],
                    "uses": [],
                },
            )
        item["nodes"].append(
            {
                k: node[k]
                for k in (
                    "node_id",
                    "title",
                    "prompt",
                    "reference_node_ids",
                    "reference_basis",
                    "source_status",
                )
                if node.get(k)
            }
        )
        by_node[key] = item
        source_rows[key] = node
    items.extend(graph_items.values())
    compact = graph.get("schema_version") == "canvas_graph_usage.v1"
    for use in uses:
        source = _identifier(use.get("source_node_id"))
        if source not in by_node:
            warnings.append(f"Missing source {source} in {use.get('composition_node_id')}.")
            continue
        row = source_rows[source]
        current = by_node[source]
        match = _matches_current_take(row, current, use, compact)
        if match is not True:
            warnings.append(f"Unverified take for {source} in {use.get('composition_node_id')}.")
            # Only legacy full graphs retain unverified node-level counts.
            if compact or match is False:
                continue
        current["uses"].append(
            {
                k: use[k]
                for k in (
                    "composition_node_id",
                    "track_index",
                    "track_id",
                    "track_type",
                    "segment_id",
                    "segment_index",
                    "source_node_id",
                    "clip",
                    "timeline",
                    "volume",
                    "source_status",
                )
                if k in use
            }
        )
    for item in items:
        item["usage_count"] = len(item["uses"])
        item["usage_complete"] = bool(graph) and not warnings
    keys = {row["key"] for row in items}
    complete = all(doc.get("complete") is True for doc in files) and not warnings
    old = {row["key"]: row for row in previous.get("items", [])}

    def matches_query(value: Any) -> bool:
        if isinstance(value, dict):
            return any(matches_query(v) for k, v in value.items() if k != "key")
        if isinstance(value, list):
            return any(matches_query(v) for v in value)
        return args.query.casefold() in _identifier(value).casefold()

    visible = [
        row
        for row in items
        if row != old.get(row["key"]) and (not args.query or matches_query(row))
    ]
    return {
        "schema_version": "pixverse.project_media.v1",
        "project": project.name,
        **({"account_id": account} if account else {}),
        "project_id": project_id,
        "workspace_id": workspace,
        "region": region,
        "revision": graph.get("revision"),
        "edit_version": graph.get("edit_version"),
        "coverage": coverage,
        "manifest_revision": local_revision,
        "received_items": len(items),
        "folder_pages_complete": complete if files else None,
        "filtered": bool(args.query),
        "delta": bool(previous),
        "items": visible,
        "removed": sorted(old.keys() - keys) if complete and not args.query else [],
        "warnings": warnings,
    }


def _frame(value: Any, field: str) -> int:
    if type(value) is not int or value < 0 or value > 2**31 - 1:
        raise ValueError(f"{field} must be a non-negative integer.")
    return value


def _key(value: Any) -> str:
    if (
        not isinstance(value, str)
        or not value.strip()
        or len(value) > 128
        or value != value.strip()
    ):
        raise ValueError("Expected a non-empty string ID up to 128 characters.")
    return value


def _local_file(project: Path, name: str) -> Path:
    file = (project / name).resolve()
    if (
        not file.is_relative_to(project.resolve())
        or not file.is_file()
        or file.suffix.lower()
        not in {".mp4", ".mov", ".m4v", ".webm", ".mp3", ".m4a", ".wav", ".ogg", ".flac", ".aac"}
    ):
        raise ValueError(f"Use an existing local media file inside {project.name}.")
    return file


def _takes(recipe: dict[str, Any]) -> dict[str, dict[str, Any]]:
    fps = _frame(recipe.get("fps"), "fps")
    if not 1 <= fps <= 240:
        raise ValueError("Use a constant integer frame rate from 1 to 240.")
    takes = {}
    for item in _rows(recipe.get("takes")):
        node = _key(item.get("node_id"))
        if node in takes or item.get("type", "video") not in {"video", "audio"}:
            raise ValueError("Expected unique video or audio take nodes.")
        if "frames" in item and not _frame(item["frames"], "frames"):
            raise ValueError("A take needs at least one frame.")
        takes[node] = item
    if not takes:
        raise ValueError("Supply at least one take.")
    return takes


def _cut(project: Path, recipe: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    takes = _takes(recipe)
    fps = recipe["fps"]

    def ms(frames: int) -> int:
        # Round absolute program boundaries once, never sum rounded clip lengths.
        return (frames * 1000 + fps // 2) // fps

    tracks: dict[str, dict[str, Any]] = {
        "picture": {"id": "picture", "type": "video", "segments": []}
    }
    cursors: dict[str, int] = {}
    ids = set()
    probes: dict[Path, media.MediaInfo] = {}
    local_takes = []
    layers = []
    for row in _rows(recipe.get("selections")):
        segment = _key(row.get("id"))
        if segment in ids:
            raise ValueError("Each occurrence needs a unique segment ID.")
        ids.add(segment)
        source = _key(row.get("node_id"))
        if source not in takes:
            raise ValueError(f"Missing take {source}.")
        take = takes[source]
        kind = row.get("type", "video")
        if kind not in ("audio", "video") or (kind == "video" and take.get("type") == "audio"):
            raise ValueError(f"Incompatible material at {segment}.")
        lane = "picture" if kind == "video" else _key(row.get("track", "sound"))
        track = tracks.setdefault(lane, {"type": kind, "id": lane, "segments": []})
        if track["type"] != kind:
            raise ValueError("Use separate track IDs for sound and picture.")
        start = _frame(row.get("in"), "in")
        end = _frame(
            int(args.trim[1]) if args.trim and args.trim[0] == segment else row.get("out"), "out"
        )
        gain = row.get("volume", 1)
        if type(gain) not in (int, float) or not 0 <= gain <= 2:
            raise ValueError(f"Invalid volume at {segment}.")
        if start >= end or end > take.get("frames", end):
            raise ValueError(f"Invalid source range at {segment}.")
        cursor = cursors.get(lane, 0)
        at = cursor if kind == "video" else _frame(row.get("at", cursor), "at")
        if at < cursor:
            raise ValueError(
                "Picture must be contiguous. Put overlapping sounds on separate tracks."
            )
        stop = at + end - start
        cursors[lane] = stop
        length = ms(stop) - ms(at)
        offset = ms(start)
        if "frames" in take and offset + length > ms(take["frames"]):
            offset = ms(take["frames"]) - length
            if offset < 0:
                raise ValueError(f"Rounded duration exceeds the source at {segment}.")
        material = source
        if kind == "audio" and take.get("type", "video") == "video" and not args.local_dir:
            if not take.get("audio_node_id"):
                raise ValueError(
                    "Use --local-dir for sound from a video, or provide an independent audio_node_id."
                )
            material = _key(take["audio_node_id"])
            if material == source or (material in takes and takes[material].get("type") != "audio"):
                raise ValueError(
                    "Map the original sound to an independent audio node or use --local-dir."
                )
        track["segments"].append(
            {
                "id": segment,
                "volume": gain,
                "material": {"type": kind, "node_id": material},
                "clip": {"from": offset, "to": offset + length},
                "timeline": {"from": ms(at), "to": ms(stop)},
            }
        )
        if args.local_dir:
            file = _local_file(project, take.get("local_path", ""))
            if file not in probes:
                try:
                    probes[file] = media.probe(file)
                except (media.MediaToolError, subprocess.TimeoutExpired) as exc:
                    raise ValueError(f"Cannot inspect local media at {segment}: {exc}") from exc
            if end > media.stream_frames(probes[file], kind, fps):
                raise ValueError(f"Invalid local {kind} source range at {segment}.")
            path = str(file)
            meta = {
                "id": segment,
                "source_node_id": source,
                "prompt": take.get("prompt", ""),
                "source_in": start / fps,
                "source_frames": [start, end],
                "gain": gain,
                "track": lane,
            }
            if kind == "video":
                local_takes.append(
                    {**meta, "media": path, "start": at / fps, "duration": (end - start) / fps}
                )
            else:
                layers.append(
                    {
                        **meta,
                        "type": "audio",
                        "source": path,
                        "during": {"start": at / fps, "end": stop / fps},
                    }
                )
    if args.trim and args.trim[0] not in ids:
        raise ValueError("No occurrence matches that segment ID.")
    if not cursors.get("picture"):
        raise ValueError("Select at least one picture segment.")
    if args.local_dir:
        if max(cursors.values()) > cursors["picture"]:
            raise ValueError("Extend picture or shorten the sound before rendering a local cut.")
        folder = args.local_dir.resolve()
        folder.mkdir(parents=True, exist_ok=True)
        timeline = folder / "timeline.json"
        plan = folder / "plan.json"
        if timeline.exists() or plan.exists():
            raise ValueError("Choose a new output directory to keep earlier edits intact.")
        canvas = {"width": 1920, "height": 1080, **recipe.get("canvas", {}), "fps": fps}
        for path, data in (
            (
                timeline,
                {
                    "format": TIMELINE_FORMAT,
                    "duration": cursors["picture"] / fps,
                    "takes": local_takes,
                    "fps": fps,
                },
            ),
            (plan, {"format": PLAN_FORMAT, "canvas": canvas, "layers": layers}),
        ):
            with path.open("x", encoding="utf-8") as stream:
                json.dump(data, stream, ensure_ascii=False, indent=2)
        return {"timeline": str(timeline), "plan": str(plan), "frames": cursors["picture"]}
    target = _key(recipe.get("node_id"))
    if any(
        seg["material"]["node_id"] == target for tr in tracks.values() for seg in tr["segments"]
    ):
        raise ValueError("The composition cannot reference itself.")
    return {
        "schema_version": "canvas_agent_graph.v1",
        "project_id": _key(recipe.get("project_id")),
        "base_edit_version": _frame(recipe.get("base_edit_version"), "base_edit_version"),
        "nodes": [
            {
                "node_id": target,
                "node_type": "video_compose",
                "payload": {"tracks": list(tracks.values())},
            }
        ],
    }


def run(project: Path, args: argparse.Namespace) -> dict[str, Any]:
    if not project.is_dir():
        raise ValueError("Select an existing local project.")
    if args.project_command == "media":
        return media_index(project, args)
    recipe = _read(args.recipe)
    if "selections" in recipe:
        _rows(recipe["selections"])
    if args.project_command == "compare":
        from .take_review import write_review

        takes = _takes(recipe)
        files = [_local_file(project, take.get("local_path", "")) for take in takes.values()]
        return write_review(recipe, files, args.output)
    return _cut(project, recipe, args)
