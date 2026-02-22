# Data Model: Azure DevOps CLI Automation

**Feature**: Azure DevOps CLI Automation
**Date**: 2026-02-22

## Entities

### Configuration

Represents the user's Azure DevOps settings persisted to YAML configuration file.

**Attributes**:

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `org` | string | Yes* | None | Azure DevOps organization name |
| `project` | string | Yes* | None | Azure DevOps project name |
| `server` | string | No | `https://dev.azure.com` | ADO server URL (cloud or on-prem) |
| `repo` | RepoConfig | No | see below | Repository display configuration |
| `build` | BuildConfig | No | see below | Build display configuration |

\* Required for API commands (repo list, build list); optional for `repo browse`

**Validation Rules**:
- `org` must be non-empty for API commands; error if missing
- `project` must be non-empty for API commands; error if missing
- `server` defaults to `https://dev.azure.com` if not specified
- Nested config objects (repo, build) have their own defaults

**Example YAML**:
```yaml
org: myorganization
project: myproject
server: https://dev.azure.com
repo:
  columns: id,name
  column-names: repo_id,repo_name
  open: true
build:
  columns: id,build_number,status,result
  column-names: Build ID,Number,Status,Result
  open: true
  top: 50
```

### RepoConfig

Repository-specific display configuration.

**Attributes**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `columns` | list[string] | ["id", "name"] | Fields to display in repo list table |
| `column_names` | list[string] | ["repo_id", "repo_name"] | Display names for columns |
| `open` | bool | true | Enable interactive open after listing |

**Validation Rules**:
- `column_names` count must match `columns` count; error if mismatch
- Supports dot notation for nested fields (e.g., `project.name`)

### BuildConfig

Build-specific display configuration.

**Attributes**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `columns` | list[string] | see below | Fields to display in build list table |
| `column_names` | list[string] | see below | Display names for columns |
| `open` | bool | true | Enable interactive open after listing |
| `top` | int | 50 | Default number of builds to fetch |

**Default Columns**:
- columns: `id,build_number,status,result,definition.name,source_branch,queue_time,finish_time`
- column-names: `Build ID,Number,Status,Result,Pipeline,Branch,Queued,Finished`

### Git Remote

Parsed representation of a git remote URL pointing to Azure DevOps.

**Attributes**:

| Field | Type | Description |
|-------|------|-------------|
| `url` | string | Original remote URL (HTTPS or SSH) |
| `org` | string | Extracted organization name |
| `project` | string | Extracted project name (if present) |
| `repo` | string | Repository name |

**Supported URL Formats**:

1. **HTTPS (cloud)**:
   - `https://dev.azure.com/{org}/_git/{repo}`
   - `https://dev.azure.com/{org}/{project}/_git/{repo}`

2. **HTTPS (on-prem)**:
   - `https://{server}/{org}/_git/{repo}`
   - `https://{server}/{org}/{project}/_git/{repo}`
   - `https://{server}/{org}/{project}/_git/{repo}.git`

3. **SSH**:
   - `git@ssh.dev.azure.com:v3/{org}/{project}/{repo}`

**Parsing Rules**:
- For SSH URLs, extract org/project/repo from path segments
- For HTTPS URLs, parse path components after `/_git/` or `/_git/{repo}.git`
- Strip `.git` suffix if present

### Work Item Reference

A lightweight reference to an Azure DevOps work item.

**Attributes**:

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Work item numeric ID |
| `url` | string | Computed URL for the work item |

**URL Construction**:
```
{server}/{org}/{project}/_workitems/edit/{id}
```

### Repository Cache

Local SQLite database for caching repository information.

**Purpose**:
- Map repository names to GUIDs for build command resolution
- Avoid repeated API calls for repository metadata
- Enable offline repository name lookup

**Schema**:

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | Repository GUID from ADO |
| `name` | TEXT UNIQUE | Repository name |
| `project` | TEXT | Project name |
| `org` | TEXT | Organization name |
| `updated_at` | TIMESTAMP | Last cache update time |

**Operations**:
- `populate(repos: List[GitRepository])`: Replace cache with fresh data from API
- `get_id_by_name(name: str) -> Optional[str]`: Lookup repository GUID by name
- `clear()`: Remove all cached entries

**Storage Location**:
- Platform-specific data directory: `~/.fus/ado.db` (via platformdirs)

### Personal Access Token (PAT)

Authentication credential for Azure DevOps API.

**Storage**: Environment variable `ADO_PAT` (NOT in config file)

**Rationale**:
- Security: Prevents accidental commit of credentials
- Standard practice for API tokens
- Easy to rotate without changing config files

**Requirements by Command**:

| Command | Requires PAT |
|---------|-------------|
| `repo browse` | No |
| `workitem browse` | No |
| `repo list` | Yes |
| `build list` | Yes |

## Relationships

```
Configuration --- contains ---> RepoConfig
Configuration --- contains ---> BuildConfig
Configuration --- used by ---> Work Item Reference (to construct URL)
Configuration --- used by ---> Git Remote (for on-prem server detection)
Configuration --- used by ---> AdoClient (for API authentication)
Git Remote --- produces ---> Repository URL (for browser)
AdoClient --- populates ---> Repository Cache
Repository Cache --- provides ---> Repository ID (for build commands)
```

## State Transitions

None - this is a stateless CLI tool. Each command execution is independent.

## Data Persistence

**Configuration Storage**:
- Format: YAML
- Location: User's config directory (platform-specific via platformdirs)
- File: `ado.yaml`
- Write behavior: Merge with existing config (preserve unspecified values)

**Repository Cache Storage**:
- Format: SQLite
- Location: User's data directory (platform-specific via platformdirs)
- File: `ado.db`
- Table: `repos`

**No Other Persistence**:
- No session state
- All configuration data derived from: git remotes (read-only), config file, command arguments

## File Locations

**Configuration File** (per platformdirs):
- Windows: `%LOCALAPPDATA%\fus\ado.yaml`
- macOS: `~/Library/Application Support/fus/ado.yaml`
- Linux: `~/.config/fus/ado.yaml` or `~/.local/share/fus/ado.yaml`

**Repository Cache** (per platformdirs):
- Windows: `%LOCALAPPDATA%\fus\ado.db`
- macOS: `~/Library/Application Support/fus/ado.db`
- Linux: `~/.local/share/fus/ado.db` or `~/.config/fus/ado.db`

**Example Directory Structure**:
```
# Windows
C:\Users\username\AppData\Local\fus\ado.yaml
C:\Users\username\AppData\Local\fus\ado.db

# macOS
/Users/username/Library/Application Support/fus/ado.yaml
/Users/username/Library/Application Support/fus/ado.db

# Linux
/home/username/.config/fus/ado.yaml
/home/username/.config/fus/ado.db
```
