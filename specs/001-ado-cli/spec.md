# Feature Specification: Azure DevOps CLI Automation

**Feature Branch**: `001-ado-cli`
**Created**: 2026-02-22
**Status**: Draft
**Input**: User description: "Build CLIs to automate manual work in daily tasks. Reduce clicking buttons and waiting for ui to load. automate daily tasks that requires navigating to multiple sites (process simplification). start with Azure DevOps, CLI name is ado."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Quick Repository Navigation (Priority: P1)

As a developer, I want to open my current repository in Azure DevOps web interface directly from the command line so that I can skip manually navigating to the site and searching for my repo.

**Why this priority**: This is the most fundamental automation task - eliminating the repetitive "navigate to ADO, find my repo" workflow that developers perform multiple times daily. It requires minimal configuration and provides immediate value.

**Independent Test**: Can be tested by running `ado repo browse` from a git repository with an Azure DevOps remote. The system should open the browser to the correct repository page without requiring manual navigation.

**Acceptance Scenarios**:

1. **Given** I am in a git repository with an Azure DevOps remote, **When** I run `ado repo browse`, **Then** my default browser opens to the repository's main page in Azure DevOps
2. **Given** I am in a git repository with an Azure DevOps remote, **When** I run `ado repo browse --branch`, **Then** the browser opens to the current branch's page
3. **Given** I am in a directory without a git repository, **When** I run `ado repo browse`, **Then** I receive a clear error message explaining that no git repository was found
4. **Given** I am in a git repository without an Azure DevOps remote, **When** I run `ado repo browse`, **Then** I receive a clear error message explaining that no Azure DevOps remote was found

---

### User Story 2 - Work Item Quick Access (Priority: P2)

As a developer, I want to open a specific work item in Azure DevOps by its ID from the command line so that I can skip the "search for work item" workflow when I already know the ID from commit messages or discussions.

**Why this priority**: Work item IDs are commonly referenced in commit messages, pull requests, and team discussions. Being able to jump directly to a work item by ID saves significant time compared to using the ADO search functionality.

**Independent Test**: Can be tested by running `ado workitem browse 1234` with a configured ADO organization. The system should open the browser to work item #1234 directly.

**Acceptance Scenarios**:

1. **Given** I have configured my ADO organization and project, **When** I run `ado workitem browse 1234`, **Then** my browser opens to work item #1234
2. **Given** I have configured my ADO organization and project, **When** I run `ado wi browse 1234` (using the alias), **Then** my browser opens to work item #1234
3. **Given** I have not configured my ADO organization, **When** I run `ado workitem browse 1234`, **Then** I receive a clear error message explaining how to configure the organization using `ado config set --org <org>`
4. **Given** I have configured my ADO organization, **When** I run `ado workitem browse` without providing a work item ID, **Then** I receive a helpful error message indicating that a work item ID is required

---

### User Story 3 - Configuration Management (Priority: P3)

As a developer working with multiple Azure DevOps organizations or projects, I want to configure my default organization, project, and server settings so that I don't have to specify them for every command.

**Why this priority**: While configuration is essential for other features to work, it's not the primary value driver. Users need to set this up once before they can use work item features, but it doesn't directly save time like the browsing features do.

**Independent Test**: Can be tested by running `ado config set --org myorg --project myproject` and then verifying that subsequent commands use these defaults without requiring the parameters.

**Acceptance Scenarios**:

1. **Given** I have not previously configured ADO settings, **When** I run `ado config set --org myorg`, **Then** the organization is saved as the default for future commands
2. **Given** I have existing ADO configuration, **When** I run `ado config set --project newproject`, **Then** only the project is updated and other settings (org, server) are preserved
3. **Given** I have configured ADO settings, **When** I run `ado config set --org neworg`, **Then** the new organization replaces the previous one in the configuration
4. **Given** I have not configured a server URL, **When** I use commands that require server information, **Then** the system defaults to `https://dev.azure.com` (Azure DevOps Services)

---

### Edge Cases

- What happens when the Azure DevOps server is unreachable? The browser will handle the error, but the CLI should still launch it correctly.
- How does the system handle work item IDs that don't exist? The CLI opens the URL correctly; ADO web interface shows the "not found" error.
- What happens when git remote URL format is unexpected? The CLI should handle both HTTPS and SSH formats and provide clear error messages for unsupported formats.
- How are credentials handled? The CLI does not store credentials; it relies on the user's existing browser session with Azure DevOps.
- What if the user has multiple remotes? The CLI should prefer "origin" and provide a way to specify which remote to use.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST provide a CLI command `ado repo browse` that opens the current git repository in Azure DevOps web interface
- **FR-002**: The system MUST parse Azure DevOps git remote URLs in both HTTPS and SSH formats
- **FR-003**: The system MUST provide a CLI command `ado workitem browse <id>` that opens a specific work item by ID
- **FR-004**: The system MUST support `ado wi browse` as an alias for `ado workitem browse`
- **FR-005**: The system MUST provide a CLI command `ado config set` to store default configuration (organization, project, server)
- **FR-006**: The system MUST persist configuration across CLI invocations
- **FR-007**: The system MUST support both Azure DevOps Services (cloud) and Azure DevOps Server (on-premises) via the server configuration
- **FR-008**: The system MUST default to `https://dev.azure.com` when no server is configured
- **FR-009**: The system MUST validate that required configuration (organization) is present before executing commands that need it
- **FR-010**: The system MUST provide clear, actionable error messages when configuration is missing or invalid

### Key Entities

- **Configuration**: User's Azure DevOps settings including organization name, project name, and server URL
- **Git Remote**: The git remote URL used to derive the repository path in Azure DevOps
- **Work Item**: An Azure DevOps work item identified by a numeric ID

## Assumptions

- Users have already authenticated with Azure DevOps in their web browser; the CLI does not handle authentication
- Users have git installed and are working within git repositories when using repo-related commands
- The CLI targets developers who are comfortable with command-line interfaces
- Azure DevOps organization and project names follow standard naming conventions

## Clarifications

### Session 2026-02-22

- **Q**: Where should configuration be stored - globally per user or per repository? → **A**: Global configuration stored in user's home directory (Option A). Configuration applies across all repositories the user works with.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can open their repository in Azure DevOps in under 5 seconds (compared to 30+ seconds for manual navigation)
- **SC-002**: Users can access a specific work item by ID in under 5 seconds from the command line
- **SC-003**: Configuration is persisted and survives across terminal sessions and system restarts
- **SC-004**: Error messages clearly explain what is wrong and how to fix it (measured by user not needing to consult documentation for common errors)
- **SC-005**: The CLI supports both Azure DevOps Services (cloud) and Azure DevOps Server (on-premises) without code changes
