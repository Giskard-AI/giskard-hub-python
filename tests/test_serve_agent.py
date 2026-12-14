"""Tests for `helpers.serve_agent` against an in-process fake agent proxy."""

# ruff: noqa: ARG001, ARG002, ARG005

import json
import asyncio
from typing import Any, Dict, List, Optional

import pytest
from pydantic import BaseModel

pytest.importorskip("websockets")

from websockets.http11 import Response  # noqa: E402
from websockets.asyncio.server import serve  # noqa: E402
from websockets.datastructures import Headers  # noqa: E402

from giskard_hub import HubClient, AsyncHubClient  # noqa: E402
from giskard_hub.lib import agent_proxy  # noqa: E402
from giskard_hub.lib.agent_proxy import (  # noqa: E402
    AgentProxyError,
    AgentProxyConflictError,
    AgentProxyPermissionError,
    AgentProxyAuthenticationError,
)

TRACE: Dict[str, Any] = {"interactions": [], "annotations": {}}  # Trace constructor params, as the Hub sends them


class FakeProxy:
    """Minimal agent proxy: scripted handshake statuses, records frames, lets tests push requests."""

    def __init__(self) -> None:
        self.handshake_statuses: List[int] = []  # popped one per connection attempt, then 101
        self.attempts = 0
        self.headers: List[Any] = []
        self.paths: List[str] = []
        self.sockets: List[Any] = []
        self.responses: "asyncio.Queue[Dict[str, Any]]" = asyncio.Queue()
        self.pongs = 0
        self.port = 0
        self.close_on_connect = False  # accept the handshake, then drop the socket at once

    async def _process_request(self, connection: Any, request: Any) -> Optional[Response]:
        self.attempts += 1
        self.headers.append(request.headers)
        self.paths.append(request.path)
        if self.handshake_statuses:
            status = self.handshake_statuses.pop(0)
            if status != 101:
                return Response(status, "denied", Headers(), b"")
        return None

    async def _handler(self, ws: Any) -> None:
        self.sockets.append(ws)
        if self.close_on_connect:
            await ws.close(1011)
            return
        async for raw in ws:
            frame = json.loads(raw)
            if frame["type"] == "pong":
                self.pongs += 1
            else:
                await self.responses.put(frame)

    async def request(self, req_id: str, body: Dict[str, Any], socket: int = -1) -> Dict[str, Any]:
        await self.sockets[socket].send(json.dumps({"type": "request", "id": req_id, "body": body, "headers": {}}))
        return await asyncio.wait_for(self.responses.get(), 5)

    async def wait_connected(self, n: int = 1) -> None:
        for _ in range(500):
            if len(self.sockets) >= n:
                return
            await asyncio.sleep(0.01)
        raise AssertionError("agent never connected")


@pytest.fixture
async def proxy():
    p = FakeProxy()
    async with serve(p._handler, "127.0.0.1", 0, process_request=p._process_request) as server:
        p.port = server.sockets[0].getsockname()[1]
        yield p


@pytest.fixture
def client(proxy: FakeProxy) -> AsyncHubClient:
    return AsyncHubClient(api_key="k-1", base_url=f"http://127.0.0.1:{proxy.port}")


