# Requirements Traceability Matrix

| Requirement | Architecture | Implementation | Verification |
|---|---|---|---|
| FR-001 Push trigger | Trigger adapter | Push execution component | Push integration test |
| FR-002 Same-repository target | Trigger and PR adapters | Repository context | Repository routing test |
| FR-003 Pull-request delivery | GitHub PR adapter | PR creation component | PR integration test |
| FR-004 Atlassian Cloud/API token | Jira connector | Jira authentication | Authentication fixture test |
| FR-005 Jira issue-key matching | Confluence connector | Page lookup | Existing-page test |
| FR-006 Create missing page | Confluence connector | Page creation | Missing-page test |
| FR-007 Preserve manual content | Managed-section contract | Section-aware updater | Preservation test |
| FR-010 Target `main` | GitHub PR adapter | Base-branch configuration | PR target test |
| FR-012 `Not Found` handling | Renderer | Missing-field guard | Missing-field test |
| FR-013 Required outputs | Renderer and traceability module | Confluence and report generators | Output-content tests |
| FR-016 Comments and attachment metadata | Jira connector and renderer | Field retrieval and report rendering | Comment/attachment render tests |
| FR-017 Retry transient API errors and expose partial progress | API client and sync orchestrator | Bounded retries and completed-key error details | Retry and partial-progress tests |
| FR-019 Approved Jira field mapping | Jira connector and renderer | Field selection and rendering | Missing-field/rendering tests |
| FR-025 Filter project by `copilot_story` label | Jira connector | JQL query | Query filter test |
| FR-026 Extract criteria only from explicit Description heading | Renderer | Description parser | Heading and missing-heading tests |
| FR-027 Preserve content outside the approved managed markers | Confluence connector | Marker-validated page update | Marker preservation and refusal tests |
| FR-020 GitHub Actions push trigger | GitHub workflow | Push trigger for all branches | Workflow inspection and CI run |
| FR-028 Publish Confluence only after PR merge | GitHub workflow | Post-merge publishing job | Workflow condition review |
| FR-029 Automatically create a report PR when output changes | GitHub workflow | Unique `feature/docs-sync-` branch and PR on changed report | Workflow inspection and CI run |
| NFR-001 Secret exclusion | Validation layer | Redaction/secret guard | Secret-leak test |
