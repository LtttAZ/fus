# Research: ADO WIQL Query Management

**Feature**: ADO WIQL Query Management
**Date**: 2026-02-22
**Status**: Complete

## Technical Decisions

### Alias Storage Mechanism

**Decision**: Extend existing SQLite database with `wiql_aliases` table

**Rationale**:
- Consistent with existing repository cache pattern in 001-ado-cli
- SQLite provides ACID guarantees for alias uniqueness
- Single database file for all ADO CLI data
- Easier querying and management than YAML nested structures
- No risk of corrupting existing config file

**Schema**:
```sql
CREATE TABLE wiql_aliases (
    alias TEXT PRIMARY KEY,
    query_id TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Alternatives considered**:
- YAML config extension (wiql.aliases section): Simpler but harder to enforce uniqueness, pollutes config file
- Separate JSON file: Adds another file to manage, less consistent

### WIQL Query Execution API

**Decision**: Use azure-devops SDK `WorkItemTrackingClient.query_by_id()`

**Rationale**:
- Official Microsoft SDK already used in project
- `query_by_id()` method accepts saved query GUID and returns work items
- Handles pagination, authentication, error handling
- Strongly-typed response objects

**Key Component**:
- `azure.devops.v7_0.work_item_tracking.work_item_tracking_client.WorkItemTrackingClient`
- Method: `query_by_id(query_id, top=None)`

**Authentication**: Reuse existing BasicAuthentication with PAT from ADO_PAT

### Work Item Display Columns

**Decision**: Default columns - ID, Title, Type, State, Assigned To

**Rationale**:
- These fields provide essential context for most queries
- Consistent with Azure DevOps web interface default view
- Configurable via config (wiql.columns) following existing pattern

**Configurable Fields**:
- id (required)
- title (required)
- type (Bug, Task, User Story, etc.)
- state (Active, Resolved, Closed, etc.)
- assigned_to (display name)
- created_date
- changed_date

### Alias Naming Constraints

**Decision**: Alphanumeric with hyphens and underscores, max 50 characters

**Rationale**:
- Easy to type on command line
- No spaces (avoids quoting issues)
- Common pattern for CLI aliases
- 50 chars is generous but prevents abuse

**Validation Pattern**: `^[a-zA-Z0-9_-]{1,50}$`

**Reserved names**: None (users can use any valid pattern)

### Query ID Validation

**Decision**: Validate UUID format before API call

**Rationale**:
- Fail fast with clear error message
- Avoids unnecessary API calls
- Azure DevOps uses standard GUID format

**Validation**: Python `uuid.UUID()` constructor - validates 36-character format with hyphens

### Default Result Limit

**Decision**: Default `--top` value of 50 work items

**Rationale**:
- Balances usefulness with performance
- Most daily queries don't need more than 50 items
- User can override with `--top` flag
- Prevents overwhelming output for large queries

## Dependencies

All dependencies already available from 001-ado-cli:
- ✅ Typer (CLI framework)
- ✅ azure-devops (ADO API SDK)
- ✅ rich (table output)
- ✅ pytest (testing)
- ✅ sqlite3 (standard library for storage)

**No new dependencies required** - feature builds entirely on existing stack.

## Integration with Existing Code

### Extending AdoConfig

Add wiql-specific properties to existing `AdoConfig` class:
```python
@property
def wiql_columns(self) -> list[str]:
    """Get columns for wiql query results."""
    return self._data.get("wiql", {}).get("columns", ["id", "title", "type", "state", "assigned_to"])
```

### Extending AdoClient

Add query execution method to existing `AdoClient` class:
```python
def execute_query_by_id(self, query_id: str, top: int = 50) -> list[WorkItem]:
    """Execute a saved WIQL query by ID."""
    wit_client = self._connection.clients.get_work_item_tracking_client()
    # Execute query and return work items
```

## Open Questions Resolved

1. **Alias storage format**: SQLite table (not YAML config) - cleaner separation, ACID guarantees
2. **Query execution method**: SDK's `query_by_id()` - official, well-documented
3. **Default columns**: ID, Title, Type, State, Assigned To - standard ADO view
4. **Alias validation**: Alphanumeric + hyphens/underscores, max 50 chars - CLI-friendly
5. **Result limit**: Default 50 items - balances usefulness with performance

## References

**Azure DevOps SDK**:
- [WorkItemTrackingClient Documentation](https://github.com/microsoft/azure-devops-python-api)
- [Azure DevOps REST API - Queries](https://learn.microsoft.com/en-us/rest/api/azure/devops/wit/queries/)

**Existing Project Patterns**:
- `specs/001-ado-cli/research.md` - ADO API client, SQLite storage
- `src/common/ado_client.py` - Existing client implementation
- `src/common/ado_repo_db.py` - Existing SQLite pattern
