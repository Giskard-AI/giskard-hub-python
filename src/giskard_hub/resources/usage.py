from __future__ import annotations

from typing import Dict, List, Tuple, Literal, Optional, overload

import httpx

from .._types import Body, Omit, Query, Headers, NotGiven, SequenceNotStr, omit, not_given
from .._utils import maybe_transform, async_maybe_transform
from .._compat import cached_property
from .._resource import SyncAPIResource, AsyncAPIResource
from .._response import (
    to_raw_response_wrapper,
    to_streamed_response_wrapper,
    async_to_raw_response_wrapper,
    async_to_streamed_response_wrapper,
)
from .._base_client import make_request_options
from ..types.common import APIResponse, APIPaginatedMetadata, APIPaginatedResponse
from ..types.credit import (
    CreditRates,
    CreditLedgerEntry,
    CreditBalancePoint,
    CreditUsageSummary,
    CreditLedgerEntryType,
    UsageRetrieveCreditsParams,
    UsageListCreditLedgerParams,
    UsageRetrieveCreditBalanceHistoryParams,
)

__all__ = ["UsageResource", "AsyncUsageResource"]


class UsageResource(SyncAPIResource):
    @cached_property
    def with_raw_response(self) -> UsageResourceWithRawResponse:
        """
        This property can be used as a prefix for any HTTP method call to return
        the raw response object instead of the parsed content.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#accessing-raw-response-data-eg-headers
        """
        return UsageResourceWithRawResponse(self)

    @cached_property
    def with_streaming_response(self) -> UsageResourceWithStreamingResponse:
        """
        An alternative to `.with_raw_response` that doesn't eagerly read the response body.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#with_streaming_response
        """
        return UsageResourceWithStreamingResponse(self)

    def retrieve_credits(
        self,
        *,
        project_id: Optional[str] | Omit = omit,
        user_id: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> CreditUsageSummary:
        """Retrieve the credit usage summary.

        Parameters
        ----------
        project_id : Optional[str] | Omit
            Restrict the summary to a single project.
        user_id : Optional[str] | Omit
            Restrict the summary to a single user.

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
        CreditUsageSummary
            Available balance, reservations, and settled credit movement.
        """
        response = self._get(
            "/v2/usage/credits",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=maybe_transform(
                    {
                        "project_id": project_id,
                        "user_id": user_id,
                    },
                    UsageRetrieveCreditsParams,
                ),
            ),
            cast_to=APIResponse[CreditUsageSummary],
        )

        return self._unwrap(response)

    def retrieve_rates(
        self,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> CreditRates:
        """Retrieve the displayed credit rate for each operation.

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
        CreditRates
            Displayed credit cost keyed by operation name.
        """
        response = self._get(
            "/v2/usage/credits/rates",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dict[str, float]],
        )

        return self._unwrap(response)

    def retrieve_balance_history(
        self,
        *,
        days: int | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[CreditBalancePoint]:
        """Retrieve the daily credit balance history.

        Parameters
        ----------
        days : int | Omit
            Number of days of history to return, from 1 to 365.
            Defaults to 30 on the server when omitted.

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
        List[CreditBalancePoint]
            One balance point per day.
        """
        response = self._get(
            "/v2/usage/credits/balance-history",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=maybe_transform({"days": days}, UsageRetrieveCreditBalanceHistoryParams),
            ),
            cast_to=APIResponse[List[CreditBalancePoint]],
        )

        return self._unwrap(response)

    @overload
    def list_ledger(
        self,
        *,
        entry_types: Optional[SequenceNotStr[CreditLedgerEntryType]] | Omit = omit,
        limit: int | Omit = omit,
        newest_first: bool | Omit = omit,
        offset: int | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: Literal[False] = False,
    ) -> List[CreditLedgerEntry]: ...

    @overload
    def list_ledger(
        self,
        *,
        entry_types: Optional[SequenceNotStr[CreditLedgerEntryType]] | Omit = omit,
        limit: int | Omit = omit,
        newest_first: bool | Omit = omit,
        offset: int | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: Literal[True],
    ) -> Tuple[List[CreditLedgerEntry], APIPaginatedMetadata]: ...

    def list_ledger(
        self,
        *,
        entry_types: Optional[SequenceNotStr[CreditLedgerEntryType]] | Omit = omit,
        limit: int | Omit = omit,
        newest_first: bool | Omit = omit,
        offset: int | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: bool = False,
    ) -> List[CreditLedgerEntry] | Tuple[List[CreditLedgerEntry], APIPaginatedMetadata]:
        """List credit ledger entries.

        Parameters
        ----------
        entry_types : SequenceNotStr[CreditLedgerEntryType] | None | Omit
            Restrict the ledger to these entry types.
        limit : int | Omit
            Maximum number of entries to return.
        newest_first : bool | Omit
            When true, return the newest entries first.
            Defaults to true on the server when omitted.
        offset : int | Omit
            Number of entries to skip.
        include_metadata : bool
            If true, return a tuple of `(data, metadata)` with pagination info.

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
        List[CreditLedgerEntry] | Tuple[List[CreditLedgerEntry], APIPaginatedMetadata]
            Ledger entries, optionally with pagination metadata.
        """
        response = self._get(
            "/v2/usage/credits/ledger",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=maybe_transform(
                    {
                        "entry_types": entry_types,
                        "limit": limit,
                        "newest_first": newest_first,
                        "offset": offset,
                    },
                    UsageListCreditLedgerParams,
                ),
            ),
            cast_to=APIPaginatedResponse[CreditLedgerEntry, None],
        )

        return self._unwrap_paginated(response, include_metadata)

    def export_ledger(
        self,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[CreditLedgerEntry]:
        """Download the credit ledger as a JSON file, newest entries first.

        The response body is a JSON array of ledger entries, not the usual
        ``{"data": ...}`` envelope.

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
        List[CreditLedgerEntry]
            Every ledger entry, newest first.
        """
        return self._get(
            "/v2/usage/credits/ledger/export",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=List[CreditLedgerEntry],
        )


class AsyncUsageResource(AsyncAPIResource):
    @cached_property
    def with_raw_response(self) -> AsyncUsageResourceWithRawResponse:
        """
        This property can be used as a prefix for any HTTP method call to return
        the raw response object instead of the parsed content.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#accessing-raw-response-data-eg-headers
        """
        return AsyncUsageResourceWithRawResponse(self)

    @cached_property
    def with_streaming_response(self) -> AsyncUsageResourceWithStreamingResponse:
        """
        An alternative to `.with_raw_response` that doesn't eagerly read the response body.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#with_streaming_response
        """
        return AsyncUsageResourceWithStreamingResponse(self)

    async def retrieve_credits(
        self,
        *,
        project_id: Optional[str] | Omit = omit,
        user_id: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> CreditUsageSummary:
        """Retrieve the credit usage summary.

        Parameters
        ----------
        project_id : Optional[str] | Omit
            Restrict the summary to a single project.
        user_id : Optional[str] | Omit
            Restrict the summary to a single user.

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
        CreditUsageSummary
            Available balance, reservations, and settled credit movement.
        """
        response = await self._get(
            "/v2/usage/credits",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=await async_maybe_transform(
                    {
                        "project_id": project_id,
                        "user_id": user_id,
                    },
                    UsageRetrieveCreditsParams,
                ),
            ),
            cast_to=APIResponse[CreditUsageSummary],
        )

        return self._unwrap(response)

    async def retrieve_rates(
        self,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> CreditRates:
        """Retrieve the displayed credit rate for each operation.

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
        CreditRates
            Displayed credit cost keyed by operation name.
        """
        response = await self._get(
            "/v2/usage/credits/rates",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dict[str, float]],
        )

        return self._unwrap(response)

    async def retrieve_balance_history(
        self,
        *,
        days: int | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[CreditBalancePoint]:
        """Retrieve the daily credit balance history.

        Parameters
        ----------
        days : int | Omit
            Number of days of history to return, from 1 to 365.
            Defaults to 30 on the server when omitted.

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
        List[CreditBalancePoint]
            One balance point per day.
        """
        response = await self._get(
            "/v2/usage/credits/balance-history",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=await async_maybe_transform({"days": days}, UsageRetrieveCreditBalanceHistoryParams),
            ),
            cast_to=APIResponse[List[CreditBalancePoint]],
        )

        return self._unwrap(response)

    @overload
    async def list_ledger(
        self,
        *,
        entry_types: Optional[SequenceNotStr[CreditLedgerEntryType]] | Omit = omit,
        limit: int | Omit = omit,
        newest_first: bool | Omit = omit,
        offset: int | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: Literal[False] = False,
    ) -> List[CreditLedgerEntry]: ...

    @overload
    async def list_ledger(
        self,
        *,
        entry_types: Optional[SequenceNotStr[CreditLedgerEntryType]] | Omit = omit,
        limit: int | Omit = omit,
        newest_first: bool | Omit = omit,
        offset: int | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: Literal[True],
    ) -> Tuple[List[CreditLedgerEntry], APIPaginatedMetadata]: ...

    async def list_ledger(
        self,
        *,
        entry_types: Optional[SequenceNotStr[CreditLedgerEntryType]] | Omit = omit,
        limit: int | Omit = omit,
        newest_first: bool | Omit = omit,
        offset: int | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: bool = False,
    ) -> List[CreditLedgerEntry] | Tuple[List[CreditLedgerEntry], APIPaginatedMetadata]:
        """List credit ledger entries.

        Parameters
        ----------
        entry_types : SequenceNotStr[CreditLedgerEntryType] | None | Omit
            Restrict the ledger to these entry types.
        limit : int | Omit
            Maximum number of entries to return.
        newest_first : bool | Omit
            When true, return the newest entries first.
            Defaults to true on the server when omitted.
        offset : int | Omit
            Number of entries to skip.
        include_metadata : bool
            If true, return a tuple of `(data, metadata)` with pagination info.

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
        List[CreditLedgerEntry] | Tuple[List[CreditLedgerEntry], APIPaginatedMetadata]
            Ledger entries, optionally with pagination metadata.
        """
        response = await self._get(
            "/v2/usage/credits/ledger",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=await async_maybe_transform(
                    {
                        "entry_types": entry_types,
                        "limit": limit,
                        "newest_first": newest_first,
                        "offset": offset,
                    },
                    UsageListCreditLedgerParams,
                ),
            ),
            cast_to=APIPaginatedResponse[CreditLedgerEntry, None],
        )

        return self._unwrap_paginated(response, include_metadata)

    async def export_ledger(
        self,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[CreditLedgerEntry]:
        """Download the credit ledger as a JSON file, newest entries first.

        The response body is a JSON array of ledger entries, not the usual
        ``{"data": ...}`` envelope.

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
        List[CreditLedgerEntry]
            Every ledger entry, newest first.
        """
        return await self._get(
            "/v2/usage/credits/ledger/export",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=List[CreditLedgerEntry],
        )


class UsageResourceWithRawResponse:
    def __init__(self, usage: UsageResource) -> None:
        self._usage = usage

        self.retrieve_credits = to_raw_response_wrapper(
            usage.retrieve_credits,
        )
        self.retrieve_rates = to_raw_response_wrapper(
            usage.retrieve_rates,
        )
        self.retrieve_balance_history = to_raw_response_wrapper(
            usage.retrieve_balance_history,
        )
        self.list_ledger = to_raw_response_wrapper(
            usage.list_ledger,
        )
        self.export_ledger = to_raw_response_wrapper(
            usage.export_ledger,
        )


class AsyncUsageResourceWithRawResponse:
    def __init__(self, usage: AsyncUsageResource) -> None:
        self._usage = usage

        self.retrieve_credits = async_to_raw_response_wrapper(
            usage.retrieve_credits,
        )
        self.retrieve_rates = async_to_raw_response_wrapper(
            usage.retrieve_rates,
        )
        self.retrieve_balance_history = async_to_raw_response_wrapper(
            usage.retrieve_balance_history,
        )
        self.list_ledger = async_to_raw_response_wrapper(
            usage.list_ledger,
        )
        self.export_ledger = async_to_raw_response_wrapper(
            usage.export_ledger,
        )


class UsageResourceWithStreamingResponse:
    def __init__(self, usage: UsageResource) -> None:
        self._usage = usage

        self.retrieve_credits = to_streamed_response_wrapper(
            usage.retrieve_credits,
        )
        self.retrieve_rates = to_streamed_response_wrapper(
            usage.retrieve_rates,
        )
        self.retrieve_balance_history = to_streamed_response_wrapper(
            usage.retrieve_balance_history,
        )
        self.list_ledger = to_streamed_response_wrapper(
            usage.list_ledger,
        )
        self.export_ledger = to_streamed_response_wrapper(
            usage.export_ledger,
        )


class AsyncUsageResourceWithStreamingResponse:
    def __init__(self, usage: AsyncUsageResource) -> None:
        self._usage = usage

        self.retrieve_credits = async_to_streamed_response_wrapper(
            usage.retrieve_credits,
        )
        self.retrieve_rates = async_to_streamed_response_wrapper(
            usage.retrieve_rates,
        )
        self.retrieve_balance_history = async_to_streamed_response_wrapper(
            usage.retrieve_balance_history,
        )
        self.list_ledger = async_to_streamed_response_wrapper(
            usage.list_ledger,
        )
        self.export_ledger = async_to_streamed_response_wrapper(
            usage.export_ledger,
        )
