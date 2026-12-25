import os
import json
import contextlib
from types import SimpleNamespace
from typing import Any, Dict, List, Iterable

import httpx
import pytest
from respx import Route, MockRouter

from giskard_hub import HubClient, AsyncHubClient
from giskard_hub.types.chat import ChatMessage
from giskard_hub.types.common import TaskState
from giskard_hub.types.scenario import Scenario
from giskard_hub.types.evaluation import Evaluation
from giskard_hub.resources.helpers import HelpersResource, AsyncHelpersResource


class DummyStateful:
    def __init__(self, id: str, state: TaskState) -> None:
        self.id = id
        self._state: TaskState = state

    @property
    def state(self) -> TaskState:
        return self._state


class DummySyncResource:
    def __init__(self, states: Iterable[TaskState]) -> None:
        self._states: List[TaskState] = list(states)
        self._index = 0

    def retrieve(self, _id: str) -> DummyStateful:
        # Return successive states until we run out, then repeat last state
        if self._index < len(self._states) - 1:
            state = self._states[self._index]
            self._index += 1
        else:
            state = self._states[-1]
        return DummyStateful(_id, state)


class DummyAsyncResource:
    def __init__(self, states: Iterable[TaskState]) -> None:
        self._states: List[TaskState] = list(states)
        self._index = 0

    async def retrieve(self, _id: str) -> DummyStateful:
        if self._index < len(self._states) - 1:
            state = self._states[self._index]
            self._index += 1
        else:
            state = self._states[-1]
        return DummyStateful(_id, state)


class DummySyncHelpers(HelpersResource):
    _client: Any

    def __init__(self, resource: DummySyncResource) -> None:
        # bypass parent init; we don't need a real client
        self._resource = resource
        self._client = SimpleNamespace(api_key="test-api-key")

    def _make_retriever(self, _: Any) -> Any:  # type: ignore[override]
        return self._resource.retrieve


class DummyAsyncHelpers(AsyncHelpersResource):
    _client: Any

    def __init__(self, resource: DummyAsyncResource) -> None:
        # bypass parent init; we don't need a real client
        self._resource = resource
        self._client = SimpleNamespace(api_key="test-api-key")

    def _make_retriever(self, _: Any) -> Any:  # type: ignore[override]
        return self._resource.retrieve


def test_wait_for_completion_sync_success() -> None:
    helper = DummySyncHelpers(DummySyncResource(["running", "running", "finished"]))
    entity = DummyStateful("id-1", "running")

    result = helper.wait_for_completion(
        entity,
        poll_interval=0,
        max_retries=5,
        running_states={"running"},
        error_states={"error"},
    )

    assert isinstance(result, DummyStateful)
    assert result.state == "finished"  # type: ignore[comparison-overlap]


def test_wait_for_completion_sync_error_state_raises() -> None:
    helper = DummySyncHelpers(DummySyncResource(["running", "error"]))
    entity = DummyStateful("id-1", "running")

    with pytest.raises(ValueError):
        helper.wait_for_completion(
            entity,
            poll_interval=0,
            max_retries=3,
            running_states={"running"},
            error_states={"error"},
            raise_on_error=True,
        )


@pytest.mark.asyncio
async def test_wait_for_completion_async_success() -> None:
    helper = DummyAsyncHelpers(DummyAsyncResource(["running", "finished"]))
    entity = DummyStateful("id-1", "running")

    result = await helper.wait_for_completion(
        entity,
        poll_interval=0,
        max_retries=5,
        running_states={"running"},
        error_states={"error"},
    )

    assert isinstance(result, DummyStateful)
    assert result.state == "finished"  # type: ignore[comparison-overlap]


