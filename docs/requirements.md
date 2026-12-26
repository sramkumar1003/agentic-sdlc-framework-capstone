# Requirements: Automated Documentation Sync

## Status

Approved; implementation is in progress. Requirements marked **Deferred** remain unresolved and must not be inferred.

## Functional Requirements

| ID | Requirement | Status | Traceability |
|---|---|---|---|
| FR-001 | The application detects pushes and initiates documentation synchronization. | Confirmed | SRC-001 |
| FR-002 | Synchronization runs for the repository that received the push. | Confirmed | SRC-002 |
| FR-003 | Documentation changes are delivered through a pull request for human review. | Confirmed | SRC-003 |
| FR-004 | The application integrates with Atlassian Cloud Jira using API-token authentication. | Confirmed | SRC-004 |
| FR-005 | Jira issue key is used to match a Jira issue with an existing Confluence page. | Confirmed | SRC-005 |
| FR-006 | A Confluence page is created when no matching page exists. | Confirmed | SRC-006 |
| FR-007 | Manual Confluence content outside managed sections is preserved. | Confirmed | SRC-007 |
| FR-008 | Synchronization runs for pushes to all branches. | Confirmed | SRC-008 |
| FR-009 | Pull-request merge commits are not given separate handling beyond the normal push trigger. | Confirmed | SRC-009 |
| FR-010 | The target pull request base branch is `main` when not overridden by approved configuration. | Confirmed | SRC-010 |
| FR-011 | Every synchronization run may create a new pull request even if one already exists. | Confirmed | SRC-011 |
| FR-012 | Missing Jira fields or unresolved source data are represented as `Not Found`. | Confirmed | SRC-012 |
| FR-013 | Generated outputs include Confluence/Wiki pages and a Jira requirement traceability report. | Confirmed | SRC-013 |
| FR-014 | Jira projects and Confluence spaces are selected through repository configuration. | Confirmed | SRC-014 |
| FR-015 | Initial configuration scope is one Jira project and one Confluence space. | Confirmed | SRC-015 |
| FR-016 | Comments and attachment metadata are included in synchronized Jira data. | Confirmed | SRC-016 |
| FR-017 | Retry transient Jira/Confluence API errors up to three times (four total attempts), then fail and report possible partial page updates; fail authentication/permission errors immediately. | Confirmed | SRC-017 |
| FR-018 | Credential storage and runtime access follow an approved repository secret strategy. | Deferred | SRC-018 |
| FR-019 | The Jira field mapping is Description, Status, Assignee, Priority, and Fix Version; acceptance criteria are extracted from Description under an explicit heading. | Confirmed | SRC-019, SRC-025 |
| FR-020 | GitHub Actions invokes report generation on pushes to all branches. | Confirmed | SRC-020 |
| FR-021 | The initial Jira project key is `CS`. | Confirmed | SRC-021 |
| FR-022 | The initial Confluence space key is `~712020eca1a8bb85c947c58d27fe4fc2d59f36`. | Confirmed | SRC-022 |
| FR-023 | Atlassian Cloud base URL is `https://epam-team-sckb9y2d.atlassian.net/`. | Confirmed | SRC-023 |
| FR-024 | Atlassian API-token authentication account email is `ramkumarsubramaniya_raja@epam.com`. | Confirmed | SRC-024 |
| FR-025 | Select only issues in project `CS` labeled `copilot_story`. | Confirmed | SRC-025 |
| FR-026 | If Description has an explicit `Acceptance Criteria` heading, extract its content until the next heading; otherwise preserve the full Description and mark Acceptance Criteria `Not Found`. | Confirmed | SRC-026 |
| FR-027 | Update only the Confluence section bounded by `<!-- DOC-SYNC:BEGIN -->` and `<!-- DOC-SYNC:END -->`; do not change pages missing exactly one ordered pair of markers. | Confirmed | SRC-027 |
| FR-028 | Create a report pull request first; publish Confluence pages only after a human merges that generated PR. | Confirmed | SRC-028 |
| FR-029 | When a push changes the generated report, automatically create a new uniquely named `feature/` branch and report pull request without a pre-creation environment approval; human review and merge remain required before Confluence publication. | Confirmed | SRC-029 |

