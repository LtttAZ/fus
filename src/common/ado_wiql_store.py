"""SQLite database for storing WIQL query aliases."""

from pathlib import Path
from typing import Optional, List
from datetime import datetime
from peewee import Model, TextField, DateTimeField, SqliteDatabase


class WiqlAlias(Model):
    """Model for storing query aliases."""
    alias = TextField(primary_key=True)
    query_id = TextField()
    created_at = DateTimeField(default=datetime.now)

    class Meta:
        table_name = "wiql_aliases"


def get_db_path() -> Path:
    """
    Get the path to the ADO database file.

    Returns:
        Path to ~/.fus/ado.db (cross-platform home directory)
    """
    return Path.home() / ".fus" / "ado.db"


def _open_db() -> SqliteDatabase:
    """Open the SQLite database and create tables if needed."""
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    database = SqliteDatabase(str(db_path))
    database.connect()
    with database.bind_ctx([WiqlAlias]):
        database.create_tables([WiqlAlias], safe=True)
    return database


def save_alias(alias: str, query_id: str) -> None:
    """
    Save a new query alias.

    Args:
        alias: The alias name (unique)
        query_id: The Azure DevOps query GUID

    Raises:
        ValueError: If alias already exists
    """
    database = _open_db()
    try:
        with database.bind_ctx([WiqlAlias]):
            # Check if alias already exists
            existing = WiqlAlias.get_or_none(WiqlAlias.alias == alias)
            if existing:
                raise ValueError(f"Alias '{alias}' already exists")

            # Create new alias
            WiqlAlias.create(alias=alias, query_id=query_id)
    finally:
        database.close()


def list_aliases() -> List[WiqlAlias]:
    """
    List all saved query aliases.

    Returns:
        List of WiqlAlias objects
    """
    database = _open_db()
    try:
        with database.bind_ctx([WiqlAlias]):
            return list(WiqlAlias.select().order_by(WiqlAlias.created_at))
    finally:
        database.close()


def remove_alias(alias: str) -> bool:
    """
    Remove a query alias.

    Args:
        alias: The alias name to remove

    Returns:
        True if alias was found and removed, False if not found
    """
    database = _open_db()
    try:
        with database.bind_ctx([WiqlAlias]):
            query = WiqlAlias.delete().where(WiqlAlias.alias == alias)
            deleted = query.execute()
            return deleted > 0
    finally:
        database.close()


def get_query_id(alias: str) -> Optional[str]:
    """
    Get the query ID for a given alias.

    Args:
        alias: The alias name

    Returns:
        The query ID if found, None otherwise
    """
    database = _open_db()
    try:
        with database.bind_ctx([WiqlAlias]):
            record = WiqlAlias.get_or_none(WiqlAlias.alias == alias)
            return record.query_id if record else None
    finally:
        database.close()


def alias_exists(alias: str) -> bool:
    """
    Check if an alias exists.

    Args:
        alias: The alias name to check

    Returns:
        True if alias exists, False otherwise
    """
    return get_query_id(alias) is not None
