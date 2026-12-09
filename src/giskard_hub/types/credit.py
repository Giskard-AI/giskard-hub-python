"""Credit estimate and usage types."""

from typing import Dict, Optional, TypeAlias, TypedDict
from datetime import date, datetime
from typing_extensions import Literal

from .._types import SequenceNotStr
from .._models import BaseModel

__all__ = [
    "CreditOperation",
    "CreditEstimate",
    "CreditUsageSummary",
    "CreditRates",
    "CreditBalancePoint",
    "CreditLedgerEntryType",
    "CreditLedgerEntry",
    "UsageRetrieveCreditsParams",
    "UsageRetrieveCreditBalanceHistoryParams",
    "UsageListCreditLedgerParams",
]

CreditOperation: TypeAlias = Literal[
    "evaluation",
    "generation",
    "scan",
    "audit",
    "audit_light",
    "audit_attestation",
    "run_check",
    "playground",
    "knowledge_base",
]


class CreditEstimate(BaseModel):
    operation: CreditOperation
    item_count: Optional[int]
    estimated_amount: float


class CreditUsageSummary(BaseModel):
    available_balance: float
    reserved_amount: float
    settled_consumption: float
    debits: float
    refunds: float
    net_movement: float
    low_balance_threshold: Optional[float] = None


class UsageRetrieveCreditsParams(TypedDict, total=False):
    project_id: Optional[str]
    user_id: Optional[str]


CreditRates: TypeAlias = Dict[str, float]


CreditLedgerEntryType: TypeAlias = Literal["seed", "top_up", "debit", "refund", "correction"]


class CreditBalancePoint(BaseModel):
    day: date
    balance: float


class CreditLedgerEntry(BaseModel):
    id: str
    entry_type: CreditLedgerEntryType
    operation: str
    amount: float
    created_at: datetime


class UsageRetrieveCreditBalanceHistoryParams(TypedDict, total=False):
    days: int


class UsageListCreditLedgerParams(TypedDict, total=False):
    entry_types: Optional[SequenceNotStr[CreditLedgerEntryType]]
    limit: int
    newest_first: bool
    offset: int
