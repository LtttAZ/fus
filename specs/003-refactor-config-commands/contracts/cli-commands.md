# CLI Command Contracts: Refactored Config Commands

**Feature**: Refactor Config Commands to Subcommand Level
**Date**: 2026-02-22

## Command Changes Overview

| Old Command | New Command | Status |
|-------------|-------------|--------|
| `ado config set --repo.columns` | `ado repo config --columns` | Moved |
| `ado config set --repo.column-names` | `ado repo config --column-names` | Moved |
| `ado config set --repo.open` | `ado repo config --open` | Moved |
| `ado config set --build.columns` | `ado build config --columns` | Moved |
| `ado config set --build.column-names` | `ado build config --column-names` | Moved |
| `ado config set --build.open` | `ado build config --open` | Moved |
| `ado config set --build.top` | `ado build config --top` | Moved |
| `ado config set --wiql.columns` | `ado wiql config --columns` | Moved |
| `ado config set --wiql.column-names` | `ado wiql config --column-names` | Moved |
| `ado config set --wiql.open` | `ado wiql config --open` | Moved |
| `ado config set --wiql.top` | `ado wiql config --top` | Moved |
| `ado config set --org` | `ado config set --org` | Unchanged |
| `ado config set --project` | `ado config set --project` | Unchanged |
| `ado config set --server` | `ado config set --server` | Unchanged |

---

## Global Config Commands

### `ado config set`

**Updated to only accept global options.**

**Usage**:

```bash
ado config set [--project <name>] [--org <name>] [--server <url>]
```

**Options**:

| Option | Required | Description |
|--------|----------|-------------|
| `--project` | No | Azure DevOps project name |
| `--org` | No | Azure DevOps organization name |
| `--server` | No | Azure DevOps server URL |

**Error Handling**:

```bash
# Old style options show helpful error
ado config set --repo.columns id,name
# Error: --repo.columns is no longer supported. Use 'ado repo config --columns' instead.

ado config set --build.top 25
# Error: --build.top is no longer supported. Use 'ado build config --top' instead.

ado config set --wiql.open false
# Error: --wiql.open is no longer supported. Use 'ado wiql config --open' instead.
```

**Exit Codes**:

| Code | Meaning |
|------|---------|
| 0 | Success - configuration saved |
| 1 | Error - invalid option or save failed |

---

## Repository Config Commands

### `ado repo config`

**New command for repository display settings.**

**Usage**:

```bash
ado repo config [--columns <fields>] [--column-names <names>] [--open <bool>]
```

**Options**:

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--columns` | No | `id,name` | Comma-separated list of fields to display |
| `--column-names` | No | `repo_id,repo_name` | Comma-separated list of column headers |
| `--open` | No | `true` | Prompt to open repo after listing (true/false) |

**Validation**:

- If both `--columns` and `--column-names` provided, counts must match
- `--open` must be "true" or "false"

**Examples**:

```bash
# Set columns
ado repo config --columns id,name,web_url

# Set columns with custom headers
ado repo config --columns id,name --column-names "ID,Name"

# Disable auto-open
ado repo config --open false

# Multiple options
ado repo config --columns id,name,url --column-names "ID,Name,URL" --open true
```

**Exit Codes**:

| Code | Meaning |
|------|---------|
| 0 | Success - configuration saved |
| 1 | Error - validation failed or save failed |

---

## Build Config Commands

### `ado build config`

**New command for build display settings.**

**Usage**:

```bash
ado build config [--columns <fields>] [--column-names <names>] [--open <bool>] [--top <n>]
```

**Options**:

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--columns` | No | See defaults | Comma-separated list of fields to display |
| `--column-names` | No | See defaults | Comma-separated list of column headers |
| `--open` | No | `true` | Prompt to open build after listing (true/false) |
| `--top` | No | `50` | Default maximum builds to return |

**Validation**:

- If both `--columns` and `--column-names` provided, counts must match
- `--open` must be "true" or "false"
- `--top` must be a positive integer

**Examples**:

```bash
# Set default build limit
ado build config --top 25

# Customize columns
ado build config --columns id,build_number,status

# Multiple options
ado build config --top 20 --open false
```

**Exit Codes**:

| Code | Meaning |
|------|---------|
| 0 | Success - configuration saved |
| 1 | Error - validation failed or save failed |

---

## WIQL Config Commands

### `ado wiql config`

**New command for WIQL query display settings.**

**Usage**:

```bash
ado wiql config [--columns <fields>] [--column-names <names>] [--open <bool>] [--top <n>]
```

**Options**:

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--columns` | No | `id,title,type,state,assigned_to` | Comma-separated list of fields to display |
| `--column-names` | No | `ID,Title,Type,State,Assigned` | Comma-separated list of column headers |
| `--open` | No | `true` | Prompt to open work item after query (true/false) |
| `--top` | No | `50` | Default maximum work items to return |

**Validation**:

- If both `--columns` and `--column-names` provided, counts must match
- `--open` must be "true" or "false"
- `--top` must be a positive integer

**Examples**:

```bash
# Set default result limit
ado wiql config --top 100

# Customize columns
ado wiql config --columns id,title,state

# Multiple options
ado wiql config --top 25 --open false
```

**Exit Codes**:

| Code | Meaning |
|------|---------|
| 0 | Success - configuration saved |
| 1 | Error - validation failed or save failed |

---

## Config File Structure (Unchanged)

All commands write to the same `ado.yaml` file structure:

```yaml
org: myorganization
project: myproject
server: https://dev.azure.com

repo:
  columns: id,name
  column-names: repo_id,repo_name
  open: true

build:
  columns: id,build_number,status,result,definition.name,source_branch,queue_time,finish_time
  column-names: Build ID,Number,Status,Result,Pipeline,Branch,Queued,Finished
  open: true
  top: 50

wiql:
  columns: id,title,type,state,assigned_to
  column-names: ID,Title,Type,State,Assigned
  open: true
  top: 50
```