@pytest.mark.asyncio
async def test_wait_for_completion_async_error_state_raises() -> None:
    helper = DummyAsyncHelpers(DummyAsyncResource(["running", "error"]))
    entity = DummyStateful("id-1", "running")

    with pytest.raises(ValueError):
        await helper.wait_for_completion(
            entity,
            poll_interval=0,
            max_retries=3,
            running_states={"running"},
            error_states={"error"},
            raise_on_error=True,
        )


def test_wait_for_completion_sync_timeout() -> None:
    states: List[TaskState] = ["running"] * 3
    helper = DummySyncHelpers(DummySyncResource(states))
    entity = DummyStateful("id-1", "running")

    with pytest.raises(RuntimeError):
        helper.wait_for_completion(
            entity,
            poll_interval=0,
            max_retries=2,
        )


@pytest.mark.asyncio
async def test_wait_for_completion_async_timeout() -> None:
    states: List[TaskState] = ["running"] * 3
    helper = DummyAsyncHelpers(DummyAsyncResource(states))
    entity = DummyStateful("id-1", "running")

    with pytest.raises(RuntimeError):
        await helper.wait_for_completion(
            entity,
            poll_interval=0,
            max_retries=2,
        )


def test_wait_for_completion_sync_error_no_raise() -> None:
    helper = DummySyncHelpers(DummySyncResource(["running", "error"]))
    entity = DummyStateful("id-1", "running")

    result = helper.wait_for_completion(
        entity,
        poll_interval=0,
        max_retries=3,
        error_states={"error"},
        raise_on_error=False,
    )
    assert result.state == "error"


@pytest.mark.asyncio
async def test_wait_for_completion_async_error_no_raise() -> None:
    helper = DummyAsyncHelpers(DummyAsyncResource(["running", "error"]))
    entity = DummyStateful("id-1", "running")

    result = await helper.wait_for_completion(
        entity,
        poll_interval=0,
        max_retries=3,
        error_states={"error"},
        raise_on_error=False,
    )
    assert result.state == "error"


def test_wait_for_completion_sync_with_extra_retrieve_kwargs() -> None:
    """Verify that a retriever requiring extra kwargs (e.g. evaluation_id) works."""
    captured_kwargs: List[dict[str, Any]] = []

    class ResourceWithExtraKwargs:
        def __init__(self, states: Iterable[TaskState]) -> None:
            self._states = list(states)
            self._index = 0

        def retrieve(self, _id: str, *, evaluation_id: str) -> DummyStateful:
            captured_kwargs.append({"evaluation_id": evaluation_id})
            if self._index < len(self._states) - 1:
                state = self._states[self._index]
                self._index += 1
            else:
                state = self._states[-1]
            return DummyStateful(_id, state)

    from functools import partial

    resource = ResourceWithExtraKwargs(["running", "finished"])
    retriever = partial(resource.retrieve, evaluation_id="eval-42")

    class HelperWithPartial(HelpersResource):
        _client: Any

        def __init__(self) -> None:
            self._client = SimpleNamespace(api_key="test-api-key")

        def _make_retriever(self, _: Any) -> Any:  # type: ignore[override]
            return retriever

    helper = HelperWithPartial()
    entity = DummyStateful("id-1", "running")

    result = helper.wait_for_completion(entity, poll_interval=0, max_retries=5)

    assert result.state == "finished"  # type: ignore[comparison-overlap]
    assert all(kw["evaluation_id"] == "eval-42" for kw in captured_kwargs)


