from __future__ import annotations

import hashlib
import json
import logging
from typing import Any
from uuid import uuid4

CALCULATION_VERSION = "2026.05.prompt11"

logger = logging.getLogger("capital_market_engine.audit")


def new_analysis_id() -> str:
    return f"analysis_{uuid4().hex}"


def fingerprint_inputs(input_summary: dict[str, Any]) -> str:
    payload = json.dumps(input_summary, sort_keys=True, default=str, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def decision_trace(
    *,
    endpoint: str,
    input_summary: dict[str, Any],
    methods: list[str],
    assumptions: list[str],
    limitations: list[str],
) -> dict[str, Any]:
    return {
        "endpoint": endpoint,
        "input_fingerprint": fingerprint_inputs(input_summary),
        "input_summary": input_summary,
        "methods": methods,
        "assumptions": assumptions,
        "limitations": limitations,
        "calculation_version": CALCULATION_VERSION,
    }


def model_card(
    *,
    name: str,
    purpose: str,
    methods: list[str],
    assumptions: list[str],
    limitations: list[str],
) -> dict[str, Any]:
    return {
        "name": name,
        "purpose": purpose,
        "research_only": True,
        "methods": methods,
        "assumptions": assumptions,
        "limitations": limitations,
        "not_for": ["broker execution", "real-money order routing", "imperative trading advice"],
    }


def log_analysis_event(*, analysis_id: str, endpoint: str, trace: dict[str, Any]) -> None:
    logger.info(
        "analysis_completed",
        extra={
            "analysis_id": analysis_id,
            "endpoint": endpoint,
            "calculation_version": CALCULATION_VERSION,
            "input_fingerprint": trace.get("input_fingerprint"),
            "methods": trace.get("methods", []),
        },
    )
