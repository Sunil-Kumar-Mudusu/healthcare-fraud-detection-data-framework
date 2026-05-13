import pytest

from hfddf.metadata_store import (
    initialize_store,
    query_datasets,
    query_runs,
    store_anomaly_result,
    store_dataset,
    store_fraud_result,
    store_pipeline_run,
    store_risk_score,
    store_schema_result,
)


@pytest.fixture()
def db(tmp_path):
    path = tmp_path / "test.db"
    initialize_store(path)
    return path


def _meta(dataset_id="ds-001"):
    return {
        "dataset_id": dataset_id,
        "source_name": "claims.csv",
        "row_count": 30,
        "column_count": 10,
        "checksum": "abcd1234abcd1234",
        "ingestion_timestamp": "2026-01-01T00:00:00+00:00",
    }


def test_initialize_creates_file(tmp_path):
    path = tmp_path / "new.db"
    assert not path.exists()
    initialize_store(path)
    assert path.exists()


def test_store_and_query_dataset(db):
    store_dataset(_meta(), db)
    datasets = query_datasets(db)
    assert len(datasets) == 1
    assert datasets[0]["dataset_id"] == "ds-001"
    assert datasets[0]["row_count"] == 30


def test_store_schema_result(db):
    result = {"passed": True, "score": 95.0, "total_checks": 4, "passed_checks": 4,
              "missing_columns": [], "checks": []}
    store_schema_result("ds-001", result, db)


def test_store_fraud_result(db):
    result = {"violations_found": 2, "flagged_claim_count": 5,
              "total_rules_evaluated": 5, "violations": []}
    store_fraud_result("ds-001", result, db)


def test_store_anomaly_result(db):
    result = {"method": "iqr", "anomaly_count": 3, "anomaly_indices": [],
              "anomaly_values": [], "summary": {}}
    store_anomaly_result("ds-001", result, db)


def test_store_risk_score(db):
    result = {"risk_score": 46.5, "risk_level": "MEDIUM",
              "components": {}, "passed": False}
    store_risk_score("ds-001", result, db)


def test_store_and_query_pipeline_run(db):
    summary = {
        "dataset_id": "ds-001",
        "pipeline_name": "test_pipeline",
        "status": "success",
    }
    store_pipeline_run("run-001", summary, db)
    runs = query_runs(db)
    assert len(runs) == 1
    assert runs[0]["run_id"] == "run-001"
    assert runs[0]["pipeline_name"] == "test_pipeline"


def test_query_runs_empty(db):
    assert query_runs(db) == []


def test_query_datasets_empty(db):
    assert query_datasets(db) == []


def test_multiple_runs(db):
    for i in range(3):
        store_pipeline_run(
            f"run-{i}",
            {"dataset_id": f"ds-{i}", "pipeline_name": "p", "status": "success"},
            db,
        )
    assert len(query_runs(db)) == 3
