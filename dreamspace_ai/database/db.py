"""
database/db.py
---------------
Lightweight SQLite storage for saved DreamSpace AI projects.
Everything the app needs to reload a past project lives in one row:
the original form inputs, the prompts that were generated, paths to
the saved images, and the AI design report — all JSON-encoded.
"""

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "dreamspace.db")


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                form_data TEXT,
                blueprint_prompt TEXT,
                interior_prompts TEXT,
                negative_prompt TEXT,
                blueprint_image_path TEXT,
                interior_image_paths TEXT,
                design_report TEXT
            )
            """
        )


def save_project(project_id: str, name: str, data: dict):
    now = datetime.now().isoformat(timespec="seconds")
    with get_conn() as conn:
        existing = conn.execute(
            "SELECT id FROM projects WHERE id = ?", (project_id,)
        ).fetchone()

        # Fields common to both INSERT and UPDATE, excluding id/name/timestamps.
        data_fields = (
            json.dumps(data.get("form_data", {})),
            data.get("blueprint_prompt", ""),
            json.dumps(data.get("interior_prompts", {})),
            data.get("negative_prompt", ""),
            data.get("blueprint_image_path", ""),
            json.dumps(data.get("interior_image_paths", {})),
            json.dumps(data.get("design_report", {})),
        )

        if existing:
            conn.execute(
                """
                UPDATE projects SET
                    name=?, updated_at=?, form_data=?, blueprint_prompt=?,
                    interior_prompts=?, negative_prompt=?, blueprint_image_path=?,
                    interior_image_paths=?, design_report=?
                WHERE id=?
                """,
                (name, now) + data_fields + (project_id,),
            )
        else:
            conn.execute(
                """
                INSERT INTO projects (
                    id, name, created_at, updated_at, form_data, blueprint_prompt,
                    interior_prompts, negative_prompt, blueprint_image_path,
                    interior_image_paths, design_report
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (project_id, name, now, now) + data_fields,
            )


def list_projects() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, name, created_at, updated_at FROM projects ORDER BY updated_at DESC"
        ).fetchall()
        return [dict(r) for r in rows]


def get_project(project_id: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM projects WHERE id = ?", (project_id,)
        ).fetchone()
        if not row:
            return None
        d = dict(row)
        d["form_data"] = json.loads(d.get("form_data") or "{}")
        d["interior_prompts"] = json.loads(d.get("interior_prompts") or "{}")
        d["interior_image_paths"] = json.loads(d.get("interior_image_paths") or "{}")
        d["design_report"] = json.loads(d.get("design_report") or "{}")
        return d


def rename_project(project_id: str, new_name: str):
    with get_conn() as conn:
        conn.execute(
            "UPDATE projects SET name = ?, updated_at = ? WHERE id = ?",
            (new_name, datetime.now().isoformat(timespec="seconds"), project_id),
        )


def delete_project(project_id: str):
    with get_conn() as conn:
        conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
