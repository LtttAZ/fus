# Data Model: FUS Base64 Encoder

**Feature**: FUS Base64 Encoder
**Date**: 2026-02-26

## Overview

This feature operates on files and does not require persistent data storage. The "data model" consists of the file entities processed by the command and their relationships.

## Entities

### InputFile

Represents the source file to be encoded.

| Attribute | Type | Description |
|-----------|------|-------------|
| path | Path | Absolute or relative path to the input file |
| name | str | Filename without extension (e.g., "test" from "test.txt") |
| exists | bool | Whether the file exists and is readable |
| is_file | bool | Whether the path points to a file (not directory) |
| size | int | File size in bytes |

**Validation Rules**:
- MUST exist (FR-008)
- MUST be a file, not a directory (error if directory provided)
- MUST be readable (error on permission denied)

### Base64OutputFile

Represents the complete base64-encoded output file.

| Attribute | Type | Description |
|-----------|------|-------------|
| path | Path | Path to output file `{input_name}_base64.txt` |
| content | bytes | Base64-encoded content (or str if text mode) |
| size | int | Output file size in bytes |

**Naming Convention**:
- Located in same directory as input file
- Named `{original_stem}_base64.txt`
- Example: `test.txt` → `test_base64.txt`

**Behavior**:
- Overwrites existing file with warning (FR-011)
- Created even if input is empty (0 bytes) (FR-012)

### SplitFile

Represents a chunk of the base64 output when splitting is requested.

| Attribute | Type | Description |
|-----------|------|-------------|
| path | Path | Path to split file `{input_name}_base64_split_N.txt` |
| sequence_number | int | Sequential number starting from 1 |
| content | bytes | Portion of base64 content |
| size | int | Size of this chunk in bytes (≤ split_size) |

**Naming Convention**:
- Located in same directory as input file
- Named `{original_stem}_base64_split_{N}.txt`
- N starts at 1 and increments
- Example: `test.txt` → `test_base64_split_1.txt`, `test_base64_split_2.txt`

**Behavior**:
- Created only when `--split` option is provided
- Each file contains at most `split_size` bytes
- Last file may contain fewer bytes (remainder)
- All split files together contain complete base64 output

## Entity Relationships

```
InputFile (1)
    │
    ├── generates ──> Base64OutputFile (1)
    │
    └── generates ──> SplitFile (0..N) [when --split provided]
```

## State Transitions

### Successful Encoding (without split)

1. Validate InputFile exists and is readable
2. Create Base64OutputFile (overwrite if exists)
3. Stream InputFile content, encode to base64
4. Write encoded content to Base64OutputFile
5. Display success message

### Successful Encoding (with split)

1. Validate InputFile exists and is readable
2. Create Base64OutputFile (overwrite if exists)
3. Create SplitFile sequence (overwrite if exist)
4. Stream InputFile content, encode to base64
5. Write complete encoded content to Base64OutputFile
6. Write chunks to SplitFiles (rotate at split_size bytes)
7. Display success message with file count

### Error States

| Error Condition | User Message | Exit Code |
|-----------------|--------------|-----------|
| File not found | "Error: File not found: {path}" | 1 |
| Path is directory | "Error: Path is a directory: {path}" | 1 |
| Permission denied | "Error: Permission denied: {path}" | 1 |
| Disk full | "Error: Insufficient disk space" | 1 |
| Missing -f option | Typer automatic validation | 2 |
| Invalid split size | Typer automatic validation | 2 |

## File Size Considerations

### Base64 Overhead

Base64 encoding increases file size by approximately 33%:
- Every 3 bytes → 4 base64 characters
- Plus potential line breaks (if used)

### Split Size Validation

- Minimum split size: 1 byte (practical minimum: 76 bytes for one line)
- No maximum enforced, but practical limit based on available disk space
- Split size applies to base64 output bytes, not input bytes

## No Persistent Storage

This feature does not require:
- Database storage
- Configuration files
- State persistence between runs

All data is transient (file processing) or derived (output file naming).
