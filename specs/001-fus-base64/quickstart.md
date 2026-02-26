# Quickstart Guide: FUS Base64 Encoder

**Feature**: FUS Base64 Encoder
**Date**: 2026-02-26

## Installation

The `fus` command is part of the fus CLI suite. Ensure you have:

1. Python 3.13.2 installed
2. Poetry dependencies installed: `poetry install`
3. The CLI is available via:
   - `poetry run python src/cli/fus.py [args]` (from project root)
   - Or use the wrapper script if configured in PATH

## Basic Usage

### Encode a File

Encode any file to base64 format:

```bash
fus base64 -f myfile.txt
```

**Output:**
- Creates `myfile_base64.txt` in the same directory

### Encode with Splitting

Split large base64 output into smaller chunks:

```bash
fus base64 -f largefile.bin --split 4000
```

**Output:**
- Creates `largefile_base64.txt` (complete encoding)
- Creates `largefile_base64_split_1.txt`, `largefile_base64_split_2.txt`, etc.
- Each split file is at most 4000 bytes

## Examples

### Example 1: Simple Text File

```bash
# Create a test file
echo "Hello, World!" > greeting.txt

# Encode it
fus base64 -f greeting.txt

# Output: greeting_base64.txt containing:
# SGVsbG8sIFdvcmxkIQ==
```

### Example 2: Binary File

```bash
# Encode an image
fus base64 -f photo.png

# Output: photo_base64.txt
```

### Example 3: Split for Email Attachments

Many email systems have size limits. Split large files:

```bash
# Split into ~1MB chunks (1048576 bytes)
fus base64 -f large-document.pdf --split 1048576

# Output:
# - large-document_base64.txt (complete)
# - large-document_base64_split_1.txt (~1MB)
# - large-document_base64_split_2.txt (~1MB)
# - large-document_base64_split_3.txt (remainder)
```

### Example 4: Batch Processing

Encode multiple files:

```bash
for file in *.txt; do
    fus base64 -f "$file"
done
```

## Common Use Cases

### Transfer Binary Data as Text

Base64 encoding converts binary data to text-safe characters:

```bash
# Encode a binary file for safe copying
fus base64 -f app-binary.exe

# Now app-binary_base64.txt can be copied via text-only channels
```

### Embed Files in Configurations

Many configuration formats support base64-encoded data:

```bash
# Encode certificate for embedding
fus base64 -f certificate.pem

# Use certificate_base64.txt content in your config
```

### Work Around Size Limitations

Split files to work within system limits:

```bash
# Database has 4KB field limit
fus base64 -f data.json --split 4096

# Upload each split file separately
```

## Error Handling

### File Not Found

```bash
fus base64 -f missing.txt
# Error: File not found: missing.txt
```

### Permission Denied

```bash
fus base64 -f /root/secret.txt
# Error: Permission denied: /root/secret.txt
```

### Invalid Split Size

```bash
fus base64 -f file.txt --split 0
# Error: --split must be a positive integer
```

## Tips

1. **Output Location**: Output files are always created in the same directory as the input file
2. **Overwriting**: Existing output files are overwritten with a warning
3. **Empty Files**: Encoding an empty file creates an empty output file
4. **Large Files**: The tool streams large files efficiently without loading them entirely into memory
5. **Binary Safe**: Works with any file type - text, binary, images, etc.

## Getting Help

```bash
# General help
fus --help

# Base64 command help
fus base64 --help
```
