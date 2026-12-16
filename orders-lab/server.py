# server.py  -  a tiny MCP server for a shop's orders
from typing import Annotated
from pydantic import Field
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("orders")

# Practice data. In real life this would be your order system.
ORDERS = {
    "ORD-1001": {"item": "Wireless headphones", "amount_inr": 2499, "status": "delivered"},
    "ORD-1002": {"item": "Office chair", "amount_inr": 8999, "status": "shipped"},
    "ORD-1003": {"item": "Laptop stand", "amount_inr": 1299, "status": "delivered"},
}

# An order id must look like ORD-1001. Anything else is rejected.
OrderId = Annotated[str, Field(pattern=r"^ORD-\d{4}$")]


@mcp.tool()
def get_order(order_id: OrderId) -> dict:
    """Look up one order by its id, for example ORD-1001."""
    if order_id not in ORDERS:
        raise ToolError(f"No order found with id {order_id}")
    return {"order_id": order_id, **ORDERS[order_id]}


if __name__ == "__main__":
    mcp.run()