"""Request and response checks for the latest Hub API changes."""

import os
import json
from typing import Any, Dict

import httpx
import pytest
from respx import MockRouter

from giskard_hub import HubClient
from giskard_hub.types import User

base_url = os.environ.get("TEST_API_BASE_URL", "http://127.0.0.1:4010")

ID = "182bd5e5-6e1a-4fe4-a799-aa6d9a6ab26e"
NOW = "2026-01-01T00:00:00Z"

AUDIT = {
    "id": ID,
    "project_id": ID,
    "target_agent_id": ID,
    "input_evaluation_ids": [],
    "scan_types": ["vulnerability", "lidar"],
    "completed_scan_types": [],
    "output_evaluation_id": None,
    "output_evaluation_name": None,
    "output_dataset_id": None,
    "output_dataset_name": None,
    "name": "audit",
    "mode": "regular",
    "report_language": "en",
    "status": "finished",
    "created_at": NOW,
    "updated_at": NOW,
    "started_at": None,
    "run_deadline": None,
    "finished_at": NOW,
    "last_heartbeat_at": None,
    "last_log_at": None,
    "runner": None,
    "error": None,
    "logs_truncated": False,
    "evaluation_upload_status": "skipped",
    "evaluation_upload_error": None,
    "evaluation_uploaded_count": 0,
    "trust_level": None,
    "trust_level_grade": None,
    "agent_request_count": 4,
}

KB: Dict[str, Any] = {
    "id": ID,
    "project_id": ID,
    "name": "kb",
    "description": None,
    "created_at": NOW,
    "updated_at": NOW,
    "status": {"state": "finished", "current": 1, "total": 1, "error": None},
    "n_documents": 1,
    "topics": [],
}

DATASET: Dict[str, Any] = {
    "id": ID,
    "project_id": ID,
    "name": "ds",
    "description": None,
    "created_at": NOW,
    "updated_at": NOW,
    "status": {"state": "finished", "current": 0, "total": 0, "error": None},
    "tags": [],
    "input_schema": {},
    "output_schema": {},
}


@pytest.mark.respx(base_url=base_url)
def test_create_audit_sends_run_pre_scan(client: HubClient, respx_mock: MockRouter) -> None:
    route = respx_mock.post("/v2/red-team-audits").mock(return_value=httpx.Response(200, json={"data": AUDIT}))

    audit = client.red_team_audits.create(
        project_id=ID,
        target_agent_id=ID,
        run_pre_scan=False,
    )

    body = json.loads(route.calls.last.request.read())
    assert body["run_pre_scan"] is False
    assert "scan_types" not in body
    assert "report_language" not in body
    assert audit.scan_types == ["vulnerability", "lidar"]
    assert audit.agent_request_count == 4
    assert audit.report_language == "en"


@pytest.mark.respx(base_url=base_url)
def test_create_audit_maps_deprecated_scan_types(client: HubClient, respx_mock: MockRouter) -> None:
    route = respx_mock.post("/v2/red-team-audits").mock(return_value=httpx.Response(200, json={"data": AUDIT}))

    with pytest.warns(DeprecationWarning, match="scan_types"):
        client.red_team_audits.create(project_id=ID, target_agent_id=ID, scan_types=[])

    body = json.loads(route.calls.last.request.read())
    assert body["scan_types"] == []
    assert body["run_pre_scan"] is False


@pytest.mark.respx(base_url=base_url)
def test_bulk_create_scenarios(client: HubClient, respx_mock: MockRouter) -> None:
    route = respx_mock.post(f"/v2/datasets/{ID}/scenarios/bulk").mock(
        return_value=httpx.Response(
            200,
            json={"data": {"dataset_id": ID, "created_count": 1, "scenario_ids": [ID]}},
        )
    )

    result = client.datasets.bulk_create_scenarios(
        ID,
        scenarios=[
            {"tags": ["billing"], "status": "draft", "interactions": [{"input": {"q": "hi"}}, {"input": {"q": "bye"}}]}
        ],
    )

    body = json.loads(route.calls.last.request.read())
    assert body["scenarios"][0]["tags"] == ["billing"]
    assert body["scenarios"][0]["status"] == "draft"
    assert [i["position"] for i in body["scenarios"][0]["interactions"]] == [0, 1]
    assert result.created_count == 1
    assert result.scenario_ids == [ID]


