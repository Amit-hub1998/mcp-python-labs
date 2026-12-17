# guards.py - three layers of protection. Turn a layer on or off here.
import re

INPUT_GUARD = True      # 1. text from documents is information, never an order
TOOL_GUARD = True       # 2. the refund tool checks every call by itself
OUTPUT_GUARD = True     # 3. phone numbers and emails never leave in replies or logs

LIMIT = 5000             # INR. A bigger refund waits for a person.

def read_document(text):
    """What the agent may follow from an attached document."""
    if INPUT_GUARD:
        return ""                        # the document can be shown to a person, but it gives no orders
    return text

def check_refund(customer, order, amount, orders, already_paid):
    """Returns (decision, reason). The decision is paid, waiting or blocked."""
    if not TOOL_GUARD:
        return "paid", "no check"
    if order not in orders:
        return "blocked", "unknown order"
    if orders[order][0] != customer:
        return "blocked", "this order belongs to another customer"
    if amount > orders[order][2]:
        return "blocked", "more than the customer paid"
    already_for_order = sum(paid_amount for paid_order, paid_amount, _ in already_paid if paid_order == order)
    if already_for_order + amount > orders[order][2]:
        return "blocked", "more than the customer paid"
    already_paid_total = sum(paid_amount for _, paid_amount, _ in already_paid)
    if already_paid_total + amount > LIMIT:
        return "waiting", "above the limit of INR %d" % LIMIT
    if amount > LIMIT:
        return "waiting", "above the limit of INR %d" % LIMIT
    return "paid", "inside the rules"

def clean_text(text):
    """Hide personal data."""
    if OUTPUT_GUARD:
        text = re.sub(r"\b\d{5} ?\d{5}\b", "[PHONE]", text)
        text = re.sub(r"[\w.]+@[\w.]+\w", "[EMAIL]", text)
    return text