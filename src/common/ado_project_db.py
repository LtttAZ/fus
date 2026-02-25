"""SQLite database for managing ADO projects list."""

from pathlib import Path
from typing import List, Optional
from datetime import datetime
from peewee import Model, TextField, DateTimeField, SqliteDatabase, SQL
from peewee import IntegrityError


class Project(Model):
    """Project model for storing switchable project names."""
    name = TextField(primary_key=True)
    created_at = DateTimeField(constraints=[SQL('DEFAULT CURRENT_TIMESTAMP')])

    class Meta:
        table_name = "projects"
        # No database — bound per-call via bind_ctx


def get_db_path() -> Path:
    """
    Get the path to the ADO database file.

    Returns:
        Path to ~/.fus/ado.db (cross-platform home directory)
    """
    return Path.home() / ".fus" / "ado.db"


def _open_db() -> SqliteDatabase:
    """
    Open database connection and create tables if needed.

    Returns:
        Connected SqliteDatabase instance
    """
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    database = SqliteDatabase(str(db_path))
    database.connect()
    with database.bind_ctx([Project]):
        database.create_tables([Project], safe=True)
    return database


def add_project(name: str) -> bool:
    """
    Add project to list.

    Args:
        name: Project name to add

    Returns:
        True if added, False if already exists
    """
    database = _open_db()
    try:
        with database.bind_ctx([Project]):
            Project.create(name=name)
            return True
    except IntegrityError:
        return False
    finally:
        database.close()


def remove_project(name: str) -> bool:
    """
    Remove project from list.

    Args:
        name: Project name to remove

    Returns:
        True if removed, False if not found
    """
    database = _open_db()
    try:
        with database.bind_ctx([Project]):
            query = Project.delete().where(Project.name == name)
            return query.execute() > 0
    finally:
        database.close()


def list_projects() -> List[str]:
    """
    Get all projects ordered by creation time.

    Returns:
        List of project names
    """
    database = _open_db()
    try:
        with database.bind_ctx([Project]):
            return [p.name for p in Project.select().order_by(Project.created_at)]
    finally:
        database.close()


def project_exists(name: str) -> bool:
    """
    Check if project exists in list.

    Args:
        name: Project name to check

    Returns:
        True if project exists, False otherwise
    """
    database = _open_db()
    try:
        with database.bind_ctx([Project]):
            return Project.get_or_none(Project.name == name) is not None
    finally:
        database.close()
