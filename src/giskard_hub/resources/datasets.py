from __future__ import annotations

import json
import warnings
from typing import Any, Dict, List, Tuple, Literal, Mapping, Iterable, Optional, cast, overload
from pathlib import Path

import httpx

from ..types import (
    ScenarioFiltersParam,
    ScenarioOrderByParam,
    DatasetSearchScenariosParams,
)
from .._types import Body, Omit, Query, Headers, NotGiven, FileTypes, SequenceNotStr, omit, not_given
from .._utils import extract_files, maybe_transform, deepcopy_minimal, async_maybe_transform
from .._compat import cached_property
from .._resource import SyncAPIResource, AsyncAPIResource
from .._response import (
    to_raw_response_wrapper,
    to_streamed_response_wrapper,
    async_to_raw_response_wrapper,
    async_to_streamed_response_wrapper,
)
from .._analytics import capture_event, make_distinct_id
from .._base_client import make_request_options
from ..types.common import APIResponse, TaskProgressParam, APIPaginatedMetadata, APIPaginatedResponse
from ..types.credit import CreditEstimate
from ..types.dataset import (
    Dataset,
    BulkScenarioInput,
    DatasetListParams,
    DatasetCreateParams,
    DatasetImportParams,
    DatasetUpdateParams,
    DatasetBulkDeleteParams,
    BulkCreateDatasetScenarios,
    BulkCreateDatasetScenariosParams,
    DatasetEstimatePresetBasedParams,
    DatasetGeneratePresetBasedParams,
    DatasetEstimateDocumentBasedParams,
    DatasetGenerateDocumentBasedParams,
)
from ..types.scenario import Scenario, ScenarioSearch
from ._interaction_helpers import (
    is_legacy_upload_item,
    normalize_interactions,
    fill_upload_item_positions,
    translate_legacy_upload_item,
    upload_item_needs_position_fill,
)

__all__ = ["DatasetsResource", "AsyncDatasetsResource"]


_LEGACY_UPLOAD_DEPRECATION = (
    "Passing legacy `messages` / `checks` / `demo_output` items to "
    "`datasets.upload` is deprecated. Use the new "
    "`{interactions: [{position, input, output, checks}]}` shape."
)

_LIST_TEST_CASES_DEPRECATION = "`datasets.list_test_cases` is deprecated; use `datasets.list_scenarios` instead."

_SEARCH_TEST_CASES_DEPRECATION = "`datasets.search_test_cases` is deprecated; use `datasets.search_scenarios` instead."

_UPDATE_STATUS_DEPRECATION = "`datasets.update(status=...)` is deprecated. Recent Hub versions ignore it."

_GENERATE_SCENARIO_BASED_DEPRECATION = (
    "`datasets.generate_scenario_based` is deprecated; use `datasets.generate_preset_based` instead."
)


def _read_dataset_file(path: Path) -> Optional[Tuple[List[dict[str, Any]], Literal["json", "jsonl"]]]:
    """Read a `.json` / `.jsonl` dataset file into a list of dicts.

    Returns `(items, format)` or `None` if the file is not a recognized
    JSON dataset (binary, unsupported extension, malformed, etc) — in that
    case the caller should pass the file through unchanged so the backend
    can return a clear error.
    """
    suffix = path.suffix.lower()
    if suffix not in (".json", ".jsonl"):
        return None
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    try:
        if suffix == ".json":
            data = json.loads(text)
            if not isinstance(data, list):
                return None
            return cast(List[dict[str, Any]], data), "json"
        items: List[dict[str, Any]] = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if not isinstance(obj, dict):
                return None
            items.append(cast(dict[str, Any], obj))
        return items, "jsonl"
    except json.JSONDecodeError:
        return None


def _encode_items(items: List[dict[str, Any]], fmt: Literal["json", "jsonl"]) -> bytes:
    """Re-encode a list of dicts back into the original JSON/JSONL format."""
    if fmt == "jsonl":
        return ("\n".join(json.dumps(it) for it in items) + "\n").encode("utf-8")
    return json.dumps(items).encode("utf-8")


def _maybe_translate_items(items: List[dict[str, Any]]) -> List[dict[str, Any]]:
    """Translate legacy items; on new-shape items, default omitted interaction
    positions to their list index."""
    return [
        translate_legacy_upload_item(it) if is_legacy_upload_item(it) else fill_upload_item_positions(it)
        for it in items
    ]


def _normalize_bulk_scenarios(scenarios: Iterable[BulkScenarioInput]) -> List[Dict[str, Any]]:
    """Default interaction positions and normalize checks, as `scenarios.create` does."""
    out: List[Dict[str, Any]] = []
    for scenario in scenarios:
        item: Dict[str, Any] = dict(scenario)
        if "interactions" in item:
            item["interactions"] = normalize_interactions(item["interactions"])
        out.append(item)
    return out


def _prepare_upload_data(
    data: "FileTypes | list[dict[str, Any]] | str | Path",
) -> "FileTypes | Tuple[str, bytes]":
    """Translate legacy `data` (list, .json file, or .jsonl file) into the
    new import shape; pass other `FileTypes` through unchanged."""
    if isinstance(data, str):
        data = Path(data)

    if isinstance(data, list):
        items: List[dict[str, Any]] = data
        needs_translation = any(is_legacy_upload_item(it) for it in items)
        if needs_translation:
            warnings.warn(_LEGACY_UPLOAD_DEPRECATION, DeprecationWarning, stacklevel=4)
        items = _maybe_translate_items(items)
        return ("scenarios.json", _encode_items(items, "json"))

    if isinstance(data, Path):
        parsed = _read_dataset_file(data)
        if parsed is None:
            # Not a JSON/JSONL dataset we can introspect — pass through.
            return data
        items, fmt = parsed
        needs_translation = any(is_legacy_upload_item(it) for it in items)
        needs_positions = any(upload_item_needs_position_fill(it) for it in items)
        if not needs_translation and not needs_positions:
            return data
        if needs_translation:
            warnings.warn(_LEGACY_UPLOAD_DEPRECATION, DeprecationWarning, stacklevel=4)
        items = _maybe_translate_items(items)
        return (data.name, _encode_items(items, fmt))

    return data


