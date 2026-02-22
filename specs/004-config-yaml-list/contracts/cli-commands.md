# CLI Command Contracts: Config Format Refactor

**Feature**: 004-config-yaml-list

## Changed Commands

### `ado config init`

**Behavior Change**: Generates config file with YAML native lists instead of comma-separated strings.

**Before**:
```yaml
repo:
  columns: "id,name"
  column-names: "repo_id,repo_name"
```

**After**:
```yaml
repo:
  columns: [id, name]
  column-names: [repo_id, repo_name]
```

---

### `ado repo config`

**Syntax Change**: Accepts multiple `--columns` and `--column-names` options.

**Before**:
```bash
ado repo config --columns "id,name" --column-names "ID,Name"
```

**After**:
```bash
ado repo config --columns id --columns name --column-names ID --column-names Name
```

**Exit Codes**:
- `0`: Success
- `1`: Validation error (empty list, count mismatch)

**Error Messages**:
- Empty columns: "Error: At least one column is required"
- Count mismatch: "Error: Column count mismatch: X columns but Y column names"

---

### `ado build config`

**Syntax Change**: Accepts multiple `--columns` and `--column-names` options.

**Before**:
```bash
ado build config --columns "id,build_number" --column-names "ID,Number"
```

**After**:
```bash
ado build config --columns id --columns build_number --column-names ID --column-names Number
```

**Exit Codes**:
- `0`: Success
- `1`: Validation error

---

### `ado wiql config`

**Syntax Change**: Accepts multiple `--columns` and `--column-names` options.

**Before**:
```bash
ado wiql config --columns "id,title" --column-names "ID,Title"
```

**After**:
```bash
ado wiql config --columns id --columns title --column-names ID --column-names Title
```

**Exit Codes**:
- `0`: Success
- `1`: Validation error

---

## Backward Compatibility

### Reading Old Configs

Config classes support reading both formats:
- **YAML lists**: Used directly
- **Comma-separated strings**: Split by comma and normalized to list

**No user action required** - existing configs continue to work.

### Writing Configs

All new writes use YAML native list format. First write operation on an old config will:
1. Read existing config (supporting both formats)
2. Apply updates
3. Write back using YAML native list format

---

## Implementation Notes

- Use Typer's `List[str]` type annotation for multiple option support
- Config class properties handle format detection and normalization
- CLI validation occurs before config write
- PyYAML handles list serialization automatically
