import json
from urllib.parse import parse_qs, urlparse
from urllib.error import HTTPError
from urllib.request import Request

import pytest

from agentic_doc_sync.config import AtlassianConfig
from agentic_doc_sync.connectors import AtlassianApiError, ConfluenceConnector, JiraConnector
from agentic_doc_sync.models import JiraIssue
from agentic_doc_sync.rendering import ManagedSectionError, MANAGED_SECTION_END, MANAGED_SECTION_START


class JsonResponse:
    def __init__(self, payload):
        self.payload = payload

    def read(self):
        return json.dumps(self.payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def make_config():
    return AtlassianConfig(
        base_url="https://example.atlassian.net",
        email="bot@example.com",
        api_token="test-token",
        jira_project_key="CS",
        confluence_space_key="~123",
    )


def test_jira_lists_project_issues():
    requests = []

    def opener(_request: Request):
        requests.append(_request)
        return JsonResponse({
            "issues": [
                {"key": "CS-1", "fields": {"summary": "One"}},
            ]
        })

    issues = JiraConnector(make_config(), opener).list_project_issues()

    assert [issue.key for issue in issues] == ["CS-1"]
    query = parse_qs(urlparse(requests[0].full_url).query)
    assert query["jql"] == ['project = CS AND labels = "copilot_story"']
    assert "description" in query["fields"][0]
    assert "comment" in query["fields"][0]
    assert "attachment" in query["fields"][0]


def test_jira_follows_pagination_tokens():
    requests = []
    responses = [
        {"issues": [{"key": "CS-1", "fields": {}}], "nextPageToken": "next"},
        {"issues": [{"key": "CS-2", "fields": {}}]},
    ]

    def opener(request: Request):
        requests.append(request)
        return JsonResponse(responses.pop(0))

    issues = JiraConnector(make_config(), opener).list_project_issues()

    assert [issue.key for issue in issues] == ["CS-1", "CS-2"]
    assert parse_qs(urlparse(requests[1].full_url).query)["nextPageToken"] == ["next"]


def test_jira_rejects_malformed_search_response():
    def opener(_request: Request):
        return JsonResponse({"issues": None})

    with pytest.raises(AtlassianApiError, match="issues list"):
        JiraConnector(make_config(), opener).list_project_issues()


def test_jira_rejects_malformed_issue_record():
    def opener(_request: Request):
        return JsonResponse({"issues": [{"key": "CS-1", "fields": None}]})

    with pytest.raises(AtlassianApiError, match="incomplete issue record"):
        JiraConnector(make_config(), opener).list_project_issues()


def test_jira_retries_transient_server_errors_three_times():
    attempts = []
    delays = []

    def opener(request: Request):
        attempts.append(request)
        raise HTTPError(request.full_url, 503, "Unavailable", None, None)

    with pytest.raises(AtlassianApiError, match="after 4 attempt"):
        JiraConnector(make_config(), opener, delays.append)._get("/probe")

    assert len(attempts) == 4
    assert delays == [0.5, 1.0, 2.0]


def test_authentication_errors_are_not_retried():
    attempts = []
    delays = []

    def opener(request: Request):
        attempts.append(request)
        raise HTTPError(request.full_url, 401, "Unauthorized", None, None)

    with pytest.raises(AtlassianApiError, match="HTTP 401 after 1 attempt"):
        JiraConnector(make_config(), opener, delays.append)._get("/probe")

    assert len(attempts) == 1
    assert delays == []


def test_confluence_create_post_is_not_retried_after_ambiguous_server_error():
    attempts = []
    delays = []

    def opener(request: Request):
        attempts.append(request)
        raise HTTPError(request.full_url, 503, "Unavailable", None, None)

    with pytest.raises(AtlassianApiError, match="HTTP 503 after 1 attempt"):
        ConfluenceConnector(make_config(), opener, delays.append).create_page("CS-1", "<p>Body</p>")

    assert len(attempts) == 1
    assert delays == []


def test_confluence_finds_page_by_issue_key():
    def opener(_request: Request):
        return JsonResponse({
            "results": [{
                "id": "101",
                "title": "CS-1 - Requirement",
                "body": {"storage": {"value": "<p>Existing</p>"}},
                "version": {"number": 3},
            }]
        })

    page = ConfluenceConnector(make_config(), opener).find_page_by_issue_key("CS-1")

    assert page is not None
    assert page.id == "101"
    assert page.version == 3


def test_confluence_returns_none_for_missing_page():
    def opener(_request: Request):
        return JsonResponse({"results": []})

    page = ConfluenceConnector(make_config(), opener).find_page_by_issue_key("CS-404")

    assert page is None


def test_confluence_search_does_not_match_issue_key_prefix():
    def opener(_request: Request):
        return JsonResponse({
            "results": [{
                "id": "110",
                "title": "CS-10: Other issue",
                "body": {"storage": {"value": "<p>Other</p>"}},
                "version": {"number": 1},
            }]
        })

    page = ConfluenceConnector(make_config(), opener).find_page_by_issue_key("CS-1")

    assert page is None


def test_confluence_rejects_multiple_matching_pages():
    def opener(_request: Request):
        return JsonResponse({
            "results": [
                {"id": "101", "title": "CS-1: First", "version": {"number": 1}},
                {"id": "102", "title": "CS-1: Duplicate", "version": {"number": 1}},
            ]
        })

    with pytest.raises(AtlassianApiError, match="Multiple Confluence pages"):
        ConfluenceConnector(make_config(), opener).find_page_by_issue_key("CS-1")


def test_confluence_rejects_malformed_search_results():
    def opener(_request: Request):
        return JsonResponse({"results": None})

    with pytest.raises(AtlassianApiError, match="results list"):
        ConfluenceConnector(make_config(), opener).find_page_by_issue_key("CS-1")


def test_confluence_creates_new_page_with_managed_markers():
    responses = [
        {"results": []},
        {"id": "201", "version": {"number": 1}},
    ]
    requests = []

    def opener(request: Request):
        requests.append(request)
        return JsonResponse(responses.pop(0))

    connector = ConfluenceConnector(make_config(), opener)
    page = connector.upsert_issue_page(
        JiraIssue(key="CS-1", fields={"summary": "Sample", "description": "Story"})
    )

    assert page.id == "201"
    payload = json.loads(requests[1].data.decode("utf-8"))
    body = payload["body"]["storage"]["value"]
    assert MANAGED_SECTION_START in body
    assert MANAGED_SECTION_END in body
    assert "Story" in body


def test_confluence_updates_only_the_managed_section():
    existing_body = (
        "<p>Manual header</p>"
        + MANAGED_SECTION_START
        + "<p>Old generated content</p>"
        + MANAGED_SECTION_END
        + "<p>Manual footer</p>"
    )
    responses = [
        {
            "results": [{
                "id": "101",
                "title": "CS-1: Existing",
                "body": {"storage": {"value": existing_body}},
                "version": {"number": 4},
            }]
        },
        {"id": "101", "version": {"number": 5}},
    ]
    requests = []

    def opener(request: Request):
        requests.append(request)
        return JsonResponse(responses.pop(0))

    connector = ConfluenceConnector(make_config(), opener)
    updated = connector.upsert_issue_page(
        JiraIssue(key="CS-1", fields={"summary": "New", "description": "Updated story"})
    )

    payload = json.loads(requests[1].data.decode("utf-8"))
    body = payload["body"]["storage"]["value"]
    assert updated.version == 5
    assert payload["version"]["number"] == 5
    assert "<p>Manual header</p>" in body
    assert "<p>Manual footer</p>" in body
    assert "Updated story" in body
    assert "Old generated content" not in body


def test_confluence_refuses_to_update_page_without_markers():
    responses = [{
        "results": [{
            "id": "101",
            "title": "CS-1: Existing",
            "body": {"storage": {"value": "<p>Manual content</p>"}},
            "version": {"number": 1},
        }]
    }]
    requests = []

    def opener(request: Request):
        requests.append(request)
        return JsonResponse(responses.pop(0))

    with pytest.raises(ManagedSectionError, match="add the approved DOC-SYNC markers"):
        ConfluenceConnector(make_config(), opener).upsert_issue_page(
            JiraIssue(key="CS-1", fields={"summary": "Existing"})
        )
    assert len(requests) == 1
