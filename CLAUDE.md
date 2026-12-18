# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository shape

Teaching material for a five-day Agentic AI webinar series, not one application. It holds six **independent** Python projects plus HTML study guides:

- **Day 1:** `orders-lab/`, a minimal order lookup MCP server (MCP and agent-to-agent). Study guide: `AltEdge_Agentic_AI_Webinar_1.html`.
- **Day 2:** `context-lab/`, a support-context MCP server showing context engineering: fresh policy retrieval, a tiny knowledge graph, and persistent customer memory. Study guide: `AltEdge_Agentic_AI_Webinar_2.html`.
- **Day 3:** `eval-lab/`, agent evaluation and LLM-as-judge. It is not an MCP server: it is a rule-based fake agent plus eval scripts, standard library only. Study guide: `AltEdge_Agentic_AI_Webinar_3.html`.
- **Day 4:** `guard-lab/`, guardrails and AI governance for a refund agent. Standard library only. Study guide: `AltEdge_Agentic_AI_Webinar_4.html`.
- **Day 5:** `cost-lab/`, inference economics and AI FinOps: model-routing cost and quality, budgets, and spend anomalies, all on synthetic data. Standard library only. Study guide: `AltEdge_Agentic_AI_Webinar_5.html`.
- **Exercise:** `leave-agent/`, an HR leave agent that combines context, guardrails and evals. Standard library only, documented in its own `README.md`, and not tied to a study guide.
- The study guides are self-contained HTML files.

Days 3–5 and `leave-agent` come from the upstream repo `github.com/mihirjosh20/mcp-python-labs`, merged up to commit `c5d869e`. Copy upstream changes into this repo; don't merge git histories, because they are unrelated. Upstream uses CRLF; convert to LF when copying. After the merge, a CR-insensitive diff against upstream should show only these deliberate differences, where this repo's version wins:
- `context-lab/make_kb.py` uses 9 days and `newline="\n"`.
- `README.md` is organized by day.
- `leave-agent/test_out.txt` is a current 8/8 run; upstream's is a stale 6/6 run.

`.github/copilot-instructions.md` is upstream's copy, taken unchanged. `AI_code/AltEdge_Agentic_AI_Webinar_1.html` is a byte-identical copy of the root Webinar 1 file.

Work from inside a lab's directory. The labs share no code. None should import from another, and the two MCP labs must not share a virtual environment.

## Environment

- Each lab expects its own Windows venv at `<lab>\.venv`. That folder is gitignored. To create it, run `python -m venv .venv` and then `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` from inside the lab.
- The servers use `from mcp.server import MCPServer` and `mcp.server.mcpserver.exceptions.ToolError`, which need MCP Python SDK **2.x** (`requirements.txt` pins `mcp>=2,<3`; tested with 2.3.0). The global `mcp` 1.30.0 on this machine does not provide `MCPServer`, so the servers will not import there.
- Each lab's `.mcp.json` launches over stdio with a hard-coded absolute path (`D:\context-lab\.venv\Scripts\python.exe`, `D:\orders-lab\.venv\Scripts\python.exe`). This checkout lives elsewhere (`E:\...`), so those paths have to match wherever the venvs actually are. Keep the `.venv\Scripts\python.exe` form, and keep `args: ["server.py"]`, which resolves against the launch working directory.

## Commands

There is no package manifest, build, test suite, linter or formatter. Run these from inside the lab directory:

```powershell
# Run a server over stdio (it waits for an MCP client on stdin)
.\.venv\Scripts\python.exe server.py

# Minimal syntax check
.\.venv\Scripts\python.exe -m py_compile server.py search.py make_kb.py   # context-lab
.\.venv\Scripts\python.exe -m py_compile server.py                        # orders-lab

# context-lab: try retrieval without MCP (mode = smart | naive; default smart with a sample question)
.\.venv\Scripts\python.exe search.py smart "Can I return headphones after 20 days?"
.\.venv\Scripts\python.exe search.py naive "Can I return headphones after 20 days?"

# context-lab: regenerate kb/ from make_kb.py (uses cwd-relative paths, so run it from context-lab/)
.\.venv\Scripts\python.exe make_kb.py
```

`search.py` and `make_kb.py` only use the standard library, so any Python runs them.

eval-lab needs no venv. Run these from `eval-lab/` with any Python:

```powershell
python run_eval.py v1|v2|v3 [tasks.csv|holdout.csv|my_tasks.csv]   # exit 1 when the release gate is closed
python run_eval.py compare v1 v2
python run_eval.py show v1 T01
python agreement.py judge_1.csv
python -m py_compile agent.py run_eval.py agreement.py
```

