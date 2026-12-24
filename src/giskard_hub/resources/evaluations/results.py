from __future__ import annotations

import warnings
from typing import Any, List, Tuple, Union, Literal, Optional, cast, overload

import httpx

from ..._types import Body, Omit, Query, Headers, NotGiven, omit, not_given
from ..._utils import maybe_transform, async_maybe_transform
from ..._compat import cached_property
from .._included import embed_included_single, embed_included_paginated
from ..._resource import SyncAPIResource, AsyncAPIResource
from ..._response import (
    to_raw_response_wrapper,
    to_streamed_response_wrapper,
    async_to_raw_response_wrapper,
    async_to_streamed_response_wrapper,
)
from ...types.agent import AgentOutputParam
from ..._base_client import make_request_options
from ...types.common import Id, APIResponse, APIPaginatedMetadata, APIPaginatedResponse, APIResponseWithIncluded
from ...types.credit import CreditEstimate
from ...types.scenario import Scenario
from ...types.evaluation import (
    ResultFiltersParam,
    ResultOrderByParam,
    ResultSearchParams,
    ResultUpdateParams,
    ScenarioEvaluation,
    FailureCategoryParam,
    ResultRetrieveParams,
    ResultUpdateVisibilityParams,
    ResultSubmitLocalOutputParams,
)

_RERUN_TEST_CASE_DEPRECATION = "`results.rerun_test_case` is deprecated; use `results.rerun_scenario` instead."
_INCLUDE_TEST_CASE_DEPRECATION = 'include=["test_case"] is deprecated; use include=["scenario"] instead.'
_SET_TEST_CASE_DRAFT_DEPRECATION = "`set_test_case_draft` is deprecated; use `set_scenario_draft` instead."
_CHAT_TEST_CASE_ID_FILTER_DEPRECATION = (
    "`filters['chat_test_case_id']` is deprecated; use `filters['scenario_id']` instead."
)


def _normalize_include(
    include: Optional[List[Literal["scenario", "test_case"]]] | Omit,
) -> Optional[List[Literal["scenario", "test_case"]]] | Omit:
    if not isinstance(include, Omit) and include and "test_case" in include:
        warnings.warn(_INCLUDE_TEST_CASE_DEPRECATION, DeprecationWarning, stacklevel=3)
        return cast(
            "List[Literal['scenario', 'test_case']]",
            ["scenario" if item == "test_case" else item for item in include],
        )
    return include


def _normalize_result_filters(
    filters: Optional[ResultFiltersParam] | Omit,
) -> Optional[ResultFiltersParam] | Omit:
    if isinstance(filters, Omit) or filters is None or "chat_test_case_id" not in filters:
        return filters
    warnings.warn(_CHAT_TEST_CASE_ID_FILTER_DEPRECATION, DeprecationWarning, stacklevel=3)
    normalized: dict[str, object] = dict(filters.items())
    chat_id = normalized.pop("chat_test_case_id")
    if normalized.get("scenario_id") is None:
        normalized["scenario_id"] = chat_id
    return cast(ResultFiltersParam, normalized)


__all__ = ["ResultsResource", "AsyncResultsResource"]


