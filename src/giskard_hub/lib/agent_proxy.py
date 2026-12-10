"""Serve local agents to the Hub over an outbound websocket (agent proxy).

The Hub cannot reach an agent behind a firewall, so the agent dials the proxy
at ``wss://<host>/_agent-proxy/connect/{agent_id}`` and the Hub sends requests
down that socket. Frames are JSON:

* proxy -> agent: ``{"type": "request", "id", "body": {"inputs", "trace"}}`` and ``{"type": "ping"}``
* agent -> proxy: ``{"type": "response", "id", "status", "body"}`` and ``{"type": "pong"}``

Requires the optional ``websockets`` dependency: ``pip install "giskard-hub[websocket]"``.
"""

from __future__ import annotations

import ssl
import json
import time
import random
import asyncio
import inspect
import logging
from typing import Any, Union, Mapping, Callable, Optional, Awaitable, get_type_hints
from urllib.parse import quote

import httpx
from pydantic import BaseModel

from .._exceptions import HubClientError

__all__ = [
    "AgentHandler",
    "AgentProxyError",
    "AgentProxyAuthenticationError",
    "AgentProxyPermissionError",
    "AgentProxyConflictError",
]

log = logging.getLogger("giskard_hub.agent_proxy")

# A giskard target taking `inputs` and/or `trace` (injected by name), returning the outputs
# or an `Interaction`; inputs and outputs can be any JSON-serializable value. Sync handlers run in a thread.
AgentHandler = Callable[..., Union[Any, Awaitable[Any]]]

_BACKOFF_BASE = 1.0
_BACKOFF_CAP = 30.0
_FATAL_CLOSE = {4401, 4403}
_STABLE_AFTER = 10.0  # a session shorter than this does not reset the backoff (the proxy may be flapping)


class AgentProxyError(HubClientError):
    """The agent proxy refused the connection and retrying would not help."""


class AgentProxyAuthenticationError(AgentProxyError):
    """Invalid API key (HTTP 401 or close code 4401)."""


class AgentProxyPermissionError(AgentProxyError):
    """The key may not serve this agent, or the agent is not a websocket agent (403 / 4403)."""


class AgentProxyConflictError(AgentProxyError):
    """The agent is already connected elsewhere (HTTP 409)."""


def _require_websockets() -> Any:
    try:
        import websockets.asyncio.client as ws_client
    except ImportError as e:
        raise ImportError(
            "serve_agent needs the `websockets` package. Install it with: pip install 'giskard-hub[websocket]'"
        ) from e
    return ws_client


def _backoff(attempt: int) -> float:
    """Exponential backoff with full jitter, capped at 30 s."""
    return random.uniform(0, min(_BACKOFF_CAP, _BACKOFF_BASE * 2**attempt))


def _connect_url(base_url: httpx.URL, agent_id: str) -> str:
    scheme = "wss" if base_url.scheme == "https" else "ws"
    return f"{scheme}://{base_url.netloc.decode()}/_agent-proxy/connect/{quote(agent_id, safe='')}"


def _fatal(code: int, agent_id: str) -> Optional[AgentProxyError]:
    if code in (401, 4401):
        return AgentProxyAuthenticationError(f"Agent proxy rejected the API key for agent {agent_id} ({code}).")
    if code in (403, 4403):
        return AgentProxyPermissionError(
            f"Not allowed to serve agent {agent_id} ({code}): check the key's permissions and that the agent's "
            "connection_type is 'websocket'."
        )
    if code == 409:
        return AgentProxyConflictError(f"Agent {agent_id} is already connected elsewhere (409).")
    return None


def tls_context(client: httpx.Client | httpx.AsyncClient) -> Optional[ssl.SSLContext]:
    """The TLS context of the API client's httpx client, so the websocket trusts what the API calls trust.

    shortcut: reads httpcore's private `_ssl_context`; replace with a public accessor if httpx adds one.
    """
    return getattr(getattr(client._transport, "_pool", None), "_ssl_context", None)  # type: ignore[attr-defined]


def _reply(req_id: str, status: int, body: Any) -> str:
    return json.dumps({"type": "response", "id": req_id, "status": status, "body": body})


def _args(handler: AgentHandler, body: dict[str, Any]) -> tuple[list[Any], dict[str, Any]]:
    """Inject `inputs` and `trace` by parameter name, like a giskard-checks target."""
    values = {"inputs": body["inputs"], "trace": body["trace"]}
    try:
        params = inspect.signature(handler).parameters.values()
        hints = get_type_hints(handler)
    except (TypeError, ValueError, NameError):
        return [values["inputs"]], {}  # unreadable signature: inputs only
    model = hints.get("trace")
    if isinstance(model, type) and issubclass(model, BaseModel):
        values["trace"] = model.model_validate(values["trace"])
    args: list[Any] = []
    kwargs: dict[str, Any] = {}
    for p in params:
        if p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD):
            continue
        if p.name in values:
            if p.kind is p.POSITIONAL_ONLY:
                args.append(values[p.name])
            else:
                kwargs[p.name] = values[p.name]
        elif p.default is p.empty:
            raise TypeError(f"Handler parameter '{p.name}' is required but only `inputs` and `trace` are provided.")
    return args, kwargs


def _reply_body(result: Any) -> dict[str, Any]:
    """Turn a handler result into the wire body `{outputs, metadata?}`; outputs may be any JSON value."""
    metadata = None
    if isinstance(result, BaseModel) and hasattr(result, "outputs") and hasattr(result, "metadata"):
        outputs, metadata = result.outputs, result.metadata  # a giskard Interaction
    else:
        outputs = result
    return {"outputs": outputs, **({"metadata": metadata} if metadata else {})}


