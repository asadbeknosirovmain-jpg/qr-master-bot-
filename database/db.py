"""Async SQLite database layer for QR Master bot."""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

import aiosqlite


@dataclass(frozen=True)
class UserSettings:
    """Stored user preferences."""

    user_id: int
    language: str = "en"
    fill_color: str = "#000000"
    back_color: str = "#FFFFFF"


@dataclass(frozen=True)
class QRRecord:
    """A single generated or scanned QR code entry in user history."""

    id: int
    user_id: int
    qr_type: str
    content: str
    display_label: str
    fill_color: str
    back_color: str
    created_at: str


class Database:
    """Manages SQLite persistence for user settings and QR code history."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    async def init(self) -> None:
        """Create database tables and indexes if they do not exist."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("PRAGMA foreign_keys = ON;")
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    full_name TEXT,
                    language TEXT NOT NULL DEFAULT 'en',
                    fill_color TEXT NOT NULL DEFAULT '#000000',
                    back_color TEXT NOT NULL DEFAULT '#FFFFFF',
                    created_at TEXT NOT NULL DEFAULT (datetime('now')),
                    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
                );
                """
            )
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS qr_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    qr_type TEXT NOT NULL,
                    content TEXT NOT NULL,
                    display_label TEXT NOT NULL,
                    fill_color TEXT NOT NULL DEFAULT '#000000',
                    back_color TEXT NOT NULL DEFAULT '#FFFFFF',
                    created_at TEXT NOT NULL DEFAULT (datetime('now')),
                    FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
                );
                """
            )
            await db.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_qr_history_user_id
                ON qr_history (user_id, id DESC);
                """
            )
            await db.commit()

    async def ensure_user(
        self,
        user_id: int,
        username: Optional[str] = None,
        full_name: Optional[str] = None,
        default_lang: str = "en",
    ) -> UserSettings:
        """Insert a user if not present and return their settings."""
        lang = "uz" if default_lang == "uz" else "en"
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO users (user_id, username, full_name, language)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    username = COALESCE(excluded.username, users.username),
                    full_name = COALESCE(excluded.full_name, users.full_name),
                    updated_at = datetime('now');
                """,
                (user_id, username, full_name, lang),
            )
            await db.commit()
            return await self._fetch_user(db, user_id)

    async def get_user(self, user_id: int) -> UserSettings:
        """Fetch user settings, creating a default record if missing."""
        async with aiosqlite.connect(self.db_path) as db:
            user = await self._fetch_user_optional(db, user_id)
            if user is not None:
                return user
        return await self.ensure_user(user_id)

    async def set_language(self, user_id: int, language: str) -> None:
        """Update the user's preferred language ('en' or 'uz')."""
        lang = "uz" if language == "uz" else "en"
        await self.ensure_user(user_id)
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                UPDATE users
                SET language = ?, updated_at = datetime('now')
                WHERE user_id = ?;
                """,
                (lang, user_id),
            )
            await db.commit()

    async def set_colors(self, user_id: int, fill_color: str, back_color: str) -> None:
        """Update the user's QR foreground and background HEX colors."""
        await self.ensure_user(user_id)
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                UPDATE users
                SET fill_color = ?, back_color = ?, updated_at = datetime('now')
                WHERE user_id = ?;
                """,
                (fill_color.upper(), back_color.upper(), user_id),
            )
            await db.commit()

    async def add_history(
        self,
        user_id: int,
        qr_type: str,
        content: str,
        display_label: str,
        fill_color: str = "#000000",
        back_color: str = "#FFFFFF",
    ) -> int:
        """Save a QR code record and return its newly created record ID."""
        await self.ensure_user(user_id)
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                INSERT INTO qr_history (
                    user_id, qr_type, content, display_label, fill_color, back_color
                )
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (user_id, qr_type, content, display_label, fill_color, back_color),
            )
            await db.commit()
            return int(cursor.lastrowid)

    async def get_history_page(
        self, user_id: int, page: int = 1, page_size: int = 5
    ) -> Tuple[List[QRRecord], int]:
        """Return a paginated slice of the user's QR history and the total count."""
        page = max(1, page)
        offset = (page - 1) * page_size
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            count_cur = await db.execute(
                "SELECT COUNT(*) AS cnt FROM qr_history WHERE user_id = ?;",
                (user_id,),
            )
            count_row = await count_cur.fetchone()
            total = int(count_row["cnt"]) if count_row else 0

            cur = await db.execute(
                """
                SELECT id, user_id, qr_type, content, display_label,
                       fill_color, back_color, created_at
                FROM qr_history
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT ? OFFSET ?;
                """,
                (user_id, page_size, offset),
            )
            rows = await cur.fetchall()
            records = [
                QRRecord(
                    id=row["id"],
                    user_id=row["user_id"],
                    qr_type=row["qr_type"],
                    content=row["content"],
                    display_label=row["display_label"],
                    fill_color=row["fill_color"],
                    back_color=row["back_color"],
                    created_at=row["created_at"],
                )
                for row in rows
            ]
            return records, total

    async def get_record(self, user_id: int, record_id: int) -> Optional[QRRecord]:
        """Fetch a single QR history record belonging to the user."""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                """
                SELECT id, user_id, qr_type, content, display_label,
                       fill_color, back_color, created_at
                FROM qr_history
                WHERE id = ? AND user_id = ?;
                """,
                (record_id, user_id),
            )
            row = await cur.fetchone()
            if row is None:
                return None
            return QRRecord(
                id=row["id"],
                user_id=row["user_id"],
                qr_type=row["qr_type"],
                content=row["content"],
                display_label=row["display_label"],
                fill_color=row["fill_color"],
                back_color=row["back_color"],
                created_at=row["created_at"],
            )

    async def delete_record(self, user_id: int, record_id: int) -> bool:
        """Delete a single QR history record belonging to the user."""
        async with aiosqlite.connect(self.db_path) as db:
            cur = await db.execute(
                "DELETE FROM qr_history WHERE id = ? AND user_id = ?;",
                (record_id, user_id),
            )
            await db.commit()
            return cur.rowcount > 0

    async def clear_history(self, user_id: int) -> int:
        """Delete all QR history records for a user and return count removed."""
        async with aiosqlite.connect(self.db_path) as db:
            cur = await db.execute(
                "DELETE FROM qr_history WHERE user_id = ?;",
                (user_id,),
            )
            await db.commit()
            return cur.rowcount

    async def count_history(self, user_id: int) -> int:
        """Return total number of saved QR records for a user."""
        async with aiosqlite.connect(self.db_path) as db:
            cur = await db.execute(
                "SELECT COUNT(*) FROM qr_history WHERE user_id = ?;",
                (user_id,),
            )
            row = await cur.fetchone()
            return int(row[0]) if row else 0

    @staticmethod
    async def _fetch_user_optional(
        db: aiosqlite.Connection, user_id: int
    ) -> Optional[UserSettings]:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            """
            SELECT user_id, language, fill_color, back_color
            FROM users
            WHERE user_id = ?;
            """,
            (user_id,),
        )
        row = await cur.fetchone()
        if row is None:
            return None
        return UserSettings(
            user_id=row["user_id"],
            language=row["language"],
            fill_color=row["fill_color"],
            back_color=row["back_color"],
        )

    @classmethod
    async def _fetch_user(cls, db: aiosqlite.Connection, user_id: int) -> UserSettings:
        user = await cls._fetch_user_optional(db, user_id)
        if user is None:
            return UserSettings(user_id=user_id)
        return user
