#!/usr/bin/env python3
"""Run a safe, dependency-free reimbursement agent demonstration."""

from __future__ import annotations

import json
import re
import uuid
from typing import Any, Callable, Literal, TypedDict


MAX_ITERATIONS = 8
MAX_EXTRACTION_RETRIES = 1


class ToolObservation(TypedDict):
    tool: str
    ok: bool
    data: dict[str, Any]
    error: str


class AgentState(TypedDict, total=False):
    request_id: str
    user_input: str
    extracted_data: dict[str, Any]
    retrieved_context: dict[str, Any]
    tool_results: list[ToolObservation]
    decision: dict[str, Any]
    evidence: list[str]
    rationale: str
    confidence: float
    retry_count: int
    iteration_count: int
    status: Literal["running", "completed", "escalated", "failed"]
    errors: list[str]


class Action(TypedDict):
    name: str
    arguments: dict[str, Any]
    rationale: str
    confidence: float


Tool = Callable[[AgentState, dict[str, Any]], ToolObservation]


def observation(tool: str, data: dict[str, Any] | None = None, error: str = "") -> ToolObservation:
    """Create a consistent tool observation."""
    return {"tool": tool, "ok": not error, "data": data or {}, "error": error}


def extract_receipt_data(state: AgentState, _: dict[str, Any]) -> ToolObservation:
    """Simulate probabilistic receipt extraction without external services."""
    amount = re.search(r"\$\s*(\d+(?:\.\d{1,2})?)", state["user_input"])
    category = next(
        (name for name in ("food", "travel", "hotel") if name in state["user_input"].lower()),
        "ambiguous",
    )
    if not amount:
        return observation("extract_receipt_data", error="No receipt amount was found.")
    return observation(
        "extract_receipt_data",
        {"amount": float(amount.group(1)), "category": category, "employee_role": "analyst"},
    )


def get_reimbursement_policy(_: AgentState, arguments: dict[str, Any]) -> ToolObservation:
    """Return a simulated, versioned policy cap for one category."""
    caps = {"food": 80.0, "travel": 500.0, "hotel": 300.0}
    category = str(arguments.get("category", ""))
    if category not in caps:
        return observation("get_reimbursement_policy", error="The category requires Finance review.")
    return observation(
        "get_reimbursement_policy",
        {"category": category, "cap": caps[category], "policy_version": "demo-2026-01"},
    )


def get_past_utilization(_: AgentState, arguments: dict[str, Any]) -> ToolObservation:
    """Return simulated prior utilization for one category."""
    category = str(arguments.get("category", ""))
    return observation("get_past_utilization", {"category": category, "used": 25.0})


def calculate_reimbursement(state: AgentState, _: dict[str, Any]) -> ToolObservation:
    """Calculate the allowed amount deterministically from validated observations."""
    try:
        requested = float(state["extracted_data"]["amount"])
        cap = float(state["retrieved_context"]["policy"]["cap"])
        used = float(state["retrieved_context"]["utilization"]["used"])
    except (KeyError, TypeError, ValueError) as exc:
        return observation("calculate_reimbursement", error=f"Invalid calculation input: {exc}")
    remaining = max(0.0, cap - used)
    approved = min(requested, remaining)
    return observation(
        "calculate_reimbursement",
        {"requested": requested, "remaining": remaining, "approved": approved},
    )


def create_reimbursement_draft(state: AgentState, _: dict[str, Any]) -> ToolObservation:
    """Create a local draft without sending email or authorizing payment."""
    approved = state["decision"]["approved_amount"]
    return observation(
        "create_reimbursement_draft",
        {"draft": f"Recommendation: reimburse ${approved:.2f}. Payment is not authorized."},
    )


def request_human_review(state: AgentState, arguments: dict[str, Any]) -> ToolObservation:
    """Simulate creation of a Finance review request."""
    reason = str(arguments.get("reason", "Human judgment is required."))
    return observation(
        "request_human_review",
        {"review_id": f"review-{state['request_id']}", "reason": reason},
    )


