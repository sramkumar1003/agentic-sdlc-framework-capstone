from collections.abc import Mapping, Sequence
from html import escape

from .models import JiraIssue


NOT_FOUND = "Not Found"
MANAGED_SECTION_START = "<!-- DOC-SYNC:BEGIN -->"
MANAGED_SECTION_END = "<!-- DOC-SYNC:END -->"


class ManagedSectionError(ValueError):
    pass


def _adf_text(value: object) -> str:
    if isinstance(value, str):
        return value
    if not isinstance(value, Mapping):
        return ""
    node_type = value.get("type")
    if node_type == "text":
        text = value.get("text")
        return text if isinstance(text, str) else ""
    if node_type == "hardBreak":
        return "\n"

    content = value.get("content")
    if not isinstance(content, Sequence) or isinstance(content, (str, bytes)):
        return ""
    parts = [_adf_text(child) for child in content]
    text = "".join(parts)
    if node_type == "heading":
        attrs = value.get("attrs")
        level = attrs.get("level", 2) if isinstance(attrs, Mapping) else 2
        prefix = "#" * level if isinstance(level, int) and 1 <= level <= 6 else "##"
        return f"{prefix} {text}\n"
    if node_type in {"paragraph", "listItem", "blockquote", "codeBlock"}:
        return f"{text}\n"
    return text


def description_text(value: object) -> str:
    text = _adf_text(value).strip()
    return text if text else NOT_FOUND


def extract_acceptance_criteria(description: object) -> str:
    text = description_text(description)
    if text == NOT_FOUND:
        return NOT_FOUND

    lines = text.splitlines()
    start_index: int | None = None
    for index, line in enumerate(lines):
        candidate = line.strip()
        while candidate.startswith("#"):
            candidate = candidate[1:].strip()
        candidate = candidate.strip("*_ ").rstrip(":").strip()
        if candidate.casefold() == "acceptance criteria":
            start_index = index + 1
            break
    if start_index is None:
        return NOT_FOUND

    criteria_lines: list[str] = []
    for line in lines[start_index:]:
        candidate = line.strip()
        if candidate.startswith("#") and criteria_lines:
            break
        if candidate.startswith("**") and candidate.endswith("**") and criteria_lines:
            break
        criteria_lines.append(line)
    criteria = "\n".join(criteria_lines).strip()
    return criteria if criteria else NOT_FOUND


def _field_text(value: object, key: str | None = None) -> str:
    if key is not None and isinstance(value, Mapping):
        value = value.get(key)
    if isinstance(value, str) and value.strip():
        return value.strip()
    return NOT_FOUND


def _field_list(value: object, key: str | None = None) -> str:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        return NOT_FOUND
    values: list[str] = []
    for item in value:
        if key is not None and isinstance(item, Mapping):
            item = item.get(key)
        if isinstance(item, str) and item.strip():
            values.append(item.strip())
    return ", ".join(values) if values else NOT_FOUND


def _record_list(value: object, key: str | None = None) -> list[Mapping[str, object]] | None:
    if key is not None:
        if not isinstance(value, Mapping):
            return None
        value = value.get(key)
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        return None
    records = [item for item in value if isinstance(item, Mapping)]
    return records if records else None


def issue_values(issue: JiraIssue) -> dict[str, str]:
    fields = issue.fields
    return {
        "key": issue.key,
        "summary": _field_text(fields.get("summary")),
        "description": description_text(fields.get("description")),
        "status": _field_text(fields.get("status"), "name"),
        "assignee": _field_text(fields.get("assignee"), "displayName"),
        "priority": _field_text(fields.get("priority"), "name"),
        "fix_version": _field_list(fields.get("fixVersions"), "name"),
        "acceptance_criteria": extract_acceptance_criteria(fields.get("description")),
    }


def _markdown_value(value: str) -> str:
    return (
        escape(value, quote=False)
        .replace("|", "\\|")
        .replace("\r\n", "\n")
        .replace("\n", "<br>")
    )


def render_issue_markdown(issue: JiraIssue) -> str:
    values = issue_values(issue)
    lines = [
        f"# {issue.key}: {values['summary']}",
        "",
        f"**Status:** {values['status']}",
        f"**Assignee:** {values['assignee']}",
        f"**Priority:** {values['priority']}",
        f"**Fix Version:** {values['fix_version']}",
        "",
        "## Description",
        "",
        values["description"],
        "",
        "## Acceptance Criteria",
        "",
        values["acceptance_criteria"],
        "",
    ]

    lines.extend(["## Comments", ""])
    comment_items = _record_list(issue.fields.get("comment"), "comments")
    if comment_items is None:
        lines.extend([NOT_FOUND, ""])
    else:
        for comment in comment_items:
            author = _field_text(comment.get("author"), "displayName")
            body = description_text(comment.get("body"))
            lines.append(f"- **{author}:** {body.replace(chr(10), '<br>')}")
        lines.append("")

    lines.extend(["## Attachments", ""])
    attachments = _record_list(issue.fields.get("attachment"))
    if attachments is None:
        lines.extend([NOT_FOUND, ""])
    else:
        for attachment in attachments:
            filename = _field_text(attachment.get("filename"))
            media_type = _field_text(attachment.get("mimeType"))
            created = _field_text(attachment.get("created"))
            author = _field_text(attachment.get("author"), "displayName")
            size = attachment.get("size")
            size_text = str(size) if isinstance(size, int) else NOT_FOUND
            lines.append(
                f"- {filename} ({media_type}, {size_text} bytes; "
                f"uploaded by {author} at {created})"
            )
        lines.append("")
    return "\n".join(lines)


