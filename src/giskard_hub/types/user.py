"""User types."""

from typing import List, Optional, TypedDict
from typing_extensions import Required

from .._models import BaseModel

__all__ = ["User", "UserReference", "GroupReference", "CurrentUser", "UserUpdateParams"]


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


class CurrentUser(BaseModel):
    id: str
    name: str
    first_name: str
    last_name: str
    email: str
    permissions: List[str]
    is_admin: bool
    groups: List[GroupReference]


class UserUpdateParams(TypedDict, total=False):
    first_name: Required[str]
    last_name: Required[str]
