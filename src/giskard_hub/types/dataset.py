"""Dataset domain types."""

from typing import Any, Dict, List, Literal, Iterable, Optional, TypedDict
from datetime import datetime
from typing_extensions import Required

from .check import InteractionParam
from .common import TaskState, OrderByParam, TaskProgress, FilterValueParam, TaskProgressParam
from .._types import FileTypes, SequenceNotStr
from .._models import BaseModel
from .scenario import ScenarioStatus

__all__ = [
    "Dataset",
    "DatasetReference",
    "DatasetSubset",
    "DatasetSubsetParam",
    "DatasetListParams",
    "DatasetCreateParams",
    "DatasetImportParams",
    "DatasetUpdateParams",
    "DatasetBulkDeleteParams",
    "BulkScenarioInput",
    "BulkCreateDatasetScenariosParams",
    "BulkCreateDatasetScenarios",
    "DatasetSearchScenariosParams",
    "DatasetSearchTestCasesParams",
    "ScenarioOrderByParam",
    "ScenarioFiltersParam",
    "TestCaseOrderByParam",
    "TestCaseFiltersParam",
    "DatasetGenerateAdversarialParams",
    "DatasetGenerateDocumentBasedParams",
    "DatasetGeneratePresetBasedParams",
    "DatasetEstimateDocumentBasedParams",
    "DatasetEstimatePresetBasedParams",
]


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------


class Dataset(BaseModel):
    id: str
    created_at: datetime
    description: Optional[str] = None
    name: str
    project_id: str
    status: TaskProgress
    tags: List[str]
    updated_at: datetime
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]

    @property
    def state(self) -> TaskState:
        return self.status.state


class DatasetReference(BaseModel):
    id: str
    name: str


class DatasetSubset(BaseModel):
    dataset_id: str
    dataset_name: Optional[str] = None
    tags: Optional[List[str]] = None
    target_type: Optional[Literal["dataset"]] = None
    input_schema: Optional[Dict[str, Any]] = None
    output_schema: Optional[Dict[str, Any]] = None


class DatasetSubsetParam(TypedDict, total=False):
    dataset_id: Required[str]
    dataset_name: Optional[str]
    tags: Optional[SequenceNotStr[str]]
    target_type: Literal["dataset"]
    input_schema: Optional[Dict[str, Any]]
    output_schema: Optional[Dict[str, Any]]


# ---------------------------------------------------------------------------
# Params
# ---------------------------------------------------------------------------


class DatasetListParams(TypedDict, total=False):
    project_id: Optional[str]


class DatasetCreateParams(TypedDict, total=False):
    name: Required[str]
    project_id: Required[str]
    description: Optional[str]
    input_schema: Optional[Dict[str, Any]]
    output_schema: Optional[Dict[str, Any]]


class DatasetImportParams(TypedDict, total=False):
    file: Required[FileTypes]
    project_id: Required[str]
    dataset_id: Optional[str]
    name: Optional[str]


class DatasetUpdateParams(TypedDict, total=False):
    description: Optional[str]
    name: Optional[str]
    status: Optional[TaskProgressParam]
    input_schema: Optional[Dict[str, Any]]
    output_schema: Optional[Dict[str, Any]]


class BulkScenarioInput(TypedDict, total=False):
    tags: SequenceNotStr[str]
    interactions: Iterable[InteractionParam]
    status: Optional[ScenarioStatus]


class BulkCreateDatasetScenariosParams(TypedDict, total=False):
    scenarios: Required[Iterable[BulkScenarioInput]]


class BulkCreateDatasetScenarios(BaseModel):
    dataset_id: str
    created_count: int
    scenario_ids: List[str]


class DatasetBulkDeleteParams(TypedDict, total=False):
    dataset_ids: Required[SequenceNotStr[str]]


# ---------------------------------------------------------------------------
# Search params
# ---------------------------------------------------------------------------

ScenarioSortColumn = Literal["created_at", "id", "status", "updated_at"]
ScenarioFilterColumn = Literal["metrics", "status", "tags"]
TestCaseSortColumn = ScenarioSortColumn
TestCaseFilterColumn = ScenarioFilterColumn

ScenarioOrderByParam = OrderByParam[ScenarioSortColumn]
ScenarioFiltersParam = Dict[ScenarioFilterColumn, FilterValueParam]
TestCaseOrderByParam = ScenarioOrderByParam
TestCaseFiltersParam = ScenarioFiltersParam


class DatasetSearchScenariosParams(TypedDict, total=False):
    search: Optional[str]
    order_by: Optional[List[ScenarioOrderByParam]]
    filters: Optional[ScenarioFiltersParam]
    limit: int
    offset: int
    summary: bool


DatasetSearchTestCasesParams = DatasetSearchScenariosParams


# ---------------------------------------------------------------------------
# Generation params
# ---------------------------------------------------------------------------


class Category(TypedDict, total=False):
    desc: Required[str]
    name: Required[str]
    id: Optional[str]


class DatasetGenerateAdversarialParams(TypedDict, total=False):
    agent_id: Required[str]
    project_id: Required[str]
    categories: Iterable[Category]
    dataset_name: str
    description: Optional[str]
    n_examples_per_category: int


class DatasetGenerateDocumentBasedParams(TypedDict, total=False):
    agent_id: Required[str]
    knowledge_base_id: Required[str]
    project_id: Required[str]
    dataset_name: str
    description: Optional[str]
    n_examples: int
    topic_ids: SequenceNotStr[str]
    target_path: Optional[str]


class DatasetGeneratePresetBasedParams(TypedDict, total=False):
    agent_id: Required[str]
    project_id: Required[str]
    prompt_preset_id: Required[str]
    dataset_name: Optional[str]
    n_examples: int


class DatasetEstimateDocumentBasedParams(TypedDict, total=False):
    n_examples: Required[int]


class DatasetEstimatePresetBasedParams(TypedDict, total=False):
    num_examples: Required[int]
