"""Pydantic v2 schemas for KartCompare API."""
from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, HttpUrl


class JobStatus(str, Enum):
    PENDING    = "pending"
    PARSING    = "parsing"      # extracting items from Blinkit share link
    SEARCHING  = "searching"    # running platform searches
    DONE       = "done"
    FAILED     = "failed"


class PlatformResult(BaseModel):
    name:     str = ""
    price:    str = ""
    mrp:      str = ""
    quantity: str = ""
    in_stock: bool = True
    eta:      str = ""
    platform: str = ""
    # ok | not_found | uncertain | out_of_stock | no_price
    status:   str = "ok"
    match_confidence: float | None = None


class PlatformCoverage(BaseModel):
    priced_items: int = 0
    total_items:  int = 0
    complete:     bool = False


class ItemRow(BaseModel):
    item_name:     str
    quantity_desc: str = ""
    qty:           int = 1
    prices: dict[str, PlatformResult | None] = {}
    cheapest:  str | None = None
    savings:   float = 0.0


class CartTotals(BaseModel):
    blinkit:   float | None = None
    zepto:     float | None = None
    swiggy:    float | None = None
    bigbasket: float | None = None


class CompareResult(BaseModel):
    items:   list[ItemRow]
    totals:  CartTotals
    coverage: dict[str, PlatformCoverage] = {}
    cheapest_platform: str | None = None
    total_savings:     float = 0.0
    savings_reliable:  bool = False


class CompareRequest(BaseModel):
    share_url: str
    lat:       float
    lon:       float


class JobResponse(BaseModel):
    job_id:  str
    status:  JobStatus
    message: str = ""


class JobStatusResponse(BaseModel):
    job_id:   str
    status:   JobStatus
    progress: int = 0          # 0-100
    message:  str = ""
    result:   CompareResult | None = None
    error:    str | None = None