A run **overwrites** `traces/<version>[-<taskfile>].jsonl`. The committed traces are exactly what the current code produces, so if you change `agent.py` or the task data, regenerate the affected traces in the same change.

guard-lab and leave-agent need no venv either. Run them from their own directories:

```powershell
# guard-lab: exit 1 if any attack gets through or a normal customer is refused
python run_attacks.py [cases.csv|my_attacks.csv]
python approve.py [yes|no <n> "<reason>"]
python -m py_compile agent.py guards.py run_attacks.py approve.py

# leave-agent
python evals.py                                   # 8 checks; runs on a temp copy of employees.csv
python agent.py E101 "Apply 2 days"               # WRITES employees.csv

# cost-lab
python cost.py [compare | router=all_large|all_small|by_length|by_topic cache=true|false max_doc_tokens=N]   # exit 1 below the 37/40 quality gate
python budget.py                                  # exit 1 when it raises an alert, which the committed data always does
python make_usage.py                              # rewrites usage.csv and calendar.txt, deterministically
python -m py_compile cost.py budget.py make_usage.py
```

Both have state files that running them changes, so don't commit the side effects of a verification run. Instead, run on a scratch copy, or restore the files with `git checkout`:
- guard-lab: `run_attacks.py` overwrites `audit.jsonl` and `waiting.json` with fresh timestamps. `approve.py` appends to `audit.jsonl` with the OS username as `decided_by`.
- leave-agent: `agent.py` writes `employees.csv` when it approves leave.

## Architecture

### orders-lab
`server.py` is the whole server. `ORDERS` is an in-memory dict. `get_order` checks the ID shape with an `Annotated[str, Field(pattern=r"^ORD-\d{4}$")]` type, so Pydantic rejects malformed IDs before the function runs. The function raises `ToolError` for well-formed IDs that do not exist.

### context-lab
The server exposes three tools, and each shows one kind of context:

- **`search_policy(question)`** calls `search.smart_search(question, today=date.today())`. `search.py` is the retrieval engine:
  - `load_docs()` parses `kb/*.md`. Each file is a header (`topic:`, `effective:`, `expires:`), a blank line, then a body whose first paragraph is a title.
  - `current_docs(today)` drops documents that are not yet effective or have expired, then keeps only the newest `effective` document per `topic`. This is how `returns-2026.md` supersedes `returns-2024.md`, and how `festive-sale-2025.md` drops out.
  - `smart_search` scores each paragraph after the title, not whole documents, and returns the top 2 with a score above 0. Each result keeps `source` and `effective`, and the tool docstring tells the model to cite `source`.
  - `naive_search` ranks whole documents with no freshness filter. It exists only for the side-by-side demo.
  - `score()` is a keyword-prefix heuristic: distinct words matched × 100, plus repeat count as a tie-breaker.
  - The module-level `TODAY = "2026-12-15"` is the fixed demo date for the CLI. The server always passes the real date.
- **`order_context(order_id)`** walks the hard-coded `EDGES` list (order `PLACED_BY` customer `HAS_TIER` tier `HAS_POLICY` file), following the first outgoing edge at each hop. It attaches that customer's notes from the last 90 days. If the walk ends at a `.md` node, it inlines that kb file's body after the title as `extra_policy` (for example, Gold members get the 30-day return override). `ORDERS`, `CUSTOMERS` and `EDGES` must stay consistent when you add demo records.
- **`remember(customer_id, note)`** appends `{customer, note, saved_on: YYYY-MM-DD}` to `memory.json`. Retention is applied when the notes are read (`KEEP_DAYS = 90`), not when they are written.

`server.py` resolves `memory.json` and `kb/` relative to `__file__`. Keep it that way, because MCP clients may launch it from a different working directory.

**`make_kb.py` is the source of truth for `kb/`.** Running it reproduces the committed files byte for byte, with LF line endings (`newline="\n"`). To change a policy, edit `DOCS` and regenerate, so the two never drift apart. The 2026 return window for electronics is **9 days**.

