# Data Model: Config Format Refactor to YAML Native Lists

**Feature**: 004-config-yaml-list

## Configuration File Structure

### Before (Current)

```yaml
server: https://dev.azure.com
org: MyOrg
project: MyProject
repo:
  columns: "id,name"
  column-names: "ID,Name"
  open: true
build:
  columns: "id,build_number,status,result"
  column-names: "Build ID,Number,Status,Result"
  open: true
  top: 50
wiql:
  columns: "id,title,type,state,assigned_to"
  column-names: "ID,Title,Type,State,Assigned"
  open: true
  top: 50
```

### After (New Format)

```yaml
server: https://dev.azure.com
org: MyOrg
project: MyProject
repo:
  columns: [id, name]
  column-names: [ID, Name]
  open: true
build:
  columns: [id, build_number, status, result]
  column-names: [Build ID, Number, Status, Result]
  open: true
  top: 50
wiql:
  columns: [id, title, type, state, assigned_to]
  column-names: [ID, Title, Type, State, Assigned]
  open: true
  top: 50
```

## Entities

### ConfigValue

Represents a configuration value that can be stored as either a list or legacy string format.

| Attribute | Type | Description |
|-----------|------|-------------|
| raw_value | Union[list, str, None] | The raw value from YAML file |
| normalized | list[str] | Always returns a list |

**Behavior**:
- If `raw_value` is a list → return as-is
- If `raw_value` is a string (legacy) → split by comma and strip whitespace
- If `raw_value` is None → return default list

### RepoConfig (Updated)

| Property | Return Type | Storage Format |
|----------|-------------|----------------|
| columns | list[str] | YAML list `[id, name]` |
| column_names | list[str] | YAML list `[ID, Name]` |
| open | bool | Scalar `true`/`false` |

### BuildConfig (Updated)

| Property | Return Type | Storage Format |
|----------|-------------|----------------|
| columns | list[str] | YAML list |
| column_names | list[str] | YAML list |
| open | bool | Scalar |
| top | int | Scalar |

### WiqlConfig (Updated)

| Property | Return Type | Storage Format |
|----------|-------------|----------------|
| columns | list[str] | YAML list |
| column_names | list[str] | YAML list |
| open | bool | Scalar |
| top | int | Scalar |

## Validation Rules

### Column Count Validation

**Rule**: The count of `columns` must equal the count of `column_names`

**When validated**:
- At CLI level when both are provided in the same command
- Error message: "Error: Column count mismatch: X columns but Y column names"

### Empty List Validation

**Rule**: Empty lists are rejected

**When validated**:
- At CLI level before saving
- Error message: "Error: At least one column is required"

## State Transitions

### Config Read Flow

1. Read YAML file
2. For each list value (columns, column-names):
   - If value is list → use directly
   - If value is string → split by comma
   - If value is missing → use defaults
3. Return normalized list

### Config Write Flow

1. CLI receives multiple `--columns` options → produces list
2. CLI validates:
   - List is not empty
   - Count matches column-names (if both provided)
3. Config written as YAML native list

## Default Values

| Config Section | Property | Default Value |
|----------------|----------|---------------|
| repo | columns | `[id, name]` |
| repo | column-names | `[repo_id, repo_name]` |
| repo | open | `true` |
| build | columns | `[id, build_number, status, result, definition.name, source_branch, queue_time, finish_time]` |
| build | column-names | `["Build ID", Number, Status, Result, Pipeline, Branch, Queued, Finished]` |
| build | open | `true` |
| build | top | `50` |
| wiql | columns | `[id, title, type, state, assigned_to]` |
| wiql | column-names | `[ID, Title, Type, State, Assigned]` |
| wiql | open | `true` |
| wiql | top | `50` |