TOOLS: dict[str, Tool] = {
    "extract_receipt_data": extract_receipt_data,
    "get_reimbursement_policy": get_reimbursement_policy,
    "get_past_utilization": get_past_utilization,
    "calculate_reimbursement": calculate_reimbursement,
    "create_reimbursement_draft": create_reimbursement_draft,
    "request_human_review": request_human_review,
}


def simulated_llm_controller(state: AgentState) -> Action:
    """Select the next bounded action through a replaceable LLM-shaped interface."""
    if "extracted_data" not in state:
        return {"name": "extract_receipt_data", "arguments": {}, "rationale": "Extract receipt fields.", "confidence": 0.85}
    if state["extracted_data"].get("category") == "ambiguous":
        return {"name": "request_human_review", "arguments": {"reason": "Expense category is ambiguous."}, "rationale": "Policy lookup is unsafe without a category.", "confidence": 0.98}
    context = state.get("retrieved_context", {})
    category = state["extracted_data"]["category"]
    if "policy" not in context:
        return {"name": "get_reimbursement_policy", "arguments": {"category": category}, "rationale": "Retrieve the applicable cap.", "confidence": 0.95}
    if "utilization" not in context:
        return {"name": "get_past_utilization", "arguments": {"category": category}, "rationale": "Retrieve prior utilization.", "confidence": 0.95}
    if "decision" not in state:
        return {"name": "calculate_reimbursement", "arguments": {}, "rationale": "Use deterministic financial calculation.", "confidence": 1.0}
    return {"name": "create_reimbursement_draft", "arguments": {}, "rationale": "Create a non-sending draft.", "confidence": 0.9}


def apply_observation(state: AgentState, result: ToolObservation) -> None:
    """Validate and apply one tool observation to state."""
    state["tool_results"].append(result)
    if not result["ok"]:
        state["errors"].append(result["error"])
        if result["tool"] == "extract_receipt_data" and state["retry_count"] < MAX_EXTRACTION_RETRIES:
            state["retry_count"] += 1
            return
        state["status"] = "escalated"
        return
    if result["tool"] == "extract_receipt_data":
        state["extracted_data"] = result["data"]
    elif result["tool"] == "get_reimbursement_policy":
        state["retrieved_context"]["policy"] = result["data"]
    elif result["tool"] == "get_past_utilization":
        state["retrieved_context"]["utilization"] = result["data"]
    elif result["tool"] == "calculate_reimbursement":
        state["decision"] = {"approved_amount": result["data"]["approved"], "payment_authorized": False}
        state["evidence"].extend(["Validated receipt", "Policy demo-2026-01", "Past utilization"])
        state["rationale"] = "The approved amount is bounded by the policy cap and prior utilization."
        state["confidence"] = 1.0
    elif result["tool"] == "create_reimbursement_draft":
        state["status"] = "completed"
    elif result["tool"] == "request_human_review":
        state["status"] = "escalated"


def run_agent(user_input: str) -> AgentState:
    """Run one bounded educational reimbursement request."""
    state: AgentState = {
        "request_id": uuid.uuid4().hex[:8],
        "user_input": user_input,
        "retrieved_context": {},
        "tool_results": [],
        "evidence": [],
        "retry_count": 0,
        "iteration_count": 0,
        "status": "running",
        "errors": [],
    }
    while state["status"] == "running" and state["iteration_count"] < MAX_ITERATIONS:
        state["iteration_count"] += 1
        action = simulated_llm_controller(state)
        tool = TOOLS.get(action["name"])
        if tool is None:
            state["errors"].append(f"Controller selected an unauthorized tool: {action['name']}")
            state["status"] = "escalated"
            break
        apply_observation(state, tool(state, action["arguments"]))
    if state["status"] == "running":
        state["errors"].append("Maximum iterations reached.")
        state["status"] = "escalated"
    return state


if __name__ == "__main__":
    demo = run_agent("Food receipt for $72.40 from a client meeting.")
    print(json.dumps(demo, indent=2))
    print("\nThis deterministic controller simulates an LLM boundary; it is not an LLM agent by itself.")