@pytest.fixture(autouse=True)
def fast_backoff(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(agent_proxy, "_BACKOFF_BASE", 0.01)


def start(client: AsyncHubClient, *args: Any, **kwargs: Any) -> "asyncio.Task[None]":
    return asyncio.create_task(client.helpers.serve_agent(*args, **kwargs))


async def stop(task: "asyncio.Task[None]") -> None:
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task


async def test_connects_with_api_key_and_replies_with_outputs_and_metadata(
    proxy: FakeProxy, client: AsyncHubClient
) -> None:
    seen: List[Any] = []

    async def handler(inputs: Dict[str, Any], trace: Dict[str, Any]) -> Any:
        seen.append((inputs, trace))
        return FakeInteraction(inputs=inputs, outputs={"response": "hi"}, metadata={"thread_id": "t1"})

    task = start(client, "a1", handler)
    await proxy.wait_connected()
    body = {"inputs": {"messages": []}, "trace": TRACE}
    reply = await proxy.request("r1", body)
    await stop(task)

    assert proxy.paths == ["/_agent-proxy/connect/a1"]
    assert proxy.headers[0]["X-API-Key"] == "k-1"
    assert seen == [(body["inputs"], TRACE)]  # trace is passed as sent, incl. annotations
    assert reply == {
        "type": "response",
        "id": "r1",
        "status": 200,
        "body": {"outputs": {"response": "hi"}, "metadata": {"thread_id": "t1"}},
    }


async def test_plain_outputs_omit_metadata_and_sync_handler_runs_in_thread(
    proxy: FakeProxy, client: AsyncHubClient
) -> None:
    import threading

    threads: List[int] = []

    def handler(inputs: Dict[str, Any]) -> Any:  # single-turn: no trace parameter
        threads.append(threading.get_ident())
        return {"response": inputs["q"]}

    task = start(client, "a1", handler)
    await proxy.wait_connected()
    reply = await proxy.request("r1", {"inputs": {"q": "x"}, "trace": TRACE})
    await stop(task)

    assert reply["body"] == {"outputs": {"response": "x"}}
    assert threads and threads[0] != threading.get_ident()


async def test_second_turn_handler_reads_metadata_from_trace(proxy: FakeProxy, client: AsyncHubClient) -> None:
    def handler(inputs: Dict[str, Any], trace: Dict[str, Any]) -> Any:
        interactions = trace["interactions"]
        thread = interactions[-1]["metadata"]["thread_id"] if interactions else "new"
        return {"thread": thread}

    task = start(client, "a1", handler)
    await proxy.wait_connected()
    trace = {**TRACE, "interactions": [{"inputs": {}, "outputs": {}, "metadata": {"thread_id": "t1"}}]}
    reply = await proxy.request("r1", {"inputs": {}, "trace": trace})
    await stop(task)

    assert reply["body"]["outputs"] == {"thread": "t1"}


async def test_handler_exception_becomes_500(proxy: FakeProxy, client: AsyncHubClient) -> None:
    async def handler(inputs: Dict[str, Any]) -> Any:
        raise ValueError("boom")

    task = start(client, "a1", handler)
    await proxy.wait_connected()
    reply = await proxy.request("r1", {"inputs": {}, "trace": TRACE})
    await stop(task)

    assert reply["status"] == 500
    assert "boom" in reply["body"]["error"]["message"]


async def test_concurrent_requests_are_correlated_by_id(proxy: FakeProxy, client: AsyncHubClient) -> None:
    async def handler(inputs: Dict[str, Any]) -> Any:
        await asyncio.sleep(inputs["delay"])
        return {"n": inputs["n"]}

    task = start(client, "a1", handler)
    await proxy.wait_connected()
    ws = proxy.sockets[0]
    # the slow request goes first; its reply must come back last, with its own id
    await ws.send(
        json.dumps({"type": "request", "id": "slow", "body": {"inputs": {"delay": 0.3, "n": 1}, "trace": TRACE}})
    )
    await ws.send(
        json.dumps({"type": "request", "id": "fast", "body": {"inputs": {"delay": 0, "n": 2}, "trace": TRACE}})
    )
    first = await asyncio.wait_for(proxy.responses.get(), 5)
    second = await asyncio.wait_for(proxy.responses.get(), 5)
    await stop(task)

    assert (first["id"], first["body"]["outputs"]) == ("fast", {"n": 2})
    assert (second["id"], second["body"]["outputs"]) == ("slow", {"n": 1})


async def test_max_concurrency_limits_in_flight_handlers(proxy: FakeProxy, client: AsyncHubClient) -> None:
    running = peak = 0

    async def handler(inputs: Dict[str, Any]) -> Any:
        nonlocal running, peak
        running += 1
        peak = max(peak, running)
        await asyncio.sleep(0.05)
        running -= 1
        return {}

    task = start(client, "a1", handler, max_concurrency=2)
    await proxy.wait_connected()
    for i in range(5):
        await proxy.sockets[0].send(
            json.dumps({"type": "request", "id": str(i), "body": {"inputs": {}, "trace": TRACE}})
        )
    for _ in range(5):
        await asyncio.wait_for(proxy.responses.get(), 5)
    await stop(task)

    assert peak == 2


async def test_answers_json_ping_with_pong(proxy: FakeProxy, client: AsyncHubClient) -> None:
    task = start(client, "a1", lambda inputs: {})
    await proxy.wait_connected()
    await proxy.sockets[0].send('{"type":"ping"}')
    for _ in range(200):
        if proxy.pongs:
            break
        await asyncio.sleep(0.01)
    await stop(task)

    assert proxy.pongs == 1


@pytest.mark.parametrize(
    "status, exc",
    [(401, AgentProxyAuthenticationError), (403, AgentProxyPermissionError), (409, AgentProxyConflictError)],
)
async def test_fatal_handshake_status_raises_without_retry(
    proxy: FakeProxy, client: AsyncHubClient, status: int, exc: type
) -> None:
    proxy.handshake_statuses = [status]
    with pytest.raises(exc):
        await asyncio.wait_for(client.helpers.serve_agent("a1", lambda inputs: {}), 5)
    assert proxy.attempts == 1


@pytest.mark.parametrize("status", [400, 404])
async def test_other_client_error_handshake_raises_without_retry(
    proxy: FakeProxy, client: AsyncHubClient, status: int
) -> None:
    proxy.handshake_statuses = [status]
    with pytest.raises(AgentProxyError, match=str(status)):
        await asyncio.wait_for(client.helpers.serve_agent("a1", lambda inputs: {}), 5)
    assert proxy.attempts == 1


@pytest.mark.parametrize("status", [408, 429])
async def test_transient_client_error_handshake_is_retried(
    proxy: FakeProxy, client: AsyncHubClient, status: int
) -> None:
    proxy.handshake_statuses = [status]
    task = start(client, "a1", lambda inputs: {"ok": True})
    await proxy.wait_connected()
    await stop(task)

    assert proxy.attempts == 2


@pytest.mark.parametrize("code, exc", [(4401, AgentProxyAuthenticationError), (4403, AgentProxyPermissionError)])
async def test_fatal_close_code_raises(proxy: FakeProxy, client: AsyncHubClient, code: int, exc: type) -> None:
    task = start(client, "a1", lambda inputs: {})
    await proxy.wait_connected()
    await proxy.sockets[0].close(code)
    with pytest.raises(exc):
        await asyncio.wait_for(task, 5)
    assert proxy.attempts == 1


@pytest.mark.parametrize("how", ["502", "1001", "1011"])
async def test_retryable_failures_reconnect_with_backoff(proxy: FakeProxy, client: AsyncHubClient, how: str) -> None:
    if how == "502":
        proxy.handshake_statuses = [502, 502]
    task = start(client, "a1", lambda inputs: {"ok": True})
    await proxy.wait_connected()
    if how != "502":
        await proxy.sockets[0].close(int(how))
        await proxy.wait_connected(2)
    reply = await proxy.request("r1", {"inputs": {}, "trace": TRACE})
    await stop(task)

    assert reply["body"]["outputs"] == {"ok": True}
    assert proxy.attempts >= 2


async def test_backoff_grows_and_is_capped() -> None:
    delays = [agent_proxy._backoff(n) for n in range(0, 12)]
    assert all(0 <= d <= 30 for d in delays)
    assert max(agent_proxy._backoff(50) for _ in range(200)) <= 30


async def test_serves_several_agents_one_socket_each(proxy: FakeProxy, client: AsyncHubClient) -> None:
    task = start(client, {"a1": lambda inputs: {"who": "a1"}, "a2": lambda inputs: {"who": "a2"}})
    await proxy.wait_connected(2)
    await stop(task)

    assert sorted(proxy.paths) == ["/_agent-proxy/connect/a1", "/_agent-proxy/connect/a2"]


async def test_argument_validation(client: AsyncHubClient) -> None:
    with pytest.raises(TypeError):
        await client.helpers.serve_agent("a1")
    with pytest.raises(TypeError):
        await client.helpers.serve_agent({"a1": lambda inputs: {}}, lambda inputs: {})
    with pytest.raises(ValueError):
        await client.helpers.serve_agent({})
    with pytest.raises(ValueError):
        await client.helpers.serve_agent("a1", lambda inputs: {}, max_concurrency=0)


def test_sync_client_serve_agent_raises_on_fatal_status() -> None:
    import threading

    p = FakeProxy()
    p.handshake_statuses = [403]
    ready = threading.Event()
    stop_server = threading.Event()

    async def run_server() -> None:
        async with serve(p._handler, "127.0.0.1", 0, process_request=p._process_request) as server:
            p.port = server.sockets[0].getsockname()[1]
            ready.set()
            while not stop_server.is_set():
                await asyncio.sleep(0.01)

    t = threading.Thread(target=lambda: asyncio.run(run_server()))
    t.start()
    try:
        assert ready.wait(5)
        hub = HubClient(api_key="k", base_url=f"http://127.0.0.1:{p.port}")
        with pytest.raises(AgentProxyPermissionError):
            hub.helpers.serve_agent("a1", lambda inputs: {})
    finally:
        stop_server.set()
        t.join(5)


def test_missing_extra_gives_clear_import_error(monkeypatch: pytest.MonkeyPatch) -> None:
    import builtins

    real_import = builtins.__import__

    def fake_import(name: str, *a: Any, **k: Any) -> Any:
        if name.startswith("websockets"):
            raise ImportError("no websockets")
        return real_import(name, *a, **k)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    with pytest.raises(ImportError, match=r"giskard-hub\[websocket\]"):
        agent_proxy._require_websockets()


def test_error_hierarchy() -> None:
    assert issubclass(AgentProxyAuthenticationError, AgentProxyError)


async def _reply_for(proxy: FakeProxy, client: AsyncHubClient, handler: Any, body: Dict[str, Any]) -> Dict[str, Any]:
    task = start(client, "a1", handler)
    await proxy.wait_connected()
    reply = await proxy.request("r1", body)
    await stop(task)
    return reply


async def test_inputs_and_outputs_are_passed_through_whatever_their_type(
    proxy: FakeProxy, client: AsyncHubClient
) -> None:
    reply = await _reply_for(proxy, client, lambda inputs: f"echo {inputs}", {"inputs": "x", "trace": TRACE})

    assert reply["body"] == {"outputs": "echo x"}


class FakeInteraction(BaseModel):  # same shape as giskard.checks.Interaction
    inputs: Any
    outputs: Any
    metadata: Dict[str, Any] = {}


async def test_interaction_return_supplies_outputs_and_metadata(proxy: FakeProxy, client: AsyncHubClient) -> None:
    def handler(inputs: Any, trace: Any) -> Any:
        return FakeInteraction(inputs=inputs, outputs="hello", metadata={"id": "42"})

    reply = await _reply_for(proxy, client, handler, {"inputs": {"q": "x"}, "trace": TRACE})

    assert reply["body"] == {"outputs": "hello", "metadata": {"id": "42"}}


class FakeTrace(BaseModel):  # same constructor params as giskard.checks.Trace
    interactions: List[FakeInteraction] = []
    annotations: Dict[str, Any] = {}


async def test_trace_annotated_with_a_model_is_validated_into_it(proxy: FakeProxy, client: AsyncHubClient) -> None:
    def handler(inputs: Any, trace: FakeTrace) -> Any:
        return {"seen": type(trace).__name__, "last": trace.interactions[-1].metadata["id"]}

    trace = {**TRACE, "interactions": [{"inputs": {}, "outputs": {}, "metadata": {"id": "7"}}]}
    reply = await _reply_for(proxy, client, handler, {"inputs": {}, "trace": trace})

    assert reply["body"]["outputs"] == {"seen": "FakeTrace", "last": "7"}


async def test_non_serializable_return_is_a_500(proxy: FakeProxy, client: AsyncHubClient) -> None:
    reply = await _reply_for(proxy, client, lambda inputs: object(), {"inputs": {}, "trace": TRACE})

    assert reply["status"] == 500


class SubTrace(FakeTrace):
    @property
    def last_id(self) -> str:
        return self.interactions[-1].metadata["id"]


async def test_trace_annotated_with_a_subclass_receives_the_subclass(proxy: FakeProxy, client: AsyncHubClient) -> None:
    def handler(inputs: Any, trace: SubTrace) -> Any:
        return {"seen": type(trace).__name__, "last": trace.last_id}

    trace = {**TRACE, "interactions": [{"inputs": {}, "outputs": {}, "metadata": {"id": "9"}}]}
    reply = await _reply_for(proxy, client, handler, {"inputs": {}, "trace": trace})

    assert reply["body"]["outputs"] == {"seen": "SubTrace", "last": "9"}


async def test_request_over_one_mib_is_answered(proxy: FakeProxy, client: AsyncHubClient) -> None:
    async def handler(inputs: Dict[str, Any]) -> Any:
        return {"size": len(inputs["blob"])}

    task = start(client, "a1", handler)
    await proxy.wait_connected()
    reply = await proxy.request("big", {"inputs": {"blob": "x" * (2 * 1024 * 1024)}, "trace": TRACE})
    await stop(task)

    assert reply["body"]["outputs"] == {"size": 2 * 1024 * 1024}


async def test_backoff_keeps_growing_when_sessions_end_immediately(
    proxy: FakeProxy, client: AsyncHubClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(agent_proxy, "_BACKOFF_BASE", 0.2)
    monkeypatch.setattr(agent_proxy.random, "uniform", lambda a, b: b)  # no jitter: delays 0.2, 0.4, 0.8...
    proxy.close_on_connect = True
    task = start(client, "a1", lambda inputs: {})
    await asyncio.sleep(1.0)
    await stop(task)

    assert proxy.attempts <= 3  # resetting the backoff on every connect would give 5-6 attempts


async def test_handler_with_unreadable_signature_gets_inputs_only(proxy: FakeProxy, client: AsyncHubClient) -> None:
    class Opaque:
        @property
        def __signature__(self) -> Any:
            raise ValueError("no signature available")

        def __call__(self, inputs: Dict[str, Any]) -> Any:
            return {"echo": inputs["q"]}

    task = start(client, "a1", Opaque())
    await proxy.wait_connected()
    reply = await proxy.request("r1", {"inputs": {"q": "x"}, "trace": TRACE})
    await stop(task)

    assert reply["status"] == 200
    assert reply["body"]["outputs"] == {"echo": "x"}


# Handler arguments are injected by name (`inputs`, `trace`), exactly like a giskard-checks target.
_BODY: Dict[str, Any] = {"inputs": {"q": "x"}, "trace": TRACE}


async def test_trace_only_handler_receives_the_trace(proxy: FakeProxy, client: AsyncHubClient) -> None:
    reply = await _reply_for(proxy, client, lambda trace: {"got": trace["interactions"]}, _BODY)

    assert reply["body"] == {"outputs": {"got": []}}


async def test_parameters_are_injected_by_name_not_position(proxy: FakeProxy, client: AsyncHubClient) -> None:
    def handler(trace: Any, inputs: Any) -> Any:
        return {"inputs": inputs, "trace": trace["interactions"]}

    reply = await _reply_for(proxy, client, handler, _BODY)

    assert reply["body"] == {"outputs": {"inputs": {"q": "x"}, "trace": []}}


async def test_keyword_only_trace_is_injected(proxy: FakeProxy, client: AsyncHubClient) -> None:
    def handler(inputs: Any, *, trace: Any) -> Any:
        return {"trace": trace["interactions"]}

    reply = await _reply_for(proxy, client, handler, _BODY)

    assert reply["body"] == {"outputs": {"trace": []}}


async def test_parameter_with_a_default_keeps_its_default(proxy: FakeProxy, client: AsyncHubClient) -> None:
    reply = await _reply_for(proxy, client, lambda inputs, temperature=0.7: {"t": temperature}, _BODY)

    assert reply["body"] == {"outputs": {"t": 0.7}}


async def test_handler_without_parameters_is_called_with_nothing(proxy: FakeProxy, client: AsyncHubClient) -> None:
    reply = await _reply_for(proxy, client, lambda: {"ok": True}, _BODY)

    assert reply["body"] == {"outputs": {"ok": True}}


async def test_unknown_required_parameter_is_a_clear_500(proxy: FakeProxy, client: AsyncHubClient) -> None:
    reply = await _reply_for(proxy, client, lambda message: "x", _BODY)

    assert reply["status"] == 500
    assert reply["body"]["error"]["type"] == "TypeError"
    assert "message" in reply["body"]["error"]["message"]


async def test_a_tuple_is_the_answer_not_outputs_and_metadata(proxy: FakeProxy, client: AsyncHubClient) -> None:
    reply = await _reply_for(proxy, client, lambda inputs: ("a", "b"), _BODY)

    assert reply["body"] == {"outputs": ["a", "b"]}


async def test_connection_uses_the_tls_context_of_the_client_http_client(monkeypatch: pytest.MonkeyPatch) -> None:
    import ssl

    import httpx
    import websockets.asyncio.client as ws_client

    seen: Dict[str, Any] = {}

    def fake_connect(url: str, **kwargs: Any) -> Any:
        seen.update(kwargs)
        raise agent_proxy_invalid_status()

    def agent_proxy_invalid_status() -> Exception:
        from websockets.exceptions import InvalidStatus

        return InvalidStatus(Response(403, "denied", Headers(), b""))

    monkeypatch.setattr(ws_client, "connect", fake_connect)
    context = ssl.create_default_context()
    hub = AsyncHubClient(api_key="k-1", base_url="https://hub.example", http_client=httpx.AsyncClient(verify=context))

    with pytest.raises(AgentProxyPermissionError):
        await hub.helpers.serve_agent("a1", lambda inputs: {})

    assert seen["ssl"] is context


async def test_plain_ws_connection_gets_no_tls_context(monkeypatch: pytest.MonkeyPatch, client: AsyncHubClient) -> None:
    import websockets.asyncio.client as ws_client
    from websockets.exceptions import InvalidStatus

    seen: Dict[str, Any] = {}

    def fake_connect(url: str, **kwargs: Any) -> Any:
        seen.update(kwargs)
        raise InvalidStatus(Response(403, "denied", Headers(), b""))

    monkeypatch.setattr(ws_client, "connect", fake_connect)

    with pytest.raises(AgentProxyPermissionError):
        await client.helpers.serve_agent("a1", lambda inputs: {})

    assert "ssl" not in seen