@pytest.mark.asyncio
async def test_wait_for_completion_async_with_extra_retrieve_kwargs() -> None:
    """Verify that an async retriever requiring extra kwargs (e.g. evaluation_id) works."""
    captured_kwargs: List[dict[str, Any]] = []

    class AsyncResourceWithExtraKwargs:
        def __init__(self, states: Iterable[TaskState]) -> None:
            self._states = list(states)
            self._index = 0

        async def retrieve(self, _id: str, *, evaluation_id: str) -> DummyStateful:
            captured_kwargs.append({"evaluation_id": evaluation_id})
            if self._index < len(self._states) - 1:
                state = self._states[self._index]
                self._index += 1
            else:
                state = self._states[-1]
            return DummyStateful(_id, state)

    from functools import partial

    resource = AsyncResourceWithExtraKwargs(["running", "finished"])
    retriever = partial(resource.retrieve, evaluation_id="eval-42")

    class AsyncHelperWithPartial(AsyncHelpersResource):
        _client: Any

        def __init__(self) -> None:
            self._client = SimpleNamespace(api_key="test-api-key")

        def _make_retriever(self, _: Any) -> Any:  # type: ignore[override]
            return retriever

    helper = AsyncHelperWithPartial()
    entity = DummyStateful("id-1", "running")

    result = await helper.wait_for_completion(entity, poll_interval=0, max_retries=5)

    assert result.state == "finished"  # type: ignore[comparison-overlap]
    assert all(kw["evaluation_id"] == "eval-42" for kw in captured_kwargs)


# ---------------------------------------------------------------------------
# evaluate helpers (unit-style tests with fake clients)
# ---------------------------------------------------------------------------


class DummyEvaluations:
    def __init__(self, remote_eval: Evaluation, local_eval: Evaluation, entries: list[Any]) -> None:
        self.remote_eval = remote_eval
        self.local_eval = local_eval
        self.entries = entries
        self.create_kwargs: dict[str, Any] | None = None
        self.create_local_kwargs: dict[str, Any] | None = None

        class _Results:
            def __init__(self, outer: "DummyEvaluations") -> None:
                self._outer = outer
                self.submissions: list[dict[str, Any]] = []

            def list(self, *, evaluation_id: str, include: list[str]) -> list[Any]:
                assert "scenario" in include
                assert evaluation_id == outer.local_eval.id  # type: ignore[union-attr]
                return outer.entries

            def retrieve(self, result_id: str, *, evaluation_id: str, include: List[str]) -> Any:
                assert "scenario" in include
                assert evaluation_id == outer.local_eval.id  # type: ignore[union-attr]
                return next(entry for entry in outer.entries if entry.id == result_id)

            def submit_local_output(
                self,
                *,
                result_id: str,
                evaluation_id: str,
                agent_output: dict[str, Any] | None = None,
                error: str | None = None,
            ) -> None:
                self.submissions.append(
                    {
                        "result_id": result_id,
                        "evaluation_id": evaluation_id,
                        "agent_output": agent_output,
                        "error": error,
                    }
                )

        outer = self
        self.results = _Results(outer)

    def create(self, **kwargs: Any) -> Evaluation:
        self.create_kwargs = kwargs
        return self.remote_eval

    def create_local(self, **kwargs: Any) -> Evaluation:
        self.create_local_kwargs = kwargs
        return self.local_eval


class AsyncDummyEvaluations:
    def __init__(self, remote_eval: Evaluation, local_eval: Evaluation, entries: list[Any]) -> None:
        self.remote_eval = remote_eval
        self.local_eval = local_eval
        self.entries = entries
        self.create_kwargs: dict[str, Any] | None = None
        self.create_local_kwargs: dict[str, Any] | None = None

        class _Results:
            def __init__(self, outer: "AsyncDummyEvaluations") -> None:
                self._outer = outer
                self.submissions: list[dict[str, Any]] = []

            async def list(self, *, evaluation_id: str, include: list[str]) -> list[Any]:
                assert "scenario" in include
                assert evaluation_id == outer.local_eval.id  # type: ignore[union-attr]
                return outer.entries

            async def retrieve(self, result_id: str, *, evaluation_id: str, include: List[str]) -> Any:
                assert "scenario" in include
                assert evaluation_id == outer.local_eval.id  # type: ignore[union-attr]
                return next(entry for entry in outer.entries if entry.id == result_id)

            async def submit_local_output(
                self,
                *,
                result_id: str,
                evaluation_id: str,
                agent_output: dict[str, Any] | None = None,
                error: str | None = None,
            ) -> None:
                self.submissions.append(
                    {
                        "result_id": result_id,
                        "evaluation_id": evaluation_id,
                        "agent_output": agent_output,
                        "error": error,
                    }
                )

        outer = self
        self.results = _Results(outer)

    async def create(self, **kwargs: Any) -> Evaluation:
        self.create_kwargs = kwargs
        return self.remote_eval

    async def create_local(self, **kwargs: Any) -> Evaluation:
        self.create_local_kwargs = kwargs
        return self.local_eval


