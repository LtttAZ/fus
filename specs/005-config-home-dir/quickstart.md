# Quickstart: Config Files in Home Directory

**Feature**: 005-config-home-dir

## What Changed

ADO CLI configuration files are now stored in `~/.fus/` on all platforms, providing a consistent location regardless of operating system.

### New Config Location

| Platform | Config Path |
|----------|-------------|
| Windows | `%USERPROFILE%\.fus\ado.yaml` |
| macOS | `~/.fus/ado.yaml` |
| Linux | `~/.fus/ado.yaml` |

## Finding Your Config

### Quick Reference

```bash
# All platforms - your config is at:
~/.fus/ado.yaml
```

### Platform-Specific Paths

**Windows:**
```
C:\Users\<your-username>\.fus\ado.yaml
```

**macOS:**
```
/Users/<your-username>/.fus/ado.yaml
```

**Linux:**
```
/home/<your-username>/.fus/ado.yaml
```

## Initialization

The `~/.fus/` directory is created automatically when you first run a config command:

```bash
ado config init
```

## Migration from Old Location

If you have an existing config at the old platform-specific location:

1. **Copy your old config** to the new location:
   ```bash
   # Windows (from old location)
   copy %LOCALAPPDATA%\fus\ado.yaml %USERPROFILE%\.fus\ado.yaml

   # macOS/Linux (from old location)
   cp ~/.config/fus/ado.yaml ~/.fus/ado.yaml
   ```

2. **Or start fresh** with:
   ```bash
   ado config init
   ```

## Directory Structure

```
~/.fus/
└── ado.yaml          # ADO CLI configuration
```

## Backup Your Config

Since all config is now in one place, backup is simple:

```bash
# Backup
zip -r ~/fus-config-backup.zip ~/.fus/

# Restore
unzip ~/fus-config-backup.zip -d ~/
```
