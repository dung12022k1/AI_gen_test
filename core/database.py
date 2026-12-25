"""SQLite persistence layer for runs, immutable snapshots, WEB_BRIDGE pauses, and Change_History."""

from __future__ import annotations

import json
from pathlib import Path
import sqlite3
from typing import Any, Optional
import uuid

from pydantic import BaseModel

from core.schemas import (
    ChangeHistoryEntry,
    RunStatus,
    WebBridgeTask,
    WorkflowStep,
    utc_now_iso,
)


class DatabaseManager:
    """Thread-safe SQLite storage for stateful multi-agent execution."""

    def __init__(self, db_path: str | Path = "data/ai_qa.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS runs (
                    run_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    project_id TEXT,
                    doc_filename TEXT NOT NULL,
                    doc_id TEXT NOT NULL,
                    current_step TEXT NOT NULL,
                    status TEXT NOT NULL,
                    revision_round INTEGER NOT NULL DEFAULT 0,
                    agent_configs_json TEXT NOT NULL DEFAULT '{}',
                    pending_web_task_json TEXT,
                    error_message TEXT
                );

                CREATE TABLE IF NOT EXISTS snapshots (
                    snapshot_id TEXT PRIMARY KEY,
                    run_id TEXT NOT NULL,
                    step_num INTEGER NOT NULL,
                    artifact_type TEXT NOT NULL,
                    version TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (run_id) REFERENCES runs(run_id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_snapshots_run_type
                    ON snapshots(run_id, artifact_type, created_at);

                CREATE TABLE IF NOT EXISTS change_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    round_num INTEGER NOT NULL,
                    step_name TEXT NOT NULL,
                    entity_type TEXT NOT NULL,
                    entity_id TEXT NOT NULL,
                    action TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    ticket_id TEXT,
                    actor TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (run_id) REFERENCES runs(run_id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS llm_invocations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    agent_id TEXT NOT NULL,
                    pass_name TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    provider_or_target TEXT NOT NULL,
                    status TEXT NOT NULL,
                    prompt_text TEXT NOT NULL,
                    response_text TEXT,
                    error_text TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (run_id) REFERENCES runs(run_id) ON DELETE CASCADE
                );
                """
            )
            cols = {r["name"] for r in conn.execute("PRAGMA table_info(runs)").fetchall()}
            if "project_id" not in cols:
                conn.execute("ALTER TABLE runs ADD COLUMN project_id TEXT")

    def create_run(
        self,
        doc_filename: str,
        doc_id: str,
        agent_configs: dict[str, Any] | None = None,
        run_id: str | None = None,
        project_id: str | None = None,
    ) -> str:
        """Create a new workflow run record and return its run_id."""
        rid = run_id or f"run-{uuid.uuid4().hex[:10]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO runs (
                    run_id, created_at, updated_at, project_id, doc_filename, doc_id,
                    current_step, status, revision_round, agent_configs_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rid,
                    now,
                    now,
                    project_id,
                    doc_filename,
                    doc_id,
                    WorkflowStep.STEP_1_INGEST.value,
                    RunStatus.RUNNING.value,
                    0,
                    json.dumps(agent_configs or {}, ensure_ascii=False),
                ),
            )
        return rid

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        """Fetch a single run row as a plain dictionary."""
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM runs WHERE run_id = ?", (run_id,)).fetchone()
        if row is None:
            return None
        return self._hydrate_run_row(row)

    def list_runs(self, limit: int = 50, project_id: str | None = None) -> list[dict[str, Any]]:
        """List recent runs ordered newest first, optionally filtered by project_id."""
        with self._connect() as conn:
            if project_id:
                rows = conn.execute(
                    "SELECT * FROM runs WHERE project_id = ? ORDER BY updated_at DESC LIMIT ?",
                    (project_id, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM runs ORDER BY updated_at DESC LIMIT ?", (limit,)
                ).fetchall()
        return [self._hydrate_run_row(r) for r in rows]

    @staticmethod
    def _hydrate_run_row(row: sqlite3.Row) -> dict[str, Any]:
        data = dict(row)
        data["agent_configs"] = json.loads(data.pop("agent_configs_json") or "{}")
        raw_web = data.pop("pending_web_task_json")
        data["pending_web_task"] = WebBridgeTask.model_validate_json(raw_web) if raw_web else None
        return data

    def update_run_state(
        self,
        run_id: str,
        *,
        current_step: WorkflowStep | str | None = None,
        status: RunStatus | str | None = None,
        revision_round: int | None = None,
        pending_web_task: Optional[WebBridgeTask] | object = ...,
        agent_configs: dict[str, Any] | None = None,
        error_message: Optional[str] | object = ...,
    ) -> None:
        """Atomically update workflow execution state for pause/resume."""
        updates: list[str] = ["updated_at = ?"]
        params: list[Any] = [utc_now_iso()]

        if current_step is not None:
            updates.append("current_step = ?")
            params.append(current_step.value if isinstance(current_step, WorkflowStep) else str(current_step))
        if status is not None:
            updates.append("status = ?")
            params.append(status.value if isinstance(status, RunStatus) else str(status))
        if revision_round is not None:
            updates.append("revision_round = ?")
            params.append(int(revision_round))
        if pending_web_task is not ...:
            updates.append("pending_web_task_json = ?")
            if pending_web_task is None:
                params.append(None)
            elif isinstance(pending_web_task, WebBridgeTask):
                params.append(pending_web_task.model_dump_json())
            else:
                raise TypeError("pending_web_task must be WebBridgeTask or None")
        if agent_configs is not None:
            updates.append("agent_configs_json = ?")
            params.append(json.dumps(agent_configs, ensure_ascii=False))
        if error_message is not ...:
            updates.append("error_message = ?")
            params.append(error_message)

        params.append(run_id)
        sql = f"UPDATE runs SET {', '.join(updates)} WHERE run_id = ?"
        with self._connect() as conn:
            conn.execute(sql, params)

    def save_snapshot(
        self,
        run_id: str,
        step_num: int,
        artifact_type: str,
        version: str,
        payload: BaseModel | dict[str, Any] | list[Any],
    ) -> str:
        """Persist a versioned snapshot for any artifact in the 10-step flow."""
        snapshot_id = f"snap-{uuid.uuid4().hex[:10]}"
        if isinstance(payload, BaseModel):
            payload_json = payload.model_dump_json()
        else:
            payload_json = json.dumps(payload, ensure_ascii=False)
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO snapshots (
                    snapshot_id, run_id, step_num, artifact_type, version, payload_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (snapshot_id, run_id, step_num, artifact_type, version, payload_json, utc_now_iso()),
            )
        return snapshot_id

    def get_latest_snapshot(self, run_id: str, artifact_type: str) -> dict[str, Any] | None:
        """Retrieve the latest snapshot payload and metadata for an artifact_type."""
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT * FROM snapshots
                WHERE run_id = ? AND artifact_type = ?
                ORDER BY rowid DESC LIMIT 1
                """,
                (run_id, artifact_type),
            ).fetchone()
        if row is None:
            return None
        record = dict(row)
        record["payload"] = json.loads(record.pop("payload_json"))
        return record

    def list_snapshots(self, run_id: str) -> list[dict[str, Any]]:
        """Return ordered snapshot metadata (and decoded payload) for a run."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM snapshots WHERE run_id = ? ORDER BY rowid ASC", (run_id,)
            ).fetchall()
        out = []
        for row in rows:
            rec = dict(row)
            rec["payload"] = json.loads(rec.pop("payload_json"))
            out.append(rec)
        return out

    def add_change_history(self, entry: ChangeHistoryEntry) -> None:
        """Append an immutable entry to Change_History."""
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO change_history (
                    run_id, round_num, step_name, entity_type, entity_id,
                    action, summary, ticket_id, actor, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    entry.run_id,
                    entry.round_num,
                    entry.step_name,
                    entry.entity_type,
                    entry.entity_id,
                    entry.action,
                    entry.summary,
                    entry.ticket_id,
                    entry.actor,
                    entry.timestamp,
                ),
            )

    def list_change_history(self, run_id: str) -> list[ChangeHistoryEntry]:
        """Fetch all Change_History records for a run in chronological order."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM change_history WHERE run_id = ? ORDER BY id ASC", (run_id,)
            ).fetchall()
        return [
            ChangeHistoryEntry(
                run_id=r["run_id"],
                round_num=r["round_num"],
                step_name=r["step_name"],
                entity_type=r["entity_type"],
                entity_id=r["entity_id"],
                action=r["action"],
                summary=r["summary"],
                ticket_id=r["ticket_id"],
                actor=r["actor"],
                timestamp=r["timestamp"],
            )
            for r in rows
        ]

    def log_llm_invocation(
        self,
        *,
        run_id: str,
        agent_id: str,
        pass_name: str,
        mode: str,
        provider_or_target: str,
        status: str,
        prompt_text: str,
        response_text: str | None = None,
        error_text: str | None = None,
    ) -> None:
        """Log every LLM prompt/response attempt for auditability."""
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO llm_invocations (
                    run_id, agent_id, pass_name, mode, provider_or_target,
                    status, prompt_text, response_text, error_text, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    agent_id,
                    pass_name,
                    mode,
                    provider_or_target,
                    status,
                    prompt_text,
                    response_text,
                    error_text,
                    utc_now_iso(),
                ),
            )

    def list_llm_invocations(self, run_id: str) -> list[dict[str, Any]]:
        """List logged LLM invocations for a run."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM llm_invocations WHERE run_id = ? ORDER BY id ASC",
                (run_id,),
            ).fetchall()
        return [dict(r) for r in rows]