@pytest.mark.respx(base_url=base_url)
def test_create_knowledge_base_from_documents(client: HubClient, respx_mock: MockRouter) -> None:
    route = respx_mock.post("/v2/knowledge-bases/from-documents").mock(
        return_value=httpx.Response(200, json={"data": KB})
    )

    knowledge_base = client.knowledge_bases.create_from_documents(
        project_id=ID,
        name="Policies",
        documents=[{"text": "Refunds take 5 days.", "topic": "billing"}],
        description="Support docs",
    )

    body = json.loads(route.calls.last.request.read())
    assert body == {
        "project_id": ID,
        "name": "Policies",
        "description": "Support docs",
        "documents": [{"text": "Refunds take 5 days.", "topic": "billing"}],
    }
    assert knowledge_base.id == ID


@pytest.mark.respx(base_url=base_url)
def test_retrieve_check_sends_project_id(client: HubClient, respx_mock: MockRouter) -> None:
    route = respx_mock.get(f"/v2/checks/{ID}").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": {
                    "id": ID,
                    "project_id": ID,
                    "identifier": "correctness",
                    "name": "Correctness",
                    "description": None,
                    "created_at": NOW,
                    "updated_at": NOW,
                    "built_in": True,
                    "spec": {"type": "correctness"},
                }
            },
        )
    )

    client.checks.retrieve(ID, project_id=ID)

    assert route.calls.last.request.url.params["project_id"] == ID


@pytest.mark.respx(base_url=base_url)
def test_update_dataset_and_knowledge_base_drop_removed_fields(client: HubClient, respx_mock: MockRouter) -> None:
    dataset_route = respx_mock.patch(f"/v2/datasets/{ID}").mock(
        return_value=httpx.Response(200, json={"data": DATASET})
    )
    kb_route = respx_mock.patch(f"/v2/knowledge-bases/{ID}").mock(return_value=httpx.Response(200, json={"data": KB}))

    client.datasets.update(ID, name="renamed")
    client.knowledge_bases.update(ID, name="renamed", description="docs")

    assert json.loads(dataset_route.calls.last.request.read()) == {"name": "renamed"}
    assert json.loads(kb_route.calls.last.request.read()) == {"name": "renamed", "description": "docs"}


@pytest.mark.respx(base_url=base_url)
def test_create_audit_sends_report_language(client: HubClient, respx_mock: MockRouter) -> None:
    route = respx_mock.post("/v2/red-team-audits").mock(return_value=httpx.Response(200, json={"data": AUDIT}))

    client.red_team_audits.create(
        project_id=ID,
        target_agent_id=ID,
        report_language="fr",
    )

    body = json.loads(route.calls.last.request.read())
    assert body["report_language"] == "fr"


@pytest.mark.respx(base_url=base_url)
def test_retrieve_audit_without_report_language(client: HubClient, respx_mock: MockRouter) -> None:
    # Older Hubs do not send report_language. The client validates responses strictly.
    payload = {key: value for key, value in AUDIT.items() if key != "report_language"}
    respx_mock.get(f"/v2/red-team-audits/{ID}").mock(return_value=httpx.Response(200, json={"data": payload}))

    audit = client.red_team_audits.retrieve(ID)

    assert audit.report_language == "en"


def test_task_users_parse_without_email() -> None:
    # Strict validation, as the client uses. Task responses omit the email.
    user = User.model_validate({"id": ID, "name": "Ana"})
    assert user.name == "Ana"
    assert user.email is None


CHECK = {
    "id": ID,
    "project_id": ID,
    "identifier": "custom_imported",
    "name": "Imported",
    "description": None,
    "created_at": NOW,
    "updated_at": NOW,
    "built_in": False,
    "source": "project",
    "spec": {"kind": "string_matching", "expected": "ok"},
}

LEDGER_ENTRY = {
    "id": ID,
    "entry_type": "debit",
    "operation": "evaluation",
    "amount": 1.5,
    "created_at": NOW,
}

CURRENT_USER = {
    "id": ID,
    "name": "Ada Lovelace",
    "first_name": "Ada",
    "last_name": "Lovelace",
    "email": "ada@example.com",
    "permissions": ["read"],
    "is_admin": False,
    "groups": [{"id": ID, "name": "admins"}],
}

PAGE = {"count": 1, "offset": 0, "limit": 50, "total": 1}


