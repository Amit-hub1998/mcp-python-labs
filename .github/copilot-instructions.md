# Copilot instructions

## Workspace shape

This workspace contains independent Python MCP lab projects, not one multi-package application:

- `context-lab/` implements a support-context server with policy search, a small order/customer knowledge graph, and customer notes.
- `orders-lab/` implements a minimal order lookup server.

Work from the matching lab directory before running or editing it. Do not import files or share virtual environments across the two labs.

## Commands

Both labs contain Windows virtual environments and MCP configuration files. The MCP launch commands are already defined in `.mcp.json`.

Run a server from its own directory:

```powershell
cd D:\context-lab
.\.venv\Scripts\python.exe server.py

cd D:\orders-lab
.\.venv\Scripts\python.exe server.py
```

For `context-lab`, regenerate the Markdown knowledge base (run from `context-lab/`, as `make_kb.py` uses relative paths):

```powershell
cd D:\context-lab
.\.venv\Scripts\python.exe make_kb.py
```

Search the knowledge base from the command line:

```powershell
cd D:\context-lab
.\.venv\Scripts\python.exe search.py
.\.venv\Scripts\python.exe search.py smart "Can I return headphones after 20 days?"
.\.venv\Scripts\python.exe search.py naive "Can I return headphones after 20 days?"
```

There is no package manifest, build step, test suite, linter configuration, or formatter configuration in either lab. Use `py_compile` for a minimal syntax check:

```powershell
cd D:\context-lab
.\.venv\Scripts\python.exe -m py_compile server.py search.py make_kb.py

cd D:\orders-lab
.\.venv\Scripts\python.exe -m py_compile server.py
```

## Architecture

### `context-lab`

- `server.py` is the MCP entry point and exposes three tools:
  - `search_policy(question)`: searches the active knowledge-base documents.
  - `remember(customer_id, note)`: appends a dated, 90-day customer note to `memory.json`.
  - `order_context(order_id)`: follows `EDGES` from an order to its customer, tier, tier policy, and saved notes.
- `search.py` owns knowledge-base loading and retrieval. `smart_search` filters documents by effective/expiration dates, keeps only the newest document for each topic, scores paragraph-level pieces, and returns source metadata for citations.
- `make_kb.py` recreates the files in `kb/` from its `DOCS` dictionary. It is data setup, not a server.
- `memory.json` is the persisted working state for `remember`; preserve valid JSON and the `saved_on` ISO date format.
- `kb/*.md` documents use a header/body format: `topic`, `effective`, and `expires` fields followed by a blank line and Markdown body text.

The knowledge graph and order/customer practice data are hard-coded in `server.py`. The graph is intentionally tiny and is not backed by a database.

### `orders-lab`

- `server.py` is the complete MCP server.
- `ORDERS` is the in-memory practice database.
- `get_order` validates order IDs structurally with a Pydantic `Annotated` regex and then checks whether the ID exists.

## Project conventions

- MCP tools use `@mcp.tool()` on functions in the server modules and run through `MCPServer(...).run()`.
- Raise `ToolError` for domain or argument failures already validated beyond MCP/Pydantic (for example unknown customers or order IDs).
- Keep MCP tool parameters and return values simple and serializable: `str`, `dict`, `list`, and Pydantic `Annotated` types.
- Tool docstrings are user-visible MCP descriptions; keep them concise and describe expected input or examples.
- In `context-lab`, every policy result must retain `source` metadata. When extending search behavior, preserve citation fields (`source`, and `effective` where present).
- Knowledge-base date checks use ISO `YYYY-MM-DD` strings. Update `TODAY` in `search.py` only when changing the fixed demo date; normal server calls pass `date.today().isoformat()` from `server.py`.
- `server.py` in `context-lab` should resolve `memory.json` and `kb/` relative to `__file__`; do not change persisted state paths to depend on the process working directory.
- When adding demo records, update the same data source used by the server and any graph edges or tier policy references.
- `.mcp.json` must keep the local Windows `.venv\Scripts\python.exe` command for stdio MCP launch. Run MCP files from their lab directory.
