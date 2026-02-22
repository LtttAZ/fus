# Quickstart: ADO WIQL Query Management

**Version**: 1.0.0

## Prerequisites

Before using `ado wiql` commands, ensure you have:

1. **ADO CLI configured**: Run `ado config set --org <org> --project <project>`
2. **Personal Access Token set**: `export ADO_PAT="your-token"` (needs "Work Items: Read" scope)
3. **Existing WIQL queries**: Queries must be created in Azure DevOps web interface first

## Finding Your Query ID

To save a query alias, you need the query's GUID from Azure DevOps:

1. Go to Azure DevOps → Boards → Queries
2. Open the query you want to save
3. Look at the URL: `https://dev.azure.com/{org}/{project}/_queries/query/{query-id}`
4. Copy the GUID from the URL

## Basic Usage

### Save a Query Alias

```bash
# Save your "Active Bugs" query with alias "mybugs"
ado wiql save --alias mybugs --query-id a1b2c3d4-e5f6-7890-abcd-ef1234567890

# Save your "Sprint Backlog" query
ado wiql save --alias sprint --query-id b2c3d4e5-f6a7-8901-bcde-f12345678901
```

### List Saved Aliases

```bash
ado wiql list
```

Output:

```
Alias    Query ID                              Created At
-------  ------------------------------------  -------------------
mybugs   a1b2c3d4-e5f6-7890-abcd-ef1234567890  2026-02-22 10:30:00
sprint   b2c3d4e5-f6a7-8901-bcde-f12345678901  2026-02-22 11:15:00
```

### Execute a Saved Query

```bash
# Run the "mybugs" query
ado wiql --alias mybugs

# Limit to 10 results
ado wiql --alias mybugs --top 10

# Interactive mode - select work item to open
ado wiql --alias mybugs --open
```

### Execute an Ad-hoc Query

```bash
# Run a query directly without saving
ado wiql --query-id a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

### Remove a Saved Alias

```bash
ado wiql remove --alias mybugs
```

## Common Workflows

### Daily Standup

```bash
# Quick check of your active items
ado wiql --alias mybugs --top 5

# Open specific item for discussion
ado wiql --alias mybugs --open
# Enter number from table to open in browser
```

### Sprint Planning

```bash
# View sprint backlog
ado wiql --alias sprint

# Check unassigned items
ado wiql save --alias unassigned --query-id <unassigned-query-id>
ado wiql --alias unassigned
```

### Managing Multiple Queries

```bash
# Organize queries by team/project
ado wiql save --alias team-bugs --query-id <guid>
ado wiql save --alias team-tasks --query-id <guid>
ado wiql save --alias my-prs --query-id <guid>

# List all for reference
ado wiql list
```

## Configuration

### Customize Display Columns

```bash
# Show only ID, Title, and State
ado config set --wiql.columns id,title,state

# Customize column headers
ado config set --wiql.column-names "ID,Description,Status"
```

### Set Default Result Limit

```bash
# Default to 25 items instead of 50
ado config set --wiql.top 25
```

### Enable Default Interactive Mode

```bash
# Always prompt to open after query (unless --no-open)
ado config set --wiql.open true
```

## Troubleshooting

### "ADO_PAT environment variable not set"

```bash
# Linux/macOS/Git Bash
export ADO_PAT="your-personal-access-token"

# Windows Command Prompt
set ADO_PAT=your-personal-access-token

# Windows PowerShell
$env:ADO_PAT="your-personal-access-token"
```

### "Alias 'X' already exists"

Choose a different alias or remove the existing one:

```bash
ado wiql remove --alias X
ado wiql save --alias X --query-id <new-guid>
```

### "Query not found in Azure DevOps"

The query may have been deleted or the GUID is incorrect. Verify in Azure DevOps:

1. Go to Boards → Queries
2. Check if the query still exists
3. Copy the correct GUID from the URL

### "No work items found"

The query executed successfully but returned no results. This is normal behavior for queries with no matching work items.

### Invalid Query ID Format

Query IDs must be valid GUIDs (36 characters with hyphens):

```bash
# Valid
ado wiql save --alias test --query-id a1b2c3d4-e5f6-7890-abcd-ef1234567890

# Invalid - will show validation error
ado wiql save --alias test --query-id not-a-valid-guid
```

## Getting Help

```bash
# Show general help
ado wiql --help

# Show command-specific help
ado wiql save --help
ado wiql list --help
ado wiql remove --help
```
