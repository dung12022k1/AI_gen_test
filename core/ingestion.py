"""ORCH-01: Deterministic Multi-Format Document Ingestion & Immutable Anchor Indexer."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
from typing import Any, Iterable, Literal
import uuid
import xml.etree.ElementTree as ET

import docx
import openpyxl
import pymupdf
import yaml

from core.schemas import AnchoredBlock, DocumentSnapshot


SRS_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".txt", ".md"}
SYSTEM_DESIGN_EXTENSIONS = SRS_EXTENSIONS | {".json", ".yaml", ".yml", ".sql", ".dbml", ".mmd", ".drawio", ".svg"}
SUPPORTED_EXTENSIONS = SRS_EXTENSIONS  # Backward-compatible alias for single-SRS upload


def _clean_text(text: str) -> str:
    """Normalize line-internal whitespace while preserving meaningful tokens."""
    collapsed = re.sub(r"[ \t]+", " ", text.replace("\xa0", " "))
    lines = [line.strip() for line in collapsed.splitlines() if line.strip()]
    return "\n".join(lines).strip()


def _format_anchor(prefix: str, file_tag: str | None, suffix: str) -> str:
    if file_tag:
        return f"{prefix}-{file_tag}-{suffix}"
    return f"{prefix}-{suffix}"


def _extract_pdf_blocks(
    raw_bytes: bytes,
    *,
    anchor_prefix: str = "SRS",
    source_origin: Literal["SRS", "SYSTEM_DESIGN", "FIGMA", "USER_CLARIFICATION"] = "SRS",
    file_tag: str | None = None,
) -> list[AnchoredBlock]:
    """Extract ordered text blocks per page from PDF via PyMuPDF."""
    blocks: list[AnchoredBlock] = []
    with pymupdf.open(stream=raw_bytes, filetype="pdf") as doc:
        for page_idx, page in enumerate(doc, start=1):
            raw_blocks = page.get_text("blocks")
            raw_blocks.sort(key=lambda b: (round(b[1], 1), round(b[0], 1)))
            block_num = 0
            for blk in raw_blocks:
                text = _clean_text(str(blk[4]))
                if not text:
                    continue
                block_num += 1
                blocks.append(
                    AnchoredBlock(
                        anchor_id=_format_anchor(anchor_prefix, file_tag, f"P{page_idx:02d}-B{block_num:02d}"),
                        source_type="pdf",
                        source_origin=source_origin,
                        location_label=f"Page {page_idx}, Block {block_num}",
                        text=text,
                        char_count=len(text),
                    )
                )
    return blocks


def _iter_docx_items_in_order(document: docx.document.Document) -> Iterable[tuple[str, str]]:
    """Yield ('paragraph'|'table_row', text) in exact document body order."""
    from docx.oxml.table import CT_Tbl
    from docx.oxml.text.paragraph import CT_P
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    for child in document.element.body.iterchildren():
        if isinstance(child, CT_P):
            para = Paragraph(child, document)
            text = _clean_text(para.text)
            if text:
                yield ("paragraph", text)
        elif isinstance(child, CT_Tbl):
            table = Table(child, document)
            for r_idx, row in enumerate(table.rows, start=1):
                cells = [_clean_text(cell.text).replace("\n", " / ") for cell in row.cells]
                if any(cells):
                    yield (f"table_row_{r_idx}", " | ".join(cells))


def _extract_docx_blocks(
    file_path: Path,
    *,
    anchor_prefix: str = "SRS",
    source_origin: Literal["SRS", "SYSTEM_DESIGN", "FIGMA", "USER_CLARIFICATION"] = "SRS",
    file_tag: str | None = None,
) -> list[AnchoredBlock]:
    """Extract ordered paragraphs and table rows from DOCX."""
    doc = docx.Document(str(file_path))
    blocks: list[AnchoredBlock] = []
    idx = 0
    for kind, text in _iter_docx_items_in_order(doc):
        idx += 1
        blocks.append(
            AnchoredBlock(
                anchor_id=_format_anchor(anchor_prefix, file_tag, f"P01-B{idx:03d}"),
                source_type="docx",
                source_origin=source_origin,
                location_label=f"DOCX {kind} #{idx}",
                text=text,
                char_count=len(text),
            )
        )
    return blocks


def _extract_xlsx_blocks(
    file_path: Path,
    *,
    anchor_prefix: str = "SRS",
    source_origin: Literal["SRS", "SYSTEM_DESIGN", "FIGMA", "USER_CLARIFICATION"] = "SRS",
    file_tag: str | None = None,
) -> list[AnchoredBlock]:
    """Extract non-empty rows per sheet from XLSX with header context when available."""
    wb = openpyxl.load_workbook(str(file_path), data_only=True, read_only=True)
    blocks: list[AnchoredBlock] = []
    try:
        for s_idx, sheet_name in enumerate(wb.sheetnames, start=1):
            ws = wb[sheet_name]
            headers: list[str] = []
            for r_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
                values = [
                    _clean_text(str(cell)) if cell is not None else ""
                    for cell in row
                ]
                if not any(values):
                    continue
                if not headers:
                    headers = values
                if r_idx == 1 and headers == values:
                    row_text = " | ".join(v for v in values if v)
                else:
                    pairs = []
                    for c_idx, val in enumerate(values):
                        if not val:
                            continue
                        col_name = headers[c_idx] if c_idx < len(headers) and headers[c_idx] else f"Col{c_idx + 1}"
                        pairs.append(f"{col_name}: {val}")
                    row_text = " | ".join(pairs)
                if not row_text:
                    continue
                blocks.append(
                    AnchoredBlock(
                        anchor_id=_format_anchor(anchor_prefix, file_tag, f"S{s_idx:02d}-B{r_idx:03d}"),
                        source_type="xlsx",
                        source_origin=source_origin,
                        location_label=f"Sheet '{sheet_name}', Row {r_idx}",
                        text=row_text,
                        char_count=len(row_text),
                    )
                )
    finally:
        wb.close()
    return blocks


def _extract_txt_blocks(
    raw_bytes: bytes,
    *,
    anchor_prefix: str = "SRS",
    source_origin: Literal["SRS", "SYSTEM_DESIGN", "FIGMA", "USER_CLARIFICATION"] = "SRS",
    file_tag: str | None = None,
) -> list[AnchoredBlock]:
    """Split plain text or Markdown into logical paragraph blocks."""
    decoded = raw_bytes.decode("utf-8", errors="replace")
    raw_chunks = [c for c in re.split(r"\r?\n\s*\r?\n", decoded) if c.strip()]
    if len(raw_chunks) == 1 and "\n" in raw_chunks[0]:
        raw_chunks = [line for line in raw_chunks[0].splitlines() if line.strip()]

    blocks: list[AnchoredBlock] = []
    idx = 0
    for chunk in raw_chunks:
        text = _clean_text(chunk)
        if not text:
            continue
        idx += 1
        blocks.append(
            AnchoredBlock(
                anchor_id=_format_anchor(anchor_prefix, file_tag, f"P01-B{idx:03d}"),
                source_type="txt",
                source_origin=source_origin,
                location_label=f"Section Block {idx}",
                text=text,
                char_count=len(text),
            )
        )
    return blocks


def _extract_openapi_or_structured_blocks(
    raw_bytes: bytes,
    ext: str,
    *,
    anchor_prefix: str = "SYS",
    source_origin: Literal["SRS", "SYSTEM_DESIGN", "FIGMA", "USER_CLARIFICATION"] = "SYSTEM_DESIGN",
    file_tag: str | None = None,
) -> list[AnchoredBlock]:
    """Deterministically extract OpenAPI/Swagger endpoints or structured JSON/YAML specs."""
    decoded = raw_bytes.decode("utf-8", errors="replace")
    data: Any = json.loads(decoded) if ext == ".json" else yaml.safe_load(decoded)

    blocks: list[AnchoredBlock] = []
    idx = 0
    if isinstance(data, dict) and ("openapi" in data or "swagger" in data) and isinstance(data.get("paths"), dict):
        info = data.get("info", {})
        if info:
            idx += 1
            info_text = f"API Info: {info.get('title', '')} v{info.get('version', '')} — {info.get('description', '')}".strip()
            blocks.append(
                AnchoredBlock(
                    anchor_id=_format_anchor(anchor_prefix, file_tag, f"API-{idx:03d}"),
                    source_type="openapi",
                    source_origin=source_origin,
                    location_label="OpenAPI Info",
                    text=info_text,
                    char_count=len(info_text),
                )
            )
        http_methods = {"get", "post", "put", "patch", "delete", "options", "head"}
        for api_path, path_item in data["paths"].items():
            if not isinstance(path_item, dict):
                continue
            for method, op in path_item.items():
                if method.lower() not in http_methods or not isinstance(op, dict):
                    continue
                idx += 1
                params = [
                    f"{p.get('name')}({p.get('in')}, req={p.get('required', False)})"
                    for p in op.get("parameters", [])
                    if isinstance(p, dict)
                ]
                req_body = op.get("requestBody", {})
                req_summary = json.dumps(req_body, ensure_ascii=False) if req_body else "None"
                resps = op.get("responses", {})
                resp_summary = ", ".join(
                    f"{code}: {r.get('description', '') if isinstance(r, dict) else r}"
                    for code, r in resps.items()
                )
                text = (
                    f"{method.upper()} {api_path} | Summary: {op.get('summary', '')} | "
                    f"Params: {', '.join(params) or 'None'} | RequestBody: {req_summary[:600]} | "
                    f"Responses: {resp_summary}"
                )
                blocks.append(
                    AnchoredBlock(
                        anchor_id=_format_anchor(anchor_prefix, file_tag, f"API-{idx:03d}"),
                        source_type="openapi",
                        source_origin=source_origin,
                        location_label=f"OpenAPI {method.upper()} {api_path}",
                        text=text,
                        char_count=len(text),
                    )
                )
        if blocks:
            return blocks

    # Generic JSON/YAML object: group by top-level keys
    if isinstance(data, dict):
        for key, val in data.items():
            idx += 1
            text = f"{key}: {json.dumps(val, ensure_ascii=False)}"
            blocks.append(
                AnchoredBlock(
                    anchor_id=_format_anchor(anchor_prefix, file_tag, f"API-{idx:03d}"),
                    source_type="openapi",
                    source_origin=source_origin,
                    location_label=f"Structured key '{key}'",
                    text=text,
                    char_count=len(text),
                )
            )
    else:
        idx += 1
        text = json.dumps(data, ensure_ascii=False)
        blocks.append(
            AnchoredBlock(
                anchor_id=_format_anchor(anchor_prefix, file_tag, f"API-{idx:03d}"),
                source_type="openapi",
                source_origin=source_origin,
                location_label="Structured JSON/YAML root",
                text=text,
                char_count=len(text),
            )
        )
    return blocks


def _extract_sql_or_dbml_blocks(
    raw_bytes: bytes,
    *,
    anchor_prefix: str = "SYS",
    source_origin: Literal["SRS", "SYSTEM_DESIGN", "FIGMA", "USER_CLARIFICATION"] = "SYSTEM_DESIGN",
    file_tag: str | None = None,
) -> list[AnchoredBlock]:
    """Extract CREATE TABLE (SQL) or Table {} (DBML) blocks cleanly."""
    decoded = raw_bytes.decode("utf-8", errors="replace")
    sql_tables = re.findall(r"CREATE\s+TABLE\b[^;]+;", decoded, flags=re.IGNORECASE | re.DOTALL)
    dbml_tables = re.findall(r"Table\s+[\w.\"`]+\s*\{[^}]+\}", decoded, flags=re.IGNORECASE | re.DOTALL)
    chunks = sql_tables or dbml_tables
    if not chunks:
        return _extract_txt_blocks(
            raw_bytes,
            anchor_prefix=anchor_prefix,
            source_origin=source_origin,
            file_tag=file_tag,
        )

    blocks: list[AnchoredBlock] = []
    for idx, stmt in enumerate(chunks, start=1):
        text = _clean_text(stmt)
        if not text:
            continue
        blocks.append(
            AnchoredBlock(
                anchor_id=_format_anchor(anchor_prefix, file_tag, f"DB-{idx:03d}"),
                source_type="sql",
                source_origin=source_origin,
                location_label=f"DB Schema Table #{idx}",
                text=text,
                char_count=len(text),
            )
        )
    return blocks


def _extract_diagram_blocks(
    raw_bytes: bytes,
    ext: str,
    *,
    anchor_prefix: str = "SYS",
    source_origin: Literal["SRS", "SYSTEM_DESIGN", "FIGMA", "USER_CLARIFICATION"] = "SYSTEM_DESIGN",
    file_tag: str | None = None,
) -> list[AnchoredBlock]:
    """Extract labels from Draw.io / SVG XML or Mermaid diagram text."""
    decoded = raw_bytes.decode("utf-8", errors="replace")
    if ext in {".drawio", ".svg"}:
        try:
            root = ET.fromstring(decoded)
            labels: list[str] = []
            for elem in root.iter():
                val = elem.attrib.get("value") or elem.attrib.get("label")
                if val:
                    clean = re.sub(r"<[^>]+>", " ", val)
                    clean = _clean_text(clean)
                    if clean and clean not in labels:
                        labels.append(clean)
                if elem.tag.endswith("text") and elem.text:
                    clean = _clean_text(elem.text)
                    if clean and clean not in labels:
                        labels.append(clean)
            if labels:
                return [
                    AnchoredBlock(
                        anchor_id=_format_anchor(anchor_prefix, file_tag, f"DIAG-{idx:03d}"),
                        source_type="diagram",
                        source_origin=source_origin,
                        location_label=f"Diagram Node #{idx}",
                        text=lbl,
                        char_count=len(lbl),
                    )
                    for idx, lbl in enumerate(labels, start=1)
                ]
        except ET.ParseError:
            pass
    return _extract_txt_blocks(
        raw_bytes,
        anchor_prefix=anchor_prefix,
        source_origin=source_origin,
        file_tag=file_tag,
    )


def ingest_document(
    file_path: str | Path,
    doc_id: str | None = None,
    *,
    anchor_prefix: str = "SRS",
    source_origin: Literal["SRS", "SYSTEM_DESIGN", "FIGMA", "USER_CLARIFICATION"] = "SRS",
    file_tag: str | None = None,
    allowed_extensions: set[str] | None = None,
) -> DocumentSnapshot:
    """Ingest SRS or System Design document into an immutable v0 DocumentSnapshot."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Requirement document not found: {path}")

    ext = path.suffix.lower()
    valid_exts = allowed_extensions or (SRS_EXTENSIONS if anchor_prefix == "SRS" else SYSTEM_DESIGN_EXTENSIONS)
    if ext not in valid_exts:
        raise ValueError(
            f"Unsupported file type '{ext}'. Supported: {', '.join(sorted(valid_exts))}"
        )

    raw_bytes = path.read_bytes()
    file_hash = hashlib.sha256(raw_bytes).hexdigest()

    if ext == ".pdf":
        blocks = _extract_pdf_blocks(
            raw_bytes,
            anchor_prefix=anchor_prefix,
            source_origin=source_origin,
            file_tag=file_tag,
        )
    elif ext == ".docx":
        blocks = _extract_docx_blocks(
            path,
            anchor_prefix=anchor_prefix,
            source_origin=source_origin,
            file_tag=file_tag,
        )
    elif ext == ".xlsx":
        blocks = _extract_xlsx_blocks(
            path,
            anchor_prefix=anchor_prefix,
            source_origin=source_origin,
            file_tag=file_tag,
        )
    elif ext in {".json", ".yaml", ".yml"}:
        blocks = _extract_openapi_or_structured_blocks(
            raw_bytes,
            ext,
            anchor_prefix=anchor_prefix,
            source_origin=source_origin,
            file_tag=file_tag,
        )
    elif ext in {".sql", ".dbml"}:
        blocks = _extract_sql_or_dbml_blocks(
            raw_bytes,
            anchor_prefix=anchor_prefix,
            source_origin=source_origin,
            file_tag=file_tag,
        )
    elif ext in {".mmd", ".drawio", ".svg"}:
        blocks = _extract_diagram_blocks(
            raw_bytes,
            ext,
            anchor_prefix=anchor_prefix,
            source_origin=source_origin,
            file_tag=file_tag,
        )
    else:
        blocks = _extract_txt_blocks(
            raw_bytes,
            anchor_prefix=anchor_prefix,
            source_origin=source_origin,
            file_tag=file_tag,
        )

    if not blocks:
        raise ValueError(f"No readable text blocks found in '{path.name}'.")

    return DocumentSnapshot(
        doc_id=doc_id or f"doc-{uuid.uuid4().hex[:10]}",
        filename=path.name,
        file_hash=file_hash,
        version="v0",
        blocks=blocks,
    )


def ingest_uploaded_bytes(
    filename: str,
    data: bytes,
    temp_dir: str | Path,
    **kwargs: Any,
) -> DocumentSnapshot:
    """Persist uploaded bytes safely to temp_dir and run ORCH-01 ingestion."""
    target_dir = Path(temp_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(filename).name
    target_path = target_dir / safe_name
    target_path.write_bytes(data)
    return ingest_document(target_path, **kwargs)