def _html_text(value: str) -> str:
    return escape(value, quote=True).replace("\r\n", "\n").replace("\n", "<br />")


def _html_paragraphs(value: str) -> str:
    if value == NOT_FOUND:
        return f"<p>{NOT_FOUND}</p>"
    return "".join(f"<p>{_html_text(line)}</p>" for line in value.splitlines() if line.strip())


def render_issue_confluence_storage(issue: JiraIssue) -> str:
    values = issue_values(issue)
    title = f"{issue.key}: {values['summary']}"
    parts = [
        f"<h1>{_html_text(title)}</h1>",
        "<ul>",
        f"<li><strong>Status:</strong> {_html_text(values['status'])}</li>",
        f"<li><strong>Assignee:</strong> {_html_text(values['assignee'])}</li>",
        f"<li><strong>Priority:</strong> {_html_text(values['priority'])}</li>",
        f"<li><strong>Fix Version:</strong> {_html_text(values['fix_version'])}</li>",
        "</ul>",
        "<h2>Description</h2>",
        _html_paragraphs(values["description"]),
        "<h2>Acceptance Criteria</h2>",
        _html_paragraphs(values["acceptance_criteria"]),
    ]

    parts.extend(["<h2>Comments</h2>", "<ul>"])
    comment_items = _record_list(issue.fields.get("comment"), "comments")
    if comment_items is None:
        parts.append(f"<li>{NOT_FOUND}</li>")
    else:
        for comment in comment_items:
            author = _field_text(comment.get("author"), "displayName")
            created = _field_text(comment.get("created"))
            body = description_text(comment.get("body"))
            parts.append(
                f"<li><strong>{_html_text(author)} ({_html_text(created)}):</strong> "
                f"{_html_text(body)}</li>"
            )
    parts.append("</ul>")

    parts.extend(["<h2>Attachments</h2>", "<ul>"])
    attachments = _record_list(issue.fields.get("attachment"))
    if attachments is None:
        parts.append(f"<li>{NOT_FOUND}</li>")
    else:
        for attachment in attachments:
            filename = _field_text(attachment.get("filename"))
            media_type = _field_text(attachment.get("mimeType"))
            size = attachment.get("size")
            size_text = str(size) if isinstance(size, int) else NOT_FOUND
            author = _field_text(attachment.get("author"), "displayName")
            created = _field_text(attachment.get("created"))
            parts.append(
                f"<li>{_html_text(filename)} ({_html_text(media_type)}, "
                f"{_html_text(size_text)} bytes; uploaded by {_html_text(author)} "
                f"at {_html_text(created)})</li>"
            )
    parts.append("</ul>")
    return "".join(parts)


def wrap_managed_section(content: str) -> str:
    return f"{MANAGED_SECTION_START}{content}{MANAGED_SECTION_END}"


def merge_managed_section(existing_body: str, generated_content: str) -> str:
    start_count = existing_body.count(MANAGED_SECTION_START)
    end_count = existing_body.count(MANAGED_SECTION_END)
    if start_count != 1 or end_count != 1:
        raise ManagedSectionError(
            "Existing page must contain exactly one DOC-SYNC begin marker and one end marker"
        )

    start = existing_body.index(MANAGED_SECTION_START)
    end = existing_body.index(MANAGED_SECTION_END)
    content_start = start + len(MANAGED_SECTION_START)
    if end < content_start:
        raise ManagedSectionError("DOC-SYNC end marker must follow its begin marker")
    return (
        existing_body[:content_start]
        + generated_content
        + existing_body[end:]
    )


def render_traceability_report(issues: Sequence[JiraIssue]) -> str:
    lines = [
        "# Jira Requirement Traceability Report",
        "",
        "| Issue | Summary | Status | Assignee | Priority | Fix Version | Acceptance Criteria |",
        "|---|---|---|---|---|---|---|",
    ]
    for issue in sorted(issues, key=lambda item: item.key):
        values = issue_values(issue)
        row = [
            values["key"],
            values["summary"],
            values["status"],
            values["assignee"],
            values["priority"],
            values["fix_version"],
            values["acceptance_criteria"],
        ]
        lines.append("| " + " | ".join(_markdown_value(value) for value in row) + " |")
    lines.append("")
    return "\n".join(lines)
