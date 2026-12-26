# Proposed Architecture

## Status

Architecture approved; delivery order refined by human decision and implemented as report PR followed by post-merge Confluence publication.

## Recommended Components

```text
GitHub Actions Push Event (all branches)
  |
  v
Jira Connector + Report Renderer
  |
  v
Generated Traceability Report
  |
Human approval gate
  |
  v
GitHub Pull Request (base: main)
  |
  v
Human review and merge
  |
  v
Post-merge GitHub Actions job
  |
  v
Confluence Connector: create/update managed sections
```

## Component Responsibilities

| Component | Responsibility |
|---|---|
| Trigger adapter | GitHub Actions receives pushes to all branches and runs report generation |
| Orchestrator | Loads configuration, coordinates retrieval and rendering, and reports completed issue keys on partial failure |
| Jira connector | Authenticates to Atlassian Cloud and retrieves configured issue data |
| Confluence connector | Finds, creates, or updates pages by Jira issue key |
| Renderer | Generates deterministic Markdown and managed Confluence sections |
| GitHub PR adapter | Automatically creates a uniquely named branch and pull request when the generated report changes |
| Post-merge publisher | Updates Confluence only after a generated report PR has been merged |
| Traceability module | Builds Jira requirement-to-documentation traceability |
| Validation hooks | Reject unsafe output, missing required metadata, and secret leakage |

## Technology Recommendation

- Python application runtime
- `httpx` or an existing Atlassian client for API access
- Pydantic or typed dataclasses for configuration and API models
- Pytest for unit and integration tests
- GitHub Actions, GitHub App, or hosted webhook selected only after the execution-mechanism decision
- Markdown as the repository/traceability interchange format

## Key Data Flow

1. A push activates the GitHub Actions report workflow.
2. The Jira connector retrieves issues selected by project and label.
3. The renderer produces a deterministic traceability report.
4. GitHub Actions creates a uniquely named `feature/docs-sync-<run-id>-<attempt>` branch and report PR without a pre-creation environment approval.
5. The report PR targets `main`; a human reviews and merges it.
6. Only a merged generated report PR triggers Confluence create/update.
7. Page updates preserve content outside the approved managed-section markers.
