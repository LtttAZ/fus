# CLI Command Contracts: ADO WIQL

**Feature**: ADO WIQL Query Management
**Date**: 2026-02-22

## Command Group: `ado wiql`

The `wiql` command provides subcommands for managing saved query aliases and executing WIQL queries.

---

### `ado wiql save`

Save a new query alias.

**Usage**:

```bash
ado wiql save --alias <name> --query-id <guid>
```

**Options**:

| Option | Required | Description |
|--------|----------|-------------|
| `--alias` | Yes | Unique alias name (alphanumeric, hyphens, underscores, max 50 chars) |
| `--query-id` | Yes | Azure DevOps query GUID |

**Exit Codes**:

| Code | Meaning |
|------|---------|
| 0 | Success - alias saved |
| 1 | Error - duplicate alias, invalid query ID format, or storage error |

**Examples**:

```bash
# Save a query alias
ado wiql save --alias mybugs --query-id a1b2c3d4-e5f6-7890-abcd-ef1234567890

# Error: duplicate alias
ado wiql save --alias mybugs --query-id different-guid
# Output: Error: Alias 'mybugs' already exists. Use 'ado wiql remove --alias mybugs' first or choose a different alias.
```

---

### `ado wiql list`

List all saved query aliases.

**Usage**:

```bash
ado wiql list
```

**Output Format**:

Table with columns: Alias, Query ID, Created At

```
Alias        Query ID                              Created At
-----------  ------------------------------------  -------------------
mybugs       a1b2c3d4-e5f6-7890-abcd-ef1234567890  2026-02-22 10:30:00
sprint-tasks b2c3d4e5-f6a7-8901-bcde-f12345678901  2026-02-22 11:15:00
```

**Exit Codes**:

| Code | Meaning |
|------|---------|
| 0 | Success (may be empty list) |
| 1 | Error - storage access error |

**Examples**:

```bash
# List all aliases
ado wiql list

# Empty list message
ado wiql list
# Output: No saved query aliases. Use 'ado wiql save --alias <name> --query-id <guid>' to add one.
```

---

### `ado wiql remove`

Remove a saved query alias.

**Usage**:

```bash
ado wiql remove --alias <name>
```

**Options**:

| Option | Required | Description |
|--------|----------|-------------|
| `--alias` | Yes | Alias name to remove |

**Exit Codes**:

| Code | Meaning |
|------|---------|
| 0 | Success - alias removed (or didn't exist) |
| 1 | Error - storage access error |

**Examples**:

```bash
# Remove an alias
ado wiql remove --alias mybugs
# Output: Removed alias 'mybugs'

# Remove non-existent alias (idempotent)
ado wiql remove --alias nonexistent
# Output: Alias 'nonexistent' not found
```

---

### `ado wiql` (Execute Query)

Execute a WIQL query by alias or query ID and display results.

**Usage**:

```bash
ado wiql --alias <name> [options]
ado wiql --query-id <guid> [options]
```

**Options**:

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--alias` | Conditional* | - | Alias of saved query |
| `--query-id` | Conditional* | - | Query GUID (bypasses alias lookup) |
| `--top` | No | 50 | Maximum number of work items to return |
| `--open` | No | false | Enable interactive work item selection to open in browser |

*One of `--alias` or `--query-id` is required.

**Exit Codes**:

| Code | Meaning |
|------|---------|
| 0 | Success - query executed, results displayed |
| 1 | Error - missing auth, invalid alias, query not found, API error |

**Output Format**:

Table with work items (columns configurable):

```
#   ID      Title                                    Type       State     Assigned
--  ------  ---------------------------------------  ---------  --------  ----------------
1   12345   Fix login button styling                 Bug        Active    John Doe
2   12346   Update documentation                     Task       Resolved  Jane Smith
3   12347   Implement search feature                 User Story Active    Bob Johnson
```

**Error Scenarios**:

```bash
# Missing ADO_PAT
ado wiql --alias mybugs
# Output: Error: ADO_PAT environment variable not set. Set it with: export ADO_PAT="your-token"

# Alias not found
ado wiql --alias nonexistent
# Output: Error: Alias 'nonexistent' not found.
#         Saved aliases: mybugs, sprint-tasks

# Query not found in ADO
ado wiql --query-id invalid-guid
# Output: Error: Query not found in Azure DevOps. The query may have been deleted.

# No results
ado wiql --alias mybugs
# Output: No work items found matching this query.
```

**Examples**:

```bash
# Execute saved query
ado wiql --alias mybugs

# Execute with limit
ado wiql --alias mybugs --top 10

# Execute ad-hoc query
ado wiql --query-id a1b2c3d4-e5f6-7890-abcd-ef1234567890

# Execute with interactive open
ado wiql --alias mybugs --open
# (Prompts: "Enter number to open work item (or press Enter to exit): ")
```

---

## Configuration Keys

New configuration options in `ado.yaml`:

```yaml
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
  open: true      # Default --open behavior
  top: 50         # Default --top value
```

**Config Commands**:

```bash
# Set WIQL display columns
ado config set --wiql.columns id,title,state

# Set default result limit
ado config set --wiql.top 25
```

---

## Command Relationships

```
ado wiql
├── save          (create alias)
├── list          (view all aliases)
├── remove        (delete alias)
└── [execute]     (run query by alias or ID)
    ├── --alias   (use saved alias)
    └── --query-id (use direct GUID)
```
