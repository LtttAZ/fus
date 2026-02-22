# Feature Specification: ADO WIQL Query Management

**Feature Branch**: `002-ado-wiql`
**Created**: 2026-02-22
**Status**: Draft
**Input**: User description: "add new command `ado wiql` wiql stands for ADO's workitem query language. User can manage their query id. query id must have a unique alias. and user must use this alias to query their workitem. e.g. `ado wiql --alias=<alias>`"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Save WIQL Queries with Aliases (Priority: P1)

As a developer, I want to save frequently used Azure DevOps query IDs with memorable aliases so that I don't have to remember long query IDs or navigate through the ADO UI to find them.

**Why this priority**: Developers often use the same set of queries repeatedly (e.g., "my active bugs", "sprint backlog", "code review items"). Saving these with short aliases eliminates the friction of finding query IDs in the ADO web interface.

**Independent Test**: Can be tested by running `ado wiql save --alias mybugs --query-id <guid>` and verifying the alias is stored persistently. This delivers value even without executing queries.

**Acceptance Scenarios**:

1. **Given** I have a valid Azure DevOps query ID, **When** I run `ado wiql save --alias mybugs --query-id 12345678-1234-1234-1234-123456789abc`, **Then** the alias is saved and can be listed later
2. **Given** I have saved a query alias, **When** I run `ado wiql list`, **Then** the saved alias and query ID are displayed
3. **Given** I try to save an alias that already exists, **When** I run `ado wiql save --alias mybugs --query-id <different-id>`, **Then** I receive an error indicating the alias already exists
4. **Given** I have a saved alias I no longer need, **When** I run `ado wiql remove --alias mybugs`, **Then** the alias is removed from storage

---

### User Story 2 - Execute Saved WIQL Queries (Priority: P2)

As a developer, I want to execute a saved WIQL query using its alias and see the results so that I can quickly check work items matching my predefined queries without opening the browser.

**Why this priority**: After saving queries (P1), the primary value is executing them to get work item results. This bridges saved aliases to actionable work item lists, saving time compared to opening ADO and navigating to saved queries.

**Independent Test**: Can be tested by saving an alias (or pre-populating config), setting ADO_PAT, and running `ado wiql --alias mybugs`. The system should display work items matching the query.

**Acceptance Scenarios**:

1. **Given** I have saved an alias "mybugs" and set ADO_PAT environment variable, **When** I run `ado wiql --alias mybugs`, **Then** a table of work items matching the query is displayed
2. **Given** I try to use an alias that doesn't exist, **When** I run `ado wiql --alias nonexistent`, **Then** I receive an error message listing available aliases
3. **Given** I have query results displayed, **When** I add `--open` flag, **Then** I can select a work item to open in browser
4. **Given** I have query results displayed, **When** the results exceed one page, **Then** I can use `--top` to limit results

---

### User Story 3 - Execute Ad-hoc WIQL Queries (Priority: P3)

As a developer, I want to execute a WIQL query directly by providing the query ID without saving it as an alias so that I can run one-off queries without cluttering my saved aliases.

**Why this priority**: Sometimes developers need to run a query once or test a query before deciding to save it. This provides flexibility without requiring the save-then-execute workflow.

**Independent Test**: Can be tested by running `ado wiql --query-id <guid>` directly. The system should display work items without requiring a saved alias.

**Acceptance Scenarios**:

1. **Given** I have a valid query ID and ADO_PAT set, **When** I run `ado wiql --query-id 12345678-1234-1234-1234-123456789abc`, **Then** work items matching the query are displayed
2. **Given** I provide both alias and query-id, **When** I run `ado wiql --alias mybugs --query-id <guid>`, **Then** the alias takes precedence or an error indicates conflicting options
3. **Given** I provide neither alias nor query-id, **When** I run `ado wiql`, **Then** I receive an error indicating that either --alias or --query-id is required

---

### Edge Cases

- What happens when the saved query ID doesn't exist in Azure DevOps? The CLI shows a clear error from the ADO API response.
- What happens when ADO_PAT is not set? The CLI shows a clear error explaining that ADO_PAT environment variable is required for WIQL queries.
- How does the system handle duplicate aliases? Aliases must be unique; attempting to save a duplicate shows an error.
- What happens if the query returns no work items? The CLI displays a friendly "No work items found" message.
- How are very long query results handled? Use `--top` parameter to limit results; default to a reasonable limit (e.g., 50).
- What if the query ID is malformed? The CLI validates UUID format and shows a clear error before calling the API.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST provide `ado wiql save --alias <name> --query-id <guid>` command to save query aliases
- **FR-002**: The system MUST provide `ado wiql list` command to display all saved aliases with their query IDs
- **FR-003**: The system MUST provide `ado wiql remove --alias <name>` command to delete saved aliases
- **FR-004**: The system MUST provide `ado wiql --alias <name>` command to execute a saved query and display results
- **FR-005**: The system MUST provide `ado wiql --query-id <guid>` command to execute ad-hoc queries without saving
- **FR-006**: The system MUST validate that alias names are unique across all saved queries
- **FR-007**: The system MUST validate that query IDs are valid UUID format before calling the API
- **FR-008**: The system MUST read Personal Access Token from `ADO_PAT` environment variable for WIQL API operations
- **FR-009**: The system MUST display work item results in a formatted table with configurable columns
- **FR-010**: The system MUST persist saved aliases across CLI invocations
- **FR-011**: The system MUST support `--top` parameter to limit the number of work items returned
- **FR-012**: The system MUST support `--open` flag to allow interactive opening of work items from results
- **FR-013**: The system MUST require either `--alias` or `--query-id` parameter when executing queries

### Key Entities

- **WIQL Query**: A Work Item Query Language query stored in Azure DevOps, identified by a GUID
- **Query Alias**: A user-defined short name (e.g., "mybugs", "sprint-backlog") mapped to a WIQL query ID
- **Work Item**: An Azure DevOps work item returned by executing a WIQL query
- **Alias Store**: Local storage for alias-to-query-ID mappings (extends existing config or separate storage)

## Assumptions

- Users have existing WIQL queries saved in Azure DevOps that they want to access via CLI
- Users have a Personal Access Token with "Work Items: Read" scope for querying work items
- Query aliases are personal to the user (not shared across team members)
- The WIQL query must already exist in Azure DevOps; the CLI does not create or modify queries
- Users are familiar with basic WIQL concepts (they have already created queries in the ADO web interface)

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can save a query alias in under 5 seconds
- **SC-002**: Users can execute a saved query and see results in under 5 seconds
- **SC-003**: Users can list all saved aliases in under 2 seconds
- **SC-004**: Error messages clearly explain validation failures (duplicate alias, invalid query ID format, missing ADO_PAT)
- **SC-005**: Query results display within 3 seconds for queries returning up to 50 work items
- **SC-006**: Alias storage persists across system restarts and terminal sessions