class ResultsResource(SyncAPIResource):
    @cached_property
    def with_raw_response(self) -> ResultsResourceWithRawResponse:
        """
        This property can be used as a prefix for any HTTP method call to return
        the raw response object instead of the parsed content.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#accessing-raw-response-data-eg-headers
        """
        return ResultsResourceWithRawResponse(self)

    @cached_property
    def with_streaming_response(self) -> ResultsResourceWithStreamingResponse:
        """
        An alternative to `.with_raw_response` that doesn't eagerly read the response body.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#with_streaming_response
        """
        return ResultsResourceWithStreamingResponse(self)

    def retrieve(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        include: Optional[List[Literal["scenario", "test_case"]]] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> ScenarioEvaluation:
        """Retrieve a specific evaluation result by its ID.

        Parameters
        ----------
        result_id : str
            The ID of the result to retrieve.
        evaluation_id : str
            The ID of the evaluation to retrieve the result for.
        include : Optional[List[Literal["scenario", "test_case"]]], optional
            Related resources to include in response.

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
        ScenarioEvaluation
            The retrieved evaluation result.
        """
        include = _normalize_include(include)
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")

        if not result_id:
            raise ValueError(f"Expected a non-empty value for `result_id` but received {result_id!r}")

        response = self._get(
            f"/v2/evaluations/{evaluation_id}/results/{result_id}",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=maybe_transform({"include": include}, ResultRetrieveParams),
            ),
            cast_to=APIResponseWithIncluded[ScenarioEvaluation, APIResponse[Scenario]],
        )

        if include is not omit and include:
            response = embed_included_single(response, id_getter=lambda result: result.id)

        return self._unwrap(response)

    def _fetch_changed(
        self,
        changed: Any,
        *,
        evaluation_id: str,
        extra_headers: Headers | None,
        timeout: float | httpx.Timeout | None | NotGiven,
    ) -> ScenarioEvaluation:
        """Fetch the full result, because recent Hub versions return only its ID. Raw responses pass through."""
        if not isinstance(changed, Id):
            return cast(ScenarioEvaluation, changed)
        return self.retrieve(changed.id, evaluation_id=evaluation_id, extra_headers=extra_headers, timeout=timeout)

    def update(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        failure_category: Optional[FailureCategoryParam] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> ScenarioEvaluation:
        """Update the failure category of an evaluation result.

        Parameters
        ----------
        result_id : str
            The ID of the result to update.
        evaluation_id : str
            The ID of the evaluation to update the result for.
        failure_category : Optional[FailureCategoryParam], optional
            The failure category to update the result for.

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
        ScenarioEvaluation
            The updated evaluation result.

        Raises
        ------
        ValueError
            If `evaluation_id` or `result_id` is empty.
        """
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")
        if not result_id:
            raise ValueError(f"Expected a non-empty value for `result_id` but received {result_id!r}")
        response = self._patch(
            f"/v2/evaluations/{evaluation_id}/results/{result_id}",
            body=maybe_transform({"failure_category": failure_category}, ResultUpdateParams),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Union[ScenarioEvaluation, Id]],
        )

        return self._fetch_changed(
            self._unwrap(response), evaluation_id=evaluation_id, extra_headers=extra_headers, timeout=timeout
        )

    def rerun_scenario(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> ScenarioEvaluation:
        """Rerun a single scenario evaluation to get fresh results.

        Parameters
        ----------
        result_id : str
            The ID of the result to rerun the scenario for.
        evaluation_id : str
            The ID of the evaluation to rerun the scenario for.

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
        ScenarioEvaluation
            The rerun evaluation result.

        Raises
        ------
        ValueError
            If `evaluation_id` or `result_id` is empty.
        """
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")
        if not result_id:
            raise ValueError(f"Expected a non-empty value for `result_id` but received {result_id!r}")
        response = self._post(
            f"/v2/evaluations/{evaluation_id}/results/{result_id}/rerun-scenario",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Union[ScenarioEvaluation, Id]],
        )

        return self._fetch_changed(
            self._unwrap(response), evaluation_id=evaluation_id, extra_headers=extra_headers, timeout=timeout
        )

    def estimate_rerun_scenario(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> CreditEstimate:
        """Estimate the credit cost of rerunning a single scenario evaluation.

        Parameters
        ----------
        result_id : str
            The ID of the result whose scenario would be rerun.
        evaluation_id : str
            The ID of the evaluation the result belongs to.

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
        CreditEstimate
            Estimated credit cost of the scenario rerun.

        Raises
        ------
        ValueError
            If `evaluation_id` or `result_id` is empty.
        """
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")
        if not result_id:
            raise ValueError(f"Expected a non-empty value for `result_id` but received {result_id!r}")
        response = self._post(
            f"/v2/evaluations/{evaluation_id}/results/{result_id}/rerun-scenario/estimate",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[CreditEstimate],
        )

        return self._unwrap(response)

    def rerun_test_case(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> ScenarioEvaluation:
        """Deprecated alias of `rerun_scenario`."""
        warnings.warn(_RERUN_TEST_CASE_DEPRECATION, DeprecationWarning, stacklevel=2)
        return self.rerun_scenario(
            result_id,
            evaluation_id=evaluation_id,
            extra_headers=extra_headers,
            extra_query=extra_query,
            extra_body=extra_body,
            timeout=timeout,
        )

    def submit_local_output(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        agent_output: Optional[AgentOutputParam] | Omit = omit,
        error: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> ScenarioEvaluation:
        """Submit a locally-generated agent output for evaluation and scoring.

        Parameters
        ----------
        result_id : str
            The ID of the result to submit the local output for.
        evaluation_id : str
            The ID of the evaluation to submit the local output for.
        agent_output : Optional[AgentOutputParam], optional
            The output to submit the local output for.
        error : Optional[str], optional
            The error to submit the local output for.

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
        ScenarioEvaluation
            The evaluation result with the submitted output.

        Raises
        ------
        ValueError
            If `evaluation_id` or `result_id` is empty.
        """
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")
        if not result_id:
            raise ValueError(f"Expected a non-empty value for `result_id` but received {result_id!r}")
        response = self._post(
            f"/v2/evaluations/{evaluation_id}/results/{result_id}/submit-local-output",
            body=maybe_transform(
                {
                    "error": error,
                    "output": agent_output,
                },
                ResultSubmitLocalOutputParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Union[ScenarioEvaluation, Id]],
        )

        return self._fetch_changed(
            self._unwrap(response), evaluation_id=evaluation_id, extra_headers=extra_headers, timeout=timeout
        )

    def list(
        self,
        evaluation_id: str,
        *,
        include: Optional[List[Literal["scenario", "test_case"]]] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[ScenarioEvaluation]:
        """List all results for a given evaluation.

        Fetches every page via :meth:`search` (same as an unfiltered search).

        Parameters
        ----------
        evaluation_id : str
            The ID of the evaluation to list the results for.
        include : Optional[List[Literal["scenario", "test_case"]]], optional
            Related resources to include in response.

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
        List[ScenarioEvaluation]
            A list of evaluation results.

        Raises
        ------
        ValueError
            If `evaluation_id` is empty.
        """
        include = _normalize_include(include)
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")

        page_limit = 100
        all_items: List[ScenarioEvaluation] = []
        offset = 0
        while True:
            page, meta = self.search(
                evaluation_id,
                limit=page_limit,
                offset=offset,
                include=include,
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                include_metadata=True,
            )
            all_items.extend(page)
            next_offset = meta.offset + meta.count
            if next_offset >= meta.total or not page:
                break
            offset = next_offset
        return all_items

    @overload
    def search(
        self,
        evaluation_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ResultOrderByParam]] | Omit = omit,
        filters: Optional[ResultFiltersParam] | Omit = omit,
        limit: Optional[int] | Omit = omit,
        offset: Optional[int] | Omit = omit,
        include: Optional[List[Literal["scenario", "test_case"]]] | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: Literal[False] = False,
    ) -> List[ScenarioEvaluation]: ...

    @overload
    def search(
        self,
        evaluation_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ResultOrderByParam]] | Omit = omit,
        filters: Optional[ResultFiltersParam] | Omit = omit,
        limit: Optional[int] | Omit = omit,
        offset: Optional[int] | Omit = omit,
        include: Optional[List[Literal["scenario", "test_case"]]] | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: Literal[True],
    ) -> Tuple[List[ScenarioEvaluation], APIPaginatedMetadata]: ...

    def search(
        self,
        evaluation_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ResultOrderByParam]] | Omit = omit,
        filters: Optional[ResultFiltersParam] | Omit = omit,
        limit: Optional[int] | Omit = omit,
        offset: Optional[int] | Omit = omit,
        include: Optional[List[Literal["scenario", "test_case"]]] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: bool = False,
    ) -> List[ScenarioEvaluation] | Tuple[List[ScenarioEvaluation], APIPaginatedMetadata]:
        """Search evaluation results using filters, sorting, and pagination.

        Parameters
        ----------
        evaluation_id : str
            The ID of the evaluation to search the results for.
        query : Optional[str], optional
            Search query for evaluation results.
        order_by : Optional[List[ResultOrderByParam]], optional
            Order by criteria for evaluation results.
        filters : Optional[ResultFiltersParam], optional
            Filter criteria for evaluation results.
        limit : Optional[int], optional
            Maximum number of results to return.
        offset : Optional[int], optional
            Number of results to skip.
        include : Optional[List[Literal["scenario", "test_case"]]], optional
            Related resources to include in response.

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
        List[ScenarioEvaluation] | Tuple[List[ScenarioEvaluation], APIPaginatedMetadata]
            The search results, optionally with pagination metadata.

        Raises
        ------
        ValueError
            If `evaluation_id` is empty.
        """
        include = _normalize_include(include)
        filters = _normalize_result_filters(filters)
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")

        response = self._post(
            f"/v2/evaluations/{evaluation_id}/results/search",
            body=maybe_transform({"filters": filters, "order_by": order_by, "search": query}, ResultSearchParams),
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=maybe_transform(
                    {
                        "limit": limit,
                        "offset": offset,
                        "include": include,
                    },
                    ResultSearchParams,
                ),
            ),
            cast_to=APIPaginatedResponse[ScenarioEvaluation, APIResponse[Scenario]],
        )

        if include is not omit and include:
            response = embed_included_paginated(response, id_getter=lambda result: result.id)

        return self._unwrap_paginated(response, include_metadata)

    def update_visibility(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        hidden: bool,
        set_scenario_draft: Optional[bool] | Omit = omit,
        set_test_case_draft: Optional[bool] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> ScenarioEvaluation:
        """Update the visibility of an evaluation result, optionally setting the linked scenario to draft.

        Parameters
        ----------
        result_id : str
            The ID of the result to update the visibility for.
        evaluation_id : str
            The ID of the evaluation to update the visibility for.
        hidden : bool
            Whether the result should be hidden.
        set_scenario_draft : Optional[bool], optional
            Whether the scenario should be set to draft.
        set_test_case_draft : Optional[bool], optional
            Deprecated alias of `set_scenario_draft`.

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
        ScenarioEvaluation
            The updated evaluation result.

        Raises
        ------
        ValueError
            If `evaluation_id` or `result_id` is empty.
        """
        if not isinstance(set_test_case_draft, Omit):
            warnings.warn(_SET_TEST_CASE_DRAFT_DEPRECATION, DeprecationWarning, stacklevel=2)
            if isinstance(set_scenario_draft, Omit):
                set_scenario_draft = set_test_case_draft
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")
        if not result_id:
            raise ValueError(f"Expected a non-empty value for `result_id` but received {result_id!r}")
        response = self._patch(
            f"/v2/evaluations/{evaluation_id}/results/{result_id}/visibility",
            body=maybe_transform(
                {"hidden": hidden, "set_scenario_draft": set_scenario_draft},
                ResultUpdateVisibilityParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Union[ScenarioEvaluation, Id]],
        )

        return self._fetch_changed(
            self._unwrap(response), evaluation_id=evaluation_id, extra_headers=extra_headers, timeout=timeout
        )


class AsyncResultsResource(AsyncAPIResource):
    @cached_property
    def with_raw_response(self) -> AsyncResultsResourceWithRawResponse:
        """
        This property can be used as a prefix for any HTTP method call to return
        the raw response object instead of the parsed content.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#accessing-raw-response-data-eg-headers
        """
        return AsyncResultsResourceWithRawResponse(self)

    @cached_property
    def with_streaming_response(self) -> AsyncResultsResourceWithStreamingResponse:
        """
        An alternative to `.with_raw_response` that doesn't eagerly read the response body.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#with_streaming_response
        """
        return AsyncResultsResourceWithStreamingResponse(self)

    async def retrieve(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        include: Optional[List[Literal["scenario", "test_case"]]] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> ScenarioEvaluation:
        """Retrieve a specific evaluation result by its ID.

        Parameters
        ----------
        result_id : str
            The ID of the result to retrieve.
        evaluation_id : str
            The ID of the evaluation to retrieve the result for.
        include : Optional[List[Literal["scenario", "test_case"]]], optional
            Related resources to include in response.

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
        ScenarioEvaluation
            The retrieved evaluation result.
        """
        include = _normalize_include(include)
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")

        if not result_id:
            raise ValueError(f"Expected a non-empty value for `result_id` but received {result_id!r}")

        response = await self._get(
            f"/v2/evaluations/{evaluation_id}/results/{result_id}",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=await async_maybe_transform({"include": include}, ResultRetrieveParams),
            ),
            cast_to=APIResponseWithIncluded[ScenarioEvaluation, APIResponse[Scenario]],
        )

        if include is not omit and include:
            response = embed_included_single(response, id_getter=lambda result: result.id)

        return self._unwrap(response)

    async def _fetch_changed(
        self,
        changed: Any,
        *,
        evaluation_id: str,
        extra_headers: Headers | None,
        timeout: float | httpx.Timeout | None | NotGiven,
    ) -> ScenarioEvaluation:
        """Fetch the full result, because recent Hub versions return only its ID. Raw responses pass through."""
        if not isinstance(changed, Id):
            return cast(ScenarioEvaluation, changed)
        return await self.retrieve(
            changed.id, evaluation_id=evaluation_id, extra_headers=extra_headers, timeout=timeout
        )

    async def update(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        failure_category: Optional[FailureCategoryParam] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> ScenarioEvaluation:
        """Update the failure category of an evaluation result.

        Parameters
        ----------
        result_id : str
            The ID of the result to update.
        evaluation_id : str
            The ID of the evaluation to update the result for.
        failure_category : Optional[FailureCategoryParam], optional
            The failure category to update the result for.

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
        ScenarioEvaluation
            The updated evaluation result.

        Raises
        ------
        ValueError
            If `evaluation_id` or `result_id` is empty.
        """
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")
        if not result_id:
            raise ValueError(f"Expected a non-empty value for `result_id` but received {result_id!r}")
        response = await self._patch(
            f"/v2/evaluations/{evaluation_id}/results/{result_id}",
            body=await async_maybe_transform({"failure_category": failure_category}, ResultUpdateParams),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Union[ScenarioEvaluation, Id]],
        )

        return await self._fetch_changed(
            self._unwrap(response), evaluation_id=evaluation_id, extra_headers=extra_headers, timeout=timeout
        )

    async def rerun_scenario(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> ScenarioEvaluation:
        """Rerun a single scenario evaluation to get fresh results.

        Parameters
        ----------
        result_id : str
            The ID of the result to rerun the scenario for.
        evaluation_id : str
            The ID of the evaluation to rerun the scenario for.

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
        ScenarioEvaluation
            The rerun evaluation result.

        Raises
        ------
        ValueError
            If `evaluation_id` or `result_id` is empty.
        """
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")
        if not result_id:
            raise ValueError(f"Expected a non-empty value for `result_id` but received {result_id!r}")
        response = await self._post(
            f"/v2/evaluations/{evaluation_id}/results/{result_id}/rerun-scenario",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Union[ScenarioEvaluation, Id]],
        )

        return await self._fetch_changed(
            self._unwrap(response), evaluation_id=evaluation_id, extra_headers=extra_headers, timeout=timeout
        )

    async def estimate_rerun_scenario(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> CreditEstimate:
        """Estimate the credit cost of rerunning a single scenario evaluation.

        Parameters
        ----------
        result_id : str
            The ID of the result whose scenario would be rerun.
        evaluation_id : str
            The ID of the evaluation the result belongs to.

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
        CreditEstimate
            Estimated credit cost of the scenario rerun.

        Raises
        ------
        ValueError
            If `evaluation_id` or `result_id` is empty.
        """
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")
        if not result_id:
            raise ValueError(f"Expected a non-empty value for `result_id` but received {result_id!r}")
        response = await self._post(
            f"/v2/evaluations/{evaluation_id}/results/{result_id}/rerun-scenario/estimate",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[CreditEstimate],
        )

        return self._unwrap(response)

    async def rerun_test_case(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> ScenarioEvaluation:
        """Deprecated alias of `rerun_scenario`."""
        warnings.warn(_RERUN_TEST_CASE_DEPRECATION, DeprecationWarning, stacklevel=2)
        return await self.rerun_scenario(
            result_id,
            evaluation_id=evaluation_id,
            extra_headers=extra_headers,
            extra_query=extra_query,
            extra_body=extra_body,
            timeout=timeout,
        )

    async def submit_local_output(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        agent_output: Optional[AgentOutputParam] | Omit = omit,
        error: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> ScenarioEvaluation:
        """Submit a locally-generated agent output for evaluation and scoring.

        Parameters
        ----------
        result_id : str
            The ID of the result to submit the local output for.
        evaluation_id : str
            The ID of the evaluation to submit the local output for.
        agent_output : Optional[AgentOutputParam], optional
            The output to submit the local output for.
        error : Optional[str], optional
            The error to submit the local output for.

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
        ScenarioEvaluation
            The evaluation result with the submitted output.

        Raises
        ------
        ValueError
            If `evaluation_id` or `result_id` is empty.
        """
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")
        if not result_id:
            raise ValueError(f"Expected a non-empty value for `result_id` but received {result_id!r}")
        response = await self._post(
            f"/v2/evaluations/{evaluation_id}/results/{result_id}/submit-local-output",
            body=await async_maybe_transform(
                {
                    "error": error,
                    "output": agent_output,
                },
                ResultSubmitLocalOutputParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Union[ScenarioEvaluation, Id]],
        )

        return await self._fetch_changed(
            self._unwrap(response), evaluation_id=evaluation_id, extra_headers=extra_headers, timeout=timeout
        )

    async def list(
        self,
        evaluation_id: str,
        *,
        include: Optional[List[Literal["scenario", "test_case"]]] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[ScenarioEvaluation]:
        """List all results for a given evaluation.

        Fetches every page via :meth:`search` (same as an unfiltered search).

        Parameters
        ----------
        evaluation_id : str
            The ID of the evaluation to list the results for.
        include : Optional[List[Literal["scenario", "test_case"]]], optional
            Related resources to include in response.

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
        List[ScenarioEvaluation]
            A list of evaluation results.

        Raises
        ------
        ValueError
            If `evaluation_id` is empty.
        """
        include = _normalize_include(include)
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")

        page_limit = 100
        all_items: List[ScenarioEvaluation] = []
        offset = 0
        while True:
            page, meta = await self.search(
                evaluation_id,
                limit=page_limit,
                offset=offset,
                include=include,
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                include_metadata=True,
            )
            all_items.extend(page)
            next_offset = meta.offset + meta.count
            if next_offset >= meta.total or not page:
                break
            offset = next_offset
        return all_items

    @overload
    async def search(
        self,
        evaluation_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ResultOrderByParam]] | Omit = omit,
        filters: Optional[ResultFiltersParam] | Omit = omit,
        limit: Optional[int] | Omit = omit,
        offset: Optional[int] | Omit = omit,
        include: Optional[List[Literal["scenario", "test_case"]]] | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: Literal[False] = False,
    ) -> List[ScenarioEvaluation]: ...

    @overload
    async def search(
        self,
        evaluation_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ResultOrderByParam]] | Omit = omit,
        filters: Optional[ResultFiltersParam] | Omit = omit,
        limit: Optional[int] | Omit = omit,
        offset: Optional[int] | Omit = omit,
        include: Optional[List[Literal["scenario", "test_case"]]] | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: Literal[True],
    ) -> Tuple[List[ScenarioEvaluation], APIPaginatedMetadata]: ...

    async def search(
        self,
        evaluation_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ResultOrderByParam]] | Omit = omit,
        filters: Optional[ResultFiltersParam] | Omit = omit,
        limit: Optional[int] | Omit = omit,
        offset: Optional[int] | Omit = omit,
        include: Optional[List[Literal["scenario", "test_case"]]] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: bool = False,
    ) -> List[ScenarioEvaluation] | Tuple[List[ScenarioEvaluation], APIPaginatedMetadata]:
        """Search evaluation results using filters, sorting, and pagination.

        Parameters
        ----------
        evaluation_id : str
            The ID of the evaluation to search the results for.
        query : Optional[str], optional
            Search query for evaluation results.
        order_by : Optional[List[ResultOrderByParam]], optional
            Order by criteria for evaluation results.
        filters : Optional[ResultFiltersParam], optional
            Filter criteria for evaluation results.
        limit : Optional[int], optional
            Maximum number of results to return.
        offset : Optional[int], optional
            Number of results to skip.
        include : Optional[List[Literal["scenario", "test_case"]]], optional
            Related resources to include in response.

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
        List[ScenarioEvaluation] | Tuple[List[ScenarioEvaluation], APIPaginatedMetadata]
            The search results, optionally with pagination metadata.

        Raises
        ------
        ValueError
            If `evaluation_id` is empty.
        """
        include = _normalize_include(include)
        filters = _normalize_result_filters(filters)
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")

        response = await self._post(
            f"/v2/evaluations/{evaluation_id}/results/search",
            body=await async_maybe_transform(
                {"filters": filters, "order_by": order_by, "search": query}, ResultSearchParams
            ),
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=await async_maybe_transform(
                    {
                        "limit": limit,
                        "offset": offset,
                        "include": include,
                    },
                    ResultSearchParams,
                ),
            ),
            cast_to=APIPaginatedResponse[ScenarioEvaluation, APIResponse[Scenario]],
        )

        if include is not omit and include:
            response = embed_included_paginated(response, id_getter=lambda result: result.id)

        return self._unwrap_paginated(response, include_metadata)

    async def update_visibility(
        self,
        result_id: str,
        *,
        evaluation_id: str,
        hidden: bool,
        set_scenario_draft: Optional[bool] | Omit = omit,
        set_test_case_draft: Optional[bool] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> ScenarioEvaluation:
        """Update the visibility of an evaluation result, optionally setting the linked scenario to draft.

        Parameters
        ----------
        result_id : str
            The ID of the result to update the visibility for.
        evaluation_id : str
            The ID of the evaluation to update the visibility for.
        hidden : bool
            Whether the result should be hidden.
        set_scenario_draft : Optional[bool], optional
            Whether the scenario should be set to draft.
        set_test_case_draft : Optional[bool], optional
            Deprecated alias of `set_scenario_draft`.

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
        ScenarioEvaluation
            The updated evaluation result.

        Raises
        ------
        ValueError
            If `evaluation_id` or `result_id` is empty.
        """
        if not isinstance(set_test_case_draft, Omit):
            warnings.warn(_SET_TEST_CASE_DRAFT_DEPRECATION, DeprecationWarning, stacklevel=2)
            if isinstance(set_scenario_draft, Omit):
                set_scenario_draft = set_test_case_draft
        if not evaluation_id:
            raise ValueError(f"Expected a non-empty value for `evaluation_id` but received {evaluation_id!r}")
        if not result_id:
            raise ValueError(f"Expected a non-empty value for `result_id` but received {result_id!r}")
        response = await self._patch(
            f"/v2/evaluations/{evaluation_id}/results/{result_id}/visibility",
            body=await async_maybe_transform(
                {"hidden": hidden, "set_scenario_draft": set_scenario_draft},
                ResultUpdateVisibilityParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Union[ScenarioEvaluation, Id]],
        )

        return await self._fetch_changed(
            self._unwrap(response), evaluation_id=evaluation_id, extra_headers=extra_headers, timeout=timeout
        )


class ResultsResourceWithRawResponse:
    def __init__(self, results: ResultsResource) -> None:
        self._results = results

        self.retrieve = to_raw_response_wrapper(
            results.retrieve,
        )
        self.update = to_raw_response_wrapper(
            results.update,
        )
        self.rerun_scenario = to_raw_response_wrapper(
            results.rerun_scenario,
        )
        self.estimate_rerun_scenario = to_raw_response_wrapper(
            results.estimate_rerun_scenario,
        )
        self.rerun_test_case = to_raw_response_wrapper(
            results.rerun_test_case,
        )
        self.submit_local_output = to_raw_response_wrapper(
            results.submit_local_output,
        )
        self.list = to_raw_response_wrapper(
            results.list,
        )
        self.search = to_raw_response_wrapper(
            results.search,
        )
        self.update_visibility = to_raw_response_wrapper(
            results.update_visibility,
        )


class AsyncResultsResourceWithRawResponse:
    def __init__(self, results: AsyncResultsResource) -> None:
        self._results = results

        self.retrieve = async_to_raw_response_wrapper(
            results.retrieve,
        )
        self.update = async_to_raw_response_wrapper(
            results.update,
        )
        self.rerun_scenario = async_to_raw_response_wrapper(
            results.rerun_scenario,
        )
        self.estimate_rerun_scenario = async_to_raw_response_wrapper(
            results.estimate_rerun_scenario,
        )
        self.rerun_test_case = async_to_raw_response_wrapper(
            results.rerun_test_case,
        )
        self.submit_local_output = async_to_raw_response_wrapper(
            results.submit_local_output,
        )
        self.list = async_to_raw_response_wrapper(
            results.list,
        )
        self.search = async_to_raw_response_wrapper(
            results.search,
        )
        self.update_visibility = async_to_raw_response_wrapper(
            results.update_visibility,
        )


class ResultsResourceWithStreamingResponse:
    def __init__(self, results: ResultsResource) -> None:
        self._results = results

        self.retrieve = to_streamed_response_wrapper(
            results.retrieve,
        )
        self.update = to_streamed_response_wrapper(
            results.update,
        )
        self.rerun_scenario = to_streamed_response_wrapper(
            results.rerun_scenario,
        )
        self.estimate_rerun_scenario = to_streamed_response_wrapper(
            results.estimate_rerun_scenario,
        )
        self.rerun_test_case = to_streamed_response_wrapper(
            results.rerun_test_case,
        )
        self.submit_local_output = to_streamed_response_wrapper(
            results.submit_local_output,
        )
        self.list = to_streamed_response_wrapper(
            results.list,
        )
        self.search = to_streamed_response_wrapper(
            results.search,
        )
        self.update_visibility = to_streamed_response_wrapper(
            results.update_visibility,
        )


class AsyncResultsResourceWithStreamingResponse:
    def __init__(self, results: AsyncResultsResource) -> None:
        self._results = results

        self.retrieve = async_to_streamed_response_wrapper(
            results.retrieve,
        )
        self.update = async_to_streamed_response_wrapper(
            results.update,
        )
        self.rerun_scenario = async_to_streamed_response_wrapper(
            results.rerun_scenario,
        )
        self.estimate_rerun_scenario = async_to_streamed_response_wrapper(
            results.estimate_rerun_scenario,
        )
        self.rerun_test_case = async_to_streamed_response_wrapper(
            results.rerun_test_case,
        )
        self.submit_local_output = async_to_streamed_response_wrapper(
            results.submit_local_output,
        )
        self.list = async_to_streamed_response_wrapper(
            results.list,
        )
        self.search = async_to_streamed_response_wrapper(
            results.search,
        )
        self.update_visibility = async_to_streamed_response_wrapper(
            results.update_visibility,
        )
