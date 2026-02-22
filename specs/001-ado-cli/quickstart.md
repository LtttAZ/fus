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

## Configuration

Before using work item commands, configure your Azure DevOps organization:

```bash
# Set your organization (required for workitem commands)
ado config set --org myorganization

# Optionally set default project
ado config set --project myproject

# For on-premises Azure DevOps Server
ado config set --org myorg --server https://ado.mycompany.com
```

Configuration is stored in your user config directory:
- **Windows**: `%LOCALAPPDATA%\fus\ado.yaml`
- **macOS**: `~/Library/Application Support/fus/ado.yaml`
- **Linux**: `~/.config/fus/ado.yaml`

## Basic Usage

### Open Repository in Browser

Navigate to any git repository with an Azure DevOps remote:

```bash
# Open repository main page
ado repo browse

# Open current branch
ado repo browse --branch

# Use specific remote (default is "origin")
ado repo browse --remote upstream
```

### Open Work Item by ID

```bash
# Open work item #1234
ado workitem browse 1234

# Using the short alias
ado wi browse 1234

# Override organization for this command only
ado workitem browse 1234 --org otherorg
```

## Common Workflows

### Daily Development Workflow

```bash
# 1. Start work - open your branch in ADO
cd /path/to/repo
ado repo browse --branch

# 2. Check related work item
ado wi browse 5678
```

### Switching Organizations

```bash
# View current config (open the config file)
# Windows
notepad %LOCALAPPDATA%\fus\ado.yaml

# macOS/Linux
nano ~/.config/fus/ado.yaml

# Update to new organization
ado config set --org neworg --project newproject
```

## Troubleshooting

### "Organization not configured"

Run `ado config set --org <your-org>` to set your default organization.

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

### Browser doesn't open

The CLI uses your system's default browser. Ensure you have a default browser configured.

## Getting Help

```bash
# Show general help
ado --help

# Show command-specific help
ado repo browse --help
ado workitem browse --help
ado config set --help
```
