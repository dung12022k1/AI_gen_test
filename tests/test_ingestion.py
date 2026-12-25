"""Unit tests for ORCH-01 deterministic document ingestion across TXT, DOCX, XLSX, and PDF."""

from __future__ import annotations

from pathlib import Path

import docx
import openpyxl
import pymupdf
import pytest

from core.ingestion import ingest_document


def test_ingest_txt_produces_immutable_anchors(tmp_path: Path) -> None:
    src = tmp_path / "srs.txt"
    src.write_text(
        "1. Overview\nUsers log in with email.\n\n2. Rules\nPassword min 8 chars.",
        encoding="utf-8",
    )
    snap1 = ingest_document(src)
    snap2 = ingest_document(src)

    assert snap1.version == "v0"
    assert snap1.file_hash == snap2.file_hash
    assert len(snap1.blocks) == 2
    assert snap1.blocks[0].anchor_id == "SRS-P01-B001"
    assert snap1.blocks[1].anchor_id == "SRS-P01-B002"
    assert "[SRS-P01-B001]" in snap1.to_anchored_text()


def test_ingest_docx_paragraphs_and_tables(tmp_path: Path) -> None:
    doc_path = tmp_path / "spec.docx"
    doc = docx.Document()
    doc.add_paragraph("Payment Requirement Header")
    table = doc.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Rule ID"
    table.cell(0, 1).text = "Description"
    table.cell(1, 0).text = "BR-01"
    table.cell(1, 1).text = "Max 20,000,000 VND"
    doc.save(str(doc_path))

    snap = ingest_document(doc_path)
    assert len(snap.blocks) == 3
    assert snap.blocks[0].source_type == "docx"
    assert "Payment Requirement Header" in snap.blocks[0].text
    assert "BR-01 | Max 20,000,000 VND" in snap.blocks[2].text


def test_ingest_xlsx_sheets_and_rows(tmp_path: Path) -> None:
    xlsx_path = tmp_path / "rules.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Rules"
    ws.append(["Rule ID", "Constraint"])
    ws.append(["BR-10", "Daily cap 50M VND"])
    wb.save(str(xlsx_path))

    snap = ingest_document(xlsx_path)
    assert len(snap.blocks) == 2
    assert snap.blocks[0].anchor_id == "SRS-S01-B001"
    assert snap.blocks[1].anchor_id == "SRS-S01-B002"
    assert "Rule ID: BR-10 | Constraint: Daily cap 50M VND" == snap.blocks[1].text


def test_ingest_pdf_pages_and_blocks(tmp_path: Path) -> None:
    pdf_path = tmp_path / "spec.pdf"
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "FR-01: OTP expires in 120 seconds.")
    doc.save(str(pdf_path))
    doc.close()

    snap = ingest_document(pdf_path)
    assert len(snap.blocks) >= 1
    assert snap.blocks[0].anchor_id == "SRS-P01-B01"
    assert "OTP expires in 120 seconds" in snap.blocks[0].text


def test_ingest_rejects_unsupported_extension(tmp_path: Path) -> None:
    bad = tmp_path / "image.png"
    bad.write_bytes(b"png")
    with pytest.raises(ValueError, match="Unsupported file type"):
        ingest_document(bad)
