# Research: FUS Base64 Encoder

**Date**: 2026-02-26
**Feature**: FUS Base64 Encoder

## Technical Decisions

### Base64 Encoding Approach

**Decision**: Use Python's standard library `base64` module

**Rationale**:
- No external dependencies needed
- Well-tested, optimized implementation
- Supports streaming for large files via `base64.encode()`
- Cross-platform compatible

**Alternatives considered**:
- Third-party libraries (base64io, etc.) - rejected: unnecessary dependency for simple encoding
- Manual base64 implementation - rejected: error-prone, not optimized

### File Handling Strategy

**Decision**: Stream files in chunks for memory efficiency

**Rationale**:
- Handles large files (1GB+) without loading entire file into memory
- Chunks of 64KB-1MB provide good throughput
- Prevents OOM errors on resource-constrained systems

**Implementation approach**:
```python
# Read input file in binary chunks
# Encode each chunk to base64
# Write to output file
# For splitting: track size and rotate output files
```

### Output Naming Convention

**Decision**: Use `{original_name}_base64.txt` pattern

**Rationale**:
- Clear indication of file content
- Preserves original filename for traceability
- Simple `.txt` extension for text-based base64 content
- Split files use `{original_name}_base64_split_N.txt` pattern

### CLI Framework

**Decision**: Use Typer (consistent with existing ADO CLI)

**Rationale**:
- Project already uses Typer for ADO CLI
- Type hints provide automatic validation
- Built-in help generation
- Cross-platform support

### Error Handling Strategy

**Decision**: Use Typer's exit with error messages

**Rationale**:
- Consistent with existing CLI patterns
- Clear error messages guide users
- Proper exit codes for scripting

**Error scenarios to handle**:
1. File not found → Exit code 1, message: "Error: File not found: {path}"
2. Path is directory → Exit code 1, message: "Error: Path is a directory: {path}"
3. Invalid split size → Typer validates (must be positive integer)
4. Permission denied → Exit code 1, message: "Error: Permission denied: {path}"
5. Disk full → Exit code 1, message: "Error: Insufficient disk space"

### Split File Logic

**Decision**: Split by byte count of base64 output

**Rationale**:
- User specifies split size in bytes
- Split occurs after complete base64 lines (multiples of 76 chars typical)
- Ensures each split file is valid base64 (no partial encoding)

**Algorithm**:
1. Encode input file to base64
2. Write to main output file `{name}_base64.txt`
3. If `--split` provided:
   - Create split files `{name}_base64_split_1.txt`, etc.
   - Each split file contains up to split_size bytes
   - Last file may be smaller (remainder)

## Dependencies

**Required** (standard library):
- `base64` - Base64 encoding
- `pathlib` - Cross-platform path handling
- `os` - File operations, disk space checks

**Required** (project):
- `typer` - CLI framework (already in project)

**No new external dependencies needed**.

## Testing Strategy

**Integration tests** using Typer's CliRunner:
1. Test encoding simple text file
2. Test encoding binary file
3. Test split functionality
4. Test error cases (missing file, invalid args)
5. Test edge cases (empty file, file with special characters)

**Test fixtures**:
- Create temporary files in tests
- Clean up after each test
- Mock file system where appropriate

## Performance Considerations

**Benchmark targets** (based on SC-003):
- 100MB file: encode in < 5 seconds
- 1GB file: encode in < 60 seconds

**Optimization strategies**:
- Stream files in 1MB chunks
- Avoid string concatenation in loops
- Use `pathlib` for efficient path operations
- No progress bar needed (simple tool expectation)

## Security Considerations

**None specific** - This is a file encoding tool:
- No network access
- No authentication
- File permissions respected (os-level)
- Input validation prevents path traversal (pathlib handles this)

## Open Questions (Resolved)

None - all clarifications completed in `/speckit.clarify` phase.
