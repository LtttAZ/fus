# Data Model: Config Files in Home Directory

**Feature**: 005-config-home-dir

## Configuration Path Structure

### Current (Old) Structure

| Platform | Old Config Path |
|----------|-----------------|
| Windows | `%LOCALAPPDATA%\fus\ado.yaml` |
| macOS | `~/Library/Application Support/fus/ado.yaml` |
| Linux | `~/.config/fus/ado.yaml` or `~/.local/share/fus/ado.yaml` |

### New Structure

| Platform | New Config Path |
|----------|-----------------|
| All | `~/.fus/ado.yaml` |

**Platform-specific resolutions**:
- Windows: `C:\Users\<username>\.fus\ado.yaml`
- macOS: `/Users/<username>/.fus/ado.yaml`
- Linux: `/home/<username>/.fus/ado.yaml`

## Entities

### ConfigDirectory

Represents the unified configuration directory.

| Attribute | Type | Description |
|-----------|------|-------------|
| path | Path | The directory path, resolved from home directory |
| exists | bool | Whether the directory has been created |

**Behavior**:
- Created on-demand when config is first written
- Uses `mkdir(parents=True, exist_ok=True)` for safe creation
- Permission errors result in clear error messages

### ConfigFile

Represents the ADO CLI configuration file.

| Attribute | Type | Description |
|-----------|------|-------------|
| path | Path | Full path to `ado.yaml` |
| parent | Path | The `.fus/` directory containing the file |
| exists | bool | Whether the file exists |

**Behavior**:
- Path: `~/.fus/ado.yaml` on all platforms
- Parent directory created automatically if needed

## Path Resolution

### Algorithm

1. Resolve home directory using `Path.home()`
2. Append `.fus/` directory name
3. Append `ado.yaml` filename
4. Return complete path

### Error Handling

| Scenario | Behavior |
|----------|----------|
| Home directory not found | Python raises `RuntimeError` (extremely rare) |
| Directory creation fails | Clear error: "Error: Cannot create config directory ~/.fus/" |
| File write permission denied | Standard Python `PermissionError` propagated |

## State Transitions

### Config Directory Lifecycle

```
[No Config] → [Directory Created] → [Config Written]
     │                                    │
     │                                    │
     └────────────────────────────────────┘
              (directory already exists)
```

### Read Flow

1. Resolve config path using `get_config_path()`
2. Check if file exists
3. If exists: read and parse YAML
4. If missing: return empty dict

### Write Flow

1. Resolve config path using `get_config_path()`
2. Ensure parent directory exists (create if needed)
3. Write YAML to file

## Migration Considerations

**Decision**: No automatic migration from old locations

**Rationale**:
- Clean break approach
- Users can manually copy old configs if needed
- Avoids complexity of detecting and migrating from multiple possible old locations
