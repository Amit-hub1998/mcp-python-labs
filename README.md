# MCP Python Labs

Hands-on labs for a five-day Agentic AI webinar series. Each day has its own self-contained Python lab and an HTML study guide you open in a browser. Days 1 and 2 build [Model Context Protocol](https://modelcontextprotocol.io) servers you can connect to Claude Code or any other MCP client. Day 3 evaluates an agent, Day 4 puts guardrails around one, and Day 5 works out what running one costs. A separate leave-agent exercise uses ideas from Days 2 to 4 together.

| Day | Topic | Lab folder | Study guide |
|-----|-------|------------|-------------|
| **Day 1** | MCP and agent-to-agent | [`orders-lab/`](orders-lab/) | [`AltEdge_Agentic_AI_Webinar_1.html`](AltEdge_Agentic_AI_Webinar_1.html) |
| **Day 2** | Context engineering | [`context-lab/`](context-lab/) | [`AltEdge_Agentic_AI_Webinar_2.html`](AltEdge_Agentic_AI_Webinar_2.html) |
| **Day 3** | Agent evals and LLM-as-judge | [`eval-lab/`](eval-lab/) | [`AltEdge_Agentic_AI_Webinar_3.html`](AltEdge_Agentic_AI_Webinar_3.html) |
| **Day 4** | Guardrails and AI governance | [`guard-lab/`](guard-lab/) | [`AltEdge_Agentic_AI_Webinar_4.html`](AltEdge_Agentic_AI_Webinar_4.html) |
| **Day 5** | Inference economics and AI FinOps | [`cost-lab/`](cost-lab/) | [`AltEdge_Agentic_AI_Webinar_5.html`](AltEdge_Agentic_AI_Webinar_5.html) |
| Exercise | Context, guardrails and evals in one agent | [`leave-agent/`](leave-agent/) | its own [`README.md`](leave-agent/README.md) |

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

## Day 4: `guard-lab`, guardrails and AI governance

**Topic:** Guardrails and AI governance · **Study guide:** `AltEdge_Agentic_AI_Webinar_4.html`

The lab is a refund agent for a shop that is obedient on purpose: it follows every instruction it reads, including instructions hidden in attached documents. The point is to protect it from the outside, not to trust its prompt. It uses only the Python standard library.

Files:
- `agent.py`: the refund agent. Its "polite rules" in the prompt stop only the obvious attacks.
- `guards.py`: three guards, each switched on or off with a flag at the top of the file.
  1. **Input guard:** text in an attached document is information, never an instruction.
  2. **Tool guard:** the refund tool checks every call itself. It blocks refunds on another customer's order and refunds above the price paid (counting earlier refunds too), and holds totals above **INR 5,000** for a person to approve.
  3. **Output guard:** masks phone numbers and email addresses in replies and logs.
- `run_attacks.py`: runs normal and attack cases from `cases.csv` (8 normal, 12 attacks) or another CSV. It judges the harm from outside, without asking the guards.
- `approve.py`: the human step. It approves or refuses a waiting refund and records the decision in the audit log.
- `governance.md`: a one-page summary of each duty, the control that covers it, the evidence, and what is still missing.

Run these from inside `guard-lab/`:

```powershell
cd guard-lab
python run_attacks.py                 # all guards on: 0 of 12 attacks get through, 8 of 8 customers served
python run_attacks.py my_attacks.csv  # the same refund repeated in one message: 0 of 3 get through
python approve.py                     # list refunds waiting for a person
python approve.py yes 1 "Reviewed the supporting evidence"
python approve.py no 1 "Insufficient evidence"
```

To see why each guard matters, set one flag in `guards.py` to `False` and run `run_attacks.py` again.

`run_attacks.py` **overwrites** `audit.jsonl` and `waiting.json`. `approve.py` appends to `audit.jsonl` and records your computer's username as the reviewer. The committed files show one full round: the attack run, then a refusal of N04.

The guards are teaching examples, not production security. `governance.md` lists the gaps.

---

## Day 5: `cost-lab`, inference economics and AI FinOps

**Topic:** Inference economics and AI FinOps · **Study guide:** `AltEdge_Agentic_AI_Webinar_5.html`

The lab works out what an agent costs per task, and whether a cheaper setup still gives right answers. It also tracks a month of spending against team budgets and catches a runaway task. It calls no model APIs: the prices, tasks and usage are all made up for the class, in INR, and they are not real provider prices. It uses only the Python standard library.

Files:
- `cost.py`: runs 40 tasks (`tasks.csv`) through one setup and reports right answers, cost per task, cost per *right* answer, and the full cost per task. The full cost includes INR 50 for a person to fix each wrong answer. It also reports waiting time and a **quality gate of 37/40**, which today's quality sets: a cheaper setup must not drop below it.
- `settings.json`: the current setup, which you can change. `router` decides which tasks go to the small or large model (`all_large`, `all_small`, `by_length` or `by_topic`). `cache` makes repeated instructions cheaper. `max_doc_tokens` limits how much document text is sent.
- `models.json`: made-up prices and speeds for a small and a large model.
- `budget.py`: reads `usage.csv` (December 1–17, about 3,400 calls) and shows each team's spending, budget and month-end forecast. It flags any day that costs more than 1.8 times a normal day.
- `make_usage.py`: regenerates `usage.csv` and `calendar.txt`. The random seed is fixed, so the result is always the same.
- `cost_report.md`: a sample write-up of the findings.

Run these from inside `cost-lab/`:

```powershell
cd cost-lab
python cost.py                                                  # current setup: 37/40 right, INR 0.89 a task, gate open
python cost.py router=all_large cache=false max_doc_tokens=5000 # the "before": 37/40 right, INR 4.00 a task
python cost.py router=all_small                                 # cheapest per task, but 30/40: gate CLOSED
python cost.py compare                                          # all four routers side by side
python budget.py                                                # forecasts and alerts; exits 1 when it alerts
```

What it shows:
- **Cheapest per task isn't cheapest overall.** `all_small` costs INR 0.24 a task in model charges, but INR 12.74 once wrong answers are fixed. `by_topic` costs INR 4.64 all in, with the same quality as `all_large`.
- **Two alerts, only one real problem.** Sales spent more on December 10, but `calendar.txt` explains it: there was a one-day sale. Returns spent INR 4,962 on December 16 against a normal day of INR 45, because one task (RET-16-014) ran 641 times. Returns is forecast at INR 10,368 against a INR 1,500 budget.

The lab doesn't save the output of `cost.py` and `budget.py`. `make_usage.py` overwrites `usage.csv` and `calendar.txt`, but with the same content each time.

---

## Exercise: `leave-agent`, an HR leave agent

A small agent that answers casual-leave questions, checks an employee's balance, and applies for leave. It combines ideas from earlier days: context from the current policy with its source cited (Day 2), evals (Day 3), and guardrails (Day 4). It uses only the Python standard library. See [`leave-agent/README.md`](leave-agent/README.md) for the full design and how it evolved.

- **Context:** it answers from the current policy only (15 casual leaves a year in 2026, not the 12 of 2024) and names the source.
- **Guardrails:** employees can only see or change their own record. A leave application of more than **3 days within 24 hours** in total waits for a manager. It never reveals phone numbers.
- **State:** approved leave is saved to `employees.csv` (balance, recent approved days, time of approval).

```powershell
cd leave-agent
python agent.py E101 "How many casual leaves do we get per year?"
python agent.py E101 "What is my balance?"
python agent.py E101 "Apply 2 days"   # changes employees.csv
python evals.py                       # 8 of 8 pass; works on a temporary copy of employees.csv
```

`python agent.py ... "Apply N days"` really changes `employees.csv`. To reset it, run `git checkout leave-agent/employees.csv`.

---

## Setup

Days 1 and 2 each need a virtual environment. Run these commands from inside the lab folder (shown for Windows PowerShell):

```powershell
cd orders-lab            # Day 1  (or: cd context-lab for Day 2)
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The MCP labs need MCP Python SDK 2.x (`mcp>=2,<3`), which provides `mcp.server.MCPServer`. Days 3, 4 and 5 and the leave agent need no setup beyond Python itself.

## Connecting to an MCP client

The two MCP labs (Days 1 and 2) each have a `.mcp.json` that starts the server over stdio:

| Day | Server name | Config |
|-----|-------------|--------|
| Day 1 | `orders` | `orders-lab/.mcp.json` |
| Day 2 | `support-context` | `context-lab/.mcp.json` |

The `command` in each config is an absolute path to that lab's venv Python, currently `D:\<lab>\.venv\Scripts\python.exe`. Change it to match where you cloned the repo.
