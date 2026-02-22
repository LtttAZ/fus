# Quickstart: Config Format Refactor

**Feature**: 004-config-yaml-list

## What Changed

Configuration list values (`columns`, `column-names`) are now stored as YAML native lists instead of comma-separated strings.

### Example

**Before:**
```yaml
repo:
  columns: "id,name,url"
  column-names: "ID,Name,URL"
```

**After:**
```yaml
repo:
  columns: [id, name, url]
  column-names: [ID, Name, URL]
```

## CLI Syntax Update

### Setting Multiple Columns

**Before:**
```bash
ado repo config --columns "id,name,url"
```

**After:**
```bash
ado repo config --columns id --columns name --columns url
```

### Setting Column Names

**Before:**
```bash
ado repo config --column-names "ID,Name,URL"
```

**After:**
```bash
ado repo config --column-names ID --column-names Name --column-names URL
```

## Migration

No manual migration needed. The system automatically:
1. Reads existing configs (both formats supported)
2. Writes new configs in YAML list format

Your first config update will convert the file automatically.

## Available Commands

All config commands support the new syntax:

```bash
# Repository display settings
ado repo config --columns id --columns name --column-names ID --column-names Name

# Build display settings
ado build config --columns id --columns build_number --column-names "Build ID" --column-names Number

# WIQL query display settings
ado wiql config --columns id --columns title --column-names ID --column-names Title
```

## Validation

The CLI validates:
- At least one column must be specified
- Column count must match column-names count

## Test Organization

Tests have been reorganized:
- `tests/integration/ado/` - CLI integration tests
- `tests/unit/ado/` - Config class unit tests
