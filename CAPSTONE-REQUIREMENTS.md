## Project Overview

In this capstone, build an Agentic SDLC Pipeline implementation from scratch using GitHub Copilot capabilities and features. The SDLC implementation should be driven through GitHub Copilot agents, prompts, instructions, skills, and hooks where appropriate.

Practice the complete software delivery lifecycle from defining requirements through merging a production-ready pull request, with GitHub Copilot used as an AI pair programmer at every stage.

## Step 1: Requirements

Use GitHub Copilot Chat/CLI to collaboratively define and document the functional and non-functional requirements for the supplied user story.

- Read a new user story from Jira, Confluence, or a Word document.
- Have Copilot ask clarifying questions and capture user responses.
- Record the final requirements in `requirements.md` and commit the file.

## Step 2: Architecture

Use GitHub Copilot Chat/CLI to design the high-level system architecture.

- Ask Copilot to propose component diagrams, technology choices, and data flow.
- Document the proposal in `architecture.md`.
- Identify key components and their responsibilities.

## Step 3: Design Review

Use GitHub Copilot Chat/CLI to conduct a structured design review of the architecture before production code is written.

- Have Copilot act as a senior reviewer and identify risks and gaps.
- Document findings and agreed design decisions in `design-review.md`.
- Update `architecture.md` when issues are found.

## Step 4: Implementation Planning

Use GitHub Copilot Chat/CLI to break the approved architecture into a prioritized, dependency-ordered task list.

- Document the plan in `impl-plan.md`.
- Order tasks by dependency.
- Identify blocked tasks that cannot start until prerequisites are complete.

## Step 5: Implementation

Use GitHub Copilot Chat/CLI to implement approved changes with human-in-the-loop oversight.

GitHub Copilot features to use in this step are defined by the capstone prompt, agent, instruction, skill, and hook configuration.

## Step 6: Review

Use GitHub Copilot Chat/CLI to perform a structured code review before creating the pull request.

Review each of the following areas:

| Review Area | Review Question |
|---|---|
| Correctness | Does each component behave as specified in `requirements.md`? |
| Security | Are secrets excluded from output? Is user input validated? |
| Error Handling | Are all API failures, missing files, and empty repositories handled gracefully? |
| Test Coverage | Do tests cover the happy path and the "Not Found" / missing-field edge cases? |
| Code Clarity | Are function names self-explanatory? Is logic easy to follow without comments? |
| DRY Principle | Is duplicate logic refactorable into a shared function? |
| Dependency Safety | Does Copilot flag known-vulnerable package versions? |

## Step 7: Verify

Use GitHub Copilot to generate and run a comprehensive verification suite.

- Verify code behavior with unit and integration tests.
- Verify final documentation quality and required content.

## Step 8: PR Using Agentic SDLC

Use GitHub Copilot agent mode to create the pull request, including:

- A PR description.
- A changelog entry.
- A reviewer checklist.
- Completion of the full agentic SDLC cycle.

The required PR description sections are:

- **Summary:** 2-3 sentence overview of what was built and why.
- **Changes Made:** Bulleted list of all files added or modified and why.
- **Test Evidence:** Test run output or link to CI results.
- **Known Limitations:** Anything marked "Not Found" or out of scope.
- **Reviewer Checklist:** Tick-list that the reviewer must complete before approval.