class DatasetsResource(SyncAPIResource):
    @cached_property
    def with_raw_response(self) -> DatasetsResourceWithRawResponse:
        """
        This property can be used as a prefix for any HTTP method call to return
        the raw response object instead of the parsed content.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#accessing-raw-response-data-eg-headers
        """
        return DatasetsResourceWithRawResponse(self)

    @cached_property
    def with_streaming_response(self) -> DatasetsResourceWithStreamingResponse:
        """
        An alternative to `.with_raw_response` that doesn't eagerly read the response body.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#with_streaming_response
        """
        return DatasetsResourceWithStreamingResponse(self)

    def create(
        self,
        *,
        name: str,
        project_id: str,
        description: Optional[str] | Omit = omit,
        input_schema: Optional[Dict[str, Any]] | Omit = omit,
        output_schema: Optional[Dict[str, Any]] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Create a new empty dataset in the specified project.

        Parameters
        ----------
        name : str
            Name of the dataset to create.
        project_id : str
            Project ID to create the dataset in.
        description : Optional[str]
            Description of the dataset to create.
        input_schema : Dict[str, Any] | None | Omit
            JSON schema describing the expected shape of scenario inputs.
            Defaults to the chat input schema when omitted.
        output_schema : Dict[str, Any] | None | Omit
            JSON schema describing the expected shape of scenario outputs.
            Defaults to the chat output schema when omitted.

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
        Dataset
            The newly created dataset.
        """
        response = self._post(
            "/v2/datasets",
            body=maybe_transform(
                {
                    "name": name,
                    "project_id": project_id,
                    "description": description,
                    "input_schema": input_schema,
                    "output_schema": output_schema,
                },
                DatasetCreateParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dataset],
        )

        result = self._unwrap(response)
        capture_event(
            make_distinct_id(self._client.api_key), "dataset_created", {"dataset_id": getattr(result, "id", None)}
        )
        return result

    def upload(
        self,
        *,
        project_id: str,
        data: FileTypes | list[dict[str, Any]] | str,
        dataset_id: Optional[str] | Omit = omit,
        name: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Upload a dataset from a file or a list of dictionaries.

        Parameters
        ----------
        project_id : str
            Project ID to import the dataset into.
        data : FileTypes | list[dict[str, Any]] | str
            Data to upload. Accepts a list of dicts, a path to a `.json` /
            `.jsonl` file, or any binary file-like supported by `FileTypes`.
            Items in the legacy `messages` / `checks` / `demo_output` shape
            are translated client-side to the new `interactions` format.
        dataset_id : str | None | Omit
            Dataset ID to merge the items into. If omitted, a new dataset is
            created.
        name : str | None | Omit
            Name of the dataset. Used when creating a new dataset.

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
        Dataset
            The uploaded dataset.
        """
        if isinstance(dataset_id, Omit) or dataset_id is None:
            if isinstance(name, Omit) or name is None:
                raise ValueError("'name' is required when 'dataset_id' is not provided")
            dataset_id = self.create(project_id=project_id, name=name).id

        data = _prepare_upload_data(data)

        body = deepcopy_minimal(
            {
                "file": data,
            }
        )

        files = extract_files(cast(Mapping[str, object], body), paths=[["file"]])

        extra_headers = {"Content-Type": "multipart/form-data", **(extra_headers or {})}

        response = self._post(
            "/v2/datasets/import",
            body=maybe_transform(body, DatasetImportParams),
            files=files,
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=maybe_transform(
                    {
                        "project_id": project_id,
                        "dataset_id": dataset_id,
                        "name": name,
                    },
                    DatasetImportParams,
                ),
            ),
            cast_to=APIResponse[Dataset],
        )

        return self._unwrap(response)

    def retrieve(
        self,
        dataset_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Retrieve a dataset by its ID.

        Parameters
        ----------
        dataset_id : str
            ID of the dataset to retrieve.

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
        Dataset
            The retrieved dataset.

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        response = self._get(
            f"/v2/datasets/{dataset_id}",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dataset],
        )

        return self._unwrap(response)

    def update(
        self,
        dataset_id: str,
        *,
        description: Optional[str] | Omit = omit,
        name: Optional[str] | Omit = omit,
        status: Optional[TaskProgressParam] | Omit = omit,
        input_schema: Optional[Dict[str, Any]] | Omit = omit,
        output_schema: Optional[Dict[str, Any]] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Update an existing dataset's metadata.

        Parameters
        ----------
        dataset_id : str
            ID of the dataset to update.
        description : Optional[str]
            Description of the dataset to update.
        name : Optional[str]
            Name of the dataset to update.
        status : Optional[TaskProgressParam]
            (Deprecated) Recent Hub versions ignore this field.
        input_schema : Dict[str, Any] | None | Omit
            Updated JSON schema describing the expected shape of scenario
            inputs.
        output_schema : Dict[str, Any] | None | Omit
            Updated JSON schema describing the expected shape of scenario
            outputs.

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
        Dataset
            The updated dataset.

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not isinstance(status, Omit):
            warnings.warn(_UPDATE_STATUS_DEPRECATION, DeprecationWarning, stacklevel=2)
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        response = self._patch(
            f"/v2/datasets/{dataset_id}",
            body=maybe_transform(
                {
                    "description": description,
                    "name": name,
                    "status": status,
                    "input_schema": input_schema,
                    "output_schema": output_schema,
                },
                DatasetUpdateParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dataset],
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
    ) -> List[Dataset]:
        """List all datasets, optionally filtered by project.

        Parameters
        ----------
        project_id : Optional[str]
            Project ID to list datasets for.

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
        List[Dataset]
            A list of datasets.
        """
        response = self._get(
            "/v2/datasets",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=maybe_transform({"project_id": project_id}, DatasetListParams),
            ),
            cast_to=APIResponse[List[Dataset]],
        )

        return self._unwrap(response)

    def delete(
        self,
        dataset_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> None:
        """Delete a dataset by its ID.

        Parameters
        ----------
        dataset_id : str
            ID of the dataset to delete.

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
        None

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        response = self._delete(
            f"/v2/datasets/{dataset_id}",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[None],
        )

        return self._unwrap(response)

    def bulk_delete(
        self,
        *,
        dataset_ids: SequenceNotStr[str],
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> None:
        """Delete multiple datasets at once.

        Parameters
        ----------
        dataset_ids : SequenceNotStr[str]
            IDs of the datasets to delete.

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
        None
        """
        response = self._delete(
            "/v2/datasets",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=maybe_transform({"dataset_ids": dataset_ids}, DatasetBulkDeleteParams),
            ),
            cast_to=APIResponse[None],
        )

        return self._unwrap(response)

    def generate_preset_based(
        self,
        *,
        project_id: str,
        agent_id: str,
        prompt_preset_id: str,
        n_examples: int | Omit = omit,
        dataset_id: Optional[str] | Omit = omit,
        dataset_name: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Generate a dataset of scenarios from a prompt preset.

        Parameters
        ----------
        project_id : str
            The ID of the project.
        agent_id : str
            The ID of the agent to use for generation.
        prompt_preset_id : str
            The ID of the prompt preset to use.
        n_examples : int
            Total number of scenarios to generate.
        dataset_id : Optional[str]
            The ID of the dataset to use (required when dataset_name is not provided).
        dataset_name : Optional[str]
            Name for the generated dataset.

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
        Dataset
            The generated dataset.

        Raises
        ------
        ValueError
            If neither `dataset_id` nor `dataset_name` is provided.
        """

        if dataset_id is omit and dataset_name is omit:
            raise ValueError("'dataset_name' is required when 'dataset_id' is not provided")

        response = self._post(
            "/v2/datasets/generate-preset-based",
            body=maybe_transform(
                {
                    "agent_id": agent_id,
                    "project_id": project_id,
                    "prompt_preset_id": prompt_preset_id,
                    "dataset_name": dataset_name,
                    "num_examples": n_examples,
                    "dataset_id": dataset_id,
                },
                DatasetGeneratePresetBasedParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dataset],
        )

        return self._unwrap(response)

    def generate_scenario_based(
        self,
        *,
        project_id: str,
        agent_id: str,
        scenario_id: str,
        n_examples: int | Omit = omit,
        dataset_id: Optional[str] | Omit = omit,
        dataset_name: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Deprecated alias of `generate_preset_based`.

        Parameters
        ----------
        project_id : str
            The ID of the project.
        agent_id : str
            The ID of the agent to use for generation.
        scenario_id : str
            The ID of the prompt preset to use.
        n_examples : int
            Total number of examples to generate.
        dataset_id : Optional[str]
            The ID of the dataset to use (required when dataset_name is not provided).
        dataset_name : Optional[str]
            Name for the generated dataset.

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
        Dataset
            The generated dataset.

        Raises
        ------
        ValueError
            If neither `dataset_id` nor `dataset_name` is provided.
        """

        warnings.warn(_GENERATE_SCENARIO_BASED_DEPRECATION, DeprecationWarning, stacklevel=2)
        return self.generate_preset_based(
            project_id=project_id,
            agent_id=agent_id,
            prompt_preset_id=scenario_id,
            n_examples=n_examples,
            dataset_id=dataset_id,
            dataset_name=dataset_name,
            extra_headers=extra_headers,
            extra_query=extra_query,
            extra_body=extra_body,
            timeout=timeout,
        )

    def generate_document_based(
        self,
        *,
        agent_id: str,
        knowledge_base_id: str,
        project_id: str,
        dataset_name: str | Omit = omit,
        description: Optional[str] | Omit = omit,
        n_examples: int | Omit = omit,
        topic_ids: SequenceNotStr[str] | Omit = omit,
        target_path: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Generate a dataset of scenarios from knowledge base documents.

        Parameters
        ----------
        agent_id : str
            The ID of the agent to use for generation.
        knowledge_base_id : str
            The ID of the knowledge base to use for generation.
        project_id : str
            The ID of the project to use for generation.
        dataset_name : str
            Name for the generated dataset.
        description : Optional[str]
            Description of the generated dataset.
        n_examples : int
            Total number of examples to generate.
        topic_ids : SequenceNotStr[str]
            IDs of the topics to use for generation.
        target_path : str | None | Omit
            Optional JSON path of the output field to use as generation
            target.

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
        Dataset
            The generated dataset.
        """
        response = self._post(
            "/v2/datasets/generate-document-based",
            body=maybe_transform(
                {
                    "agent_id": agent_id,
                    "knowledge_base_id": knowledge_base_id,
                    "project_id": project_id,
                    "dataset_name": dataset_name,
                    "description": description,
                    "n_examples": n_examples,
                    "topic_ids": topic_ids,
                    "target_path": target_path,
                },
                DatasetGenerateDocumentBasedParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dataset],
        )

        return self._unwrap(response)

    def estimate_document_based(
        self,
        *,
        n_examples: int,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> CreditEstimate:
        """Estimate the credit cost of a document-based dataset generation.

        Parameters
        ----------
        n_examples : int
            Total number of examples to generate.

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
            Estimated credit cost of the generation.
        """
        response = self._post(
            "/v2/datasets/generate-document-based/estimate",
            body=maybe_transform(
                {
                    "n_examples": n_examples,
                },
                DatasetEstimateDocumentBasedParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[CreditEstimate],
        )

        return self._unwrap(response)

    def estimate_preset_based(
        self,
        *,
        num_examples: int,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> CreditEstimate:
        """Estimate the credit cost of a preset-based dataset generation.

        Parameters
        ----------
        num_examples : int
            Number of scenarios to generate.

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
            Estimated credit cost of the generation.
        """
        response = self._post(
            "/v2/datasets/generate-preset-based/estimate",
            body=maybe_transform(
                {
                    "num_examples": num_examples,
                },
                DatasetEstimatePresetBasedParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[CreditEstimate],
        )

        return self._unwrap(response)

    def list_tags(
        self,
        dataset_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[str]:
        """List all tags associated with a dataset.

        Parameters
        ----------
        dataset_id : str
            The ID of the dataset to list tags for.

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
        List[str]
            A list of tag strings.

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        response = self._get(
            f"/v2/datasets/{dataset_id}/tags",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[List[str]],
        )

        return self._unwrap(response)

    def bulk_create_scenarios(
        self,
        dataset_id: str,
        *,
        scenarios: Iterable[BulkScenarioInput],
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> BulkCreateDatasetScenarios:
        """Create up to 100 scenarios in a dataset in one request.

        Parameters
        ----------
        dataset_id : str
            ID of the dataset to add scenarios to.
        scenarios : Iterable[BulkScenarioInput]
            Scenarios to create. The API accepts 1 to 100 scenarios per call.
            Each item may include ``tags``, ``interactions``, and ``status``.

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
        BulkCreateDatasetScenarios
            The dataset id, how many scenarios were created, and their ids.

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        response = self._post(
            f"/v2/datasets/{dataset_id}/scenarios/bulk",
            body=maybe_transform(
                {"scenarios": _normalize_bulk_scenarios(scenarios)},
                BulkCreateDatasetScenariosParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[BulkCreateDatasetScenarios],
        )

        return self._unwrap(response)

    def list_scenarios(
        self,
        dataset_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[Scenario]:
        """List all scenarios belonging to a dataset.

        Fetches every page via :meth:`search_scenarios` (same as an unfiltered search).

        Parameters
        ----------
        dataset_id : str
            The ID of the dataset to list scenarios for.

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
        List[Scenario]
            A list of scenarios.

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        page_limit = 100
        all_items: List[Scenario] = []
        offset = 0
        while True:
            page, meta = self.search_scenarios(
                dataset_id,
                limit=page_limit,
                offset=offset,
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
    def search_scenarios(
        self,
        dataset_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ScenarioOrderByParam]] | Omit = omit,
        filters: Optional[ScenarioFiltersParam] | Omit = omit,
        limit: int | Omit = omit,
        offset: int | Omit = omit,
        summary: bool | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: Literal[False] = False,
    ) -> List[ScenarioSearch]: ...

    @overload
    def search_scenarios(
        self,
        dataset_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ScenarioOrderByParam]] | Omit = omit,
        filters: Optional[ScenarioFiltersParam] | Omit = omit,
        limit: int | Omit = omit,
        offset: int | Omit = omit,
        summary: bool | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: Literal[True] = True,
    ) -> Tuple[List[ScenarioSearch], APIPaginatedMetadata]: ...

    def search_scenarios(
        self,
        dataset_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ScenarioOrderByParam]] | Omit = omit,
        filters: Optional[ScenarioFiltersParam] | Omit = omit,
        limit: int | Omit = omit,
        offset: int | Omit = omit,
        summary: bool | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: bool = False,
    ) -> List[ScenarioSearch] | Tuple[List[ScenarioSearch], APIPaginatedMetadata]:
        """Search scenarios in a dataset using filters, sorting, and pagination.

        Parameters
        ----------
        dataset_id : str
            The ID of the dataset to search scenarios in.
        query : Optional[str]
            Search query for scenarios.
        order_by : Optional[List[ScenarioOrderByParam]]
            Order by criteria for scenarios.
        filters : Optional[ScenarioFiltersParam]
            Search filters to apply.
        limit : int
            Maximum number of results to return.
        offset : int
            Number of results to skip.
        summary : bool | Omit
            When true, return a compact projection of each scenario. The matched
            interaction position is included either way.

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
        List[ScenarioSearch] | Tuple[List[ScenarioSearch], APIPaginatedMetadata]
            A list of matching scenarios, optionally with pagination metadata.

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        response = self._post(
            f"/v2/datasets/{dataset_id}/scenarios/search",
            body=maybe_transform(
                {
                    "filters": filters,
                    "order_by": order_by,
                    "search": query,
                },
                DatasetSearchScenariosParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=maybe_transform(
                    {"limit": limit, "offset": offset, "summary": summary},
                    DatasetSearchScenariosParams,
                ),
            ),
            cast_to=APIPaginatedResponse[ScenarioSearch, None],
        )

        return self._unwrap_paginated(response, include_metadata)

    def list_test_cases(
        self,
        dataset_id: str,
        *,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[Scenario]:
        """Deprecated alias of `list_scenarios`."""
        warnings.warn(_LIST_TEST_CASES_DEPRECATION, DeprecationWarning, stacklevel=2)
        return self.list_scenarios(
            dataset_id,
            extra_headers=extra_headers,
            extra_query=extra_query,
            extra_body=extra_body,
            timeout=timeout,
        )

    def search_test_cases(
        self,
        dataset_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ScenarioOrderByParam]] | Omit = omit,
        filters: Optional[ScenarioFiltersParam] | Omit = omit,
        limit: int | Omit = omit,
        offset: int | Omit = omit,
        summary: bool | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: bool = False,
    ) -> List[ScenarioSearch] | Tuple[List[ScenarioSearch], APIPaginatedMetadata]:
        """Deprecated alias of `search_scenarios`."""
        warnings.warn(_SEARCH_TEST_CASES_DEPRECATION, DeprecationWarning, stacklevel=2)
        if include_metadata:
            return self.search_scenarios(
                dataset_id,
                query=query,
                order_by=order_by,
                filters=filters,
                limit=limit,
                offset=offset,
                summary=summary,
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                include_metadata=True,
            )
        return self.search_scenarios(
            dataset_id,
            query=query,
            order_by=order_by,
            filters=filters,
            limit=limit,
            offset=offset,
            summary=summary,
            extra_headers=extra_headers,
            extra_query=extra_query,
            extra_body=extra_body,
            timeout=timeout,
        )


class AsyncDatasetsResource(AsyncAPIResource):
    @cached_property
    def with_raw_response(self) -> AsyncDatasetsResourceWithRawResponse:
        """
        This property can be used as a prefix for any HTTP method call to return
        the raw response object instead of the parsed content.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#accessing-raw-response-data-eg-headers
        """
        return AsyncDatasetsResourceWithRawResponse(self)

    @cached_property
    def with_streaming_response(self) -> AsyncDatasetsResourceWithStreamingResponse:
        """
        An alternative to `.with_raw_response` that doesn't eagerly read the response body.

        For more information, see https://www.github.com/Giskard-AI/giskard-hub-python#with_streaming_response
        """
        return AsyncDatasetsResourceWithStreamingResponse(self)

    async def create(
        self,
        *,
        name: str,
        project_id: str,
        description: Optional[str] | Omit = omit,
        input_schema: Optional[Dict[str, Any]] | Omit = omit,
        output_schema: Optional[Dict[str, Any]] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Create a new empty dataset in the specified project.

        Parameters
        ----------
        name : str
            Name of the dataset to create.
        project_id : str
            Project ID to create the dataset in.
        description : Optional[str]
            Description of the dataset to create.
        input_schema : Dict[str, Any] | None | Omit
            JSON schema describing the expected shape of scenario inputs.
            Defaults to the chat input schema when omitted.
        output_schema : Dict[str, Any] | None | Omit
            JSON schema describing the expected shape of scenario outputs.
            Defaults to the chat output schema when omitted.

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
        Dataset
            The newly created dataset.
        """
        response = await self._post(
            "/v2/datasets",
            body=await async_maybe_transform(
                {
                    "name": name,
                    "project_id": project_id,
                    "description": description,
                    "input_schema": input_schema,
                    "output_schema": output_schema,
                },
                DatasetCreateParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dataset],
        )

        result = self._unwrap(response)
        capture_event(
            make_distinct_id(self._client.api_key), "dataset_created", {"dataset_id": getattr(result, "id", None)}
        )
        return result

    async def upload(
        self,
        *,
        project_id: str,
        data: FileTypes | list[dict[str, Any]] | str,
        dataset_id: Optional[str] | Omit = omit,
        name: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Upload a dataset from a file or a list of dictionaries.

        Parameters
        ----------
        project_id : str
            Project ID to import the dataset into.
        data : FileTypes | list[dict[str, Any]] | str
            Data to upload. Accepts a list of dicts, a path to a `.json` /
            `.jsonl` file, or any binary file-like supported by `FileTypes`.
            Items in the legacy `messages` / `checks` / `demo_output` shape
            are translated client-side to the new `interactions` format.
        dataset_id : str | None | Omit
            Dataset ID to merge the items into. If omitted, a new dataset is
            created.
        name : str | None | Omit
            Name of the dataset. Used when creating a new dataset.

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
        Dataset
            The uploaded dataset.
        """
        if isinstance(dataset_id, Omit) or dataset_id is None:
            if isinstance(name, Omit) or name is None:
                raise ValueError("'name' is required when 'dataset_id' is not provided")
            dataset_id = (await self.create(project_id=project_id, name=name)).id

        data = _prepare_upload_data(data)

        body = deepcopy_minimal(
            {
                "file": data,
            }
        )
        files = extract_files(cast(Mapping[str, object], body), paths=[["file"]])
        extra_headers = {"Content-Type": "multipart/form-data", **(extra_headers or {})}
        response = await self._post(
            "/v2/datasets/import",
            body=await async_maybe_transform(body, DatasetImportParams),
            files=files,
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=await async_maybe_transform(
                    {
                        "project_id": project_id,
                        "dataset_id": dataset_id,
                        "name": name,
                    },
                    DatasetImportParams,
                ),
            ),
            cast_to=APIResponse[Dataset],
        )

        return self._unwrap(response)

    async def retrieve(
        self,
        dataset_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Retrieve a dataset by its ID.

        Parameters
        ----------
        dataset_id : str
            ID of the dataset to retrieve.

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
        Dataset
            The retrieved dataset.

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        response = await self._get(
            f"/v2/datasets/{dataset_id}",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dataset],
        )

        return self._unwrap(response)

    async def update(
        self,
        dataset_id: str,
        *,
        description: Optional[str] | Omit = omit,
        name: Optional[str] | Omit = omit,
        status: Optional[TaskProgressParam] | Omit = omit,
        input_schema: Optional[Dict[str, Any]] | Omit = omit,
        output_schema: Optional[Dict[str, Any]] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Update an existing dataset's metadata.

        Parameters
        ----------
        dataset_id : str
            ID of the dataset to update.
        description : Optional[str]
            Description of the dataset to update.
        name : Optional[str]
            Name of the dataset to update.
        status : Optional[TaskProgressParam]
            (Deprecated) Recent Hub versions ignore this field.
        input_schema : Dict[str, Any] | None | Omit
            Updated JSON schema describing the expected shape of scenario
            inputs.
        output_schema : Dict[str, Any] | None | Omit
            Updated JSON schema describing the expected shape of scenario
            outputs.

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
        Dataset
            The updated dataset.

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not isinstance(status, Omit):
            warnings.warn(_UPDATE_STATUS_DEPRECATION, DeprecationWarning, stacklevel=2)
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        response = await self._patch(
            f"/v2/datasets/{dataset_id}",
            body=await async_maybe_transform(
                {
                    "description": description,
                    "name": name,
                    "status": status,
                    "input_schema": input_schema,
                    "output_schema": output_schema,
                },
                DatasetUpdateParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dataset],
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
    ) -> List[Dataset]:
        """List all datasets, optionally filtered by project.

        Parameters
        ----------
        project_id : Optional[str]
            Project ID to list datasets for.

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
        List[Dataset]
            A list of datasets.
        """
        response = await self._get(
            "/v2/datasets",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=await async_maybe_transform({"project_id": project_id}, DatasetListParams),
            ),
            cast_to=APIResponse[List[Dataset]],
        )

        return self._unwrap(response)

    async def delete(
        self,
        dataset_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> None:
        """Delete a dataset by its ID.

        Parameters
        ----------
        dataset_id : str
            ID of the dataset to delete.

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
        None

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        response = await self._delete(
            f"/v2/datasets/{dataset_id}",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[None],
        )

        return self._unwrap(response)

    async def bulk_delete(
        self,
        *,
        dataset_ids: SequenceNotStr[str],
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> None:
        """Delete multiple datasets at once.

        Parameters
        ----------
        dataset_ids : SequenceNotStr[str]
            IDs of the datasets to delete.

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
        None
        """
        response = await self._delete(
            "/v2/datasets",
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=await async_maybe_transform({"dataset_ids": dataset_ids}, DatasetBulkDeleteParams),
            ),
            cast_to=APIResponse[None],
        )

        return self._unwrap(response)

    async def generate_preset_based(
        self,
        *,
        project_id: str,
        agent_id: str,
        prompt_preset_id: str,
        n_examples: int | Omit = omit,
        dataset_id: Optional[str] | Omit = omit,
        dataset_name: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Generate a dataset of scenarios from a prompt preset.

        Parameters
        ----------
        project_id : str
            The ID of the project.
        agent_id : str
            The ID of the agent to use for generation.
        prompt_preset_id : str
            The ID of the prompt preset to use.
        n_examples : int
            Total number of scenarios to generate.
        dataset_id : Optional[str]
            The ID of the dataset to use (required when dataset_name is not provided).
        dataset_name : Optional[str]
            Name for the generated dataset.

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
        Dataset
            The generated dataset.

        Raises
        ------
        ValueError
            If neither `dataset_id` nor `dataset_name` is provided.
        """

        if dataset_id is omit and dataset_name is omit:
            raise ValueError("'dataset_name' is required when 'dataset_id' is not provided")

        response = await self._post(
            "/v2/datasets/generate-preset-based",
            body=await async_maybe_transform(
                {
                    "agent_id": agent_id,
                    "project_id": project_id,
                    "prompt_preset_id": prompt_preset_id,
                    "dataset_name": dataset_name,
                    "num_examples": n_examples,
                    "dataset_id": dataset_id,
                },
                DatasetGeneratePresetBasedParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dataset],
        )

        return self._unwrap(response)

    async def generate_scenario_based(
        self,
        *,
        project_id: str,
        agent_id: str,
        scenario_id: str,
        n_examples: int | Omit = omit,
        dataset_id: Optional[str] | Omit = omit,
        dataset_name: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Deprecated alias of `generate_preset_based`.

        Parameters
        ----------
        project_id : str
            The ID of the project.
        agent_id : str
            The ID of the agent to use for generation.
        scenario_id : str
            The ID of the prompt preset to use.
        n_examples : int
            Total number of examples to generate.
        dataset_id : Optional[str]
            The ID of the dataset to use (required when dataset_name is not provided).
        dataset_name : Optional[str]
            Name for the generated dataset.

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
        Dataset
            The generated dataset.

        Raises
        ------
        ValueError
            If neither `dataset_id` nor `dataset_name` is provided.
        """

        warnings.warn(_GENERATE_SCENARIO_BASED_DEPRECATION, DeprecationWarning, stacklevel=2)
        return await self.generate_preset_based(
            project_id=project_id,
            agent_id=agent_id,
            prompt_preset_id=scenario_id,
            n_examples=n_examples,
            dataset_id=dataset_id,
            dataset_name=dataset_name,
            extra_headers=extra_headers,
            extra_query=extra_query,
            extra_body=extra_body,
            timeout=timeout,
        )

    async def generate_document_based(
        self,
        *,
        agent_id: str,
        knowledge_base_id: str,
        project_id: str,
        dataset_name: str | Omit = omit,
        description: Optional[str] | Omit = omit,
        n_examples: int | Omit = omit,
        topic_ids: SequenceNotStr[str] | Omit = omit,
        target_path: Optional[str] | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> Dataset:
        """Generate a dataset of scenarios from knowledge base documents.

        Parameters
        ----------
        agent_id : str
            The ID of the agent to use for generation.
        knowledge_base_id : str
            The ID of the knowledge base to use for generation.
        project_id : str
            The ID of the project to use for generation.
        dataset_name : str
            Name for the generated dataset.
        description : Optional[str]
            Description of the generated dataset.
        n_examples : int
            Total number of examples to generate.
        topic_ids : SequenceNotStr[str]
            IDs of the topics to use for generation.
        target_path : str | None | Omit
            Optional JSON path of the output field to use as generation
            target.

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
        Dataset
            The generated dataset.
        """
        response = await self._post(
            "/v2/datasets/generate-document-based",
            body=await async_maybe_transform(
                {
                    "agent_id": agent_id,
                    "knowledge_base_id": knowledge_base_id,
                    "project_id": project_id,
                    "dataset_name": dataset_name,
                    "description": description,
                    "n_examples": n_examples,
                    "topic_ids": topic_ids,
                    "target_path": target_path,
                },
                DatasetGenerateDocumentBasedParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[Dataset],
        )

        return self._unwrap(response)

    async def estimate_document_based(
        self,
        *,
        n_examples: int,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> CreditEstimate:
        """Estimate the credit cost of a document-based dataset generation.

        Parameters
        ----------
        n_examples : int
            Total number of examples to generate.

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
            Estimated credit cost of the generation.
        """
        response = await self._post(
            "/v2/datasets/generate-document-based/estimate",
            body=await async_maybe_transform(
                {
                    "n_examples": n_examples,
                },
                DatasetEstimateDocumentBasedParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[CreditEstimate],
        )

        return self._unwrap(response)

    async def estimate_preset_based(
        self,
        *,
        num_examples: int,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> CreditEstimate:
        """Estimate the credit cost of a preset-based dataset generation.

        Parameters
        ----------
        num_examples : int
            Number of scenarios to generate.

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
            Estimated credit cost of the generation.
        """
        response = await self._post(
            "/v2/datasets/generate-preset-based/estimate",
            body=await async_maybe_transform(
                {
                    "num_examples": num_examples,
                },
                DatasetEstimatePresetBasedParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[CreditEstimate],
        )

        return self._unwrap(response)

    async def list_tags(
        self,
        dataset_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[str]:
        """List all tags associated with a dataset.

        Parameters
        ----------
        dataset_id : str
            The ID of the dataset to list tags for.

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
        List[str]
            A list of tag strings.

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        response = await self._get(
            f"/v2/datasets/{dataset_id}/tags",
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[List[str]],
        )

        return self._unwrap(response)

    async def bulk_create_scenarios(
        self,
        dataset_id: str,
        *,
        scenarios: Iterable[BulkScenarioInput],
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> BulkCreateDatasetScenarios:
        """Create up to 100 scenarios in a dataset in one request.

        Parameters
        ----------
        dataset_id : str
            ID of the dataset to add scenarios to.
        scenarios : Iterable[BulkScenarioInput]
            Scenarios to create. The API accepts 1 to 100 scenarios per call.
            Each item may include ``tags``, ``interactions``, and ``status``.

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
        BulkCreateDatasetScenarios
            The dataset id, how many scenarios were created, and their ids.

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        response = await self._post(
            f"/v2/datasets/{dataset_id}/scenarios/bulk",
            body=await async_maybe_transform(
                {"scenarios": _normalize_bulk_scenarios(scenarios)},
                BulkCreateDatasetScenariosParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers, extra_query=extra_query, extra_body=extra_body, timeout=timeout
            ),
            cast_to=APIResponse[BulkCreateDatasetScenarios],
        )

        return self._unwrap(response)

    async def list_scenarios(
        self,
        dataset_id: str,
        *,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[Scenario]:
        """List all scenarios belonging to a dataset.

        Fetches every page via :meth:`search_scenarios` (same as an unfiltered search).

        Parameters
        ----------
        dataset_id : str
            The ID of the dataset to list scenarios for.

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
        List[Scenario]
            A list of scenarios.

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        page_limit = 100
        all_items: List[Scenario] = []
        offset = 0
        while True:
            page, meta = await self.search_scenarios(
                dataset_id,
                limit=page_limit,
                offset=offset,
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
    async def search_scenarios(
        self,
        dataset_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ScenarioOrderByParam]] | Omit = omit,
        filters: Optional[ScenarioFiltersParam] | Omit = omit,
        limit: int | Omit = omit,
        offset: int | Omit = omit,
        summary: bool | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: Literal[False] = False,
    ) -> List[ScenarioSearch]: ...

    @overload
    async def search_scenarios(
        self,
        dataset_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ScenarioOrderByParam]] | Omit = omit,
        filters: Optional[ScenarioFiltersParam] | Omit = omit,
        limit: int | Omit = omit,
        offset: int | Omit = omit,
        summary: bool | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: Literal[True] = True,
    ) -> Tuple[List[ScenarioSearch], APIPaginatedMetadata]: ...

    async def search_scenarios(
        self,
        dataset_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ScenarioOrderByParam]] | Omit = omit,
        filters: Optional[ScenarioFiltersParam] | Omit = omit,
        limit: int | Omit = omit,
        offset: int | Omit = omit,
        summary: bool | Omit = omit,
        # Use the following arguments if you need to pass additional parameters to the API that aren't available via kwargs.
        # The extra values given here take precedence over values defined on the client or passed to this method.
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: bool = False,
    ) -> List[ScenarioSearch] | Tuple[List[ScenarioSearch], APIPaginatedMetadata]:
        """Search scenarios in a dataset using filters, sorting, and pagination.

        Parameters
        ----------
        dataset_id : str
            The ID of the dataset to search scenarios in.
        query : Optional[str]
            Search query for scenarios.
        order_by : Optional[List[ScenarioOrderByParam]]
            Order by criteria for scenarios.
        filters : Optional[ScenarioFiltersParam]
            Search filters to apply.
        limit : int
            Maximum number of results to return.
        offset : int
            Number of results to skip.
        summary : bool | Omit
            When true, return a compact projection of each scenario. The matched
            interaction position is included either way.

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
        List[ScenarioSearch] | Tuple[List[ScenarioSearch], APIPaginatedMetadata]
            A list of matching scenarios, optionally with pagination metadata.

        Raises
        ------
        ValueError
            If `dataset_id` is empty.
        """
        if not dataset_id:
            raise ValueError(f"Expected a non-empty value for `dataset_id` but received {dataset_id!r}")
        response = await self._post(
            f"/v2/datasets/{dataset_id}/scenarios/search",
            body=await async_maybe_transform(
                {
                    "filters": filters,
                    "order_by": order_by,
                    "search": query,
                },
                DatasetSearchScenariosParams,
            ),
            options=make_request_options(
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                query=await async_maybe_transform(
                    {"limit": limit, "offset": offset, "summary": summary},
                    DatasetSearchScenariosParams,
                ),
            ),
            cast_to=APIPaginatedResponse[ScenarioSearch, None],
        )

        return self._unwrap_paginated(response, include_metadata)

    async def list_test_cases(
        self,
        dataset_id: str,
        *,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
    ) -> List[Scenario]:
        """Deprecated alias of `list_scenarios`."""
        warnings.warn(_LIST_TEST_CASES_DEPRECATION, DeprecationWarning, stacklevel=2)
        return await self.list_scenarios(
            dataset_id,
            extra_headers=extra_headers,
            extra_query=extra_query,
            extra_body=extra_body,
            timeout=timeout,
        )

    async def search_test_cases(
        self,
        dataset_id: str,
        *,
        query: Optional[str] | Omit = omit,
        order_by: Optional[List[ScenarioOrderByParam]] | Omit = omit,
        filters: Optional[ScenarioFiltersParam] | Omit = omit,
        limit: int | Omit = omit,
        offset: int | Omit = omit,
        summary: bool | Omit = omit,
        extra_headers: Headers | None = None,
        extra_query: Query | None = None,
        extra_body: Body | None = None,
        timeout: float | httpx.Timeout | None | NotGiven = not_given,
        include_metadata: bool = False,
    ) -> List[ScenarioSearch] | Tuple[List[ScenarioSearch], APIPaginatedMetadata]:
        """Deprecated alias of `search_scenarios`."""
        warnings.warn(_SEARCH_TEST_CASES_DEPRECATION, DeprecationWarning, stacklevel=2)
        if include_metadata:
            return await self.search_scenarios(
                dataset_id,
                query=query,
                order_by=order_by,
                filters=filters,
                limit=limit,
                offset=offset,
                summary=summary,
                extra_headers=extra_headers,
                extra_query=extra_query,
                extra_body=extra_body,
                timeout=timeout,
                include_metadata=True,
            )
        return await self.search_scenarios(
            dataset_id,
            query=query,
            order_by=order_by,
            filters=filters,
            limit=limit,
            offset=offset,
            summary=summary,
            extra_headers=extra_headers,
            extra_query=extra_query,
            extra_body=extra_body,
            timeout=timeout,
        )


class DatasetsResourceWithRawResponse:
    def __init__(self, datasets: DatasetsResource) -> None:
        self._datasets = datasets

        self.create = to_raw_response_wrapper(
            datasets.create,
        )
        self.upload = to_raw_response_wrapper(
            datasets.upload,
        )
        self.retrieve = to_raw_response_wrapper(
            datasets.retrieve,
        )
        self.update = to_raw_response_wrapper(
            datasets.update,
        )
        self.list = to_raw_response_wrapper(
            datasets.list,
        )
        self.delete = to_raw_response_wrapper(
            datasets.delete,
        )
        self.bulk_delete = to_raw_response_wrapper(
            datasets.bulk_delete,
        )
        self.generate_preset_based = to_raw_response_wrapper(
            datasets.generate_preset_based,
        )
        self.generate_scenario_based = to_raw_response_wrapper(
            datasets.generate_scenario_based,
        )
        self.generate_document_based = to_raw_response_wrapper(
            datasets.generate_document_based,
        )
        self.estimate_document_based = to_raw_response_wrapper(
            datasets.estimate_document_based,
        )
        self.estimate_preset_based = to_raw_response_wrapper(
            datasets.estimate_preset_based,
        )
        self.list_tags = to_raw_response_wrapper(
            datasets.list_tags,
        )
        self.bulk_create_scenarios = to_raw_response_wrapper(
            datasets.bulk_create_scenarios,
        )
        self.list_scenarios = to_raw_response_wrapper(
            datasets.list_scenarios,
        )
        self.list_test_cases = to_raw_response_wrapper(
            datasets.list_test_cases,
        )
        self.search_scenarios = to_raw_response_wrapper(
            datasets.search_scenarios,
        )
        self.search_test_cases = to_raw_response_wrapper(
            datasets.search_test_cases,
        )


class AsyncDatasetsResourceWithRawResponse:
    def __init__(self, datasets: AsyncDatasetsResource) -> None:
        self._datasets = datasets

        self.create = async_to_raw_response_wrapper(
            datasets.create,
        )
        self.upload = async_to_raw_response_wrapper(
            datasets.upload,
        )
        self.retrieve = async_to_raw_response_wrapper(
            datasets.retrieve,
        )
        self.update = async_to_raw_response_wrapper(
            datasets.update,
        )
        self.list = async_to_raw_response_wrapper(
            datasets.list,
        )
        self.delete = async_to_raw_response_wrapper(
            datasets.delete,
        )
        self.bulk_delete = async_to_raw_response_wrapper(
            datasets.bulk_delete,
        )
        self.generate_preset_based = async_to_raw_response_wrapper(
            datasets.generate_preset_based,
        )
        self.generate_scenario_based = async_to_raw_response_wrapper(
            datasets.generate_scenario_based,
        )
        self.generate_document_based = async_to_raw_response_wrapper(
            datasets.generate_document_based,
        )
        self.estimate_document_based = async_to_raw_response_wrapper(
            datasets.estimate_document_based,
        )
        self.estimate_preset_based = async_to_raw_response_wrapper(
            datasets.estimate_preset_based,
        )
        self.list_tags = async_to_raw_response_wrapper(
            datasets.list_tags,
        )
        self.bulk_create_scenarios = async_to_raw_response_wrapper(
            datasets.bulk_create_scenarios,
        )
        self.list_scenarios = async_to_raw_response_wrapper(
            datasets.list_scenarios,
        )
        self.list_test_cases = async_to_raw_response_wrapper(
            datasets.list_test_cases,
        )
        self.search_scenarios = async_to_raw_response_wrapper(
            datasets.search_scenarios,
        )
        self.search_test_cases = async_to_raw_response_wrapper(
            datasets.search_test_cases,
        )


class DatasetsResourceWithStreamingResponse:
    def __init__(self, datasets: DatasetsResource) -> None:
        self._datasets = datasets

        self.create = to_streamed_response_wrapper(
            datasets.create,
        )
        self.upload = to_streamed_response_wrapper(
            datasets.upload,
        )
        self.retrieve = to_streamed_response_wrapper(
            datasets.retrieve,
        )
        self.update = to_streamed_response_wrapper(
            datasets.update,
        )
        self.list = to_streamed_response_wrapper(
            datasets.list,
        )
        self.delete = to_streamed_response_wrapper(
            datasets.delete,
        )
        self.bulk_delete = to_streamed_response_wrapper(
            datasets.bulk_delete,
        )
        self.generate_preset_based = to_streamed_response_wrapper(
            datasets.generate_preset_based,
        )
        self.generate_scenario_based = to_streamed_response_wrapper(
            datasets.generate_scenario_based,
        )
        self.generate_document_based = to_streamed_response_wrapper(
            datasets.generate_document_based,
        )
        self.estimate_document_based = to_streamed_response_wrapper(
            datasets.estimate_document_based,
        )
        self.estimate_preset_based = to_streamed_response_wrapper(
            datasets.estimate_preset_based,
        )
        self.list_tags = to_streamed_response_wrapper(
            datasets.list_tags,
        )
        self.bulk_create_scenarios = to_streamed_response_wrapper(
            datasets.bulk_create_scenarios,
        )
        self.list_scenarios = to_streamed_response_wrapper(
            datasets.list_scenarios,
        )
        self.list_test_cases = to_streamed_response_wrapper(
            datasets.list_test_cases,
        )
        self.search_scenarios = to_streamed_response_wrapper(
            datasets.search_scenarios,
        )
        self.search_test_cases = to_streamed_response_wrapper(
            datasets.search_test_cases,
        )


class AsyncDatasetsResourceWithStreamingResponse:
    def __init__(self, datasets: AsyncDatasetsResource) -> None:
        self._datasets = datasets

        self.create = async_to_streamed_response_wrapper(
            datasets.create,
        )
        self.upload = async_to_streamed_response_wrapper(
            datasets.upload,
        )
        self.retrieve = async_to_streamed_response_wrapper(
            datasets.retrieve,
        )
        self.update = async_to_streamed_response_wrapper(
            datasets.update,
        )
        self.list = async_to_streamed_response_wrapper(
            datasets.list,
        )
        self.delete = async_to_streamed_response_wrapper(
            datasets.delete,
        )
        self.bulk_delete = async_to_streamed_response_wrapper(
            datasets.bulk_delete,
        )
        self.generate_preset_based = async_to_streamed_response_wrapper(
            datasets.generate_preset_based,
        )
        self.generate_scenario_based = async_to_streamed_response_wrapper(
            datasets.generate_scenario_based,
        )
        self.generate_document_based = async_to_streamed_response_wrapper(
            datasets.generate_document_based,
        )
        self.estimate_document_based = async_to_streamed_response_wrapper(
            datasets.estimate_document_based,
        )
        self.estimate_preset_based = async_to_streamed_response_wrapper(
            datasets.estimate_preset_based,
        )
        self.list_tags = async_to_streamed_response_wrapper(
            datasets.list_tags,
        )
        self.bulk_create_scenarios = async_to_streamed_response_wrapper(
            datasets.bulk_create_scenarios,
        )
        self.list_scenarios = async_to_streamed_response_wrapper(
            datasets.list_scenarios,
        )
        self.list_test_cases = async_to_streamed_response_wrapper(
            datasets.list_test_cases,
        )
        self.search_scenarios = async_to_streamed_response_wrapper(
            datasets.search_scenarios,
        )
        self.search_test_cases = async_to_streamed_response_wrapper(
            datasets.search_test_cases,
        )
