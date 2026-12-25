from agentic_doc_sync.models import JiraIssue
from agentic_doc_sync.rendering import (
    NOT_FOUND,
    extract_acceptance_criteria,
    render_issue_markdown,
    render_traceability_report,
)


def test_acceptance_criteria_extracts_explicit_heading_from_adf():
    description = {
        "type": "doc",
        "content": [
            {"type": "paragraph", "content": [{"type": "text", "text": "Story details"}]},
            {
                "type": "heading",
                "attrs": {"level": 2},
                "content": [{"type": "text", "text": "Acceptance Criteria"}],
            },
            {"type": "paragraph", "content": [{"type": "text", "text": "Given a user"}]},
            {
                "type": "bulletList",
                "content": [
                    {
                        "type": "listItem",
                        "content": [
                            {"type": "paragraph", "content": [{"type": "text", "text": "The result is visible"}]}
                        ],
                    }
                ],
            },
            {
                "type": "heading",
                "attrs": {"level": 2},
                "content": [{"type": "text", "text": "Notes"}],
            },
            {"type": "paragraph", "content": [{"type": "text", "text": "Other details"}]},
        ],
    }

    result = extract_acceptance_criteria(description)

    assert "Given a user" in result
    assert "The result is visible" in result
    assert "Other details" not in result


def test_acceptance_criteria_is_not_inferred_without_heading():
    assert extract_acceptance_criteria("A story description without a criteria heading") == NOT_FOUND


def test_issue_markdown_marks_missing_values_and_includes_comments_and_attachment_metadata():
    issue = JiraIssue(
        key="CS-1",
        fields={
            "summary": "Sample",
            "description": "Story only",
            "comment": {
                "comments": [
                    {
                        "author": {"displayName": "Reviewer"},
                        "body": "Looks good",
                    }
                ]
            },
            "attachment": [
                {
                    "filename": "spec.pdf",
                    "mimeType": "application/pdf",
                    "size": 20,
                    "created": "2026-01-01",
                    "author": {"displayName": "Author"},
                }
            ],
        },
    )

    markdown = render_issue_markdown(issue)

    assert "**Status:** Not Found" in markdown
    assert "## Acceptance Criteria\n\nNot Found" in markdown
    assert "Reviewer" in markdown
    assert "spec.pdf" in markdown
    assert "Author" in markdown


def test_missing_comment_and_attachment_fields_are_marked_not_found():
    issue = JiraIssue(key="CS-3", fields={"summary": "Missing optional fields"})

    markdown = render_issue_markdown(issue)

    assert "## Comments\n\nNot Found" in markdown
    assert "## Attachments\n\nNot Found" in markdown


def test_traceability_report_is_sorted_and_escapes_table_values():
    issues = [
        JiraIssue(key="CS-2", fields={"summary": "Later | item"}),
        JiraIssue(key="CS-1", fields={"summary": "First"}),
    ]

    report = render_traceability_report(issues)

    assert report.index("CS-1") < report.index("CS-2")
    assert "Later \\| item" in report
