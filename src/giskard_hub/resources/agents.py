from __future__ import annotations

from typing import Any, Dict, List, Tuple, Iterable, Optional, cast

import httpx

from ..types import GenerateCompletionOutput
from .._types import Body, Omit, Query, Headers, NoneType, NotGiven, SequenceNotStr, omit, not_given
from .._utils import maybe_transform, async_maybe_transform
from .._compat import cached_property
from .._resource import SyncAPIResource, AsyncAPIResource
from .._response import (
    to_raw_response_wrapper,
    to_streamed_response_wrapper,
    async_to_raw_response_wrapper,
    async_to_streamed_response_wrapper,
)
from .._analytics import capture_event, make_distinct_id
from ..types.chat import HeaderParam, ChatMessageParam
from ..types.agent import (
    Agent,
    ConnectionType,
    AgentListParams,
    AgentProxyStatus,
    AutoBindingParam,
    AgentCreateParams,
    AgentUpdateParams,
    AgentBulkDeleteParams,
    AgentTestConnectionParams,
    AgentGenerateCompletionParams,
    AgentAutofillDescriptionParams,
)
from .._base_client import make_request_options
from ..types.common import APIResponse
from ._check_helpers import coerce_messages_to_input_dict

__all__ = ["AgentsResource", "AsyncAgentsResource"]


def _normalize_test_connection_headers(
    headers: Dict[str, str] | Iterable[HeaderParam] | Omit,
) -> List[HeaderParam] | Omit:
    """Accept either `Dict[str, str]` (legacy) or a list of `HeaderParam`."""
    if isinstance(headers, Omit):
        return omit
    if isinstance(headers, dict):
        return [HeaderParam(name=name, value=value) for name, value in cast(Dict[str, str], headers).items()]
    return list(headers)


