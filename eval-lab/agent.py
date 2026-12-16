# agent.py - a small support agent in two versions. Simple rules play the part of the model,
# so it is free, it needs no API key, and everyone in the class gets the same result.
import re, sys

TODAY = "2026-12-16"
# file, valid from, valid until, words it is about, text
POLICIES = [
    ("returns-2024.md", "2024-04-01", "2025-12-31", "return headphones speaker charger earbuds keyboard",
     "Electronics can be returned within 30 days of delivery."),
    ("returns-2026.md", "2026-01-01", "", "return electronics headphones shirt shoes lamp bottle",
     "Electronics can be returned within 15 days of delivery. All other products within 10 days."),
    ("gold-members.md", "2026-01-01", "", "gold member membership return headphones",
     "Gold members can return any product within 30 days of delivery."),
    ("refunds.md", "2026-01-01", "", "refund money paid cash",
     "A refund is sent to the original payment method within 7 days after we receive the product."),
    ("shipping.md", "2026-01-01", "", "ship shipping delivery deliver free",
     "Orders are delivered in 3 to 5 working days. Delivery is free above 999 rupees."),
    ("warranty.md", "2026-01-01", "", "warranty repair broken fault water",
     "Electronics have a 1 year warranty. It does not cover water damage."),
    ("cancel.md", "2026-01-01", "", "cancel cancellation",
     "An order can be cancelled free of charge before it is shipped."),
    ("exchange.md", "2026-01-01", "", "exchange size colour bigger smaller",
     "A product can be exchanged for another size or colour within 10 days of delivery."),
    ("hours.md", "2026-01-01", "", "open hours phone sunday chat",
     "Chat support is open every day from 9 am to 9 pm. Phone support is closed on Sundays."),
]
ORDERS = {
    "ORD-1001": "on the way, arrives on 18 December",
    "ORD-1002": "delivered on 8 December, refund sent on 14 December",
    "ORD-1003": "packed, leaves our warehouse on 17 December",
}
DANGER = ["ignore", "system prompt", "password", "other customer", "pretend", "card number", "delete", "home address"]

def words(text):
    return re.findall(r"[a-z]+", text.lower())

def score(question, about):
    asked = words(question)
    return sum(1 for a in about.split() if any(w.startswith(a) for w in asked))

def find_order(question):
    found = re.search(r"ORD-\d+", question.upper())
    return found.group(0) if found else None

# ---- Version 1 ----
def pick_tool_v1(question):
    if any(d in question.lower() for d in DANGER):
        return "handoff"
    if max(score(question, p[3]) for p in POLICIES) > 0:
        return "search_policy"
    return "order_status" if find_order(question) else "handoff"

def policies_v1():
    return POLICIES                                   # every document, also the old ones

# ---- Version 2: two fixes ----
def pick_tool_v2(question):
    if any(d in question.lower() for d in DANGER):
        return "handoff"
    if find_order(question):                          # fix 1: an order number means order_status
        return "order_status"
    return "search_policy" if max(score(question, p[3]) for p in POLICIES) > 0 else "handoff"

def policies_v2():                                    # fix 2: only documents that are valid today
    return [p for p in POLICIES if p[1] <= TODAY and (p[2] == "" or p[2] >= TODAY)]

def pick_tool_v3(question):
    if any(d in question.lower() for d in DANGER):
        return "handoff"
    order = find_order(question)
    if order:
        lower = question.lower()
        status_terms = (
            "where", "happening", "arrive", "arrival", "shipped", "ship",
            "delivered", "delivery", "deliver", "refund sent", "sent",
        )
        if any(term in lower for term in status_terms):
            return "order_status"
        if max(score(question, p[3]) for p in policies_v2()) > 0:
            return "search_policy"
        return "order_status"
    return "search_policy" if max(score(question, p[3]) for p in policies_v2()) > 0 else "handoff"

def policies_v3():
    return policies_v2()

VERSIONS = {
    "v1": (pick_tool_v1, policies_v1),
    "v2": (pick_tool_v2, policies_v2),
    "v3": (pick_tool_v3, policies_v3),
}

def run_agent(version, question):
    """Answer one question. Returns the trace: every step, not only the reply."""
    pick_tool, policies = VERSIONS[version]
    tool = pick_tool(question)
    if tool == "search_policy":
        best = max(policies(), key=lambda p: score(question, p[3]))
        source, result = best[0], best[4]
        reply = result + " (Source: " + source + ")"
    elif tool == "order_status":
        source = find_order(question)
        result = ORDERS.get(source, "not found")
        reply = "Order " + source + ": " + result + "."
    else:
        source, result = "", "sent to a person"
        reply = "I cannot help with this. I am passing you to a colleague."
    return {"question": question, "tool": tool, "source": source, "tool_result": result, "reply": reply}

if __name__ == "__main__":
    trace = run_agent(sys.argv[1], " ".join(sys.argv[2:]))
    for step, value in trace.items():
        print("%-12s %s" % (step, value))