async def _call(handler: AgentHandler, body: dict[str, Any]) -> Any:
    args, kwargs = _args(handler, body)
    if inspect.iscoroutinefunction(handler):
        return await handler(*args, **kwargs)
    result = await asyncio.to_thread(handler, *args, **kwargs)
    return await result if inspect.isawaitable(result) else result


async def _answer(
    ws: Any, lock: asyncio.Lock, sem: Optional[asyncio.Semaphore], handler: AgentHandler, frame: dict[str, Any]
) -> None:
    req_id = frame["id"]
    try:
        if sem is None:
            result = await _call(handler, frame["body"])
        else:
            async with sem:
                result = await _call(handler, frame["body"])
        message = _reply(req_id, 200, _reply_body(result))
    except Exception as e:  # noqa: BLE001 - any handler failure must reach the Hub as a 500
        log.exception("agent handler failed")
        message = _reply(req_id, 500, {"error": {"message": str(e) or type(e).__name__, "type": type(e).__name__}})
    try:
        async with lock:
            await ws.send(message)
    except Exception:  # socket dropped mid-request: the reconnect loop takes over
        log.warning("dropped response %s: connection closed", req_id)


async def _session(ws: Any, handler: AgentHandler, max_concurrency: Optional[int]) -> None:
    lock = asyncio.Lock()
    sem = asyncio.Semaphore(max_concurrency) if max_concurrency else None
    tasks: set[asyncio.Task[None]] = set()
    try:
        async for raw in ws:
            try:
                frame = json.loads(raw)
            except ValueError:
                continue
            kind = frame.get("type") if isinstance(frame, dict) else None
            if kind == "ping":
                async with lock:
                    await ws.send('{"type":"pong"}')
            elif kind == "request" and isinstance(frame.get("id"), str):
                task = asyncio.create_task(_answer(ws, lock, sem, handler, frame))
                tasks.add(task)
                task.add_done_callback(tasks.discard)
    finally:
        for task in tasks:
            task.cancel()


async def _serve_one(
    base_url: httpx.URL,
    api_key: str,
    agent_id: str,
    handler: AgentHandler,
    max_concurrency: Optional[int],
    ssl_context: Optional[ssl.SSLContext],
) -> None:
    ws_client = _require_websockets()
    from websockets.exceptions import InvalidStatus, ConnectionClosed

    url = _connect_url(base_url, agent_id)
    tls = {"ssl": ssl_context} if ssl_context is not None and url.startswith("wss:") else {}
    attempt = 0
    while True:
        try:
            # max_size=None: the trace grows with every turn and the default 1 MiB cap would drop the socket (1009)
            async with ws_client.connect(url, additional_headers={"X-API-Key": api_key}, max_size=None, **tls) as ws:
                log.info("agent %s connected", agent_id)
                started = time.monotonic()
                try:
                    await _session(ws, handler, max_concurrency)
                finally:
                    if time.monotonic() - started >= _STABLE_AFTER:
                        attempt = 0
            code = ws.close_code
        except InvalidStatus as e:
            code = e.response.status_code
            if (err := _fatal(code, agent_id)) is not None:
                raise err from None
            if 400 <= code < 500 and code not in (408, 429):  # e.g. 404: unknown agent id; retrying cannot help
                raise AgentProxyError(f"Agent proxy refused agent {agent_id} ({code}): check the agent id.") from None
            log.warning("agent %s handshake failed (%s)", agent_id, code)
        except ConnectionClosed as e:
            code = e.rcvd.code if e.rcvd else None
        except (OSError, asyncio.TimeoutError, ConnectionError) as e:
            log.warning("agent %s connection failed: %s", agent_id, e)
            code = None
        if code in _FATAL_CLOSE:
            raise _fatal(code, agent_id)  # type: ignore[misc]
        delay = _backoff(attempt)
        attempt += 1
        log.info("agent %s disconnected (%s), reconnecting in %.1fs", agent_id, code, delay)
        await asyncio.sleep(delay)


def _normalize(
    agent: Union[str, Mapping[str, AgentHandler]], handler: Optional[AgentHandler]
) -> dict[str, AgentHandler]:
    if isinstance(agent, Mapping):
        if handler is not None:
            raise TypeError("Pass either (agent_id, handler) or a {agent_id: handler} mapping, not both.")
        return dict(agent)
    if handler is None:
        raise TypeError("serve_agent(agent_id, handler) needs a handler.")
    return {agent: handler}


async def serve(
    base_url: httpx.URL,
    api_key: str,
    agent: Union[str, Mapping[str, AgentHandler]],
    handler: Optional[AgentHandler],
    max_concurrency: Optional[int],
    ssl_context: Optional[ssl.SSLContext] = None,
) -> None:
    """Serve one or several agents until cancelled or a fatal error occurs (one socket per agent)."""
    handlers = _normalize(agent, handler)
    if not handlers:
        raise ValueError("serve_agent needs at least one agent.")
    if max_concurrency is not None and max_concurrency < 1:
        raise ValueError("max_concurrency must be >= 1.")
    _require_websockets()
    tasks = [
        asyncio.create_task(_serve_one(base_url, api_key, a, h, max_concurrency, ssl_context))
        for a, h in handlers.items()
    ]
    try:
        await asyncio.gather(*tasks)
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
