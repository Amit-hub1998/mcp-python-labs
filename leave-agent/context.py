import csv
from pathlib import Path


POLICIES_FILE = Path(__file__).with_name("policies.csv")


def answer_leave_policy() -> str:
    with POLICIES_FILE.open(newline="", encoding="utf-8-sig") as file:
        policies = csv.DictReader(file)
        current_policy = next(
            (row for row in policies if row["policy_id"] == "current_policy"),
            None,
        )

    if current_policy is None:
        raise ValueError(f"Current policy is missing from {POLICIES_FILE.name}")

    return (
        f"We get {current_policy['casual_leaves_per_year']} casual leaves per year. "
        f"Source: {POLICIES_FILE.name}, current_policy ({current_policy['year']})."
    )
