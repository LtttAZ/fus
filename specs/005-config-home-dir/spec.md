# Feature Specification: Config Files in Home Directory

**Feature Branch**: `005-config-home-dir`
**Created**: 2026-02-22
**Status**: Draft
**Input**: User description: "ado config files should be in ~/.fus/, use user home. same for Windows, MacOS, Linux"

## User Scenarios & Testing

### User Story 1 - Unified Config Location (Priority: P1)

As a user, I want all ADO CLI configuration files to be stored in a single, predictable location (`~/.fus/`) across all operating systems, so that I can easily find, backup, and manage my configuration files regardless of which platform I'm using.

**Why this priority**: A unified config location improves user experience by providing consistency across platforms. It eliminates confusion about where config files are stored and makes it easier for users to manage their settings.

**Independent Test**: Can be tested by running `ado config init` and verifying the config file is created in `~/.fus/ado.yaml` on all platforms.

**Acceptance Scenarios**:

1. **Given** a user runs `ado config init` on any platform, **When** the command executes, **Then** the config file is created at `~/.fus/ado.yaml`
2. **Given** a user has an existing config at the old platform-specific location, **When** they run any config command, **Then** the system only uses the new `~/.fus/` location (old configs are ignored)
3. **Given** a user on Windows, **When** they check their config location, **Then** it is at `%USERPROFILE%\.fus\ado.yaml`

---

### User Story 2 - Cross-Platform Consistency (Priority: P1)

As a developer who works across multiple operating systems, I want the config directory path to follow the same pattern on Windows, macOS, and Linux, so that I can use the same documentation and scripts regardless of platform.

**Why this priority**: Cross-platform consistency reduces documentation complexity and user confusion. It aligns with modern CLI tools that use home-directory-based configs.

**Independent Test**: Can be tested by verifying the config path resolves to the home directory on all three platforms.

**Acceptance Scenarios**:

1. **Given** a user on macOS, **When** they run a config command, **Then** the config is read from `~/.fus/ado.yaml`
2. **Given** a user on Linux, **When** they run a config command, **Then** the config is read from `~/.fus/ado.yaml`
3. **Given** a user on Windows, **When** they run a config command, **Then** the config is read from `%USERPROFILE%\.fus\ado.yaml`

---

## Clarifications

### Session 2026-02-22

- Q: How should the system handle existing configs at the old platform-specific location? → A: Use new location exclusively, ignore old config files (user must migrate manually)

### Edge Cases

- **Resolved**: The system uses the new `~/.fus/` location exclusively. Old config files at platform-specific locations are ignored. Users must manually migrate if needed.
- What happens when the `~/.fus/` directory doesn't exist? (Auto-created per FR-002)
- How does the system handle permission issues when creating the directory? (Clear error message per FR-005)
- What if a user has configs in both locations? (Only new location is used)

## Requirements

### Functional Requirements

- **FR-001**: The system MUST store all ADO CLI configuration files in `~/.fus/` directory (or `%USERPROFILE%\.fus\` on Windows)
- **FR-002**: The system MUST create the `~/.fus/` directory automatically if it doesn't exist
- **FR-003**: The system MUST use the same relative path structure across all platforms (Windows, macOS, Linux)
- **FR-004**: The system MUST resolve the home directory using the user's home directory path (e.g., `~` on Unix, `%USERPROFILE%` on Windows)
- **FR-005**: The system MUST provide clear error messages if the directory cannot be created due to permissions
- **FR-006**: The config file path MUST be `~/.fus/ado.yaml` on all platforms
- **FR-007**: The system MUST NOT read from or migrate old platform-specific config locations (e.g., `%LOCALAPPDATA%\fus\` on Windows, `~/.config/fus/` on Linux, `~/Library/Application Support/fus/` on macOS)

### Key Entities

- **Config Directory**: `~/.fus/` - The unified location for all fus CLI configuration files
- **Config File**: `~/.fus/ado.yaml` - The ADO CLI configuration file
- **Home Directory**: The user's home directory path (platform-specific resolution)

## Success Criteria

### Measurable Outcomes

- **SC-001**: Config files are stored in `~/.fus/` on macOS and Linux
- **SC-002**: Config files are stored in `%USERPROFILE%\.fus\` on Windows
- **SC-003**: All 212+ existing tests pass with the new config location
- **SC-004**: Users can locate their config files using a consistent path pattern across platforms
- **SC-005**: The directory is created automatically when first needed
- **SC-006**: Old platform-specific config locations are not used (clean break approach)
