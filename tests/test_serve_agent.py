"""Tests for `helpers.serve_agent` against an in-process fake agent proxy."""

# ruff: noqa: ARG001, ARG002, ARG005

import json
import asyncio
from typing import Any, Dict, List, Optional

import pytest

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

TRACE: Dict[str, Any] = {"interactions": [], "annotations": []}  # Trace constructor params, as the Hub sends them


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
    seen: List[Dict[str, Any]] = []

    async def handler(payload: Dict[str, Any]) -> Any:
        seen.append(payload)
        return {"response": "hi"}, {"thread_id": "t1"}

    task = start(client, "a1", handler)
    await proxy.wait_connected()
    body = {"inputs": {"messages": []}, "trace": TRACE}
    reply = await proxy.request("r1", body)
    await stop(task)

    assert proxy.paths == ["/_agent-proxy/connect/a1"]
    assert proxy.headers[0]["X-API-Key"] == "k-1"
    assert seen == [body]  # handler sees the Hub payload untouched, incl. annotations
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

    def handler(payload: Dict[str, Any]) -> Any:
        threads.append(threading.get_ident())
        return {"response": payload["inputs"]["q"]}

    task = start(client, "a1", handler)
    await proxy.wait_connected()
    reply = await proxy.request("r1", {"inputs": {"q": "x"}, "trace": TRACE})
    await stop(task)

    assert reply["body"] == {"outputs": {"response": "x"}}
    assert threads and threads[0] != threading.get_ident()


async def test_second_turn_handler_reads_metadata_from_trace(proxy: FakeProxy, client: AsyncHubClient) -> None:
    def handler(payload: Dict[str, Any]) -> Any:
        interactions = payload["trace"]["interactions"]
        thread = interactions[-1]["metadata"]["thread_id"] if interactions else "new"
        return {"thread": thread}

    task = start(client, "a1", handler)
    await proxy.wait_connected()
    trace = {**TRACE, "interactions": [{"inputs": {}, "outputs": {}, "metadata": {"thread_id": "t1"}}]}
    reply = await proxy.request("r1", {"inputs": {}, "trace": trace})
    await stop(task)

    assert reply["body"]["outputs"] == {"thread": "t1"}


async def test_handler_exception_becomes_500(proxy: FakeProxy, client: AsyncHubClient) -> None:
    async def handler(payload: Dict[str, Any]) -> Any:
        raise ValueError("boom")

    task = start(client, "a1", handler)
    await proxy.wait_connected()
    reply = await proxy.request("r1", {"inputs": {}, "trace": TRACE})
    await stop(task)

    assert reply["status"] == 500
    assert "boom" in reply["body"]["error"]["message"]


async def test_concurrent_requests_are_correlated_by_id(proxy: FakeProxy, client: AsyncHubClient) -> None:
    async def handler(payload: Dict[str, Any]) -> Any:
        await asyncio.sleep(payload["inputs"]["delay"])
        return {"n": payload["inputs"]["n"]}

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

    async def handler(payload: Dict[str, Any]) -> Any:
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
    task = start(client, "a1", lambda p: {})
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
        await asyncio.wait_for(client.helpers.serve_agent("a1", lambda p: {}), 5)
    assert proxy.attempts == 1


@pytest.mark.parametrize("code, exc", [(4401, AgentProxyAuthenticationError), (4403, AgentProxyPermissionError)])
async def test_fatal_close_code_raises(proxy: FakeProxy, client: AsyncHubClient, code: int, exc: type) -> None:
    task = start(client, "a1", lambda p: {})
    await proxy.wait_connected()
    await proxy.sockets[0].close(code)
    with pytest.raises(exc):
        await asyncio.wait_for(task, 5)
    assert proxy.attempts == 1


@pytest.mark.parametrize("how", ["502", "1001", "1011"])
async def test_retryable_failures_reconnect_with_backoff(proxy: FakeProxy, client: AsyncHubClient, how: str) -> None:
    if how == "502":
        proxy.handshake_statuses = [502, 502]
    task = start(client, "a1", lambda p: {"ok": True})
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
    task = start(client, {"a1": lambda p: {"who": "a1"}, "a2": lambda p: {"who": "a2"}})
    await proxy.wait_connected(2)
    await stop(task)

    assert sorted(proxy.paths) == ["/_agent-proxy/connect/a1", "/_agent-proxy/connect/a2"]


async def test_argument_validation(client: AsyncHubClient) -> None:
    with pytest.raises(TypeError):
        await client.helpers.serve_agent("a1")
    with pytest.raises(TypeError):
        await client.helpers.serve_agent({"a1": lambda p: {}}, lambda p: {})
    with pytest.raises(ValueError):
        await client.helpers.serve_agent({})
    with pytest.raises(ValueError):
        await client.helpers.serve_agent("a1", lambda p: {}, max_concurrency=0)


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
            hub.helpers.serve_agent("a1", lambda payload: {})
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
    with pytest.raises(ImportError, match=r"giskard-hub\[agent-proxy\]"):
        agent_proxy._require_websockets()


def test_error_hierarchy() -> None:
    assert issubclass(AgentProxyAuthenticationError, AgentProxyError)
