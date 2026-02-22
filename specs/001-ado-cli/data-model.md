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
| `project` | string | No | None | Azure DevOps project name |
| `server` | string | No | `https://dev.azure.com` | ADO server URL (cloud or on-prem) |

\* Required for `workitem browse` command; optional for `repo browse`

**Validation Rules**:
- `org` must be non-empty when accessed; error if missing
- `server` defaults to `https://dev.azure.com` if not specified
- `project` is optional; if not provided, workitem URLs use org-only format

**Example YAML**:
```yaml
org: myorganization
project: myproject
server: https://dev.azure.com
```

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
{server}/{org}/_workitems/edit/{id}
# or with project:
{server}/{org}/{project}/_workitems/edit/{id}
```

## Relationships

```
Configuration <-- used by --> Work Item Reference (to construct URL)
Configuration <-- used by --> Git Remote (for on-prem server detection)
Git Remote <-- produces --> Repository URL (for browser)
```

## State Transitions

None - this is a stateless CLI tool. Each command execution is independent.

## Data Persistence

**Configuration Storage**:
- Format: YAML
- Location: User's config directory (platform-specific via platformdirs)
- File: `ado.yaml`
- Write behavior: Merge with existing config (preserve unspecified values)

**No Other Persistence**:
- No database
- No cache files
- No session state
- All data derived from: git remotes (read-only), config file, command arguments

## File Locations

**Configuration File** (per platformdirs):
- Windows: `%LOCALAPPDATA%\fus\ado.yaml`
- macOS: `~/Library/Application Support/fus/ado.yaml`
- Linux: `~/.config/fus/ado.yaml` or `~/.local/share/fus/ado.yaml`

**Example Directory Structure**:
```
# Windows
C:\Users\username\AppData\Local\fus\ado.yaml

# macOS
/Users/username/Library/Application Support/fus/ado.yaml

# Linux
/home/username/.config/fus/ado.yaml
```
