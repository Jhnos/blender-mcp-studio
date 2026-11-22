"""Workflow records in the existing runtime job database, with compare-and-swap revisions."""

from pathlib import Path

import aiosqlite

from src.core.domain.model_workflow import ModelWorkflowError, WorkflowRecord


class SQLiteModelWorkflowStore:
    def __init__(self, database: Path) -> None:
        self._database = database

    async def _ensure(self) -> None:
        self._database.parent.mkdir(parents=True, exist_ok=True)
        async with aiosqlite.connect(self._database) as c:
            await c.execute(
                "CREATE TABLE IF NOT EXISTS model_workflows (id TEXT PRIMARY KEY, revision INTEGER NOT NULL, document TEXT NOT NULL)"
            )
            await c.commit()

    async def create(self, record: WorkflowRecord) -> None:
        await self._ensure()
        async with aiosqlite.connect(self._database) as c:
            await c.execute(
                "INSERT INTO model_workflows VALUES (?,?,?)",
                (record.workflow_id, record.revision, record.document),
            )
            await c.commit()

    async def get(self, workflow_id: str) -> WorkflowRecord | None:
        await self._ensure()
        async with aiosqlite.connect(self._database) as c:
            cursor = await c.execute(
                "SELECT id,revision,document FROM model_workflows WHERE id=?", (workflow_id,)
            )
            row = await cursor.fetchone()
        return None if row is None else WorkflowRecord(str(row[0]), int(row[1]), str(row[2]))

    async def save(self, record: WorkflowRecord, expected_revision: int) -> None:
        if len(record.document.encode()) > 256000:
            raise ModelWorkflowError("workflow evidence budget exceeded")
        await self._ensure()
        async with aiosqlite.connect(self._database) as c:
            cursor = await c.execute(
                "UPDATE model_workflows SET revision=?,document=? WHERE id=? AND revision=?",
                (record.revision, record.document, record.workflow_id, expected_revision),
            )
            if cursor.rowcount != 1:
                raise ModelWorkflowError("stale workflow revision")
            await c.commit()
