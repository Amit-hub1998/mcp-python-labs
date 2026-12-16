# server.py - gives an AI agent three kinds of context: policy, customer graph and memory.
import json, os
from datetime import date, timedelta
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from search import smart_search

mcp = MCPServer("support-context")
HERE = os.path.dirname(os.path.abspath(__file__))
MEMORY_FILE = os.path.join(HERE, "memory.json")
KEEP_DAYS = 90

# A tiny knowledge graph: who placed which order, which tier they have, which policy the tier adds.
EDGES = [
    ("ORD-1001", "PLACED_BY", "C-102"), ("C-102", "HAS_TIER", "Gold"),
    ("ORD-1004", "PLACED_BY", "C-101"), ("C-101", "HAS_TIER", "Regular"),
    ("Gold", "HAS_POLICY", "gold-members.md"),
]
ORDERS = {"ORD-1001": "Wireless headphones, delivered 20 days ago",
          "ORD-1004": "Wireless headphones, delivered 20 days ago"}
CUSTOMERS = {"C-102": "Asha Rao", "C-101": "Ravi Shah"}

@mcp.tool()
def search_policy(question: str) -> list:
    """Find the current policy text for a question. Every result has its source file. Always name the source in your answer."""
    return smart_search(question, today=date.today().isoformat())

def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return []
    with open(MEMORY_FILE, encoding="utf-8") as f:
        return json.load(f)

@mcp.tool()
def remember(customer_id: str, note: str) -> str:
    """Save one short note about a customer, for example a preference. Notes are kept for 90 days."""
    if customer_id not in CUSTOMERS:
        raise ToolError("Unknown customer " + customer_id)
    notes = load_memory() + [{"customer": customer_id, "note": note, "saved_on": date.today().isoformat()}]
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(notes, f, indent=2)
    return "Saved for " + customer_id

@mcp.tool()
def order_context(order_id: str) -> dict:
    """Everything connected to an order: the customer, their tier, any policy that tier adds, and saved notes."""
    if order_id not in ORDERS:
        raise ToolError("Unknown order " + order_id)
    path, node, customer = [], order_id, None
    while True:                                   # walk the graph, one hop at a time
        hops = [e for e in EDGES if e[0] == node]
        if not hops:
            break
        source, relation, target = hops[0]
        path.append("%s -%s-> %s" % (source, relation, target))
        if relation == "PLACED_BY":
            customer = target
        node = target
    oldest = (date.today() - timedelta(days=KEEP_DAYS)).isoformat()
    result = {"order": ORDERS[order_id], "customer": CUSTOMERS[customer], "path": path,
              "notes": [m["note"] for m in load_memory() if m["customer"] == customer and m["saved_on"] >= oldest]}
    if node.endswith(".md"):                      # the walk ended at a policy document
        with open(os.path.join(HERE, "kb", node), encoding="utf-8") as f:
            result["extra_policy"] = {"source": node, "text": f.read().split("\n\n", 2)[2].strip()}
    return result

if __name__ == "__main__":
    mcp.run()