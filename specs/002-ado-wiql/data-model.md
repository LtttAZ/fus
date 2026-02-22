# Data Model: ADO WIQL Query Management

**Feature**: ADO WIQL Query Management
**Date**: 2026-02-22

## Entity Overview

```
+----------------+        +------------------+        +------------------+
|  QueryAlias    |        |   WIQL Query     |        |   WorkItem       |
|   (Stored)     |------->|   (ADO Remote)   |------->|   (ADO Remote)   |
+----------------+        +------------------+        +------------------+
```

## Entities

### QueryAlias

A locally stored mapping between a user-friendly alias and an Azure DevOps query ID.

**Purpose**: Allow users to reference queries by short memorable names instead of GUIDs.

**Fields**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| alias | string | Primary Key, Regex: `^[a-zA-Z0-9_-]{1,50}$` | User-defined short name (e.g., "mybugs", "sprint-backlog") |
| query_id | string | UUID format, Not Null | Azure DevOps query GUID (e.g., "12345678-1234-1234-1234-123456789abc") |
| created_at | datetime | Auto-generated | When the alias was created |

**Validation Rules**:
- Alias must be unique (enforced by PRIMARY KEY)
- Alias length: 1-50 characters
- Alias characters: alphanumeric, hyphen, underscore only
- Query ID must be valid UUID format (36 characters with hyphens)

**Example**:
```json
{
  "alias": "mybugs",
  "query_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "created_at": "2026-02-22T10:30:00Z"
}
```

---

### WIQLQuery (External)

A Work Item Query Language query stored in Azure DevOps. This is a remote entity managed by ADO.

**Purpose**: Predefined filter criteria for work items, created and managed in Azure DevOps web interface.

**Fields** (as accessed via API):

| Field | Type | Description |
|-------|------|-------------|
| id | string (UUID) | Query identifier in Azure DevOps |
| name | string | Display name of the query (in ADO) |
| wiql | string | The WIQL query string (not used by CLI, but defines results) |
| path | string | Folder path in ADO query hierarchy |

**Note**: The CLI does not create or modify WIQL queries - they are read-only references.

---

### WorkItem (External)

A work item returned by executing a WIQL query. This is a remote entity from Azure DevOps.

**Purpose**: Individual work items (bugs, tasks, user stories) matching the query criteria.

**Fields** (selected display fields):

| Field | Type | Description |
|-------|------|-------------|
| id | integer | Work item ID (e.g., 12345) |
| title | string | Work item title/summary |
| type | string | Work item type (Bug, Task, User Story, etc.) |
| state | string | Current state (Active, Resolved, Closed, etc.) |
| assigned_to | string | Display name of assignee |
| created_date | datetime | When work item was created |
| changed_date | datetime | Last modification time |
| url | string | Direct URL to work item in ADO |

**Relationships**:
- A WIQL Query returns 0 to N WorkItems
- WorkItems are transient (displayed, not stored locally)

---

## Relationships

```
+-------------+         1:1          +-------------+
| QueryAlias  |---------------------| WIQL Query  |
|  (local)    |  references by ID    |  (remote)   |
+-------------+                      +-------------+
                                             |
                                             | 1:N
                                             v
                                       +-------------+
                                       |  WorkItem   |
                                       |  (remote)   |
                                       +-------------+
```

### QueryAlias to WIQL Query

- **Type**: One-to-One reference
- **Direction**: Local QueryAlias references remote WIQL Query by ID
- **Constraint**: Query must exist in Azure DevOps when executed
- **Lifecycle**: Deleting a query in ADO breaks the alias (error on execution)

### WIQL Query to WorkItem

- **Type**: One-to-Many (returns 0-N work items)
- **Direction**: Query execution produces work items
- **Constraint**: Limited by `--top` parameter (default 50)
- **Lifecycle**: Work items are read-only display data

---

## Storage Schema

### SQLite Table: `wiql_aliases`

```sql
CREATE TABLE IF NOT EXISTS wiql_aliases (
    alias TEXT PRIMARY KEY,
    query_id TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- For listing aliases in creation order
CREATE INDEX IF NOT EXISTS idx_wiql_aliases_created
ON wiql_aliases(created_at);
```

### Storage Location

Same SQLite database as repository cache:
- **Windows**: `%LOCALAPPDATA%\fus\ado.db`
- **macOS**: `~/Library/Application Support/fus/ado.db`
- **Linux**: `~/.local/share/fus/ado.db`

---

## State Transitions

### QueryAlias Lifecycle

```
+--------+    save     +----------+    remove    +--------+
|  New   | ----------> |  Saved   | ---------->  | Deleted|
| Alias  |             |  Alias   |              |        |
+--------+             +----------+              +--------+
     |                       |
     |                       | execute
     |                       v
     |                 +----------+
     |                 | Results  |
     |                 |Displayed |
     |                 +----------+
     |
     | duplicate alias error
     v
+----------+
|  Error   |
| Duplicate|
+----------+
```

---

## Configuration Extension

### New Config Section: `wiql`

```yaml
# In ado.yaml
org: myorg
project: myproject

# WIQL display configuration (no aliases stored here)
wiql:
  columns:
    - id
    - title
    - type
    - state
    - assigned_to
  column_names:
    - ID
    - Title
    - Type
    - State
    - Assigned
  open: true
  top: 50
```

**Note**: Query aliases are stored in SQLite (not YAML config) for better data integrity and separation of concerns.
