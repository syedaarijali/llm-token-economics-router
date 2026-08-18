import json
import sqlite3
from pathlib import Path
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS requests (
 id TEXT PRIMARY KEY, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, prompt_hash TEXT NOT NULL,
 model_used TEXT NOT NULL, strategy TEXT NOT NULL, optimization TEXT NOT NULL, category TEXT NOT NULL,
 difficulty TEXT NOT NULL, input_tokens INTEGER NOT NULL, output_tokens INTEGER NOT NULL,
 estimated_cost REAL NOT NULL, measured_latency_seconds REAL NOT NULL, quality_score REAL,
 routing_success INTEGER NOT NULL, fallback_used INTEGER NOT NULL, metrics_kind TEXT NOT NULL,
 decision_json TEXT NOT NULL
);"""

class Repository:
    def __init__(self, path: Path | str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as conn: conn.executescript(SCHEMA)

    def connect(self):
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    def save(self, row: dict[str, Any]) -> None:
        columns = ",".join(row)
        placeholders = ",".join("?" for _ in row)
        values = [json.dumps(v) if k == "decision_json" else v for k, v in row.items()]
        with self.connect() as conn:
            conn.execute(f"INSERT INTO requests ({columns}) VALUES ({placeholders})", values)

    def rows(self) -> list[dict]:
        with self.connect() as conn:
            return [dict(r) for r in conn.execute("SELECT * FROM requests ORDER BY created_at DESC")]

    def clear(self) -> None:
        with self.connect() as conn: conn.execute("DELETE FROM requests")
