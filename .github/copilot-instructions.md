# Copilot instructions

## Workspace shape

This workspace contains independent learning projects, not one multi-package application:

- `context-lab/` is a support-context MCP server with policy search, customer notes, and a small order/customer graph.
- `orders-lab/` is a minimal order-lookup MCP server.
- `eval-lab/` evaluates deterministic support-agent versions with CSV task sets and JSONL traces.
- `guard-lab/` demonstrates refund safeguards, adversarial cases, human approvals, and audit records.
- `leave-agent/` demonstrates policy lookup, employee leave balances, approval thresholds, and regression evaluations.
- `cost-lab/` compares model-routing costs and analyzes synthetic usage against budgets.
- `AltEdge_Agentic_AI_Webinar_*.html` are study guides that accompany the labs.

Work from the matching lab directory before running or editing it. Do not import files or share virtual environments across labs. `eval-lab/`, `guard-lab/`, `leave-agent/`, and `cost-lab/` use the Python standard library; the MCP servers use their own environments.

## Commands

### MCP servers

Each MCP lab has a `.mcp.json` for stdio launch. The checked-in files currently use local Windows paths; update `command` if the checkout moves.

```powershell
cd D:\context-lab
.\.venv\Scripts\python.exe server.py

cd D:\orders-lab
.\.venv\Scripts\python.exe server.py
```

### Context search and knowledge base

Run `make_kb.py` from `context-lab/`, as it writes to a relative `kb/` path:

```powershell
cd D:\context-lab
.\.venv\Scripts\python.exe make_kb.py
.\.venv\Scripts\python.exe search.py
.\.venv\Scripts\python.exe search.py smart "Can I return headphones after 20 days?"
.\.venv\Scripts\python.exe search.py naive "Can I return headphones after 20 days?"
```

### Evaluation lab

Run from `eval-lab/`; commands use only the Python standard library. The runner writes or overwrites the corresponding JSONL trace under `traces/`.

```powershell
cd D:\eval-lab
py run_eval.py v1
py run_eval.py v3 my_tasks.csv
py run_eval.py show v1 T01
py run_eval.py compare v1 v2
py agreement.py judge_1.csv
```

### Guardrails lab

Run from `guard-lab/`; commands use only the Python standard library. `run_attacks.py` overwrites `audit.jsonl` and `waiting.json`. `approve.py` changes the waiting list and appends decisions to the audit log.

```powershell
cd D:\guard-lab
py run_attacks.py
py run_attacks.py my_attacks.csv
py approve.py
py approve.py yes 1 "Reviewed the supporting evidence"
py approve.py no 1 "Insufficient evidence"
```

### Leave agent

Run from `leave-agent/`. Approved requests update `employees.csv`; `evals.py` uses a temporary copy and restores the original file.

```powershell
cd D:\leave-agent
py agent.py E101 "What is my balance?"
py agent.py E101 "Apply 2 days"
py evals.py
```

### Cost lab

Run from `cost-lab/`. Prices and usage are synthetic. `make_usage.py` overwrites `usage.csv` and `calendar.txt`; `budget.py` reads `usage.csv` and may exit with status 1 when it reports anomaly alerts.

```powershell
cd D:\cost-lab
py cost.py
py cost.py compare
py cost.py router=by_topic cache=true max_doc_tokens=800
py make_usage.py
py budget.py
```

No package manifest, configured test suite, build step, linter, or formatter exists. Minimal syntax checks:

```powershell
cd D:\context-lab
.\.venv\Scripts\python.exe -m py_compile server.py search.py make_kb.py
cd D:\orders-lab
.\.venv\Scripts\python.exe -m py_compile server.py
cd D:\eval-lab
py -m py_compile agent.py agreement.py run_eval.py
cd D:\guard-lab
py -m py_compile agent.py approve.py guards.py run_attacks.py
cd D:\leave-agent
py -m py_compile agent.py context.py evals.py guardrails.py tools.py
cd D:\cost-lab
py -m py_compile budget.py cost.py make_usage.py
```

## Architecture

### `context-lab`

- `server.py` exposes `search_policy`, `remember`, and `order_context`.
- `search.py` loads dated Markdown policies, filters to currently valid documents, keeps the newest document per topic, scores paragraph-sized text, and retains citation metadata.
- `make_kb.py` regenerates `kb/*.md` from its `DOCS` dictionary.
- `memory.json` is persisted state for customer notes.
- `kb/*.md` documents have `topic`, `effective`, and `expires` header fields followed by a blank line and Markdown body.
- The order/customer/tier graph is hard-coded in `server.py`; it is intentionally not database-backed.

### `orders-lab`

- `server.py` contains both the MCP server and its in-memory `ORDERS` records.
- `get_order` uses a Pydantic `Annotated` regex for order ID shape, then checks whether the ID exists.

### `eval-lab`

- `agent.py` holds the deterministic versioned agent behavior and demo policy/order data.
- `run_eval.py` runs task CSVs, checks tool/source/required-answer fields, and writes JSONL traces; `compare` reads those saved traces.
- Keep task CSV columns and trace checks aligned when changing evaluation behavior.
- `agreement.py` compares judge verdicts against `human_labels.csv`; `RUBRIC.md` defines the scoring rules.

### `guard-lab`

- `agent.py` parses demo refund, contact, and order-status requests and delegates checks/masking to `guards.py`.
- `guards.py` owns input-document, refund-tool, and output guards.
- `run_attacks.py` evaluates `cases.csv` or another compatible CSV, then replaces `audit.jsonl` and `waiting.json`.
- `approve.py` removes a selected pending item and appends the human decision to `audit.jsonl`.
- The controls are educational examples, not production security controls.

### `leave-agent`

- `agent.py` routes leave-policy, balance, and application requests to helpers in `context.py` and `tools.py`.
- `tools.py` reads and updates `employees.csv`; `guardrails.py` validates leave amounts and applies the rolling 24-hour manager-review threshold.
- `evals.py` tests policy answers, ownership, balance changes, and the 24-hour boundary using a temporary employee CSV. Keep CSV headers aligned with the fields consumed by `tools.py`.

### `cost-lab`

- `cost.py` evaluates routing strategies against `tasks.csv`, prices in `models.json`, and defaults in `settings.json`; the prices and task outcomes are synthetic.
- `make_usage.py` generates `usage.csv` and `calendar.txt`; `budget.py` reports budget forecasts and daily usage anomalies from the generated CSV.
- Keep synthetic usage schemas and cost calculations aligned when changing generators or reports.

## Project conventions

- MCP tools use `@mcp.tool()` on server functions and run through `MCPServer(...).run()`.
- Raise `ToolError` for domain or argument failures already validated beyond MCP/Pydantic.
- Keep MCP tool parameters and results simple and serializable: `str`, `dict`, `list`, and Pydantic `Annotated` types.
- Tool docstrings are user-visible MCP descriptions; describe expected input or examples concisely.
- Policy search results must retain `source` metadata and `effective` where present.
- Date metadata uses ISO `YYYY-MM-DD`; normal `context-lab` server calls pass `date.today().isoformat()`.
- Resolve `context-lab` `memory.json` and `kb/` relative to `__file__`, not the caller's working directory.
- When changing demo records, update their source data and any dependent graph edges, policies, or fixtures.
