"""User types."""

from typing import List, Literal, Optional, TypeAlias, TypedDict
from datetime import date, datetime
from typing_extensions import Required

from .._models import BaseModel

__all__ = [
    "User",
    "UserReference",
    "GroupReference",
    "HubApiKeyDuration",
    "HubApiKeyMetadata",
    "CreatedHubApiKey",
    "RotatedHubApiKey",
    "UserApiKeyCreateParams",
]


class GroupReference(BaseModel):
    id: str
    name: str


class UserReference(BaseModel):
    id: str
    name: str


class User(BaseModel):
    id: str
    email: Optional[str] = None
    name: Optional[str] = None
    groups: List[GroupReference] = []


HubApiKeyDuration: TypeAlias = Literal["never", "30d", "90d", "1y"]


class HubApiKeyMetadata(BaseModel):
    """A Hub API key as listed. Carries the key's ID but never the key itself."""

    id: str
    name: str
    created_at: datetime
    expires_at: Optional[datetime] = None
    duration: Optional[HubApiKeyDuration] = None
    last4: str
    legacy: bool
    last_used_day: Optional[date] = None
    locked_until: Optional[datetime] = None


class CreatedHubApiKey(HubApiKeyMetadata):
    """The response of a creation: the only time the full key is returned."""

    key: str


class RotatedHubApiKey(CreatedHubApiKey):
    """The response of a rotation: the new key, shown once."""

    previous_last4: str


class UserApiKeyCreateParams(TypedDict, total=False):
    name: Required[str]
    duration: Required[HubApiKeyDuration]
