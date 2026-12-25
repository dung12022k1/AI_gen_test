"""Official Figma URL parser, REST API client (no auth bypass), and offline export reader."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
from typing import Any, Callable
from urllib.parse import parse_qs, urlparse

from PIL import Image
import requests

from core.ingestion import ingest_document
from core.schemas import AnchoredBlock, FigmaAccessReport


FIGMA_URL_RE = re.compile(
    r"https?://(?:www\.)?figma\.com/(?:file|design|proto)/([A-Za-z0-9]+)",
    re.IGNORECASE,
)

FIGMA_OFFLINE_EXTENSIONS = {".json", ".pdf", ".png", ".jpg", ".jpeg", ".svg", ".txt", ".md"}


def parse_figma_url(url: str) -> tuple[str | None, str | None]:
    """Extract (file_key, node_id) from a standard Figma URL."""
    cleaned = url.strip()
    match = FIGMA_URL_RE.search(cleaned)
    if not match:
        return None, None
    file_key = match.group(1)
    parsed = urlparse(cleaned)
    qs = parse_qs(parsed.query)
    raw_node = qs.get("node-id", [None])[0]
    node_id = raw_node.replace("-", ":") if raw_node else None
    return file_key, node_id


def _safe_node_token(node_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", node_id).strip("_").upper() or "ROOT"


def _collect_figma_node_details(node: dict[str, Any], out_texts: list[str], out_interactions: list[str], out_states: list[str]) -> None:
    """Recursively collect authentic text labels, interactions, and UI states inside a Screen/Frame."""
    ntype = str(node.get("type", ""))
    name = str(node.get("name", "")).strip()

    if ntype == "TEXT":
        chars = str(node.get("characters", "")).strip()
        if chars:
            out_texts.append(f"[{name or 'Text'}] {chars}")
    elif ntype in {"COMPONENT", "INSTANCE", "COMPONENT_SET"} and name:
        lower = name.lower()
        if any(k in lower for k in ("error", "empty", "disabled", "loading", "success", "state", "alert", "toast", "dialog", "modal")):
            out_states.append(name)
        else:
            out_texts.append(f"[Component] {name}")

    # Prototype interactions / navigation
    transition_id = node.get("transitionNodeID")
    if transition_id:
        out_interactions.append(f"{name or ntype} -> transitionTo({transition_id})")
    for rx in node.get("reactions", []) or []:
        if isinstance(rx, dict):
            trigger = rx.get("trigger", {}).get("type", "TAP") if isinstance(rx.get("trigger"), dict) else "TAP"
            action = rx.get("action") or (rx.get("actions")[0] if rx.get("actions") else {})
            dest = action.get("destinationId") if isinstance(action, dict) else None
            if dest or trigger:
                out_interactions.append(f"{name or ntype} on {trigger} -> dest({dest})")

    for child in node.get("children", []) or []:
        if isinstance(child, dict):
            _collect_figma_node_details(child, out_texts, out_interactions, out_states)


def extract_blocks_from_figma_json(
    data: dict[str, Any],
    *,
    source_type: str = "figma_json",
    file_tag: str | None = None,
) -> list[AnchoredBlock]:
    """Convert Figma REST API /files or /nodes JSON into immutable [FIG-...] AnchoredBlocks."""
    blocks: list[AnchoredBlock] = []
    prefix = f"FIG-{file_tag}" if file_tag else "FIG"

    # Support /v1/files/:key structure
    pages: list[dict[str, Any]] = []
    if isinstance(data.get("document"), dict):
        pages = [c for c in data["document"].get("children", []) if isinstance(c, dict)]
    elif isinstance(data.get("nodes"), dict):
        for node_entry in data["nodes"].values():
            if isinstance(node_entry, dict) and isinstance(node_entry.get("document"), dict):
                pages.append({"name": "Selected Node", "children": [node_entry["document"]]})

    screen_idx = 0
    for page in pages:
        page_name = str(page.get("name", "Page")).strip()
        for child in page.get("children", []) or []:
            if not isinstance(child, dict):
                continue
            screen_idx += 1
            node_id = str(child.get("id", f"S{screen_idx:03d}"))
            screen_name = str(child.get("name", f"Screen_{screen_idx}")).strip()
            texts: list[str] = []
            interactions: list[str] = []
            states: list[str] = []
            _collect_figma_node_details(child, texts, interactions, states)

            # Deduplicate while preserving order
            uniq_texts = list(dict.fromkeys(texts))[:40]
            uniq_inter = list(dict.fromkeys(interactions))[:25]
            uniq_states = list(dict.fromkeys(states))[:25]

            summary_parts = [
                f"Page: {page_name}",
                f"Screen: {screen_name} (node {node_id})",
                f"UI Components/Text: {'; '.join(uniq_texts) or 'None'}",
                f"Interactions/Navigation: {'; '.join(uniq_inter) or 'None'}",
                f"UI/Error/Empty States: {'; '.join(uniq_states) or 'None'}",
            ]
            block_text = " | ".join(summary_parts)
            blocks.append(
                AnchoredBlock(
                    anchor_id=f"{prefix}-N{_safe_node_token(node_id)}",
                    source_type=source_type,  # type: ignore[arg-type]
                    source_origin="FIGMA",
                    location_label=f"Figma '{page_name}' / '{screen_name}' ({node_id})",
                    text=block_text,
                    char_count=len(block_text),
                )
            )
    return blocks


def fetch_figma_url(
    url: str,
    *,
    token: str | None = None,
    token_env_var: str = "FIGMA_ACCESS_TOKEN",
    http_get_fn: Callable[..., Any] | None = None,
    file_tag: str | None = None,
) -> tuple[FigmaAccessReport, list[AnchoredBlock]]:
    """Check Figma URL access via official Figma REST API (never bypasses auth)."""
    file_key, node_id = parse_figma_url(url)
    if not file_key:
        return (
            FigmaAccessReport(
                url=url,
                status="INVALID_URL",
                message="URL không khớp định dạng Figma chuẩn (figma.com/file/... hoặc /design/... hoặc /proto/...).",
            ),
            [],
        )

    resolved_token = (token if token is not None else os.getenv(token_env_var, "")).strip()
    if not resolved_token:
        return (
            FigmaAccessReport(
                url=url,
                file_key=file_key,
                node_id=node_id,
                status="AUTH_REQUIRED",
                message=(
                    f"Chưa có `{token_env_var}` trong `.env` (hoặc chưa cài Figma Plugin chính thức). "
                    "Vui lòng cấp token có quyền đọc, dùng Figma Plugin, hoặc upload file export offline — "
                    "hệ thống không tự vượt qua xác thực."
                ),
            ),
            [],
        )

    getter = http_get_fn or requests.get
    endpoint = f"https://api.figma.com/v1/files/{file_key}"
    if node_id:
        endpoint = f"https://api.figma.com/v1/files/{file_key}/nodes?ids={node_id}"

    try:
        resp = getter(
            endpoint,
            headers={"X-Figma-Token": resolved_token},
            timeout=30,
        )
    except Exception as exc:
        return (
            FigmaAccessReport(
                url=url,
                file_key=file_key,
                node_id=node_id,
                status="ERROR",
                message=f"Lỗi kết nối Figma REST API: {exc}",
            ),
            [],
        )

    if resp.status_code == 401:
        return (
            FigmaAccessReport(
                url=url,
                file_key=file_key,
                node_id=node_id,
                status="AUTH_REQUIRED",
                message="Figma trả về HTTP 401 Unauthorized — Token không hợp lệ hoặc đã hết hạn.",
            ),
            [],
        )
    if resp.status_code == 403:
        return (
            FigmaAccessReport(
                url=url,
                file_key=file_key,
                node_id=node_id,
                status="ACCESS_DENIED",
                message="Figma trả về HTTP 403 Forbidden — Tài khoản/Token không có quyền xem file này.",
            ),
            [],
        )
    if resp.status_code != 200:
        return (
            FigmaAccessReport(
                url=url,
                file_key=file_key,
                node_id=node_id,
                status="ERROR",
                message=f"Figma REST API trả về HTTP {resp.status_code}.",
            ),
            [],
        )

    data = resp.json()
    blocks = extract_blocks_from_figma_json(data, source_type="figma_api", file_tag=file_tag)
    return (
        FigmaAccessReport(
            url=url,
            file_key=file_key,
            node_id=node_id,
            status="ACCESSIBLE",
            message=f"Truy cập thành công qua Figma REST API; đã trích xuất {len(blocks)} screen/frame.",
            frames_extracted=len(blocks),
        ),
        blocks,
    )


def ingest_figma_offline_file(
    file_path: str | Path,
    *,
    file_tag: str = "F01",
) -> list[AnchoredBlock]:
    """Ingest offline Figma exports (.json, .pdf, .svg, .txt, .md, .png, .jpg) without modifying them."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Figma export file not found: {path}")

    ext = path.suffix.lower()
    if ext not in FIGMA_OFFLINE_EXTENSIONS:
        raise ValueError(
            f"Unsupported Figma export type '{ext}'. Supported: {', '.join(sorted(FIGMA_OFFLINE_EXTENSIONS))}"
        )

    if ext == ".json":
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        if isinstance(data, dict) and ("document" in data or "nodes" in data):
            blocks = extract_blocks_from_figma_json(data, source_type="figma_json", file_tag=file_tag)
            if blocks:
                return blocks
        snap = ingest_document(
            path,
            anchor_prefix="FIG",
            source_origin="FIGMA",
            file_tag=file_tag,
            allowed_extensions={".json"},
        )
        return snap.blocks

    if ext in {".png", ".jpg", ".jpeg"}:
        with Image.open(path) as im:
            w, h = im.size
            fmt = im.format or ext.lstrip(".").upper()
        text = (
            f"Figma Offline Frame Image: '{path.name}' ({fmt}, {w}x{h}px). "
            "Cần đối chiếu hình ảnh trực quan hoặc bổ sung JSON/spec text nếu thiếu nhãn UI."
        )
        return [
            AnchoredBlock(
                anchor_id=f"FIG-{file_tag}-IMG-001",
                source_type="figma_image",
                source_origin="FIGMA",
                location_label=f"Figma Image '{path.name}' ({w}x{h})",
                text=text,
                char_count=len(text),
            )
        ]

    snap = ingest_document(
        path,
        anchor_prefix="FIG",
        source_origin="FIGMA",
        file_tag=file_tag,
        allowed_extensions={".pdf", ".svg", ".txt", ".md"},
    )
    return snap.blocks
