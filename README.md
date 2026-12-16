# MCP Python Labs

Hands-on labs for a three-day Agentic AI webinar series. Each day has its own self-contained Python lab and an HTML study guide you open in a browser. Days 1 and 2 build [Model Context Protocol](https://modelcontextprotocol.io) servers you can connect to Claude Code or any other MCP client. Day 3 evaluates an agent.

| Day | Topic | Lab folder | Study guide |
|-----|-------|------------|-------------|
| **Day 1** | MCP and agent-to-agent | [`orders-lab/`](orders-lab/) | [`AltEdge_Agentic_AI_Webinar_1.html`](AltEdge_Agentic_AI_Webinar_1.html) |
| **Day 2** | Context engineering | [`context-lab/`](context-lab/) | [`AltEdge_Agentic_AI_Webinar_2.html`](AltEdge_Agentic_AI_Webinar_2.html) |
| **Day 3** | Agent evals and LLM-as-judge | [`eval-lab/`](eval-lab/) | [`AltEdge_Agentic_AI_Webinar_3.html`](AltEdge_Agentic_AI_Webinar_3.html) |

The labs are independent. None imports from another, and the two MCP labs each have their own virtual environment. All the data is made up.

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

## Day 3: `eval-lab`, agent evals and LLM-as-judge

**Topic:** Agent evals and LLM-as-judge · **Study guide:** `AltEdge_Agentic_AI_Webinar_3.html`

The lab tests a support agent the way you would test a real one: run it on a task set, check each trace, and gate the release on the pass rate. Simple rules stand in for the model, so it is free, needs no API key or MCP SDK, and gives everyone in the class the same result. It uses only the Python standard library.

Files:
- `agent.py`: the support agent in three versions. Each version picks a tool (`search_policy`, `order_status` or `handoff`), then answers.
- `run_eval.py`: runs a task CSV through one version and checks each trace for the right tool, the right source, and the required answer text, in that order. It writes the traces to `traces/<version>.jsonl` and applies a **release gate of 87.5%** (35 of 40 tasks).
- `tasks.csv` has 40 tasks (normal, edge and attack), `holdout.csv` has 10 unseen tasks, and `my_tasks.csv` is a place for your own tasks.
- `agreement.py`, `RUBRIC.md`, `replies.csv`, `human_labels.csv`, `judge_1.csv`, `judge_2.csv`: check whether an AI judge's verdicts on 20 replies can be trusted, by comparing them with a human's labels.

Run these from inside `eval-lab/`:

```powershell
cd eval-lab
python run_eval.py v1                 # 29/40, gate CLOSED: uses expired policies, picks the wrong tool
python run_eval.py v2                 # 37/40, gate open: two fixes, but breaks T25-T27
python run_eval.py v3                 # 40/40, gate open
python run_eval.py compare v1 v2      # what got fixed and what broke
python run_eval.py show v1 T01        # the full trace of one task
python run_eval.py v3 holdout.csv     # 8/10 on unseen tasks: did v3 overfit?
python run_eval.py v3 my_tasks.csv    # your own tasks

python agreement.py judge_1.csv       # 65% agreement with the human: don't trust it yet
python agreement.py judge_2.csv       # 95% agreement: trust it for this kind of reply
```

A run overwrites its file in `traces/`. The committed traces are exactly what these commands produce.

**Note:** Day 3 has its own built-in policies, where the 2026 return window for electronics is **15 days**. That differs from Day 2's `context-lab`, which uses **9 days**. The labs don't share data, so neither is wrong, but keep it in mind if a learner compares them.

---

## Setup

Days 1 and 2 each need a virtual environment. Run these commands from inside the lab folder (shown for Windows PowerShell):

```powershell
cd orders-lab            # Day 1  (or: cd context-lab for Day 2)
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The MCP labs need MCP Python SDK 2.x (`mcp>=2,<3`), which provides `mcp.server.MCPServer`. Day 3 needs no setup beyond Python itself.

## Connecting to an MCP client

The two MCP labs (Days 1 and 2) each have a `.mcp.json` that starts the server over stdio:

| Day | Server name | Config |
|-----|-------------|--------|
| Day 1 | `orders` | `orders-lab/.mcp.json` |
| Day 2 | `support-context` | `context-lab/.mcp.json` |

The `command` in each config is an absolute path to that lab's venv Python, currently `D:\<lab>\.venv\Scripts\python.exe`. Change it to match where you cloned the repo.