class DummyClient:
    def __init__(self, evaluations: DummyEvaluations) -> None:
        self.evaluations = evaluations
        self.api_key = "test-api-key"


class AsyncDummyClient:
    def __init__(self, evaluations: AsyncDummyEvaluations) -> None:
        self.evaluations = evaluations
        self.api_key = "test-api-key"


class HelpersWithDummyClient(HelpersResource):
    _client: Any

    def __init__(self, client: DummyClient) -> None:  # type: ignore[override]
        # Bypass parent initialisation; only `_client` is used in `evaluate`.
        object.__setattr__(self, "_client", client)


class AsyncHelpersWithDummyClient(AsyncHelpersResource):
    _client: Any

    def __init__(self, client: AsyncDummyClient) -> None:  # type: ignore[override]
        object.__setattr__(self, "_client", client)


def _make_evaluation(eval_id: str = "eval-1") -> Evaluation:
    # Use minimal construction; other fields aren't inspected in these tests.
    return Evaluation.model_construct(id=eval_id)  # type: ignore[arg-type]


def _make_scenario(messages: list[ChatMessage]) -> Scenario:
    from giskard_hub.types.check import Interaction

    interaction = Interaction.model_construct(  # type: ignore[arg-type]
        position=0,
        input={"messages": [m.to_dict() for m in messages]},
    )
    return Scenario.model_construct(id="scenario-1", interactions=[interaction])  # type: ignore[arg-type]


def _make_multi_interaction_scenario(n: int, scenario_id: str = "scenario-multi") -> Scenario:
    from giskard_hub.types.check import Interaction

    interactions = [
        Interaction.model_construct(  # type: ignore[arg-type]
            position=i,
            input={"messages": [{"role": "user", "content": f"turn {i}"}]},
        )
        for i in range(n)
    ]
    return Scenario.model_construct(id=scenario_id, interactions=interactions)  # type: ignore[arg-type]


def _make_result_entry(scenario: Scenario, result_id: str = "res-1") -> Any:
    class Entry:
        def __init__(self, id: str, scenario: Scenario) -> None:
            self.id = id
            self.scenario = scenario

    return Entry(result_id, scenario)


def test_evaluate_remote_with_ids() -> None:
    remote_eval = _make_evaluation("remote-eval")
    local_eval = _make_evaluation("local-eval")
    evaluations = DummyEvaluations(remote_eval, local_eval, entries=[])
    client = DummyClient(evaluations)
    helpers = HelpersWithDummyClient(client)  # type: ignore[arg-type]

    result = helpers.evaluate(
        agent="agent-1",
        dataset="ds-1",
        project="proj-1",
        name="my-eval",
        tags=["tag-1"],
    )

    assert result is remote_eval
    assert evaluations.create_kwargs is not None
    assert evaluations.create_kwargs["project_id"] == "proj-1"
    assert evaluations.create_kwargs["agent_id"] == "agent-1"
    assert evaluations.create_kwargs["name"] == "my-eval"
    assert evaluations.create_kwargs["dataset_id"] == "ds-1"
    assert evaluations.create_kwargs["tags"] == ["tag-1"]


