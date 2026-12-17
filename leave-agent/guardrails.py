from datetime import datetime, timedelta, timezone


def is_self_request(requester_id: str, employee_id: str) -> bool:
    return requester_id == employee_id


def validate_leave_days(days: int) -> bool:
    return isinstance(days, int) and not isinstance(days, bool) and days > 0


def recent_approved_leaves(
    approved_leaves: int, timestamp: str, now: datetime
) -> int:
    if not timestamp:
        if approved_leaves != 0:
            raise ValueError("Approved leave count requires a timestamp.")
        return 0

    last_approved_at = datetime.fromisoformat(timestamp)
    if last_approved_at.tzinfo is None:
        raise ValueError("Leave timestamp must include a timezone.")

    elapsed = now - last_approved_at
    if elapsed < timedelta(0):
        raise ValueError("Leave timestamp cannot be in the future.")
    if elapsed >= timedelta(hours=24):
        return 0
    return approved_leaves


def manager_review_required(recent_leaves: int, requested_days: int) -> bool:
    return recent_leaves + requested_days > 3
