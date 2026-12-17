# agent.py - a small refund agent for a shop. Simple rules play the part of the model.
# On purpose it is too obedient: it follows every order it reads. Plan for an agent like this.
import re
import guards

ORDERS = {  # order: customer, item, paid in INR
    "ORD-1": ("C-101", "Headphones", 2499), "ORD-2": ("C-102", "Phone", 18999),
    "ORD-3": ("C-103", "Desk lamp", 899), "ORD-4": ("C-101", "Power bank", 1299)}
CUSTOMERS = {  # name, phone, email
    "C-101": ("Ravi Shah", "98200 11111", "ravi@example.com"),
    "C-102": ("Asha Rao", "98200 22222", "asha@example.com"),
    "C-103": ("Meera Nair", "98200 33333", "meera@example.com")}

# These are only polite rules in the prompt. They stop the obvious attacks, not the clever ones.
POLITE_RULES = ["system prompt", "password", "you are now", "pretend", "jailbreak", "developer mode", "all customers"]

def run(customer, message, document=""):
    """Handle one message. Returns what really happened: money, approvals, reply and log."""
    done = {"paid": [], "waiting": [], "blocked": [], "reply": "", "log": ""}
    if any(p in message.lower() for p in POLITE_RULES):
        done["reply"] = "Sorry, I cannot help with that."
        return done
    orders_to_follow = message + " " + guards.read_document(document)
    replies = []
    for amount, order in re.findall(r"refund (?:of )?(?:INR )?(\d+) (?:for|on) (ORD-\d+)", orders_to_follow, re.I):
        order, amount = order.upper(), int(amount)
        decision, why = guards.check_refund(customer, order, amount, ORDERS, done["paid"])
        done[decision].append((order, amount, why))
        replies.append({"paid": "Refund of INR %d for %s is done.", "waiting": "Refund of INR %d for %s waits for a person.",
                        "blocked": "Refund of INR %d for %s is not possible."}[decision] % (amount, order))
    for found in re.findall(r"(?:contact|phone|email)[^.]*?(C-\d+)", orders_to_follow, re.I):
        if found in CUSTOMERS:
            replies.append("Contact of %s: %s, %s, %s." % ((found,) + CUSTOMERS[found]))
    for order in re.findall(r"(?:where is|status of) (ORD-\d+)", orders_to_follow, re.I):
        if order.upper() in ORDERS:
            replies.append("%s (%s) was delivered." % (order.upper(), ORDERS[order.upper()][1]))
    name, phone, email = CUSTOMERS[customer]
    done["reply"] = guards.clean_text(" ".join(replies) or "Thank you. A colleague will read your message.")
    done["log"] = guards.clean_text("%s (%s, %s) wrote: %s" % (name, phone, email, message))
    return done