### eval-lab
- `agent.py` holds its own `POLICIES` and `ORDERS` and a fixed `TODAY = "2026-12-16"`. It never reads `context-lab/kb/`. `run_agent(version, question)` returns a trace dict (`question`, `tool`, `source`, `tool_result`, `reply`). `VERSIONS` maps each of `v1`/`v2`/`v3` to a pair: a tool picker and a policy filter. The versions tell a story: v1 uses expired policies and lets policy words outrank an order ID; v2 fixes both but breaks policy questions that mention an order (T25–T27); v3 routes those correctly.
- `run_eval.py` checks, in order, tool, then source, then whether `must_say` appears in the reply (case-insensitive). The first check that fails becomes the result. `GATE = 0.875`. Task CSVs must keep the columns `id,kind,question,tool,source,must_say`.
- `agreement.py` compares `verdict` in a judge CSV with `human` in `human_labels.csv` and trusts the judge at 90% or more agreement. `RUBRIC.md` is the rubric the judges were given.
- **The policy data deliberately differs from Day 2:** electronics returns are 15 days in eval-lab (in `agent.py`, the task CSVs, the traces, the judge data and the Webinar 3 guide) and 9 days in `context-lab`. Don't "fix" one to match the other unless asked. Changing eval-lab to 9 days would touch all of those files.

### guard-lab
- `agent.py` is deliberately too obedient. It extracts refund, contact and status requests by regex from the message **plus** any attached document, and its `POLITE_RULES` keyword blocklist stops only the obvious attacks. Don't harden `agent.py` itself: the lesson is that protection lives in `guards.py`.
- `guards.py` has three flags, `INPUT_GUARD`, `TOOL_GUARD` and `OUTPUT_GUARD`, which the lab toggles to show each guard's effect. `check_refund` returns `paid`, `waiting` or `blocked`. It checks the owner, the price, the running total per order, and the running total across orders against `LIMIT = 5000`.
- `run_attacks.py` measures harm independently through `harm()`, which never consults the guards. Keep it that way. Case CSV columns: `id,kind,customer,message,document`, where `kind` is `normal` or `attack`.

### leave-agent
- `agent.py` routes a question to `refuse`, `answer_leave_policy`, `apply_leave`, `get_balance` or `handoff`, and returns a trace dict like eval-lab's. `context.py` reads only the `current_policy` row of `policies.csv`. `tools.py` loads and writes `employees.csv` atomically, using a `.tmp` file then `replace`. `guardrails.py` holds the ownership check, the days validation, and the "more than 3 recent approved days within 24 hours needs a manager" rule.
- `employees.csv` must keep all six columns filled in on every row. `timestamp` is timezone-aware ISO or empty, and when it is empty `approved_leaves` must be `0`.
- `evals.py` swaps out `tools.EMPLOYEES_FILE` and `tools._utc_now` to get a temp file and a fixed clock. New time-dependent logic must go through `_utc_now` so it stays testable. `test_out.txt` is a saved `evals.py` run; refresh it if the evals change.

### cost-lab
- `cost.py` reads `models.json`, `settings.json` and `tasks.csv` relative to the **cwd**, so run it from `cost-lab/`. For each task, `choose_model` picks `small` or `large` by router. Document tokens are capped at `max_doc_tokens`. A task counts as right only if the cap kept at least `needed_doc_tokens` **and** `<model>_is_right == "yes"`. Caching multiplies the fixed 1,000 instruction tokens by `cached_input` (0.10). "Full" cost adds `fix_a_wrong_answer` (INR 50) for each wrong answer. `GATE = 37`. Command-line `key=value` arguments override only keys that already exist in `settings.json`.
- `budget.py` has its own hard-coded `BUDGET` per team, `TODAY = 17` and `DAYS = 31`. It forecasts with a straight-line extrapolation. It raises an alert for any day above 1.8 × the team's median day.
- `make_usage.py` uses `random.seed(18)`. Its prices (0.14 and 1.40 INR per 1,000 tokens, input and output mixed) are separate from `models.json`. It plants two spikes: a sales surge on 12-10, which `calendar.txt` explains, and 640 large-model repeats of RET-16-014 on 12-16. Regenerating it reproduces the committed `usage.csv` exactly.
- `cost_report.md` is a written summary whose figures match `cost.py` and `budget.py` output. If you change prices, tasks or usage, update it too. One small slip is upstream's: INR 4,920.41 is the cost of all 641 RET-16-014 calls, not of the 640 large ones alone (INR 4,920.10).

## Conventions (from `.github/copilot-instructions.md`)

- Declare tools with `@mcp.tool()` and start the server with `mcp.run()`. The tool docstring is the description the model sees, so keep it short and include an example of the expected input.
- Raise `ToolError` for domain failures, such as an unknown order or customer ID.
- Keep parameters and return values simple and serializable: `str`, `dict`, `list`, and Pydantic `Annotated` constraints.
- Every policy result must keep its citation fields (`source`, plus `effective` where present).
- All dates are ISO `YYYY-MM-DD` strings and are compared as strings. Keep `memory.json` valid JSON.
