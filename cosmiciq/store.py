"""Server-side archive of traveler charts.

The browser is the memory that recognizes a returning traveler. This archive
lets a star key restore the same chart on another browser when the disk lasts,
which it does on your own computer and on a host with a persistent folder.
"""

from __future__ import annotations

import os
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cosmiciq.profile import dumps_profile, normalize, profile_from_storage


def default_db_path() -> Path:
    override = os.environ.get("DATA_DIR", "").strip()
    if override:
        return Path(override).expanduser() / "cosmiciq.db"
    return Path(__file__).resolve().parents[1] / "data" / "cosmiciq.db"


class StarStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or default_db_path()
        self.available = True
        self._lock = threading.Lock()
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self._connect() as connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS profiles (
                        id TEXT PRIMARY KEY,
                        star_key TEXT NOT NULL UNIQUE,
                        name TEXT NOT NULL,
                        payload TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                    """
                )
        except Exception:
            self.available = False

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=5)
        connection.row_factory = sqlite3.Row
        return connection

    def upsert(self, profile: dict[str, Any]) -> bool:
        if not self.available:
            return False
        try:
            cleaned = normalize(profile)
            payload = dumps_profile(cleaned)
            updated = datetime.now(timezone.utc).isoformat()
            with self._lock, self._connect() as connection:
                connection.execute(
                    """
                    INSERT INTO profiles (id, star_key, name, payload, updated_at)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        star_key = excluded.star_key,
                        name = excluded.name,
                        payload = excluded.payload,
                        updated_at = excluded.updated_at
                    """,
                    (cleaned["id"], cleaned["star_key"], cleaned["name"], payload, updated),
                )
            return True
        except Exception:
            self.available = False
            return False

    def get_by_star_key(self, star_key: str) -> dict[str, Any] | None:
        if not self.available:
            return None
        try:
            with self._lock, self._connect() as connection:
                row = connection.execute(
                    "SELECT payload FROM profiles WHERE star_key = ?",
                    (star_key,),
                ).fetchone()
            if row is None:
                return None
            profile, _warning = profile_from_storage(row["payload"])
            return profile
        except Exception:
            self.available = False
            return None

    def delete(self, profile_id: str) -> bool:
        if not self.available:
            return False
        try:
            with self._lock, self._connect() as connection:
                connection.execute("DELETE FROM profiles WHERE id = ?", (profile_id,))
            return True
        except Exception:
            self.available = False
            return False
