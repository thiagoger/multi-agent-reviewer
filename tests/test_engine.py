import pytest

from agent_reviewer import Finding, ReviewEngine, ReviewReport, default_reviewers


def test_engine_merges_findings_from_all_reviewers():
    engine = ReviewEngine(default_reviewers())
    src = 'password = "leakedsecret1"  # TODO: move to env\n'
    report = engine.review_text("config.py", src)
    reviewers = {f.reviewer for f in report.findings}
    assert "secrets" in reviewers and "todos" in reviewers


def test_engine_requires_at_least_one_reviewer():
    with pytest.raises(ValueError):
        ReviewEngine([])


def test_finding_rejects_unknown_severity():
    with pytest.raises(ValueError):
        Finding(reviewer="x", severity="oops", path="a", line=1, message="m")


def test_report_clean_and_counts_and_ordering():
    report = ReviewReport()
    assert report.clean
    report.findings = [
        Finding("a", "low", "f", 5, "m"),
        Finding("b", "critical", "f", 9, "m"),
        Finding("c", "medium", "f", 1, "m"),
    ]
    assert not report.clean
    assert report.by_severity() == {"low": 1, "critical": 1, "medium": 1}
    # sorted puts critical first regardless of line number
    assert report.sorted()[0].severity == "critical"


def test_review_paths_skips_unreadable(tmp_path):
    good = tmp_path / "ok.py"
    good.write_text('TOKEN = "AKIA1234567890ABCDEF"\n', encoding="utf-8")
    binary = tmp_path / "blob.bin"
    binary.write_bytes(b"\x00\x01\x02\xff\xfe")
    report = ReviewEngine(default_reviewers()).review_paths([good, binary])
    assert any(f.path.endswith("ok.py") for f in report.findings)
