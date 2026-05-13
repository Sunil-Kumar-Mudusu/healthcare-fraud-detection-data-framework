import hashlib
from pathlib import Path

import pandas as pd
import pytest

from hfddf.ingestion import ingest_claims


@pytest.fixture()
def claims_csv(tmp_path):
    path = tmp_path / "claims.csv"
    path.write_text(
        "claim_id,provider_id,member_id,procedure_code,claim_amount,service_date,submission_date\n"
        "CLM001,PRV100,MBR001,99213,250.00,2024-01-01,2024-01-05\n"
        "CLM002,PRV101,MBR002,99214,375.00,2024-01-02,2024-01-06\n"
    )
    return path


def test_returns_dataframe_and_metadata(claims_csv):
    df, meta = ingest_claims(claims_csv)
    assert isinstance(df, pd.DataFrame)
    assert isinstance(meta, dict)


def test_row_count(claims_csv):
    df, meta = ingest_claims(claims_csv)
    assert meta["row_count"] == 2
    assert len(df) == 2


def test_column_count(claims_csv):
    df, meta = ingest_claims(claims_csv)
    assert meta["column_count"] == 7
    assert len(df.columns) == 7


def test_dataset_id_is_uuid(claims_csv):
    import uuid
    _, meta = ingest_claims(claims_csv)
    parsed = uuid.UUID(meta["dataset_id"])
    assert str(parsed) == meta["dataset_id"]


def test_checksum_is_16_hex(claims_csv):
    _, meta = ingest_claims(claims_csv)
    assert len(meta["checksum"]) == 16
    int(meta["checksum"], 16)


def test_checksum_matches_file(claims_csv):
    raw = claims_csv.read_bytes()
    expected = hashlib.sha256(raw).hexdigest()[:16]
    _, meta = ingest_claims(claims_csv)
    assert meta["checksum"] == expected


def test_source_name_is_filename(claims_csv):
    _, meta = ingest_claims(claims_csv)
    assert meta["source_name"] == claims_csv.name


def test_ingestion_timestamp_present(claims_csv):
    _, meta = ingest_claims(claims_csv)
    assert meta.get("ingestion_timestamp")


def test_missing_file_raises(tmp_path):
    from hfddf.exceptions import IngestionError
    with pytest.raises(IngestionError, match="not found"):
        ingest_claims(tmp_path / "missing.csv")


def test_non_csv_raises(tmp_path):
    from hfddf.exceptions import IngestionError
    p = tmp_path / "data.txt"
    p.write_text("a,b\n1,2\n")
    with pytest.raises(IngestionError, match=".txt"):
        ingest_claims(p)


def test_empty_file_raises(tmp_path):
    from hfddf.exceptions import IngestionError
    p = tmp_path / "empty.csv"
    p.write_text("")
    with pytest.raises(IngestionError):
        ingest_claims(p)


def test_unique_dataset_ids_per_call(claims_csv):
    _, m1 = ingest_claims(claims_csv)
    _, m2 = ingest_claims(claims_csv)
    assert m1["dataset_id"] != m2["dataset_id"]