class AgentsResource(SyncAPIResource):
    @cached_property
    def with_raw_response(self) -> AgentsResourceWithRawResponse:
        """
        This property can be used as a prefix for any HTTP method call to return
        the raw response object instead of the parsed content.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#accessing-raw-response-data-eg-headers
        """
        return AgentsResourceWithRawResponse(self)

    @cached_property
    def with_streaming_response(self) -> AgentsResourceWithStreamingResponse:
        """
        An alternative to `.with_raw_response` that doesn't eagerly read the response body.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#with_streaming_response
        """
        return AgentsResourceWithStreamingResponse(self)

    def create(
        self,
        *,
        name: str,
        project_id: str,
        supported_languages: SequenceNotStr[str],
        url: str,
        headers: Dict[str, str] | Omit = omit,
        description: Optional[str] | Omit = omit,
        auto_bindings: Optional[Iterable[AutoBindingParam]] | Omit = omit,
        input_schema: Optional[Dict[str, Any]] | Omit = omit,
        output_schema: Optional[Dict[str, Any]] | Omit = omit,
        connection_type: ConnectionType | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Agent:
        """Create a new agent in the specified project.

        Parameters
        ----------
        name : str
            Name of the agent.
        project_id : str
            Project ID to create the agent in.
        supported_languages : SequenceNotStr[str]
            Supported languages for the agent.
        url : str
            URL endpoint of the agent.
        headers : Dict[str, str] | Omit
            HTTP headers to include when calling the agent.
        description : str | None | Omit
            Human-readable description of the agent.
        auto_bindings : Iterable[AutoBindingParam] | None | Omit
            Automatic input/output bindings for the agent (forward or
            aggregate bindings).
        input_schema : Dict[str, Any] | None | Omit
            JSON schema describing the agent's expected input.
        output_schema : Dict[str, Any] | None | Omit
            JSON schema describing the agent's expected output.
        connection_type : ConnectionType | Omit
            How the agent is reached (`http` or `websocket`). Defaults to `http`.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        Agent
            The newly created agent.
        """
        headers_api: list[HeaderParam] = []

        if headers is not omit:
            headers_api = [
                HeaderParam(name=header_name, value=header_value)
                for header_name, header_value in cast(Dict[str, str], headers).items()
            ]

        response = self._post(
            "/v2/agents",
            body=maybe_transform(
                {
                    "name": name,
                    "headers": headers_api,
                    "project_id": project_id,
                    "supported_languages": supported_languages,
                    "url": url,
                    "description": description,
                    "auto_bindings": auto_bindings,
                    "input_schema": input_schema,
                    "output_schema": output_schema,
                    "connection_type": connection_type,
                },
                AgentCreateParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Agent],
        )

        result = self._unwrap(response)
        capture_event(
            make_distinct_id(self._client.api_key), "agent_created", {"agent_id": getattr(result, "id", None)}
        )
        return result

    def retrieve(
        self,
        agent_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Agent:
        """Retrieve an agent by its ID.

        Parameters
        ----------
        agent_id : str
            ID of the agent to retrieve.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        Agent
            The requested agent.

        Raises
        ------
        ValueError
            If `agent_id` is empty.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")
        response = self._get(
            f"/v2/agents/{agent_id}",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Agent],
        )

        return self._unwrap(response)

    def update(
        self,
        agent_id: str,
        *,
        description: Optional[str] | Omit = omit,
        headers: Optional[Dict[str, str]] | Omit = omit,
        name: Optional[str] | Omit = omit,
        supported_languages: Optional[SequenceNotStr[str]] | Omit = omit,
        url: Optional[str] | Omit = omit,
        auto_bindings: Optional[Iterable[AutoBindingParam]] | Omit = omit,
        input_schema: Optional[Dict[str, Any]] | Omit = omit,
        output_schema: Optional[Dict[str, Any]] | Omit = omit,
        connection_type: Optional[ConnectionType] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Agent:
        """Update an existing agent's configuration.

        Parameters
        ----------
        agent_id : str
            ID of the agent to update.
        description : str | None | Omit
            Updated description of the agent.
        headers : Dict[str, str] | Omit
            Updated HTTP headers for agent calls.
        name : str | None | Omit
            Updated name of the agent.
        supported_languages : SequenceNotStr[str] | None | Omit
            Updated supported languages.
        url : str | None | Omit
            Updated URL endpoint of the agent.
        auto_bindings : Iterable[AutoBindingParam] | None | Omit
            Updated automatic input/output bindings for the agent.
        input_schema : Dict[str, Any] | None | Omit
            Updated JSON schema describing the agent's expected input.
        output_schema : Dict[str, Any] | None | Omit
            Updated JSON schema describing the agent's expected output.
        connection_type : ConnectionType | None | Omit
            Updated connection type (`http` or `websocket`).

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        Agent
            The updated agent.

        Raises
        ------
        ValueError
            If `agent_id` is empty.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")

        headers_api: list[HeaderParam] | Omit
        if headers is omit or headers is None:
            headers_api = omit
        else:
            headers_api = [
                HeaderParam(name=header_name, value=header_value)
                for header_name, header_value in cast(Dict[str, str], headers).items()
            ]

        response = self._patch(
            f"/v2/agents/{agent_id}",
            body=maybe_transform(
                {
                    "description": description,
                    "headers": headers_api,
                    "name": name,
                    "supported_languages": supported_languages,
                    "url": url,
                    "auto_bindings": auto_bindings,
                    "input_schema": input_schema,
                    "output_schema": output_schema,
                    "connection_type": connection_type,
                },
                AgentUpdateParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Agent],
        )

        return self._unwrap(response)

    def list(
        self,
        *,
        project_id: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[Agent]:
        """List all agents, optionally filtered by project.

        Parameters
        ----------
        project_id : str | None | Omit
            Project ID to filter agents by.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        list[Agent]
            List of agents matching the criteria.
        """
        response = self._get(
            "/v2/agents",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=maybe_transform({"project_id": project_id}, AgentListParams),
            ),
            cast_to=APIResponse[List[Agent]],
        )

        return self._unwrap(response)

    def delete(
        self,
        agent_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> None:
        """Delete an agent by its ID.

        Parameters
        ----------
        agent_id : str
            ID of the agent to delete.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Raises
        ------
        ValueError
            If `agent_id` is empty.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")
        response = self._delete(
            f"/v2/agents/{agent_id}",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[None],
        )

        return self._unwrap(response)

    def bulk_delete(
        self,
        *,
        agent_ids: SequenceNotStr[str],
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> None:
        """Delete multiple agents at once.

        Parameters
        ----------
        agent_ids : SequenceNotStr[str]
            IDs of the agents to delete.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.
        """
        response = self._delete(
            "/v2/agents",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=maybe_transform({"agent_ids": agent_ids}, AgentBulkDeleteParams),
            ),
            cast_to=APIResponse[None],
        )

        return self._unwrap(response)

    def generate_completion(
        self,
        agent_id: str,
        *,
        input: Dict[str, Any] | Omit = omit,
        messages: Iterable[ChatMessageParam] | Omit = omit,
        chat_id: Optional[str] | Omit = omit,
        interactions: Iterable[Tuple[Dict[str, Any], Dict[str, Any]]] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> GenerateCompletionOutput:
        """Send input to the agent and get a completion response.

        Parameters
        ----------
        agent_id : str
            ID of the agent to generate a completion from.
        input : Dict[str, Any] | Omit
            Structured input matching the agent's `input_schema`. For
            chat-style agents this is typically `{"messages": [...]}`.
        messages : Iterable[ChatMessageParam] | Omit
            (Deprecated) Conversation messages. Pass
            `input={"messages": [...]}` instead.
        chat_id : str | None | Omit
            ID of a playground chat to use as conversation context. If
            given, the chat's prior exchanges are used as `interactions`
            and any `interactions` passed here are ignored.
        interactions : Iterable[Tuple[Dict[str, Any], Dict[str, Any]]] | Omit
            Prior `(input, output)` turns to use as conversation context.
            Ignored when `chat_id` is provided.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        GenerateCompletionOutput
            The agent's completion response.

        Raises
        ------
        ValueError
            If `agent_id` is empty, if both `input` and `messages` are
            given, or if neither is provided.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")

        resolved_input = coerce_messages_to_input_dict(
            input=input,
            messages=messages,
            new_param="input",
            deprecated_param="messages",
            method_name="agents.generate_completion",
        )
        body: Dict[str, Any] = {"input": resolved_input}
        if not isinstance(chat_id, Omit):
            body["chat_id"] = chat_id
        if not isinstance(interactions, Omit):
            body["interactions"] = interactions

        response = self._post(
            f"/v2/agents/{agent_id}/generate-completion",
            body=maybe_transform(body, AgentGenerateCompletionParams),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[GenerateCompletionOutput],
        )

        return self._unwrap(response)

    def test_connection(
        self,
        *,
        url: str,
        project_id: str,
        headers: Dict[str, str] | Iterable[HeaderParam] | Omit = omit,
        agent_id: str | Omit = omit,
        input_schema: Dict[str, Any] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dict[str, Any]:
        """Test the connection to an agent endpoint without persisting it.

        Parameters
        ----------
        url : str
            URL endpoint to test the connection to.
        project_id : str
            ID of the project the agent belongs to.
        headers : Dict[str, str] | Iterable[HeaderParam] | Omit
            HTTP headers to include in the test request. Accepts either a
            `Dict[str, str]` (convenience) or a list of `HeaderParam`.
        agent_id : str | Omit
            Optional ID of an existing agent to test against.
        input_schema : Dict[str, Any] | Omit
            Optional input schema for the agent.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        Dict[str, Any]
            The agent's test response.
        """
        response = self._post(
            "/v2/agents/test-connection",
            body=maybe_transform(
                {
                    "url": url,
                    "project_id": project_id,
                    "headers": _normalize_test_connection_headers(headers),
                    "agent_id": agent_id,
                    "input_schema": input_schema,
                },
                AgentTestConnectionParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dict[str, Any]],
        )

        return self._unwrap(response)

    def generate_description(
        self,
        agent_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> str:
        """Auto-generate a description for an agent by probing its capabilities.

        Discovers the agent's tone, features, goals, and constraints, then
        formats the findings into a human-readable description.

        Parameters
        ----------
        agent_id : str
            ID of the agent to generate a description for.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        str
            The generated agent description.

        Raises
        ------
        ValueError
            If `agent_id` is empty.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")
        response = self._post(
            f"/v2/agents/{agent_id}/autofill-description",
            body=maybe_transform({}, AgentAutofillDescriptionParams),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[str],
        )

        return self._unwrap(response)

    def proxy_authorize(
        self,
        agent_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> None:
        """Authorize an agent proxy connection.

        Parameters
        ----------
        agent_id : str
            ID of the agent to authorize for the proxy.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Raises
        ------
        ValueError
            If `agent_id` is empty.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")
        return self._get(
            f"/v2/agents/{agent_id}/proxy-authorize",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=NoneType,
        )

    def proxy_status(
        self,
        agent_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> AgentProxyStatus:
        """Get whether a websocket agent is currently connected to the agent proxy.

        Parameters
        ----------
        agent_id : str
            ID of the agent whose proxy status to retrieve.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        AgentProxyStatus
            The current proxy connection status.

        Raises
        ------
        ValueError
            If `agent_id` is empty.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")
        return self._get(
            f"/v2/agents/{agent_id}/proxy-status",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=AgentProxyStatus,
        )


class AsyncAgentsResource(AsyncAPIResource):
    @cached_property
    def with_raw_response(self) -> AsyncAgentsResourceWithRawResponse:
        """
        This property can be used as a prefix for any HTTP method call to return
        the raw response object instead of the parsed content.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#accessing-raw-response-data-eg-headers
        """
        return AsyncAgentsResourceWithRawResponse(self)

    @cached_property
    def with_streaming_response(self) -> AsyncAgentsResourceWithStreamingResponse:
        """
        An alternative to `.with_raw_response` that doesn't eagerly read the response body.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#with_streaming_response
        """
        return AsyncAgentsResourceWithStreamingResponse(self)

    async def create(
        self,
        *,
        name: str,
        project_id: str,
        supported_languages: SequenceNotStr[str],
        url: str,
        headers: Dict[str, str] | Omit = omit,
        description: Optional[str] | Omit = omit,
        auto_bindings: Optional[Iterable[AutoBindingParam]] | Omit = omit,
        input_schema: Optional[Dict[str, Any]] | Omit = omit,
        output_schema: Optional[Dict[str, Any]] | Omit = omit,
        connection_type: ConnectionType | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Agent:
        """Create a new agent in the specified project.

        Parameters
        ----------
        name : str
            Name of the agent.
        project_id : str
            Project ID to create the agent in.
        supported_languages : SequenceNotStr[str]
            Supported languages for the agent.
        url : str
            URL endpoint of the agent.
        headers : Dict[str, str] | Omit
            HTTP headers to include when calling the agent.
        description : str | None | Omit
            Human-readable description of the agent.
        auto_bindings : Iterable[AutoBindingParam] | None | Omit
            Automatic input/output bindings for the agent (forward or
            aggregate bindings).
        input_schema : Dict[str, Any] | None | Omit
            JSON schema describing the agent's expected input.
        output_schema : Dict[str, Any] | None | Omit
            JSON schema describing the agent's expected output.
        connection_type : ConnectionType | Omit
            How the agent is reached (`http` or `websocket`). Defaults to `http`.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        Agent
            The newly created agent.
        """
        headers_api: list[HeaderParam] = []

        if headers is not omit:
            headers_api = [
                HeaderParam(name=header_name, value=header_value)
                for header_name, header_value in cast(Dict[str, str], headers).items()
            ]

        response = await self._post(
            "/v2/agents",
            body=await async_maybe_transform(
                {
                    "name": name,
                    "headers": headers_api,
                    "project_id": project_id,
                    "supported_languages": supported_languages,
                    "url": url,
                    "description": description,
                    "auto_bindings": auto_bindings,
                    "input_schema": input_schema,
                    "output_schema": output_schema,
                    "connection_type": connection_type,
                },
                AgentCreateParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Agent],
        )

        result = self._unwrap(response)
        capture_event(
            make_distinct_id(self._client.api_key), "agent_created", {"agent_id": getattr(result, "id", None)}
        )
        return result

    async def retrieve(
        self,
        agent_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Agent:
        """Retrieve an agent by its ID.

        Parameters
        ----------
        agent_id : str
            ID of the agent to retrieve.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        Agent
            The requested agent.

        Raises
        ------
        ValueError
            If `agent_id` is empty.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")
        response = await self._get(
            f"/v2/agents/{agent_id}",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Agent],
        )

        return self._unwrap(response)

    async def update(
        self,
        agent_id: str,
        *,
        description: Optional[str] | Omit = omit,
        headers: Optional[Dict[str, str]] | Omit = omit,
        name: Optional[str] | Omit = omit,
        supported_languages: Optional[SequenceNotStr[str]] | Omit = omit,
        url: Optional[str] | Omit = omit,
        auto_bindings: Optional[Iterable[AutoBindingParam]] | Omit = omit,
        input_schema: Optional[Dict[str, Any]] | Omit = omit,
        output_schema: Optional[Dict[str, Any]] | Omit = omit,
        connection_type: Optional[ConnectionType] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Agent:
        """Update an existing agent's configuration.

        Parameters
        ----------
        agent_id : str
            ID of the agent to update.
        description : str | None | Omit
            Updated description of the agent.
        headers : Dict[str, str] | Omit
            Updated HTTP headers for agent calls.
        name : str | None | Omit
            Updated name of the agent.
        supported_languages : SequenceNotStr[str] | None | Omit
            Updated supported languages.
        url : str | None | Omit
            Updated URL endpoint of the agent.
        auto_bindings : Iterable[AutoBindingParam] | None | Omit
            Updated automatic input/output bindings for the agent.
        input_schema : Dict[str, Any] | None | Omit
            Updated JSON schema describing the agent's expected input.
        output_schema : Dict[str, Any] | None | Omit
            Updated JSON schema describing the agent's expected output.
        connection_type : ConnectionType | None | Omit
            Updated connection type (`http` or `websocket`).

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        Agent
            The updated agent.

        Raises
        ------
        ValueError
            If `agent_id` is empty.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")

        headers_api: list[HeaderParam] | Omit
        if headers is omit or headers is None:
            headers_api = omit
        else:
            headers_api = [
                HeaderParam(name=header_name, value=header_value)
                for header_name, header_value in cast(Dict[str, str], headers).items()
            ]

        response = await self._patch(
            f"/v2/agents/{agent_id}",
            body=await async_maybe_transform(
                {
                    "description": description,
                    "headers": headers_api,
                    "name": name,
                    "supported_languages": supported_languages,
                    "url": url,
                    "auto_bindings": auto_bindings,
                    "input_schema": input_schema,
                    "output_schema": output_schema,
                    "connection_type": connection_type,
                },
                AgentUpdateParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Agent],
        )

        return self._unwrap(response)

    async def list(
        self,
        *,
        project_id: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[Agent]:
        """List all agents, optionally filtered by project.

        Parameters
        ----------
        project_id : str | None | Omit
            Project ID to filter agents by.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        list[Agent]
            List of agents matching the criteria.
        """
        response = await self._get(
            "/v2/agents",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=await async_maybe_transform({"project_id": project_id}, AgentListParams),
            ),
            cast_to=APIResponse[List[Agent]],
        )

        return self._unwrap(response)

    async def delete(
        self,
        agent_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> None:
        """Delete an agent by its ID.

        Parameters
        ----------
        agent_id : str
            ID of the agent to delete.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Raises
        ------
        ValueError
            If `agent_id` is empty.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")
        response = await self._delete(
            f"/v2/agents/{agent_id}",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[None],
        )

        return self._unwrap(response)

    async def bulk_delete(
        self,
        *,
        agent_ids: SequenceNotStr[str],
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> None:
        """Delete multiple agents at once.

        Parameters
        ----------
        agent_ids : SequenceNotStr[str]
            IDs of the agents to delete.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.
        """
        response = await self._delete(
            "/v2/agents",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=await async_maybe_transform({"agent_ids": agent_ids}, AgentBulkDeleteParams),
            ),
            cast_to=APIResponse[None],
        )

        return self._unwrap(response)

    async def generate_completion(
        self,
        agent_id: str,
        *,
        input: Dict[str, Any] | Omit = omit,
        messages: Iterable[ChatMessageParam] | Omit = omit,
        chat_id: Optional[str] | Omit = omit,
        interactions: Iterable[Tuple[Dict[str, Any], Dict[str, Any]]] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> GenerateCompletionOutput:
        """Send input to the agent and get a completion response.

        Parameters
        ----------
        agent_id : str
            ID of the agent to generate a completion from.
        input : Dict[str, Any] | Omit
            Structured input matching the agent's `input_schema`. For
            chat-style agents this is typically `{"messages": [...]}`.
        messages : Iterable[ChatMessageParam] | Omit
            (Deprecated) Conversation messages. Pass
            `input={"messages": [...]}` instead.
        chat_id : str | None | Omit
            ID of a playground chat to use as conversation context. If
            given, the chat's prior exchanges are used as `interactions`
            and any `interactions` passed here are ignored.
        interactions : Iterable[Tuple[Dict[str, Any], Dict[str, Any]]] | Omit
            Prior `(input, output)` turns to use as conversation context.
            Ignored when `chat_id` is provided.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        GenerateCompletionOutput
            The agent's completion response.

        Raises
        ------
        ValueError
            If `agent_id` is empty, if both `input` and `messages` are
            given, or if neither is provided.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")

        resolved_input = coerce_messages_to_input_dict(
            input=input,
            messages=messages,
            new_param="input",
            deprecated_param="messages",
            method_name="agents.generate_completion",
        )
        body: Dict[str, Any] = {"input": resolved_input}
        if not isinstance(chat_id, Omit):
            body["chat_id"] = chat_id
        if not isinstance(interactions, Omit):
            body["interactions"] = interactions

        response = await self._post(
            f"/v2/agents/{agent_id}/generate-completion",
            body=await async_maybe_transform(body, AgentGenerateCompletionParams),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[GenerateCompletionOutput],
        )

        return self._unwrap(response)

    async def test_connection(
        self,
        *,
        url: str,
        project_id: str,
        headers: Dict[str, str] | Iterable[HeaderParam] | Omit = omit,
        agent_id: str | Omit = omit,
        input_schema: Dict[str, Any] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dict[str, Any]:
        """Test the connection to an agent endpoint without persisting it.

        Parameters
        ----------
        url : str
            URL endpoint to test the connection to.
        project_id : str
            ID of the project the agent belongs to.
        headers : Dict[str, str] | Iterable[HeaderParam] | Omit
            HTTP headers to include in the test request. Accepts either a
            `Dict[str, str]` (convenience) or a list of `HeaderParam`.
        agent_id : str | Omit
            Optional ID of an existing agent to test against.
        input_schema : Dict[str, Any] | Omit
            Optional input schema for the agent.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        Dict[str, Any]
            The agent's test response.
        """
        response = await self._post(
            "/v2/agents/test-connection",
            body=await async_maybe_transform(
                {
                    "url": url,
                    "project_id": project_id,
                    "headers": _normalize_test_connection_headers(headers),
                    "agent_id": agent_id,
                    "input_schema": input_schema,
                },
                AgentTestConnectionParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dict[str, Any]],
        )

        return self._unwrap(response)

    async def generate_description(
        self,
        agent_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> str:
        """Auto-generate a description for an agent by probing its capabilities.

        Discovers the agent's tone, features, goals, and constraints, then
        formats the findings into a human-readable description.

        Parameters
        ----------
        agent_id : str
            ID of the agent to generate a description for.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        str
            The generated agent description.

        Raises
        ------
        ValueError
            If `agent_id` is empty.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")
        response = await self._post(
            f"/v2/agents/{agent_id}/autofill-description",
            body=await async_maybe_transform({}, AgentAutofillDescriptionParams),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[str],
        )

        return self._unwrap(response)

    async def proxy_authorize(
        self,
        agent_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> None:
        """Authorize an agent proxy connection.

        Parameters
        ----------
        agent_id : str
            ID of the agent to authorize for the proxy.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Raises
        ------
        ValueError
            If `agent_id` is empty.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")
        return await self._get(
            f"/v2/agents/{agent_id}/proxy-authorize",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=NoneType,
        )

    async def proxy_status(
        self,
        agent_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> AgentProxyStatus:
        """Get whether a websocket agent is currently connected to the agent proxy.

        Parameters
        ----------
        agent_id : str
            ID of the agent whose proxy status to retrieve.

        Other Parameters
        ----------------
        extra_headers : Headers | None
            Send extra headers.
        extra_query : Query | None
            Add additional query parameters to the request.
        extra_body : Body | None
            Add additional JSON properties to the request.
        timeout : float | httpx.Timeout | None | NotGiven
            Override the client-level default timeout for this request, in seconds.

        Returns
        -------
        AgentProxyStatus
            The current proxy connection status.

        Raises
        ------
        ValueError
            If `agent_id` is empty.
        """
        if not agent_id:
            raise ValueError(f"Expected a non-empty value for `agent_id` but received {agent_id!r}")
        return await self._get(
            f"/v2/agents/{agent_id}/proxy-status",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=AgentProxyStatus,
        )


class AgentsResourceWithRawResponse:
    def __init__(self, agents: AgentsResource) -> None:
        self._agents = agents

        self.create = to_raw_response_wrapper(
            agents.create,
        )
        self.retrieve = to_raw_response_wrapper(
            agents.retrieve,
        )
        self.update = to_raw_response_wrapper(
            agents.update,
        )
        self.list = to_raw_response_wrapper(
            agents.list,
        )
        self.delete = to_raw_response_wrapper(
            agents.delete,
        )
        self.bulk_delete = to_raw_response_wrapper(
            agents.bulk_delete,
        )
        self.generate_completion = to_raw_response_wrapper(
            agents.generate_completion,
        )
        self.test_connection = to_raw_response_wrapper(
            agents.test_connection,
        )
        self.generate_description = to_raw_response_wrapper(
            agents.generate_description,
        )
        self.proxy_authorize = to_raw_response_wrapper(
            agents.proxy_authorize,
        )
        self.proxy_status = to_raw_response_wrapper(
            agents.proxy_status,
        )


class AsyncAgentsResourceWithRawResponse:
    def __init__(self, agents: AsyncAgentsResource) -> None:
        self._agents = agents

        self.create = async_to_raw_response_wrapper(
            agents.create,
        )
        self.retrieve = async_to_raw_response_wrapper(
            agents.retrieve,
        )
        self.update = async_to_raw_response_wrapper(
            agents.update,
        )
        self.list = async_to_raw_response_wrapper(
            agents.list,
        )
        self.delete = async_to_raw_response_wrapper(
            agents.delete,
        )
        self.bulk_delete = async_to_raw_response_wrapper(
            agents.bulk_delete,
        )
        self.generate_completion = async_to_raw_response_wrapper(
            agents.generate_completion,
        )
        self.test_connection = async_to_raw_response_wrapper(
            agents.test_connection,
        )
        self.generate_description = async_to_raw_response_wrapper(
            agents.generate_description,
        )
        self.proxy_authorize = async_to_raw_response_wrapper(
            agents.proxy_authorize,
        )
        self.proxy_status = async_to_raw_response_wrapper(
            agents.proxy_status,
        )


class AgentsResourceWithStreamingResponse:
    def __init__(self, agents: AgentsResource) -> None:
        self._agents = agents

        self.create = to_streamed_response_wrapper(
            agents.create,
        )
        self.retrieve = to_streamed_response_wrapper(
            agents.retrieve,
        )
        self.update = to_streamed_response_wrapper(
            agents.update,
        )
        self.list = to_streamed_response_wrapper(
            agents.list,
        )
        self.delete = to_streamed_response_wrapper(
            agents.delete,
        )
        self.bulk_delete = to_streamed_response_wrapper(
            agents.bulk_delete,
        )
        self.generate_completion = to_streamed_response_wrapper(
            agents.generate_completion,
        )
        self.test_connection = to_streamed_response_wrapper(
            agents.test_connection,
        )
        self.generate_description = to_streamed_response_wrapper(
            agents.generate_description,
        )
        self.proxy_authorize = to_streamed_response_wrapper(
            agents.proxy_authorize,
        )
        self.proxy_status = to_streamed_response_wrapper(
            agents.proxy_status,
        )


class AsyncAgentsResourceWithStreamingResponse:
    def __init__(self, agents: AsyncAgentsResource) -> None:
        self._agents = agents

        self.create = async_to_streamed_response_wrapper(
            agents.create,
        )
        self.retrieve = async_to_streamed_response_wrapper(
            agents.retrieve,
        )
        self.update = async_to_streamed_response_wrapper(
            agents.update,
        )
        self.list = async_to_streamed_response_wrapper(
            agents.list,
        )
        self.delete = async_to_streamed_response_wrapper(
            agents.delete,
        )
        self.bulk_delete = async_to_streamed_response_wrapper(
            agents.bulk_delete,
        )
        self.generate_completion = async_to_streamed_response_wrapper(
            agents.generate_completion,
        )
        self.test_connection = async_to_streamed_response_wrapper(
            agents.test_connection,
        )
        self.generate_description = async_to_streamed_response_wrapper(
            agents.generate_description,
        )
        self.proxy_authorize = async_to_streamed_response_wrapper(
            agents.proxy_authorize,
        )
        self.proxy_status = async_to_streamed_response_wrapper(
            agents.proxy_status,
        )