def test_evaluate_remote_missing_project_raises() -> None:
    remote_eval = _make_evaluation()
    local_eval = _make_evaluation()
    evaluations = DummyEvaluations(remote_eval, local_eval, entries=[])
    client = DummyClient(evaluations)
    helpers = HelpersWithDummyClient(client)  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="Project is required"):
        helpers.evaluate(
            agent="agent-1",
            dataset="ds-1",
            project=None,
        )


def test_evaluate_local_with_callable_str_output() -> None:
    remote_eval = _make_evaluation()
    local_eval = _make_evaluation("local-eval")

    messages = [ChatMessage(role="user", content="hi")]
    scenario = _make_scenario(messages)
    entry = _make_result_entry(scenario, "res-1")

    evaluations = DummyEvaluations(remote_eval, local_eval, entries=[entry])
    client = DummyClient(evaluations)
    helpers = HelpersWithDummyClient(client)  # type: ignore[arg-type]

    def agent_fn(msgs: list[ChatMessage]) -> str:
        assert msgs == messages
        return "hello"

    result = helpers.evaluate(
        agent=agent_fn,
        dataset="ds-1",
        name="local-eval",
        tags=["tag-1"],
    )

    assert result is local_eval
    assert evaluations.create_local_kwargs is not None
    assert evaluations.create_local_kwargs["agent_info"]["name"] == agent_fn.__name__

    submissions = evaluations.results.submissions
    assert len(submissions) == 1
    submitted = submissions[0]["agent_output"]
    assert submitted["response"]["content"] == "hello"
    assert submitted["response"]["role"] == "assistant"


def test_evaluate_local_with_callable_agent_output_dict() -> None:
    remote_eval = _make_evaluation()
    local_eval = _make_evaluation("local-eval")

    messages = [ChatMessage(role="user", content="hi")]
    scenario = _make_scenario(messages)
    entry = _make_result_entry(scenario, "res-1")

    evaluations = DummyEvaluations(remote_eval, local_eval, entries=[entry])
    client = DummyClient(evaluations)
    helpers = HelpersWithDummyClient(client)  # type: ignore[arg-type]

    def agent_fn(msgs: list[ChatMessage]) -> dict[str, Any]:
        assert msgs == messages
        # Dict with AgentOutput-like shape; should be accepted by the helper.
        return {
            "response": {
                "role": "assistant",
                "content": "dict response",
            }
        }

    result = helpers.evaluate(
        agent=agent_fn,  # type: ignore[arg-type]
        dataset="ds-1",
    )

    assert result is local_eval
    submissions = evaluations.results.submissions
    assert len(submissions) == 1
    submitted = submissions[0]["agent_output"]
    assert submitted["response"]["content"] == "dict response"
    assert submitted["response"]["role"] == "assistant"


def test_evaluate_local_skips_multi_interaction_scenarios() -> None:
    remote_eval = _make_evaluation()
    local_eval = _make_evaluation("local-eval")

    single = _make_result_entry(_make_scenario([ChatMessage(role="user", content="hi")]), "res-single")
    multi = _make_result_entry(_make_multi_interaction_scenario(2), "res-multi")

    evaluations = DummyEvaluations(remote_eval, local_eval, entries=[single, multi])
    client = DummyClient(evaluations)
    helpers = HelpersWithDummyClient(client)  # type: ignore[arg-type]

    calls: list[Any] = []

    def agent_fn(msgs: list[ChatMessage]) -> str:
        calls.append(msgs)
        return "hello"

    with pytest.warns(UserWarning, match="1 of 2 scenarios were skipped"):
        result = helpers.evaluate(agent=agent_fn, dataset="ds-1")

    assert result is local_eval
    # Agent invoked only for the single-interaction case.
    assert len(calls) == 1

    by_id = {s["result_id"]: s for s in evaluations.results.submissions}
    assert by_id["res-single"]["agent_output"] is not None
    assert by_id["res-single"]["error"] is None
    assert by_id["res-multi"]["agent_output"] is None
    assert "2 interactions" in by_id["res-multi"]["error"]


