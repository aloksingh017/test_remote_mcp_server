# 💸 Expense Tracker MCP Server (Remote, FastMCP)

> An async **Model Context Protocol (MCP)** server that gives any MCP-compatible AI agent or client, such as Claude Desktop, Cursor, or a LangGraph agent, tools to **log, list and summarize personal expenses**. It's served over HTTP so it can be deployed remotely.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastMCP](https://img.shields.io/badge/FastMCP-3.x-6E56CF?style=for-the-badge)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![uv](https://img.shields.io/badge/uv-DE5FE9?style=for-the-badge&logo=uv&logoColor=white)

---

## 📌 Overview

Large language models can't keep state or touch a database on their own. This project exposes a small expense-tracking backend as **MCP tools and resources**, so an LLM agent can turn a request like *"add ₹1000 for dinner on 10 May and show everything I spent in May"* into real database operations.

It was built to test a **remote MCP deployment** end to end. The server runs over HTTP transport, so it works the same on `localhost` or on a cloud host. The companion [langGraph](https://github.com/aloksingh017/langGraph) project (`12_mcp.py` and the Streamlit MCP chatbot) connects to it with `langchain-mcp-adapters` over streamable HTTP.

## ✨ Features

- **3 MCP tools**
  | Tool | Description |
  |---|---|
  | `add_expense(date, amount, category, subcategory="", note="")` | Insert a new expense and return its `id` |
  | `list_expenses(start_date, end_date)` | List expenses in an inclusive date range, newest first |
  | `summarize(start_date, end_date, category=None)` | Totals and counts per category, optionally filtered to one category |
- **1 MCP resource:** `expense:///categories` (`application/json`) serves a detailed taxonomy of **20 categories** with subcategories from [`categories.json`](categories.json), covering food, transport, housing, utilities, health, travel, investments, taxes and more. A default list is used if the file is missing.
- **Async I/O.** Tools use `aiosqlite`, so slow queries don't block the server's event loop.
- **Cloud-friendly storage.** The database lives in the OS temp directory (`tempfile.gettempdir()`) with SQLite **WAL** mode, and write access is checked at startup. That suits hosts where the app directory is read-only.
- **Structured errors.** Tools return `{"status": "error", "message": ...}` instead of crashing, and read-only database errors are reported clearly.

## 🏗️ Architecture

```mermaid
flowchart LR
    A[🤖 MCP client<br/>LangGraph agent / Claude Desktop / Cursor] -->|MCP over HTTP| S[FastMCP server<br/>ExpenseTracker]
    S --> T1[add_expense]
    S --> T2[list_expenses]
    S --> T3[summarize]
    S --> R[(resource<br/>expense:///categories)]
    T1 & T2 & T3 -->|aiosqlite| DB[(SQLite · WAL<br/>$TMPDIR/expenses.db)]
    R --> C[categories.json]
```

### Database schema

```sql
CREATE TABLE expenses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    date        TEXT NOT NULL,     -- ISO date, e.g. 2026-05-10
    amount      REAL NOT NULL,
    category    TEXT NOT NULL,
    subcategory TEXT DEFAULT '',
    note        TEXT DEFAULT ''
);
```

## 📁 Project structure

```
test_remote_mcp_server/
├── main.py            # FastMCP server: tools, resource, DB init
├── categories.json    # Expense category → subcategory taxonomy
├── pyproject.toml     # Project metadata & dependencies
├── uv.lock            # Locked dependency versions (uv)
├── .python-version    # 3.10
└── expenses.db        # Local SQLite file (not used at runtime; the server writes to the temp dir)
```

## 🚀 Getting started

### Prerequisites

- Python **3.10+**
- [uv](https://docs.astral.sh/uv/), recommended

### Install

```bash
git clone https://github.com/aloksingh017/test_remote_mcp_server.git
cd test_remote_mcp_server
uv sync
uv add aiosqlite   # main.py imports aiosqlite, but it isn't listed in pyproject.toml yet
```

Or with pip:

```bash
pip install "fastmcp>=3.2.0" aiosqlite
```

### Run the server

```bash
uv run main.py
```

The server starts with HTTP transport on `0.0.0.0:8000`. FastMCP serves the MCP endpoint at `http://localhost:8000/mcp`.

To try it interactively with the MCP Inspector:

```bash
npx @modelcontextprotocol/inspector
# Transport: Streamable HTTP · URL: http://localhost:8000/mcp
```

## 🔌 Connecting a client

### LangGraph / LangChain (Python)

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({
    "expense": {"transport": "streamable_http", "url": "http://localhost:8000/mcp"}
})
tools = await client.get_tools()   # -> add_expense, list_expenses, summarize
```

This is how the [langGraph](https://github.com/aloksingh017/langGraph) project uses the server. In that project, an LLM agent turns natural-language requests into calls to these tools. To use your own deployment, replace `http://localhost:8000/mcp` with your server's `/mcp` URL.

### Claude Desktop / Cursor

Start the server locally (`uv run main.py`), then add it as a remote (HTTP) MCP server in your client's MCP settings, pointing at `http://localhost:8000/mcp`.

## 💬 Example

Prompt sent through the LangGraph agent:

> *"add an expense for food at athiti restraunt on 10 may for 1000 rupees and list down all expense done in may month"*

The agent calls `add_expense(date="…-05-10", amount=1000, category="food", …)` and then `list_expenses(start_date="…-05-01", end_date="…-05-31")`.

## 🔭 Future work

- Add `aiosqlite` to `pyproject.toml` dependencies
- Add type hints to tool signatures so clients get richer JSON schemas
- Persistent storage, such as Postgres or a mounted volume, instead of the temp directory
- Authentication for the remote endpoint (FastMCP auth providers)
- `update_expense` / `delete_expense` tools and budget alerts

## 👤 Author

**Alok Kumar Singh**, AI Engineer (LLMs · Agentic AI · MCP)
[GitHub](https://github.com/aloksingh017) · [LinkedIn](https://www.linkedin.com/in/aloksingh017/)
