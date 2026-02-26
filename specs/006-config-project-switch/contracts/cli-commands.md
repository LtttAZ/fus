# CLI Command Contracts: ADO Config Project Switch

**Feature**: 006-config-project-switch
**Date**: 2026-02-25

## Command: `ado project`

**Purpose**: Display the currently active project

**Usage**:
```bash
ado project
```

**Output**:
- If project is set: `Current project: <project-name>`
- If no project: `No project configured. Use 'ado config set --project <name>' to set one.`

**Exit Codes**:
- 0: Success

---

## Command: `ado project list`

**Purpose**: Display all projects in the switchable list

**Usage**:
```bash
ado project list
```

**Output**:
```
Configured projects:
  1. ProjectA (active)
  2. ProjectB
  3. ProjectC
```

Or if empty:
```
No projects configured. Use 'ado project add <name>' to add projects.
```

**Exit Codes**:
- 0: Success

---

## Command: `ado project add`

**Purpose**: Add a project to the switchable list

**Usage**:
```bash
ado project add <project-name>
```

**Arguments**:
- `project-name` (positional, required): Name of the project to add

**Output**:
- On success: `Added project '<project-name>' to the list.`
- On duplicate: `Project '<project-name>' is already in the list.`

**Exit Codes**:
- 0: Success (or already exists - idempotent)

---

## Command: `ado project remove`

**Purpose**: Remove a project from the switchable list

**Usage**:
```bash
ado project remove <project-name>
```

**Arguments**:
- `project-name` (positional, required): Name of the project to remove

**Output**:
- On success: `Removed project '<project-name>' from the list.`
- On not found: `Project '<project-name>' not found in the list.`

**Exit Codes**:
- 0: Success
- 1: Project not found

---

## Command: `ado project switch`

**Purpose**: Interactively switch the active project

**Usage**:
```bash
ado project switch
```

**Interactive Flow**:
1. Display numbered list of projects:
   ```
   Select a project to switch to:

     1. ProjectA (current)
     2. ProjectB
     3. ProjectC

   Enter number (or press Enter to cancel):
   ```

2. User enters a number

3. Result:
   - Valid selection: `Switched to project: <project-name>`
   - Empty input: Exit silently
   - Invalid number: `Error: Invalid selection. Active project unchanged.`
   - Non-numeric: `Error: Please enter a valid number.`

**Output**:
- On success: `Switched to project: <project-name>`
- On empty list: `No projects configured. Use 'ado project add <name>' to add projects.`
- On invalid input: Error message, active project unchanged

**Exit Codes**:
- 0: Success or cancelled
- 1: Invalid input

---

## Implementation Notes

### Database Module: `src/common/ado_project_db.py`

Create a new module following the pattern from `ado_repo_db.py`:

```python
"""SQLite database for managing ADO projects list."""

from pathlib import Path
from typing import List
from datetime import datetime
from peewee import Model, TextField, DateTimeField, SqliteDatabase, SQL
from peewee import IntegrityError


class Project(Model):
    name = TextField(primary_key=True)
    created_at = DateTimeField(constraints=[SQL('DEFAULT CURRENT_TIMESTAMP')])

    class Meta:
        table_name = "projects"


def get_db_path() -> Path:
    """Get path to ADO database (shared with repo cache)."""
    return Path.home() / ".fus" / "ado.db"


def _open_db() -> SqliteDatabase:
    """Open database connection and create tables if needed."""
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    database = SqliteDatabase(str(db_path))
    database.connect()
    with database.bind_ctx([Project]):
        database.create_tables([Project], safe=True)
    return database


def add_project(name: str) -> bool:
    """Add project to list. Returns True if added, False if already exists."""


def remove_project(name: str) -> bool:
    """Remove project from list. Returns True if removed, False if not found."""


def list_projects() -> List[str]:
    """Get all projects ordered by creation time."""


def project_exists(name: str) -> bool:
    """Check if project exists in list."""
```

### Config Operations (existing module)

Use existing functions from `src/common/ado_config.py`:

```python
# For reading/writing active project
config = read_config(config_path)
active_project = config.get("project")
config["project"] = new_project_name
write_config(config_path, config)
```

### CLI Integration

Add to `src/cli/ado.py`:

```python
project_app = typer.Typer(help="Project management commands")
app.add_typer(project_app, name="project")

@project_app.callback(invoke_without_command=True)
def project_show(ctx: typer.Context) -> None:
    """Show current project when called without subcommand."""

@project_app.command("list")
def project_list() -> None:
    """List all configured projects."""

@project_app.command("add")
def project_add(project_name: str) -> None:
    """Add a project to the list."""

@project_app.command("remove")
def project_remove(project_name: str) -> None:
    """Remove a project from the list."""

@project_app.command("switch")
def project_switch() -> None:
    """Interactively switch the active project."""
```