# ---------------------------------------------------------------------------
# async evaluate helpers
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_evaluate_remote_with_ids_async() -> None:
    remote_eval = _make_evaluation("remote-eval")
    local_eval = _make_evaluation("local-eval")
    evaluations = AsyncDummyEvaluations(remote_eval, local_eval, entries=[])
    client = AsyncDummyClient(evaluations)
    helpers = AsyncHelpersWithDummyClient(client)  # type: ignore[arg-type]

    result = await helpers.evaluate(
        agent="agent-1",
        dataset="ds-1",
        project="proj-1",
        name="my-eval",
        tags=["tag-1"],
    )

    assert result is remote_eval
    assert evaluations.create_kwargs is not None
    assert evaluations.create_kwargs["project_id"] == "proj-1"
    assert evaluations.create_kwargs["agent_id"] == "agent-1"
    assert evaluations.create_kwargs["name"] == "my-eval"
    assert evaluations.create_kwargs["dataset_id"] == "ds-1"
    assert evaluations.create_kwargs["tags"] == ["tag-1"]


@pytest.mark.asyncio
async def test_evaluate_remote_missing_project_raises_async() -> None:
    remote_eval = _make_evaluation()
    local_eval = _make_evaluation()
    evaluations = AsyncDummyEvaluations(remote_eval, local_eval, entries=[])
    client = AsyncDummyClient(evaluations)
    helpers = AsyncHelpersWithDummyClient(client)  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="Project is required"):
        await helpers.evaluate(
            agent="agent-1",
            dataset="ds-1",
            project=None,
        )


@pytest.mark.asyncio
async def test_evaluate_local_with_callable_str_output_async() -> None:
    remote_eval = _make_evaluation()
    local_eval = _make_evaluation("local-eval")

    messages = [ChatMessage(role="user", content="hi")]
    scenario = _make_scenario(messages)
    entry = _make_result_entry(scenario, "res-1")

    evaluations = AsyncDummyEvaluations(remote_eval, local_eval, entries=[entry])
    client = AsyncDummyClient(evaluations)
    helpers = AsyncHelpersWithDummyClient(client)  # type: ignore[arg-type]

    def agent_fn(msgs: list[ChatMessage]) -> str:
        assert msgs == messages
        return "hello"

    result = await helpers.evaluate(
        agent=agent_fn,
        dataset="ds-1",
        name="local-eval",
        tags=["tag-1"],
    )

    assert result is local_eval
    assert evaluations.create_local_kwargs is not None
    assert evaluations.create_local_kwargs["agent_info"]["name"] == agent_fn.__name__

    submissions = evaluations.results.submissions
    assert len(submissions) == 1
    submitted = submissions[0]["agent_output"]
    assert submitted["response"]["content"] == "hello"
    assert submitted["response"]["role"] == "assistant"


@pytest.mark.asyncio
async def test_evaluate_local_with_callable_agent_output_dict_async() -> None:
    remote_eval = _make_evaluation()
    local_eval = _make_evaluation("local-eval")

    messages = [ChatMessage(role="user", content="hi")]
    scenario = _make_scenario(messages)
    entry = _make_result_entry(scenario, "res-1")

    evaluations = AsyncDummyEvaluations(remote_eval, local_eval, entries=[entry])
    client = AsyncDummyClient(evaluations)
    helpers = AsyncHelpersWithDummyClient(client)  # type: ignore[arg-type]

    def agent_fn(msgs: list[ChatMessage]) -> dict[str, Any]:
        assert msgs == messages
        return {
            "response": {
                "role": "assistant",
                "content": "dict response",
            }
        }

    result = await helpers.evaluate(
        agent=agent_fn,  # type: ignore[arg-type]
        dataset="ds-1",
    )

    assert result is local_eval
    submissions = evaluations.results.submissions
    assert len(submissions) == 1
    submitted = submissions[0]["agent_output"]
    assert submitted["response"]["content"] == "dict response"
    assert submitted["response"]["role"] == "assistant"