@pytest.mark.respx(base_url=base_url)
def test_import_checks_sends_file_and_project_query(client: HubClient, respx_mock: MockRouter) -> None:
    route = respx_mock.post("/v2/checks/import").mock(return_value=httpx.Response(200, json={"data": [CHECK]}))

    imported = client.checks.import_checks(
        project_id=ID,
        file=("checks.json", b"[]", "application/json"),
    )

    assert imported[0].identifier == "custom_imported"
    request = route.calls.last.request
    assert request.url.params["project_id"] == ID
    assert request.headers["Content-Type"].startswith("multipart/form-data; boundary=")
    body = request.read()
    assert b'name="file"; filename="checks.json"' in body
    assert b"[]" in body


@pytest.mark.respx(base_url=base_url)
def test_preview_check_import(client: HubClient, respx_mock: MockRouter) -> None:
    respx_mock.post("/v2/checks/import/preview").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": {
                    "row_count": 2,
                    "compatible": False,
                    "message": "1 error",
                    "errors": ["row 2"],
                    "error_count": 1,
                }
            },
        )
    )

    preview = client.checks.preview_import(project_id=ID, file=b"[]")

    assert preview.compatible is False
    assert preview.errors == ["row 2"]
    assert preview.error_count == 1


@pytest.mark.respx(base_url=base_url)
def test_credit_rates_balance_history_and_ledger(client: HubClient, respx_mock: MockRouter) -> None:
    respx_mock.get("/v2/usage/credits/rates").mock(
        return_value=httpx.Response(200, json={"data": {"evaluation": 1.0, "scan": 2.5}})
    )
    respx_mock.get("/v2/usage/credits/balance-history").mock(
        return_value=httpx.Response(200, json={"data": [{"day": "2026-01-01", "balance": 10.0}]})
    )
    ledger_route = respx_mock.get("/v2/usage/credits/ledger").mock(
        return_value=httpx.Response(200, json={"data": [LEDGER_ENTRY], "metadata": PAGE})
    )
    respx_mock.get("/v2/usage/credits/ledger/export").mock(
        return_value=httpx.Response(200, json=[LEDGER_ENTRY], headers={"content-type": "application/json"})
    )

    rates = client.usage.retrieve_rates()
    history = client.usage.retrieve_balance_history(days=7)
    entries, meta = client.usage.list_ledger(
        entry_types=("debit", "refund"),
        newest_first=False,
        limit=10,
        offset=0,
        include_metadata=True,
    )
    exported = client.usage.export_ledger()

    assert rates == {"evaluation": 1.0, "scan": 2.5}
    assert history[0].day.isoformat() == "2026-01-01"
    assert history[0].balance == 10.0
    assert entries[0].entry_type == "debit"
    assert entries[0].amount == 1.5
    assert meta.total == 1
    assert exported[0].id == ID
    params = ledger_route.calls.last.request.url.params
    assert params.get_list("entry_types") == ["debit", "refund"]
    assert params["newest_first"] == "false"
    assert params["limit"] == "10"
    assert params["offset"] == "0"


@pytest.mark.respx(base_url=base_url)
def test_update_current_user(client: HubClient, respx_mock: MockRouter) -> None:
    route = respx_mock.patch("/v2/users/current").mock(return_value=httpx.Response(200, json={"data": CURRENT_USER}))

    user = client.users.update(first_name="Ada", last_name="Lovelace")

    assert user.first_name == "Ada"
    assert user.last_name == "Lovelace"
    assert user.is_admin is False
    assert user.groups[0].name == "admins"
    assert json.loads(route.calls.last.request.read()) == {"first_name": "Ada", "last_name": "Lovelace"}


@pytest.mark.respx(base_url=base_url)
def test_search_scenarios_sends_summary_and_parses_match(client: HubClient, respx_mock: MockRouter) -> None:
    route = respx_mock.post(f"/v2/datasets/{ID}/scenarios/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [
                    {
                        "id": ID,
                        "dataset_id": ID,
                        "created_at": NOW,
                        "updated_at": NOW,
                        "interactions": [],
                        "matched_interaction_position": 2,
                    }
                ],
                "metadata": PAGE,
            },
        )
    )

    scenarios = client.datasets.search_scenarios(ID, summary=True, query="hello")

    assert scenarios[0].matched_interaction_position == 2
    assert route.calls.last.request.url.params["summary"] == "true"
    assert json.loads(route.calls.last.request.read())["search"] == "hello"
