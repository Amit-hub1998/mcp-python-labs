# make_kb.py - creates a small knowledge base for a retail support agent. Everything is made up.
import os

os.makedirs("kb", exist_ok=True)

DOCS = {
"returns-2024.md": ("returns", "2024-04-01", "", """Return policy.

You can return headphones, speakers and other electronics within 30 days of delivery. Return the headphones in the original box. Return requests after 30 days are not accepted.

Clothing and home products can be returned within 30 days of delivery."""),
"returns-2026.md": ("returns", "2026-01-01", "", """Return policy.

Electronics, including headphones, can be returned within 9 days of delivery. The product must be in its original box.

All other products can be returned within 10 days of delivery.

A return request after the return window is not accepted, unless a membership policy says something else."""),
"festive-sale-2025.md": ("festive-returns", "2025-10-01", "2025-11-30", """Festive sale returns.

During the festive sale, any product, including headphones, can be returned within 45 days of delivery. This offer covers orders placed during the sale only."""),
"gold-members.md": ("membership", "2026-01-01", "", """Gold membership benefits.

Gold members can return any product within 30 days of delivery. This is longer than the normal return window.

Gold members also get free delivery on every order."""),
"refunds.md": ("refunds", "2026-01-01", "", """Refund policy.

When we receive the product back, the refund is sent to the original payment method within one week.

Cash on delivery orders are refunded to a bank account."""),
"shipping.md": ("shipping", "2026-01-01", "", """Shipping policy.

Orders are delivered in 3 to 5 working days. Delivery is free for orders above 999 rupees.

You can track the order from the link in your delivery email."""),
"warranty.md": ("warranty", "2025-06-01", "", """Warranty policy.

Headphones and other electronics have a one year warranty against manufacturing faults. The warranty does not cover water damage or accidental damage.

Keep the invoice. It is needed for every warranty request."""),
"cancellations.md": ("cancellations", "2026-01-01", "", """Cancellation policy.

An order can be cancelled free of charge before it is shipped. After shipping, please refuse the delivery or use the return policy."""),
"exchange.md": ("exchange", "2026-01-01", "", """Exchange policy.

A product can be exchanged for a different size or colour within 10 days of delivery, if stock is available."""),
"gift-cards.md": ("gift-cards", "2025-01-01", "", """Gift cards.

Gift cards are valid for one year from purchase. They cannot be returned or exchanged for cash."""),
"privacy.md": ("privacy", "2025-08-01", "", """Privacy note.

We keep order details for 5 years because the tax rules need it. We never sell customer data. Support notes about a customer are kept for 90 days."""),
"store-hours.md": ("support", "2026-01-01", "", """Support hours.

Chat support is open every day from 9 am to 9 pm. Phone support is closed on Sundays."""),
}

for name, (topic, effective, expires, body) in DOCS.items():
    with open("kb/" + name, "w", encoding="utf-8", newline="\n") as f:
        f.write("topic: %s\neffective: %s\nexpires: %s\n\n%s\n" % (topic, effective, expires, body))

print("Created", len(DOCS), "documents in kb/")