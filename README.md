# MCP Python Labs

Hands-on labs for a two-day Agentic AI webinar series. Each day has its own self-contained [Model Context Protocol](https://modelcontextprotocol.io) server written in Python, which you can connect to Claude Code or any other MCP client, plus an HTML study guide you open in a browser.

| Day | Topic | Lab folder | Study guide |
|-----|-------|------------|-------------|
| **Day 1** | MCP and agent-to-agent | [`orders-lab/`](orders-lab/) | [`AltEdge_Agentic_AI_Webinar_1.html`](AltEdge_Agentic_AI_Webinar_1.html) |
| **Day 2** | Context engineering | [`context-lab/`](context-lab/) | [`AltEdge_Agentic_AI_Webinar_2.html`](AltEdge_Agentic_AI_Webinar_2.html) |

The two labs are independent. Each has its own virtual environment, and neither imports from the other. All the data is made up.

---

## Day 1: `orders-lab`, your first MCP server

**Topic:** MCP and agent-to-agent · **Study guide:** `AltEdge_Agentic_AI_Webinar_1.html`

A minimal MCP server for a shop's orders, all in one file (`server.py`).

| Tool | What it does |
|------|--------------|
| `get_order(order_id)` | Looks up an order such as `ORD-1001` in a small in-memory list of orders. |

What it teaches:
- Declaring a tool with `@mcp.tool()`. The docstring becomes the description the model reads.
- Validating input with a Pydantic type (`^ORD-\d{4}$`), so malformed IDs are rejected before the code runs.
- Raising `ToolError` for an ID that has the right shape but doesn't exist.

Sample orders: `ORD-1001`, `ORD-1002`, `ORD-1003`.

---

## Day 2: `context-lab`, context engineering

**Topic:** Context engineering · **Study guide:** `AltEdge_Agentic_AI_Webinar_2.html`

A server for a retail support agent that gives the agent three kinds of context.

| Tool | Kind of context | What it does |
|------|-----------------|--------------|
| `search_policy(question)` | Retrieval | Finds current policy text in `kb/`. It skips expired or replaced documents and cites the source file. |
| `order_context(order_id)` | Knowledge graph | Follows order → customer → tier → tier policy, and adds saved notes. |
| `remember(customer_id, note)` | Memory | Saves a customer note to `memory.json`. Notes are kept for 90 days. |

Files:
- `server.py`: the MCP server.
- `search.py`: the retrieval engine. It also runs on its own to compare smart and naive search.
- `make_kb.py`: generates the `kb/` policy documents. It is the source of truth for `kb/`.
- `kb/*.md`: policy documents, each with `topic`, `effective` and `expires` dates.
- `memory.json`: saved customer notes.

Demo scenario: both `ORD-1001` (Asha, Gold tier) and `ORD-1004` (Ravi, Regular) are headphones delivered 20 days ago. The current 2026 return window for electronics is **9 days**, but Gold members get **30 days**. So the same question gets a different answer depending on who is asking.

Try the retrieval without an MCP client:

```powershell
cd context-lab
python search.py smart "Can I return headphones after 20 days?"
python search.py naive "Can I return headphones after 20 days?"
```

Smart search drops documents that have expired or been replaced, scores single paragraphs, and keeps the source of each one. Naive search ranks whole documents. Compare which policies each one picks and how much context each sends.

---

## Setup (both days)

Run these commands from inside the lab folder (shown for Windows PowerShell):

```powershell
cd orders-lab            # Day 1  (or: cd context-lab for Day 2)
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The labs need MCP Python SDK 2.x (`mcp>=2,<3`), which provides `mcp.server.MCPServer`.

## Connecting to an MCP client

Each lab has a `.mcp.json` that starts the server over stdio:

| Day | Server name | Config |
|-----|-------------|--------|
| Day 1 | `orders` | `orders-lab/.mcp.json` |
| Day 2 | `support-context` | `context-lab/.mcp.json` |

The `command` in each config is an absolute path to that lab's venv Python, currently `D:\<lab>\.venv\Scripts\python.exe`. Change it to match where you cloned the repo.
