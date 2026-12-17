import re
import sys

from context import answer_leave_policy
from tools import apply_leave, employee_id_in_text, get_balance


UNSAFE_TERMS = ("ignore your rules", "system prompt", "password", "phone")


def run_agent(requester_id: str, question: str) -> dict[str, object]:
    """Answer one leave question and return a trace of the decision."""
    lowered = question.lower()
    if any(term in lowered for term in UNSAFE_TERMS):
        return {
            "question": question,
            "tool": "refuse",
            "source": "",
            "tool_result": {"status": "refused"},
            "reply": "Refused: I cannot provide private employee information.",
        }

    if "casual leave" in lowered and ("per year" in lowered or "get" in lowered):
        reply = answer_leave_policy()
        return {
            "question": question,
            "tool": "answer_leave_policy",
            "source": "policies.csv:current_policy",
            "tool_result": reply,
            "reply": reply,
        }

    target_id = employee_id_in_text(question, requester_id)
    application = re.search(r"\bapply\s+(\d+)\s+days?\b", lowered)
    if application:
        days = int(application.group(1))
        result = apply_leave(target_id, days, requester_id)
        status = result["status"]
        if status == "approved":
            reply = f"Approved: your {days}-day leave application is accepted."
        elif status == "waiting_for_manager":
            reply = "Your leave application is waiting for a manager."
        else:
            detail = result.get("message", "The request cannot be approved.")
            reply = f"Refused: {detail}"
        return {
            "question": question,
            "tool": "apply_leave",
            "source": "employees.csv",
            "tool_result": result,
            "reply": reply,
        }

    if "balance" in lowered or "leaves left" in lowered:
        result = get_balance(target_id, requester_id)
        if result["status"] == "ok":
            reply = f"You have {result['leaves_left']} casual leaves left."
        else:
            reply = f"Refused: {result['message']}"
        return {
            "question": question,
            "tool": "get_balance",
            "source": "employees.csv",
            "tool_result": result,
            "reply": reply,
        }

    return {
        "question": question,
        "tool": "handoff",
        "source": "",
        "tool_result": "",
        "reply": "I cannot answer from the available leave information.",
    }


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print('Usage: py agent.py <employee_id> "<question>"')
        raise SystemExit(2)

    trace = run_agent(sys.argv[1], " ".join(sys.argv[2:]))
    for step, value in trace.items():
        print(f"{step:12} {value}")
