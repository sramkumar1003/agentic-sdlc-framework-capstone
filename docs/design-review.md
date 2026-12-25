# Design Review

## Status

Approved for Implementation Planning.

## Findings

| ID | Severity | Finding | Decision |
|---|---|---|---|
| DR-001 | Critical | The GitHub push execution mechanism was unresolved. | Resolved: GitHub Actions on all branch pushes; Confluence publication runs after a generated report PR merges. |
| DR-002 | Critical | Credential storage had not been finalized. | Resolved: non-secret settings use `doc-sync.toml`; API token is supplied through GitHub Actions secret/environment only. |
| DR-003 | High | Jira field mapping was unresolved. | Resolved: Description, Status, Assignee, Priority, Fix Version, comments, and attachment metadata; Acceptance Criteria is extracted only from an explicit Description heading. |
| DR-004 | High | API failure/retry behavior was unresolved. | Resolved: retry transient GET/PUT errors at most three times; fail auth/permission errors immediately and report possible partial updates. |
| DR-005 | High | Confluence page update semantics needed a managed-section contract. | Resolved: `<!-- DOC-SYNC:BEGIN -->` / `<!-- DOC-SYNC:END -->`; do not update a page without exactly one ordered pair. |
| DR-006 | Medium | Pushes on every branch can cause duplicate pull requests. | Existing pull-request reuse is not required; new PR behavior is confirmed. |
| DR-007 | Medium | Cross-system idempotency depends on a stable Jira issue key. | Use Jira issue key as the primary key and add a verification check. |
| DR-008 | Medium | Secret exposure is possible in API traces and diffs. | Add deterministic secret-validation hooks. |

## Recommended Design Decisions

- Keep connectors isolated behind interfaces.
- Store no Jira or Confluence credentials in repository files.
- Mark missing fields as `Not Found`.
- Use managed Confluence sections for generated content.
- Create a pull request only after validation succeeds.
- Require human approval before merge and before production architecture approval.
