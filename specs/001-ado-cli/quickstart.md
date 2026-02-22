# Quickstart: Azure DevOps CLI

**Version**: 1.0.0

## Installation

The `ado` CLI is part of the `fus` project and is run directly via Python:

```bash
# From project directory
poetry run python src/cli/ado.py [command]

# Or if scripts/ directory is in PATH (Windows)
ado.bat [command]
```

## Initial Setup

### 1. Create Configuration File

```bash
# Create config with defaults
ado config init
```

This creates `ado.yaml` in your user config directory with default values.

### 2. Set Your Organization and Project

```bash
# Set required values
ado config set --org myorganization --project myproject

# Optionally set server (for on-premises ADO)
ado config set --server https://ado.mycompany.com
```

### 3. Verify Configuration

```bash
# List all config values
ado config list
```

### 4. Set Up Personal Access Token (for API commands)

```bash
# Linux/macOS/Git Bash
export ADO_PAT="your-personal-access-token"

# Windows Command Prompt
set ADO_PAT=your-personal-access-token

# Windows PowerShell
$env:ADO_PAT="your-personal-access-token"
```

**Note**: PAT is required for `repo list` and `build list` commands. Browse commands (`repo browse`, `workitem browse`) do not require PAT.

**Getting a PAT**: Go to Azure DevOps → User Settings → Personal Access Tokens → New Token. Minimum scope: "Code: Read" for repository operations.

## Basic Usage

### Repository Commands

#### Browse Current Repository

Navigate to any git repository with an Azure DevOps remote:

```bash
# Open repository main page
ado repo browse

# Open current branch
ado repo browse --branch

# Use specific remote (default is "origin")
ado repo browse --remote upstream
```

#### List Repositories in Project

```bash
# List all repositories (requires ADO_PAT)
ado repo list

# Filter by pattern
do repo list --pattern "my-*"        # repos starting with "my-"
ado repo list --pattern "*-service"  # repos ending with "-service"
ado repo list --pattern "api-?"      # repos like "api-1", "api-2"

# Interactive open after listing
ado repo list --open
```

### Build Commands

```bash
# First, populate repository cache
ado repo list

# List builds for a repository
ado build list --repo-name my-repo

# Limit to recent builds
ado build list --repo-name my-repo --top 10
```

### Work Item Commands

```bash
# Set up configuration first
ado config set --org myorg --project myproject

# Browse work item (full command)
ado workitem browse --id 12345

# Browse work item (short alias)
ado wi browse --id 67890
```

## Configuration Management

### View Current Config

```bash
ado config list
```

### Update Configuration

```bash
# Update single value
ado config set --org neworg

# Update multiple values
ado config set --org myorg --project myproject --server https://dev.azure.com

# Configure display options for repo list
ado config set --repo.columns id,name,web_url
ado config set --repo.column-names "ID,Name,URL"
ado config set --repo.open=false

# Configure display options for build list
ado config set --build.top 20
ado config set --build.open=false
```

### Configuration File Location

Configuration is stored in your user config directory:
- **Windows**: `%LOCALAPPDATA%\fus\ado.yaml`
- **macOS**: `~/Library/Application Support/fus/ado.yaml`
- **Linux**: `~/.config/fus/ado.yaml`

Example config file:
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
  column-names: ID,Number,Status,Result
  open: true
  top: 50
```

## Common Workflows

### Daily Development Workflow

```bash
# 1. Start work - open your branch in ADO
cd /path/to/repo
ado repo browse --branch

# 2. Check related work item
ado wi browse --id 5678

# 3. Check recent builds
ado repo list                    # populate cache if needed
ado build list --repo-name my-repo --top 5
```

### Discovering Repositories

```bash
# Set up PAT
export ADO_PAT="your-token"

# List all repos with interactive open
ado repo list --open

# Filter and open
ado repo list --pattern "api-*" --open
```

### Switching Organizations

```bash
# Update to new organization
ado config set --org neworg --project newproject

# Verify change
ado config list
```

## Troubleshooting

### "Organization not configured"

Run `ado config set --org <your-org>` to set your organization.

### "Project not configured"

Run `ado config set --project <your-project>` to set your project.

### "ADO_PAT environment variable not set"

API commands (`repo list`, `build list`) require a Personal Access Token:

```bash
export ADO_PAT="your-token-here"
```

### "Not a git repository"

Ensure you're in a git repository directory when running `ado repo browse`.

### "No Azure DevOps remote found"

Check that your git remote points to Azure DevOps:

```bash
git remote -v
```

Supported formats:
- HTTPS: `https://dev.azure.com/{org}/...`
- SSH: `git@ssh.dev.azure.com:...`

### "Repository not found in cache"

Run `ado repo list` first to populate the repository cache before using `build list`.

### Browser doesn't open

The CLI uses your system's default browser. Ensure you have a default browser configured.

## Getting Help

```bash
# Show general help
ado --help

# Show command-specific help
ado config --help
ado config set --help
ado repo browse --help
ado repo list --help
ado build list --help
ado workitem browse --help
```
