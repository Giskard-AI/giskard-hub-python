"""Common type definitions shared across resources."""

from typing import (
    Any,
    Dict,
    List,
    Union,
    Generic,
    Literal,
    TypeVar,
    Optional,
    TypeAlias,
)
from typing_extensions import Required, TypedDict, override

from ..._models import BaseModel

__all__ = [
    "APIResponse",
    "APIPaginatedMetadata",
    "APIPaginatedResponse",
    "APIResponseWithIncluded",
    "PaginatedMetadata",
    "FilterValueParam",
    "ListFilterValueParam",
    "DateRangeFilterValueParam",
    "OrderByParam",
    "TaskState",
    "TaskProgress",
    "TaskProgressParam",
    "JsonValue",
    "Id",
    "Ids",
]

T = TypeVar("T")
TIncluded = TypeVar("TIncluded")

JsonValue: TypeAlias = Union[Dict[str, Any], List[Any], str, int, float, bool, None]


# ---------------------------------------------------------------------------
# Response wrappers
# ---------------------------------------------------------------------------


class APIResponse(BaseModel, Generic[T]):
    data: T

    @override
    def __repr__(self) -> str:
        return f"APIResponse[{type(self.data).__name__}](data={self.data!r})"


class APIResponseWithIncluded(BaseModel, Generic[T, TIncluded]):
    data: T
    included: Optional[Dict[str, Dict[str, TIncluded]]] = None


class APIPaginatedMetadata(BaseModel):
    count: int
    offset: int
    limit: int
    total: int


class APIPaginatedResponse(BaseModel, Generic[T, TIncluded]):
    data: List[T]
    included: Optional[Dict[str, Dict[str, TIncluded]]] = None
    metadata: APIPaginatedMetadata


class PaginatedMetadata(BaseModel):
    total: int
    limit: int
    offset: int


# ---------------------------------------------------------------------------
# Filter / ordering helpers
# ---------------------------------------------------------------------------


class ListFilterValueParam(TypedDict, total=False):
    selected_options: List[Any]
    is_empty: bool
    match_mode: Literal["include", "exclude"]
    match_logic: Literal["any", "all"]


class DateRangeFilterValueParam(TypedDict, total=False):
    from_: Optional[str]
    to_: Optional[str]


FilterValueParam: TypeAlias = Union[ListFilterValueParam, DateRangeFilterValueParam]


class OrderByParam(TypedDict, Generic[T], total=False):
    id: Required[T]
    desc: bool


# ---------------------------------------------------------------------------
# Task state / progress (shared across many domain modules)
# ---------------------------------------------------------------------------

TaskState: TypeAlias = Literal["skipped", "finished", "error", "running", "canceled"]


class TaskProgress(BaseModel):
    state: TaskState
    current: int
    total: int
    error: Optional[str] = None


class TaskProgressParam(TypedDict, total=False):
    state: TaskState
    current: int
    total: int
    error: Optional[str]


class Id(BaseModel):
    """Id of the entity a single mutation changed."""

    id: str


class Ids(BaseModel):
    """Ids of the entities a bulk mutation changed."""

    ids: List[str]
