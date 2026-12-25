"""Unit tests for ORCH-02 rapidfuzz deterministic Evidence Verifier."""

from __future__ import annotations

from core.schemas import (
    AnchoredBlock,
    DocumentSnapshot,
    EvidenceCitation,
    RequirementAnalysisOutput,
    RequirementItem,
)
from core.verifier import EvidenceVerifier


def _sample_snapshot() -> DocumentSnapshot:
    return DocumentSnapshot(
        doc_id="doc-1",
        filename="srs.txt",
        file_hash="abc123",
        blocks=[
            AnchoredBlock(
                anchor_id="SRS-P01-B01",
                source_type="txt",
                location_label="Block 1",
                text="Minimum transfer amount per transaction is 10,000 VND and maximum is 20,000,000 VND.",
                char_count=85,
            ),
            AnchoredBlock(
                anchor_id="SRS-P01-B02",
                source_type="txt",
                location_label="Block 2",
                text="OTP expires after 120 seconds and locks after 3 consecutive failed attempts.",
                char_count=76,
            ),
        ],
    )


def test_verifier_exact_and_near_match_pass() -> None:
    snap = _sample_snapshot()
    verifier = EvidenceVerifier(threshold=80.0)
    bmap = snap.block_map()

    exact = verifier.verify_citation(
        EvidenceCitation(anchor_id="[SRS-P01-B01]", quoted_text="Minimum transfer amount per transaction is 10,000 VND"),
        bmap,
        "req[0]",
    )
    assert exact.status == "VERIFIED"
    assert exact.match_score == 100.0

    # Minor punctuation/spacing variation still >= 80%
    near = verifier.verify_citation(
        EvidenceCitation(anchor_id="SRS-P01-B02", quoted_text="OTP expires after 120 seconds & locks after 3 consecutive failed attempts"),
        bmap,
        "req[1]",
    )
    assert near.status == "VERIFIED"
    assert near.match_score >= 80.0


def test_verifier_flags_fabricated_quote_and_missing_anchor() -> None:
    snap = _sample_snapshot()
    verifier = EvidenceVerifier(threshold=80.0)
    bmap = snap.block_map()

    hallucinated = verifier.verify_citation(
        EvidenceCitation(anchor_id="SRS-P01-B01", quoted_text="VIP users get instant 500,000 VND cashback every Friday."),
        bmap,
        "req[bad]",
    )
    assert hallucinated.status == "UNVERIFIED_CLAIM"
    assert hallucinated.match_score < 80.0

    missing_anchor = verifier.verify_citation(
        EvidenceCitation(anchor_id="SRS-P99-B99", quoted_text="Minimum transfer amount"),
        bmap,
        "req[missing]",
    )
    assert missing_anchor.status == "UNVERIFIED_CLAIM"
    assert missing_anchor.match_score == 0.0


def test_verifier_guards_against_short_token_and_long_stuffing() -> None:
    snap = _sample_snapshot()
    verifier = EvidenceVerifier(threshold=80.0)
    bmap = snap.block_map()

    # 3-char quote not present literally as substring shouldn't pass
    short_bad = verifier.verify_citation(
        EvidenceCitation(anchor_id="SRS-P01-B01", quoted_text="xyz"),
        bmap,
        "short",
    )
    assert short_bad.status == "UNVERIFIED_CLAIM"

    # Quote much longer than block with invented rules appended
    stuffed = verifier.verify_citation(
        EvidenceCitation(
            anchor_id="SRS-P01-B02",
            quoted_text=(
                "OTP expires after 120 seconds and locks after 3 consecutive failed attempts "
                "PLUS completely invented rule about biometric override and admin bypass for 99 hours and extra fee."
            ),
        ),
        bmap,
        "stuffed",
    )
    assert stuffed.status == "UNVERIFIED_CLAIM"


def test_verifier_summarizes_requirement_analysis() -> None:
    snap = _sample_snapshot()
    verifier = EvidenceVerifier(threshold=80.0)
    analysis = RequirementAnalysisOutput(
        summary="Transfer & OTP specification summary.",
        requirements=[
            RequirementItem(
                requirement_id="REQ-001",
                title="Amount Limits",
                description="Transfer amount must be between 10,000 and 20,000,000 VND.",
                category="BusinessRule",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B01", quoted_text="Minimum transfer amount per transaction is 10,000 VND")],
            ),
            RequirementItem(
                requirement_id="REQ-002",
                title="Invented Rule",
                description="Fake rule.",
                category="BusinessRule",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B02", quoted_text="This sentence does not exist anywhere in the SRS.")],
            ),
        ],
    )
    summary = verifier.verify_requirement_analysis(snap, analysis)
    assert summary.total_citations == 2
    assert summary.verified_count == 1
    assert summary.unverified_count == 1
