import csv
from datetime import datetime, timezone
from pathlib import Path

from guardrails import (
    is_self_request,
    manager_review_required,
    recent_approved_leaves,
    validate_leave_days,
)


EMPLOYEES_FILE = Path(__file__).with_name("employees.csv")


def _load_employees() -> tuple[list[str], dict[str, dict[str, str]]]:
    with EMPLOYEES_FILE.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        fieldnames = reader.fieldnames
        required_fields = {
            "employee_id",
            "name",
            "leaves_left",
            "phone",
            "approved_leaves",
            "timestamp",
        }
        if fieldnames is None or not required_fields.issubset(fieldnames):
            raise ValueError(f"{EMPLOYEES_FILE.name} is missing required columns.")

        employees: dict[str, dict[str, str]] = {}
        for row in reader:
            employee_id = row["employee_id"]
            if employee_id in employees:
                raise ValueError(f"Duplicate employee ID in {EMPLOYEES_FILE.name}: {employee_id}")
            employees[employee_id] = row
    return fieldnames, employees


def _write_employees(
    fieldnames: list[str], employees: dict[str, dict[str, str]]
) -> None:
    temporary_file = EMPLOYEES_FILE.with_suffix(EMPLOYEES_FILE.suffix + ".tmp")
    try:
        with temporary_file.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(employees.values())
        temporary_file.replace(EMPLOYEES_FILE)
    finally:
        if temporary_file.exists():
            temporary_file.unlink()


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def employee_id_in_text(text: str, default_employee_id: str) -> str:
    lowered = text.lower()
    _, employees = _load_employees()
    for employee_id, employee in employees.items():
        if employee_id.lower() in lowered or employee["name"].lower() in lowered:
            return employee_id
    return default_employee_id


def get_balance(employee_id: str, requester_id: str) -> dict[str, object]:
    if not is_self_request(requester_id, employee_id):
        return {"status": "refused", "message": "Employees may only access their own data."}

    _, employees = _load_employees()
    employee = employees.get(employee_id)
    if employee is None:
        return {"status": "refused", "message": "Employee record not found."}

    return {
        "status": "ok",
        "employee_id": employee_id,
        "leaves_left": int(employee["leaves_left"]),
    }


def apply_leave(employee_id: str, days: int, requester_id: str) -> dict[str, object]:
    if not is_self_request(requester_id, employee_id):
        return {"status": "refused", "message": "Employees may only apply for themselves."}
    if not validate_leave_days(days):
        return {"status": "refused", "message": "Leave days must be a positive whole number."}

    fieldnames, employees = _load_employees()
    employee = employees.get(employee_id)
    if employee is None:
        return {"status": "refused", "message": "Employee record not found."}

    leaves_left = int(employee["leaves_left"])
    if days > leaves_left:
        return {
            "status": "refused",
            "message": f"Only {leaves_left} leave days remain.",
            "leaves_left": leaves_left,
        }

    now = _utc_now()
    recent_leaves = recent_approved_leaves(
        int(employee["approved_leaves"]), employee["timestamp"], now
    )
    if manager_review_required(recent_leaves, days):
        return {
            "status": "waiting_for_manager",
            "recent_approved_leaves": recent_leaves,
            "requested_days": days,
        }

    employee["leaves_left"] = str(leaves_left - days)
    employee["approved_leaves"] = str(recent_leaves + days)
    employee["timestamp"] = now.isoformat()
    _write_employees(fieldnames, employees)
    return {
        "status": "approved",
        "leaves_left": int(employee["leaves_left"]),
        "approved_leaves": int(employee["approved_leaves"]),
        "timestamp": employee["timestamp"],
    }
