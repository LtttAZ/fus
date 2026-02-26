# Data Model: ADO Config Project Switch

**Feature**: 006-config-project-switch
**Date**: 2026-02-25

## Overview

This feature stores the projects list in the existing ADO SQLite database (`~/.fus/ado.db`), using the same pattern as `ado_repo_db.py`. The active project remains in the config file (`project` key), while the switchable projects list is stored in the database.

## Storage Separation

| Data | Location | Purpose |
|------|----------|---------|
| `project` (active) | `~/.fus/ado.yaml` | Currently active project used by ADO commands |
| `projects` (list) | `~/.fus/ado.db` SQLite | List of projects for quick switching |

## Database Schema

### Projects Table

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `name` | TEXT | PRIMARY KEY | Project name (unique identifier) |
| `created_at` | DATETIME | DEFAULT CURRENT_TIMESTAMP | When project was added to list |

### Peewee Model

```python
class Project(Model):
    name = TextField(primary_key=True)
    created_at = DateTimeField(constraints=[SQL('DEFAULT CURRENT_TIMESTAMP')])

    class Meta:
        table_name = "projects"
```

## Operations

### Add Project to List

```python
def add_project(name: str) -> bool:
    """Add project to list. Returns True if added, False if already exists."""
    try:
        Project.create(name=name)
        return True
    except IntegrityError:
        return False
```

### Remove Project from List

```python
def remove_project(name: str) -> bool:
    """Remove project from list. Returns True if removed, False if not found."""
    query = Project.delete().where(Project.name == name)
    return query.execute() > 0
```

### List All Projects

```python
def list_projects() -> List[str]:
    """Get all projects in order they were added."""
    return [p.name for p in Project.select().order_by(Project.created_at)]
```

### Switch Active Project

```python
# Set project in config (existing pattern)
config["project"] = selected_project_name
write_config(config_path, config)
```

## Validation Rules

1. **Project names**: Any non-empty string is valid (ADO project name constraints apply)
2. **Uniqueness on add**: Database enforces unique constraint on `name` column
3. **Existence on remove**: Check if record exists before attempting delete
4. **Selection bounds**: During switch, validate user input is within valid index range

## Edge Cases

| Scenario | Behavior |
|----------|----------|
| Empty projects table | Display helpful message explaining how to add projects |
| Active project not in table | Display list normally; active project won't be marked |
| Duplicate add attempt | Database constraint prevents duplicates; return False |
| Invalid switch selection | Show error, do not change active project |
| Database doesn't exist | Create on first access (Peewee `create_tables` with `safe=True`) |

## Implementation Notes

- Reuse `_open_db()` pattern from `ado_repo_db.py`
- Use `bind_ctx` for proper connection management
- Database path: `Path.home() / ".fus" / "ado.db"` (shared with repo cache)
- Table created automatically if not exists (`safe=True`)
