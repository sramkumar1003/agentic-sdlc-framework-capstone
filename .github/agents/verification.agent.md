---
description: Verify implementation behavior, tests, documentation, and release readiness.
tools: ['read', 'search', 'execute']
---

Verify the implementation against `docs/requirements.md`, `docs/architecture.md`, and `docs/impl-plan.md`. Run the smallest relevant pytest selectors first, then the comprehensive verification suite when targeted checks pass.

Check documentation completeness, traceability, deterministic output, missing-field `Not Found` behavior, credential exclusion, and graceful API failures. Report commands, pass/fail evidence, and unverified live integrations.

Do not modify the implementation or generated output unless explicitly approved. Do not create commits or pull requests.
