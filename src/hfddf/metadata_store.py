import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_DB_PATH = Path("hfddf_metadata.db")


def _conn(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def initialize_store(db_path: Path = DEFAULT_DB_PATH) -> None:
    with _conn(db_path) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS datasets (
                id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id          TEXT NOT NULL,
                source_name         TEXT,
                row_count           INTEGER,
                column_count        INTEGER,
                checksum            TEXT,
                ingestion_timestamp TEXT,
                raw_metadata        TEXT,
                created_at          TEXT
            );
            CREATE TABLE IF NOT EXISTS schema_results (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id TEXT NOT NULL,
                passed     INTEGER,
                score      REAL,
                raw_result TEXT,
                created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS fraud_results (
                id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id          TEXT NOT NULL,
                violations_found    INTEGER,
                flagged_claim_count INTEGER,
                raw_result          TEXT,
                created_at          TEXT
            );
            CREATE TABLE IF NOT EXISTS anomaly_results (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id    TEXT NOT NULL,
                method        TEXT,
                anomaly_count INTEGER,
                raw_result    TEXT,
                created_at    TEXT
            );
            CREATE TABLE IF NOT EXISTS risk_scores (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id TEXT NOT NULL,
                risk_score REAL,
                risk_level TEXT,
                raw_result TEXT,
                created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS pipeline_runs (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id        TEXT NOT NULL,
                dataset_id    TEXT,
                pipeline_name TEXT,
                status        TEXT,
                raw_summary   TEXT,
                created_at    TEXT
            );
        """)


def store_dataset(metadata: dict, db_path: Path = DEFAULT_DB_PATH) -> None:
    with _conn(db_path) as conn:
        conn.execute(
            """INSERT INTO datasets
               (dataset_id, source_name, row_count, column_count, checksum,
                ingestion_timestamp, raw_metadata, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                metadata["dataset_id"], metadata["source_name"],
                metadata["row_count"], metadata["column_count"],
                metadata["checksum"], metadata["ingestion_timestamp"],
                json.dumps(metadata), _now(),
            ),
        )


def store_schema_result(dataset_id: str, result: dict, db_path: Path = DEFAULT_DB_PATH) -> None:
    with _conn(db_path) as conn:
        conn.execute(
            """INSERT INTO schema_results (dataset_id, passed, score, raw_result, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (dataset_id, int(result["passed"]), result["score"], json.dumps(result), _now()),
        )


def store_fraud_result(dataset_id: str, result: dict, db_path: Path = DEFAULT_DB_PATH) -> None:
    with _conn(db_path) as conn:
        conn.execute(
            """INSERT INTO fraud_results
               (dataset_id, violations_found, flagged_claim_count, raw_result, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (
                dataset_id, result["violations_found"],
                result["flagged_claim_count"], json.dumps(result), _now(),
            ),
        )


def store_anomaly_result(dataset_id: str, result: dict, db_path: Path = DEFAULT_DB_PATH) -> None:
    with _conn(db_path) as conn:
        conn.execute(
            """INSERT INTO anomaly_results
               (dataset_id, method, anomaly_count, raw_result, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (dataset_id, result["method"], result["anomaly_count"], json.dumps(result), _now()),
        )


def store_risk_score(dataset_id: str, result: dict, db_path: Path = DEFAULT_DB_PATH) -> None:
    with _conn(db_path) as conn:
        conn.execute(
            """INSERT INTO risk_scores
               (dataset_id, risk_score, risk_level, raw_result, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (dataset_id, result["risk_score"], result["risk_level"], json.dumps(result), _now()),
        )


def store_pipeline_run(run_id: str, summary: dict, db_path: Path = DEFAULT_DB_PATH) -> None:
    with _conn(db_path) as conn:
        conn.execute(
            """INSERT INTO pipeline_runs
               (run_id, dataset_id, pipeline_name, status, raw_summary, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                run_id, summary.get("dataset_id"), summary.get("pipeline_name"),
                summary.get("status"), json.dumps(summary), _now(),
            ),
        )


def query_runs(db_path: Path = DEFAULT_DB_PATH) -> list[dict]:
    with _conn(db_path) as conn:
        rows = conn.execute(
            """SELECT run_id, dataset_id, pipeline_name, status, created_at
               FROM pipeline_runs ORDER BY created_at DESC"""
        ).fetchall()
    return [dict(r) for r in rows]


def query_datasets(db_path: Path = DEFAULT_DB_PATH) -> list[dict]:
    with _conn(db_path) as conn:
        rows = conn.execute(
            """SELECT dataset_id, source_name, row_count, column_count, ingestion_timestamp
               FROM datasets ORDER BY created_at DESC"""
        ).fetchall()
    return [dict(r) for r in rows]
