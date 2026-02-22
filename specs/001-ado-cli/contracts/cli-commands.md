# CLI Command Contracts: Azure DevOps CLI

**Version**: 1.0.0
**Date**: 2026-02-22
**CLI Name**: `ado`

## Command Overview

```
ado [COMMAND] [OPTIONS] [ARGUMENTS]
```

**Global Options**:
- `--help`: Show help message and exit
- `--version`: Show version and exit

---

## `ado config init`

Create config file with default values.

**Usage**:
```bash
ado config init
```

**Behavior**:
- Creates config directory if it doesn't exist
- Creates `ado.yaml` with default values
- If config file already exists, exits with error (use `config set` to update)

**Created File**:
```yaml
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
```

**Exit Codes**:
- `0`: Success
- `1`: Config file already exists

---

## `ado config list`

List all configuration values alphabetically.

**Usage**:
```bash
ado config list
```

**Output**: key: value (sorted alphabetically, default `server: https://dev.azure.com` shown if not configured)

**Exit Codes**:
- `0`: Success

---

## `ado config set`

Set configuration values for organization, project, server, and display options.

**Usage**:
```bash
ado config set [OPTIONS]
```

**Options**:

| Option | Type | Required | Description |
|--------|------|----------|-------------|
| `--org` | string | No | Azure DevOps organization name |
| `--project` | string | No | Azure DevOps project name |
| `--server` | string | No | Azure DevOps server URL (default: https://dev.azure.com) |
| `--repo.columns` | string | No | Comma-separated fields for repo list display |
| `--repo.column-names` | string | No | Comma-separated display names for repo columns |
| `--repo.open` | bool | No | Enable interactive open after repo list (true/false) |
| `--build.columns` | string | No | Comma-separated fields for build list display |
| `--build.column-names` | string | No | Comma-separated display names for build columns |
| `--build.open` | bool | No | Enable interactive open after build list (true/false) |
| `--build.top` | int | No | Default number of builds to fetch |

**Behavior**:
- Merges provided values with existing configuration
- Preserves unspecified values
- Creates config file if it doesn't exist
- Uses platformdirs to determine config file location
- Supports dot notation for nested config keys

**Exit Codes**:
- `0`: Success
- `1`: Config file write error or no options provided

**Examples**:
```bash
# Set organization only
ado config set --org myorg

# Set multiple values
ado config set --org myorg --project myproject

# Set repo display options
ado config set --repo.columns id,name,web_url --repo.column-names "ID,Name,URL"

# Set build display options
ado config set --build.top 20 --build.open false
```

---

## `ado repo browse`

Open the current git repository in Azure DevOps web interface.

**Usage**:
```bash
ado repo browse [OPTIONS]
```

**Options**:

| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--branch` | flag | No | False | Open current branch page instead of main repo page |
| `--remote` | string | No | "origin" | Git remote name to use |

**Behavior**:
- Detects git repository in current directory
- Parses remote URL (supports HTTPS and SSH formats)
- Constructs ADO web URL for repository
- Opens default browser to repository page

**Exit Codes**:
- `0`: Success (browser launched)
- `1`: Not a git repository
- `1`: No Azure DevOps remote found
- `1`: Browser launch failed

**Error Messages**:
- "Error: Not a git repository"
- "Error: No Azure DevOps remote found"
- "Error: Failed to open browser"

**Examples**:
```bash
# Open repository main page
ado repo browse

# Open current branch
ado repo browse --branch

# Use specific remote
ado repo browse --remote upstream
```

---

## `ado repo list`

List all repositories in the configured project with optional pattern filtering and interactive opening.

**Usage**:
```bash
ado repo list [OPTIONS]
```

**Options**:

| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--pattern` | string | No | None | Filter repositories by glob pattern (e.g., `my-*`, `*-repo`) |
| `--open` | bool | No | from config | Prompt to open repository after listing |

**Requirements**: `org`, `project` in config; `ADO_PAT` env var

**Configuration**:
- `repo.columns`: Comma-separated fields to display (default: `id,name`)
- `repo.column-names`: Comma-separated display names (default: `repo_id,repo_name`)
- `repo.open`: Enable interactive open (default: `true`)

**Field Access**: Supports dot notation for nested fields (e.g., `project.name`)

**Available Fields**: Any `GitRepository` field: `name`, `id`, `remote_url`, `ssh_url`, `web_url`, `default_branch`, `size`, `project.name`, `project.id`, etc.

**Filtering**: Client-side filtering using Python's `fnmatch` module with glob patterns:
- `*` - matches any sequence of characters
- `?` - matches any single character
- `[seq]` - matches any character in seq

**Output**: Rich table with auto-incrementing `#` column + configured columns

**Exit Codes**:
- `0`: Success
- `1`: Config missing, PAT not set, auth failed, invalid field, column name count mismatch

**Examples**:
```bash
# List all repositories
ado repo list

# Filter by pattern
ado repo list --pattern "my-*"
ado repo list --pattern "*-service"
ado repo list --pattern "api-?"

# Interactive open
ado repo list --open
ado repo list --pattern "api-*" --open
```

---

## `ado build list`

List recent CI/CD builds for a specific repository with optional interactive opening.

**Usage**:
```bash
ado build list --repo-name <name> [--top N]
```

**Options**:

| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--repo-name` | string | Yes | None | Repository name (resolved to GUID via local cache) |
| `--top` | int | No | from config | Maximum builds to return (default: 50) |

**Requirements**: `org`, `project` in config; `ADO_PAT` env var; repository must exist in local cache

**Configuration**:
- `build.columns`: Comma-separated fields (default: `id,build_number,status,result,definition.name,source_branch,queue_time,finish_time`)
- `build.column-names`: Comma-separated display names
- `build.open`: Enable interactive open (default: `true`)
- `build.top`: Default number of builds (default: `50`)

**Field Access**: Supports dot notation for nested fields (e.g., `definition.name`)

**Available Fields**: Any Build API field: `id`, `build_number`, `status`, `result`, `reason`, `priority`, `definition.name`, `source_branch`, `queue_time`, `start_time`, `finish_time`, `requested_by.display_name`, etc.

**Output**: Rich table with auto-incrementing `#` column + configured columns. DateTime fields formatted as `YYYY-MM-DD HH:MM`.

**Repo Resolution**: Repository name resolved to GUID via local SQLite cache. If not found, suggests running `ado repo list` first.

**Exit Codes**:
- `0`: Success
- `1`: Repo not found in cache, config missing, PAT not set, auth failed, API error

**Examples**:
```bash
# List builds (uses default --top from config)
ado build list --repo-name my-repo

# Limit results
ado build list --repo-name my-repo --top 10
```

---

## `ado workitem browse`

Open a specific work item in Azure DevOps by ID.

**Aliases**: `ado wi browse`

**Usage**:
```bash
ado workitem browse --id <WORK_ITEM_ID>
```

**Options**:

| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--id` | int | Yes | None | Work item numeric ID |
| `--org` | string | No | from config | Override organization |
| `--project` | string | No | from config | Override project |
| `--server` | string | No | from config | Override server URL |

**Behavior**:
- Requires configured organization (or `--org` option)
- Constructs work item URL from config + work item ID
- Opens default browser to work item page

**Exit Codes**:
- `0`: Success (browser launched)
- `1`: Organization not configured (shows help message)
- `1`: Work item ID not provided
- `1`: Browser launch failed

**Error Messages**:
- "Error: Organization not configured. Use 'ado config set --org <org>' to set it."
- "Error: Project not configured. Use 'ado config set --project <project>' to set it."
- "Error: Work item ID is required"

**Examples**:
```bash
# Open work item #1234
ado workitem browse --id 1234

# Using alias
ado wi browse --id 1234

# Override organization
ado workitem browse --id 1234 --org otherorg
```

---

## Configuration File Format

**Location**: Platform-specific config directory (via platformdirs)
**Filename**: `ado.yaml`

**Schema**:
```yaml
org: string        # Azure DevOps organization name
project: string    # Azure DevOps project name
server: string?    # Optional server URL (default: https://dev.azure.com)
repo:              # Repository display configuration
  columns: string       # Comma-separated fields (default: "id,name")
  column-names: string  # Comma-separated display names (default: "repo_id,repo_name")
  open: bool            # Enable interactive open (default: true)
build:             # Build display configuration
  columns: string       # Comma-separated fields
  column-names: string  # Comma-separated display names
  open: bool            # Enable interactive open (default: true)
  top: int              # Default builds to fetch (default: 50)
```

**Example**:
```yaml
org: myorganization
project: myproject
server: https://dev.azure.com
repo:
  columns: id,name,web_url
  column-names: ID,Name,URL
  open: true
build:
  columns: id,build_number,status,result
  column-names: ID,Number,Status,Result
  open: true
  top: 20
```

---

## Supported Git Remote URL Formats

### HTTPS (Azure DevOps Services)
```
https://dev.azure.com/{org}/_git/{repo}
https://dev.azure.com/{org}/{project}/_git/{repo}
```

### HTTPS (Azure DevOps Server - on-premises)
```
https://{server}/{org}/_git/{repo}
https://{server}/{org}/{project}/_git/{repo}
```

### SSH
```
git@ssh.dev.azure.com:v3/{org}/{project}/{repo}
```

---

## Authentication

### Personal Access Token (PAT)

**Source**: Environment variable `ADO_PAT`

**Setting the PAT**:

Unix/Linux/macOS:
```bash
export ADO_PAT="your-personal-access-token-here"
```

Windows (Command Prompt):
```cmd
set ADO_PAT=your-personal-access-token-here
```

Windows (PowerShell):
```powershell
$env:ADO_PAT="your-personal-access-token-here"
```

**Commands Requiring PAT**:
- `ado repo list`
- `ado build list`

**Commands NOT Requiring PAT**:
- `ado repo browse`
- `ado workitem browse`
- `ado config *`

---

## Version

**CLI Version**: 1.0.0
