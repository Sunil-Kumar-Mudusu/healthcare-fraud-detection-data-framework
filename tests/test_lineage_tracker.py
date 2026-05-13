import pytest

from hfddf.lineage_tracker import get_lineage, record_lineage


@pytest.fixture()
def lineage_file(tmp_path):
    return tmp_path / "lineage.jsonl"


def test_creates_file(lineage_file):
    record_lineage("ds-1", "ingestion", [], ["raw"], {}, lineage_path=lineage_file)
    assert lineage_file.exists()


def test_record_and_retrieve(lineage_file):
    record_lineage("ds-1", "ingestion", ["src.csv"], ["raw_claims"],
                   {"row_count": 30}, lineage_path=lineage_file)
    events = get_lineage("ds-1", lineage_file)
    assert len(events) == 1
    assert events[0]["step"] == "ingestion"


def test_lineage_fields(lineage_file):
    record_lineage("ds-1", "validation", ["raw"], ["validated"], {"score": 95},
                   lineage_path=lineage_file)
    event = get_lineage("ds-1", lineage_file)[0]
    for field in ("dataset_id", "step", "inputs", "outputs", "metadata", "timestamp"):
        assert field in event


def test_multiple_steps(lineage_file):
    steps = ["ingestion", "schema_validation", "claims_profiling",
             "fraud_rules", "anomaly_detection", "risk_scoring"]
    for step in steps:
        record_lineage("ds-1", step, [], [], {}, lineage_path=lineage_file)
    events = get_lineage("ds-1", lineage_file)
    assert len(events) == 6


def test_filtered_by_dataset_id(lineage_file):
    record_lineage("ds-A", "ingestion", [], [], {}, lineage_path=lineage_file)
    record_lineage("ds-B", "ingestion", [], [], {}, lineage_path=lineage_file)
    events = get_lineage("ds-A", lineage_file)
    assert len(events) == 1
    assert events[0]["dataset_id"] == "ds-A"


def test_metadata_stored(lineage_file):
    record_lineage("ds-1", "risk_scoring", [], [], {"score": 42.5}, lineage_path=lineage_file)
    event = get_lineage("ds-1", lineage_file)[0]
    assert event["metadata"]["score"] == 42.5


def test_no_records_returns_empty(lineage_file):
    record_lineage("ds-X", "ingestion", [], [], {}, lineage_path=lineage_file)
    assert get_lineage("ds-Y", lineage_file) == []


def test_missing_file_returns_empty(tmp_path):
    assert get_lineage("ds-1", tmp_path / "missing.jsonl") == []
