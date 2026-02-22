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

## `ado config set`

Set configuration values for organization, project, and server.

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

**Behavior**:
- Merges provided values with existing configuration
- Preserves unspecified values
- Creates config file if it doesn't exist
- Uses platformdirs to determine config file location

**Exit Codes**:
- `0`: Success
- `1`: Config file write error

**Examples**:
```bash
# Set organization only
ado config set --org myorg

# Set multiple values
ado config set --org myorg --project myproject

# Set on-premises server
ado config set --org myorg --server https://ado.mycompany.com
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

## `ado workitem browse`

Open a specific work item in Azure DevOps by ID.

**Aliases**: `ado wi browse`

**Usage**:
```bash
ado workitem browse [OPTIONS] <WORK_ITEM_ID>
```

**Arguments**:

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `WORK_ITEM_ID` | integer | Yes | Work item numeric ID |

**Options**:

| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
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
- "Error: Work item ID is required"
- "Error: Failed to open browser"

**Examples**:
```bash
# Open work item #1234
ado workitem browse 1234

# Using alias
ado wi browse 1234

# Override organization
ado workitem browse 1234 --org otherorg
```

---

## Configuration File Format

**Location**: Platform-specific config directory (via platformdirs)
**Filename**: `ado.yaml`

**Schema**:
```yaml
org: string        # Azure DevOps organization name
project: string?   # Optional project name
server: string?    # Optional server URL (default: https://dev.azure.com)
```

**Example**:
```yaml
org: myorganization
project: myproject
server: https://dev.azure.com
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

## Version

**CLI Version**: 1.0.0