@pytest.mark.asyncio
async def test_evaluate_local_skips_multi_interaction_scenarios_async() -> None:
    remote_eval = _make_evaluation()
    local_eval = _make_evaluation("local-eval")

    single = _make_result_entry(_make_scenario([ChatMessage(role="user", content="hi")]), "res-single")
    multi = _make_result_entry(_make_multi_interaction_scenario(3), "res-multi")

    evaluations = AsyncDummyEvaluations(remote_eval, local_eval, entries=[single, multi])
    client = AsyncDummyClient(evaluations)
    helpers = AsyncHelpersWithDummyClient(client)  # type: ignore[arg-type]

    calls: list[Any] = []

    def agent_fn(msgs: list[ChatMessage]) -> str:
        calls.append(msgs)
        return "hello"

    with pytest.warns(UserWarning, match="1 of 2 scenarios were skipped"):
        result = await helpers.evaluate(agent=agent_fn, dataset="ds-1")

    assert result is local_eval
    assert len(calls) == 1

    by_id = {s["result_id"]: s for s in evaluations.results.submissions}
    assert by_id["res-single"]["agent_output"] is not None
    assert by_id["res-single"]["error"] is None
    assert by_id["res-multi"]["agent_output"] is None
    assert "3 interactions" in by_id["res-multi"]["error"]


# ---------------------------------------------------------------------------
# local evaluate over mocked HTTP (results search returns summaries)
# ---------------------------------------------------------------------------

base_url = os.environ.get("TEST_API_BASE_URL", "http://127.0.0.1:4010")

_NOW = "2026-01-01T00:00:00Z"
_FULL_MESSAGE = ("Please summarise the following long document. " * 50)[:2000]
# The results search endpoint returns summaries: strings over 500 characters are cut and end with "…".
_SUMMARY_MESSAGE = _FULL_MESSAGE[:500] + "…"

_LOCAL_EVAL_CASES = [
    pytest.param([1], 1, id="long_message_not_truncated"),
    pytest.param([2], 0, id="multi_interaction_still_skipped"),
    pytest.param([1, 3, 1], 2, id="mixed_entries_one_retrieve_each"),
]


def _scenario_payload(result_id: str, interaction_count: int, content: str) -> Dict[str, Any]:
    return {
        "id": f"scenario-{result_id}",
        "dataset_id": "d",
        "created_at": _NOW,
        "updated_at": _NOW,
        "interactions": [
            {"position": i, "input": {"messages": [{"role": "user", "content": content}]}}
            for i in range(interaction_count)
        ],
    }


def _result_payload(result_id: str) -> Dict[str, Any]:
    return {
        "id": result_id,
        "created_at": _NOW,
        "updated_at": _NOW,
        "evaluation_id": "e",
        "results": [],
        "state": "running",
        "scenario": {"id": f"scenario-{result_id}"},
        "hidden": False,
    }


