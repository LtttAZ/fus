# Quickstart: Refactored Config Commands

**Version**: 1.0.0

## Overview

The config commands have been reorganized for better clarity:
- `ado config` now only manages **global connection settings** (org, project, server)
- **Domain-specific settings** have moved to their respective command groups:
  - `ado repo config` - Repository display settings
  - `ado build config` - Build display settings
  - `ado wiql config` - WIQL query display settings

The underlying config file format (`ado.yaml`) remains unchanged.

## Migration Guide

### If you were using old commands:

| Old Command | New Command |
|-------------|-------------|
| `ado config set --repo.columns id,name` | `ado repo config --columns id,name` |
| `ado config set --build.top 25` | `ado build config --top 25` |
| `ado config set --wiql.open false` | `ado wiql config --open false` |

The CLI will show a helpful error if you use the old syntax:
```bash
$ ado config set --repo.columns id,name
Error: --repo.columns is no longer supported. Use 'ado repo config --columns' instead.
```

## Basic Usage

### Global Configuration

```bash
# Set organization
ado config set --org myorganization

# Set project
ado config set --project myproject

# Set server (for on-premises ADO)
ado config set --server https://ado.mycompany.com

# Set multiple at once
ado config set --org myorg --project myproject
```

### Repository Configuration

```bash
# View available options
ado repo config --help

# Set columns to display
ado repo config --columns id,name,web_url

# Customize column headers
ado repo config --columns id,name --column-names "ID,Name"

# Disable automatic open prompt
ado repo config --open false
```

### Build Configuration

```bash
# View available options
ado build config --help

# Set default build limit
ado build config --top 25

# Customize columns
ado build config --columns id,build_number,status

# Disable automatic open prompt
ado build config --open false
```

### WIQL Configuration

```bash
# View available options
ado wiql config --help

# Set default result limit
ado wiql config --top 100

# Customize columns
ado wiql config --columns id,title,state

# Disable automatic open prompt
ado wiql config --open false
```

## Configuration File Location

Configuration is still stored in the same location:
- **Windows**: `%LOCALAPPDATA%\fus\ado.yaml`
- **macOS**: `~/Library/Application Support/fus/ado.yaml`
- **Linux**: `~/.config/fus/ado.yaml` or `~/.local/share/fus/ado.yaml`

## Example Config File

```yaml
org: myorganization
project: myproject
server: https://dev.azure.com

repo:
  columns: id,name,web_url
  column-names: ID,Name,URL
  open: true

build:
  columns: id,build_number,status
  column-names: ID,Number,Status
  open: true
  top: 25

wiql:
  columns: id,title,state
  column-names: ID,Title,State
  open: false
  top: 100
```

## Getting Help

```bash
# Global config help
ado config set --help

# Repo config help
ado repo config --help

# Build config help
ado build config --help

# WIQL config help
ado wiql config --help
```