## Non-Functional Requirements

| ID | Requirement | Status |
|---|---|---|
| NFR-001 | Sensitive Jira or GitHub credentials must not appear in logs or pull-request output. | Confirmed |
| NFR-002 | API failures must not silently corrupt or delete existing documentation. | Confirmed |
| NFR-003 | Generated documentation must use deterministic formatting for repeatable diffs. | Proposed |
| NFR-004 | Runs must be observable through logs and structured status output. | Proposed |
| NFR-005 | Unit and integration tests must cover happy paths and `Not Found` cases. | Confirmed |
| NFR-006 | The implementation runtime is Python. | Confirmed |

## Sources

| Source ID | Source decision |
|---|---|
| SRC-001 | Primary trigger: push |
| SRC-002 | Documentation target: same repository |
| SRC-003 | Delivery method: pull request |
| SRC-004 | Atlassian Cloud, API-token authentication |
| SRC-005 | Match key: Jira issue key |
| SRC-006 | Create missing pages |
| SRC-007 | Preserve manual content |
| SRC-008 | Trigger scope: all branches |
| SRC-009 | No special merge-commit behavior |
| SRC-010 | Base branch: `main` |
| SRC-011 | Create a new sync pull request |
| SRC-012 | Missing data marked `Not Found` |
| SRC-013 | Confluence/Wiki pages and Jira traceability report |
| SRC-014 | Repository configuration |
| SRC-015 | One project and one space |
| SRC-016 | Include comments and attachment metadata |
| SRC-017 | Retry transient API errors up to three times (four attempts total); fail auth/permission errors immediately and report completed issue keys if a batch fails |
| SRC-018 | Credential strategy deferred |
| SRC-019 | Jira fields: Description, Status, Assignee, Priority, Acceptance Criteria from Description, and Fix Version |
| SRC-020 | GitHub Actions workflow for all branch pushes |
| SRC-021 | Jira project key: `CS` |
| SRC-022 | Confluence space key: `~712020eca1a8bb85c947c58d27fe4fc2d59f36` |
| SRC-023 | Atlassian base URL: `https://epam-team-sckb9y2d.atlassian.net/` |
| SRC-024 | Atlassian account email: `ramkumarsubramaniya_raja@epam.com` |
| SRC-025 | Filter to project `CS` issues labeled `copilot_story` |
| SRC-026 | Acceptance criteria are within Description under an explicit heading; do not infer criteria when no heading exists |
| SRC-027 | Managed Confluence section markers: `<!-- DOC-SYNC:BEGIN -->` and `<!-- DOC-SYNC:END -->`; preserve all content outside the marker pair and refuse update if markers are absent or malformed |
| SRC-028 | Delivery order: report PR on push; update Confluence only after generated PR is merged |
| SRC-029 | Automatically create a report PR on a unique `feature/` branch when report output changes; no environment approval before PR creation, but review and merge remain required |

## Acceptance Criteria

- A push identifies changed repository state and starts one synchronization run.
- Jira issue data is retrieved through the approved Atlassian API integration.
- Existing Confluence pages are matched by Jira issue key.
- Missing pages are created only in the configured Confluence space.
- Existing unmanaged Confluence content is preserved.
- A pull request contains only generated documentation changes.
- Missing fields are rendered as `Not Found`.
- The Jira issue search is restricted to project `CS` and label `copilot_story`.
- Acceptance criteria are extracted only from an explicit `Acceptance Criteria` section in Description.
- Existing Confluence pages are updated only inside the approved marker pair; pages without exactly one ordered pair are left unchanged and reported as requiring setup.
- When a push changes the report, GitHub Actions automatically creates a uniquely named `feature/` report branch and PR without an environment approval; Confluence publication runs only after a human merges the generated PR.
- Tests cover successful synchronization, missing Jira fields, missing pages, API failures, and empty repositories.
- Transient reads/updates retry up to three attempts with backoff; page-creation POSTs are not retried automatically to avoid duplicate pages.
