# Config Path Contract: Home Directory Location

**Feature**: 005-config-home-dir

## Config Path Contract

### Path Resolution

**Function**: `get_config_path()` in `src/common/ado_config.py`

**New Behavior**:
- Returns: `Path.home() / '.fus' / 'ado.yaml'`
- Cross-platform: Same relative path on all operating systems

### Platform-Specific Paths

| Platform | Resolved Path Example |
|----------|----------------------|
| Windows | `C:\Users\johndoe\.fus\ado.yaml` |
| macOS | `/Users/johndoe/.fus/ado.yaml` |
| Linux | `/home/johndoe/.fus/ado.yaml` |

### Directory Creation

**Function**: `write_config()` in `src/common/ado_config.py`

**Behavior**:
1. Resolve parent directory of config path
2. Create directory using `mkdir(parents=True, exist_ok=True)`
3. If permission error: raise with clear message

### Error Messages

| Scenario | Error Message |
|----------|---------------|
| Permission denied creating directory | `"Error: Cannot create config directory at {path}. Check permissions."` |
| Permission denied writing file | Standard Python `PermissionError` |

## Migration Notes

### Old Locations (No Longer Used)

- Windows: `%LOCALAPPDATA%\fus\ado.yaml`
- macOS: `~/Library/Application Support/fus/ado.yaml`
- Linux: `~/.config/fus/ado.yaml` or `~/.local/share/fus/ado.yaml`

### User Impact

Users with existing configs at old locations must:
1. Manually copy their old config to `~/.fus/ado.yaml`
2. Or run `ado config init` to create a new config

## Testing Contract

### Test Fixture Update

**File**: `tests/integration/ado/conftest.py`

**Fixture**: `mock_config_dir`

**Behavior**:
- Create temp directory
- Monkeypatch `get_config_path()` to return temp dir
- Test runs in isolation from user's real config

### Verification

All tests must verify:
- Config writes to mocked path (not real home directory)
- Directory creation works on all platforms
- Permission errors are handled gracefully
