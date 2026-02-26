# CLI Command Contracts: FUS Base64

**Feature**: FUS Base64 Encoder
**Date**: 2026-02-26

## Command Overview

```
fus base64 -f <file> [--split <bytes>]
```

## Command: `fus base64`

Encode a file to base64 format with optional splitting.

### Arguments

| Option | Short | Required | Type | Default | Description |
|--------|-------|----------|------|---------|-------------|
| `--file` | `-f` | Yes | Path | - | Path to input file to encode |
| `--split` | - | No | int | - | Maximum size in bytes for each split chunk |

### Behavior

1. Reads input file specified by `-f`
2. Encodes content to base64
3. Creates `{input_name}_base64.txt` with complete encoding
4. If `--split` provided, creates `{input_name}_base64_split_N.txt` files
5. Displays success message with output file paths
6. Displays warning if output files already exist (overwrites them)

### Output Files

| Condition | Files Created |
|-----------|---------------|
| No split | `{name}_base64.txt` |
| With split | `{name}_base64.txt`, `{name}_base64_split_1.txt`, `{name}_base64_split_2.txt`, ... |

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Runtime error (file not found, permission denied, etc.) |
| 2 | CLI validation error (missing required option, invalid type) |

### Examples

**Basic encoding:**
```bash
$ fus base64 -f test.txt
Configuration saved: project=TestProject
Project 'TestProject' added to project list.
```

Wait, that's wrong. Let me fix that:

**Basic encoding:**
```bash
$ fus base64 -f test.txt
Created: test_base64.txt
```

**Encoding with split:**
```bash
$ fus base64 -f test.txt --split 4000
Created: test_base64.txt (6000 bytes)
Created: test_base64_split_1.txt (4000 bytes)
Created: test_base64_split_2.txt (2000 bytes)
```

**File already exists (warning):**
```bash
$ fus base64 -f test.txt
Warning: Overwriting existing file: test_base64.txt
Created: test_base64.txt
```

**Error - file not found:**
```bash
$ fus base64 -f nonexistent.txt
Error: File not found: nonexistent.txt
```

**Error - missing required option:**
```bash
$ fus base64
Usage: fus base64 [OPTIONS]
Try 'fus base64 --help' for help.

Error: Missing option '-f' / '--file'.
```

## Help Output

```bash
$ fus base64 --help

 Usage: fus base64 [OPTIONS]

 Encode a file to base64 format.

╭─ Options ──────────────────────────────────────────────╮
│  -f, --file      PATH  Input file to encode [required] │
│  --split         INTEGER  Split output into chunks of  │
│                       specified byte size [default: None]│
│  --help               Show this message and exit.      │
╰────────────────────────────────────────────────────────╯
```

## Parent Command: `fus`

Main entry point for the fus CLI tool.

### Subcommands

| Command | Description |
|---------|-------------|
| `base64` | Encode files to base64 format |

### Help Output

```bash
$ fus --help

 Usage: fus [OPTIONS] COMMAND [ARGS]...

 FUS - File Utility Suite

╭─ Options ──────────────────────────────────────────────╮
│  --install-completion  Install completion for the      │
│                        current shell.                  │
│  --show-completion     Show completion for the current │
│                        shell, to copy or customize.    │
│  --help                Show this message and exit.     │
╰────────────────────────────────────────────────────────╯

╭─ Commands ─────────────────────────────────────────────╮
│  base64    Encode files to base64 format               │
╰────────────────────────────────────────────────────────╯
```