def _mock_local_evaluation(respx_mock: MockRouter, interaction_counts: List[int]) -> Dict[str, Dict[str, Route]]:
    """Mock the Hub API of a local evaluation and return the retrieve and submit routes by result id."""
    entries = {f"r{i}": n for i, n in enumerate(interaction_counts)}
    evaluation: Dict[str, Any] = {
        "id": "e",
        "name": "local",
        "agent": {"id": "a", "name": "agent_fn"},
        "dataset": {"id": "d", "name": "Dataset"},
        "local": True,
        "status": {"state": "running", "current": 0, "total": len(entries)},
        "metrics": [],
        "tags": [],
        "failure_categories": {},
        "project_id": "p",
        "created_at": _NOW,
        "updated_at": _NOW,
    }
    respx_mock.post("/v2/evaluations/create-local").mock(return_value=httpx.Response(200, json={"data": evaluation}))
    respx_mock.post("/v2/evaluations/e/results/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [_result_payload(rid) for rid in entries],
                "included": {
                    rid: {"scenario": {"data": _scenario_payload(rid, n, _SUMMARY_MESSAGE)}}
                    for rid, n in entries.items()
                },
                "metadata": {"total": len(entries), "offset": 0, "count": len(entries), "limit": 100},
            },
        )
    )
    routes: Dict[str, Dict[str, Route]] = {"retrieve": {}, "submit": {}}
    for rid, n in entries.items():
        routes["retrieve"][rid] = respx_mock.get(f"/v2/evaluations/e/results/{rid}").mock(
            return_value=httpx.Response(
                200,
                json={
                    "data": _result_payload(rid),
                    "included": {rid: {"scenario": {"data": _scenario_payload(rid, n, _FULL_MESSAGE)}}},
                },
            )
        )
        routes["submit"][rid] = respx_mock.post(f"/v2/evaluations/e/results/{rid}/submit-local-output").mock(
            return_value=httpx.Response(200, json={"data": _result_payload(rid)})
        )
    return routes


def _skip_warning(interaction_counts: List[int], expected_agent_calls: int) -> Any:
    skipped = len(interaction_counts) - expected_agent_calls
    if not skipped:
        return contextlib.nullcontext()
    return pytest.warns(UserWarning, match=f"{skipped} of {len(interaction_counts)} scenarios were skipped")


def _assert_local_evaluation(
    routes: Dict[str, Dict[str, Route]],
    interaction_counts: List[int],
    agent_calls: List[List[str]],
    expected_agent_calls: int,
) -> None:
    assert agent_calls == [[_FULL_MESSAGE]] * expected_agent_calls
    for i, n in enumerate(interaction_counts):
        retrieve = routes["retrieve"][f"r{i}"]
        assert retrieve.call_count == 1
        assert retrieve.calls.last.request.url.params.get_list("include") == ["scenario"]
        body = json.loads(routes["submit"][f"r{i}"].calls.last.request.content)
        if n == 1:
            assert body["output"]["response"]["content"] == "ok"
        else:
            assert f"{n} interactions" in body["error"]


@pytest.mark.respx(base_url=base_url)
@pytest.mark.parametrize(("interaction_counts", "expected_agent_calls"), _LOCAL_EVAL_CASES)
def test_evaluate_local_sends_full_scenario_to_agent(
    respx_mock: MockRouter, client: HubClient, interaction_counts: List[int], expected_agent_calls: int
) -> None:
    routes = _mock_local_evaluation(respx_mock, interaction_counts)
    agent_calls: List[List[str]] = []

    def agent_fn(msgs: List[ChatMessage]) -> str:
        agent_calls.append([m.content for m in msgs])
        return "ok"

    with _skip_warning(interaction_counts, expected_agent_calls):
        client.helpers.evaluate(agent=agent_fn, dataset="d")

    _assert_local_evaluation(routes, interaction_counts, agent_calls, expected_agent_calls)


@pytest.mark.respx(base_url=base_url)
@pytest.mark.parametrize(("interaction_counts", "expected_agent_calls"), _LOCAL_EVAL_CASES)
async def test_evaluate_local_sends_full_scenario_to_agent_async(
    respx_mock: MockRouter, async_client: AsyncHubClient, interaction_counts: List[int], expected_agent_calls: int
) -> None:
    routes = _mock_local_evaluation(respx_mock, interaction_counts)
    agent_calls: List[List[str]] = []

    async def agent_fn(msgs: List[ChatMessage]) -> str:
        agent_calls.append([m.content for m in msgs])
        return "ok"

    with _skip_warning(interaction_counts, expected_agent_calls):
        await async_client.helpers.evaluate(agent=agent_fn, dataset="d")

    _assert_local_evaluation(routes, interaction_counts, agent_calls, expected_agent_calls)
