---
name: documentation-sync
description: Analyze source data and safely generate synchronized Confluence and traceability documentation.
---

Use this skill only for documentation synchronization work:

1. Load approved configuration.
2. Retrieve Jira data through an authenticated connector.
3. Match pages by Jira issue key.
4. Render managed Confluence sections and a traceability report.
5. Preserve unmanaged page content.
6. Emit `Not Found` for missing fields.
7. Run validation before proposing repository changes.
