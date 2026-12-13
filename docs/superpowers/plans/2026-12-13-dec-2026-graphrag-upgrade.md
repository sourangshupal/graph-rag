# December 2026 GraphRAG Repo Upgrade Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Upgrade the entire GraphRAG repository (dependencies, `.venv`, notebooks, scripts, and guides) to December 2026 library APIs and best practices while fixing known bugs and security advisories.

**Architecture:** Move the repo to a single `uv`-managed Python 3.12 environment on LangChain 1.6 / LangGraph 1.3 / `langchain-neo4j` 0.11.0, Neo4j driver 6.4.1, `neo4j-graphrag` 1.24.0, LlamaIndex 0.14.26, RAGAS 0.4.4, and `graphiti-core` 0.32.1. Resolve the `neo4j<6` pin in `llama-index-graph-stores-neo4j` 0.9.0 via an explicit, documented `[tool.uv] override-dependencies` entry (its store only uses `driver.execute_query` / `session.run`, which are unchanged in driver 6.x).

**Tech Stack:** Python 3.12, uv, LangChain 1.6 + LangChain Classic 1.1, LangGraph 1.3, `langchain-neo4j` 0.11, `neo4j-graphrag` 1.24, Neo4j driver 6.4, LlamaIndex 0.14.26, RAGAS 0.4.4, DeepEval 4.3, Graphiti 0.32.1 + FalkorDB 1.8.2.

**Spec:** User-approved December 2026 upgrade scope from the repo audit (LangChain 1.x migration, `LLMGraphTransformer` move, official `neo4j-graphrag` SDK, RAGAS v1 import deprecation, Graphiti CVE-2026-32247, LlamaIndex Pydantic/matplotlib/global-search bugs, `.gitignore` hygiene).

## Global Constraints

- Python `>=3.12` (pinned in `.python-version`: `3.12`).
- Never read, print, or modify `.env` credentials. Live OpenAI calls are blocked until the user replaces the expired key in `.env`.
- Neo4j server and Docker daemon are not running locally; database-touching cells must be verified for syntax, imports, and constructor contracts without requiring a live DB.
- Do not create a pytest scaffolding suite (project has no tests); verify via `uv sync`, package import/contract checks, `ast.parse` of every notebook code cell, and local pure-Python smoke checks.
- No AI assistant attribution in repo files or git history; do not commit unless asked.

## Review Focus

1. **LangChain 1.x legacy imports:** `langchain.retrievers` / `langchain.schema` fail or warn on 1.x; all notebooks must use `langchain_classic` or `langchain_core`.
2. **Neo4j driver 6 + `llama-index-graph-stores-neo4j` override:** `uv sync` must resolve cleanly with `neo4j>=6.3.1,<7` and import `Neo4jPropertyGraphStore`.
3. **Pydantic / mutable class state in `GraphRAGStore`:** `community_summary` must be instance-level (`__init__`), not shared across runs.
4. **Graphiti 0.32 public API + security:** no `graphiti._search`, no hardcoded dead cloud host, `graphiti-core>=0.32.1`, Colab + local env fallback.
5. **Missing PDFs / stale docs:** `data/` is empty; notebooks should auto-download sample PDFs or fail with clear instructions, and README should match the updated notebook structure.

---

### Task 1: Dependency manifests, `.venv` upgrade, and `.gitignore` / `.env.example`

**Files:**
- Modify: `pyproject.toml`
- Modify: `requirements.txt`
- Modify: `.gitignore`
- Modify: `.env.example`

**Interfaces:**
- Produces: `uv sync`-resolvable `pyproject.toml` with `[tool.uv] override-dependencies = ["neo4j>=6.3.1,<7"]`; updated `uv.lock` and `.venv`.

- [ ] **Step 1:** Update `pyproject.toml` dependencies (`langchain>=1.6.0,<2`, `langchain-core>=1.9.4,<2`, `langchain-classic>=1.1.0,<2`, `langchain-community>=0.4.2,<1`, `langchain-neo4j>=0.11.0,<1`, `langchain-openai>=1.8.9,<2`, `langgraph>=1.3.3,<2`, `neo4j>=6.3.1,<7`, `neo4j-graphrag[openai]>=1.24.0,<2`, `llama-index>=0.14.26,<1`, `llama-index-core>=0.14.26,<1`, `llama-index-graph-stores-neo4j>=0.9.0,<1`, `llama-index-llms-openai>=0.9.1,<1`, `llama-index-embeddings-openai>=0.8.0,<1`, `openai>=3.68.0,<4`, `ragas>=0.4.4,<1`, `deepeval>=4.3.7,<5`, `graphiti-core[falkordb]>=0.32.1,<1`, `pymupdf>=2.2`, `unstructured[all-docs]>=0.27.39`, `yfiles-jupyter-graphs>=2.0.0`, `ipykernel`, `matplotlib>=3.10.8`, `graspologic>=3.4.4`, etc.) and set project description.
- [ ] **Step 2:** Mirror versions in `requirements.txt`, update `.env.example` (`NEO4J_URI`, `OPENAI_API_KEY`, `LLAMA_CLOUD_API_KEY`, `FALKORDB_*`, `MODEL_EXTRACT`, `MODEL_GENERATE`), and fix `.gitignore` (stop ignoring `extras/*`, `docs/*`, `main.py`; add `.DS_Store`, `data/`).
- [ ] **Step 3:** Run `uv sync` and verify `uv pip check` passes with zero dependency conflicts.

### Task 2: Upgrade `graphrag_langchain.ipynb` (main LangChain + LangGraph demo)

**Files:**
- Modify: `graphrag_langchain.ipynb`

**Interfaces:**
- Uses: `from langchain_neo4j import Neo4jGraph, Neo4jVector, LLMGraphTransformer`, `from langchain_classic.retrievers import EnsembleRetriever`, `from langchain_core.retrievers import BaseRetriever`, `from langchain_core.documents import Document`, `from neo4j_graphrag.retrievers import HybridCypherRetriever, Text2CypherRetriever, ToolsRetriever`, `from neo4j_graphrag.generation import GraphRAG`.

- [ ] **Step 1:** Update install/setup cells for December 2026 packages and model defaults (`gpt-4.1-mini` extraction, `gpt-4o`/`gpt-4.1` generation; note gpt-5 reasoning parameter rules).
- [ ] **Step 2:** Replace `langchain_experimental` import with `langchain_neo4j.LLMGraphTransformer`; replace legacy `langchain.retrievers`/`langchain.schema` imports with `langchain_classic` / `langchain_core`.
- [ ] **Step 3:** Fix `GraphRetriever` Cypher (`UNWIND relationships(path) AS rel` instead of `relationships(path)[0]`) and robust JSON parsing via `json_repair`; add read-only transaction guidance for LLM-generated Cypher.
- [ ] **Step 4:** Add modern `neo4j-graphrag` retrieval + `ToolsRetriever` / `GraphRAG` pipeline section, fix mismatched example queries, and add RAGAS evaluation cell using `from ragas.metrics.collections import faithfulness, answer_relevancy`.

### Task 3: Upgrade KG construction & quick-start notebooks

**Files:**
- Modify: `extras/kg_from_documents.ipynb`
- Modify: `Getting_Started_GraphRAG.ipynb`

**Interfaces:**
- Consumes: `langchain_neo4j.LLMGraphTransformer`, `langchain_neo4j.Neo4jGraph`, `neo4j_graphrag.retrievers.Text2CypherRetriever`, `neo4j_graphrag.generation.GraphRAG`.

- [ ] **Step 1:** In `extras/kg_from_documents.ipynb`, replace `langchain_experimental` with `langchain_neo4j.LLMGraphTransformer`, update install cells and OpenAI embedding/dedup calls to LangChain 1.x / OpenAI 3.x APIs, and add a clear missing-PDF fallback/download cell.
- [ ] **Step 2:** In `Getting_Started_GraphRAG.ipynb`, migrate `LLMGraphTransformer` import and replace the legacy `GraphCypherQAChain` demo with `neo4j_graphrag` `Text2CypherRetriever` + `GraphRAG` (noting `GraphCypherQAChain` as the legacy alternative).

### Task 4: Upgrade `extras/graphrag_llamaindex.ipynb`

**Files:**
- Modify: `extras/graphrag_llamaindex.ipynb`

**Interfaces:**
- Produces: `GraphRAGStore` with instance-level `__init__` state, `plt.get_cmap` (matplotlib >=3.9), untruncated global summaries, and `ragas.metrics.collections` imports.

- [ ] **Step 1:** Update install cells to `llama-index>=0.14.26`, `llama-index-graph-stores-neo4j>=0.9.0`, `llama-index-llms-openai>=0.9.1`, `llama-index-embeddings-openai>=0.8.0`.
- [ ] **Step 2:** Fix `GraphRAGStore.__init__` so `self.community_summary = {}` and `self.entity_info = None` are per-instance; pass `database` through `GraphRAGStore` init.
- [ ] **Step 3:** Replace removed `cm.get_cmap` with `plt.get_cmap`, fix Global mode truncation (`s[:200]` → full summaries), and update RAGAS imports to `ragas.metrics.collections`.

### Task 5: Upgrade `Falkordb_Graphiti_Demo26.ipynb` and `extras/graph_databases_fundamentals.ipynb`

**Files:**
- Modify: `Falkordb_Graphiti_Demo26.ipynb`
- Modify: `extras/graph_databases_fundamentals.ipynb`

**Interfaces:**
- Uses: `graphiti-core[falkordb]>=0.32.1`, `await graphiti.search_(query=..., config=...)`, `os.environ` / `.env` fallback for Colab `userdata`.

- [ ] **Step 1:** Pin `graphiti-core[falkordb]==0.32.1`, replace private `graphiti._search` with `graphiti.search_`, replace hardcoded cloud host with env config, add Colab/local credential helper, and make Wikipedia table extraction robust to column/index changes.
- [ ] **Step 2:** Verify `graph_databases_fundamentals.ipynb` imports (`neo4j` 6.x driver, `yfiles_jupyter_graphs` 2.0, `networkx` 3.6) and update any deprecated calls.

### Task 6: Update documentation (`README.md`, `extras/GraphRAG_Complete_Guide.md`)

**Files:**
- Modify: `README.md`
- Modify: `extras/GraphRAG_Complete_Guide.md`

- [ ] **Step 1:** Update `README.md` stack table, `uv sync` setup, notebook sequence, `neo4j-graphrag` + LangChain 1.x + Graphiti notes, and Neo4j 2026.x requirements.
- [ ] **Step 2:** Update `extras/GraphRAG_Complete_Guide.md` ecosystem section for December 2026 (LangChain 1.6, `langchain-neo4j` 0.11, `neo4j-graphrag` 1.24, Microsoft `graphrag` v3.3 maintenance mode, DRIFT & LazyGraphRAG, Graphiti 0.32 bi-temporal memory).

### Task 7: End-to-end verification

- [ ] **Step 1:** Run `uv sync` + `uv pip check`.
- [ ] **Step 2:** Run a contract check importing every updated notebook symbol (`LLMGraphTransformer` from `langchain_neo4j`, `EnsembleRetriever` from `langchain_classic.retrievers`, `neo4j_graphrag` retrievers/pipeline, `Neo4jPropertyGraphStore`, `ragas.metrics.collections`, `graphiti_core` 0.32.1).
- [ ] **Step 3:** Extract and `ast.parse` every Python code cell in all 6 notebooks; verify `GraphRAGStore` instance isolation, Cypher generation, and RAGAS collection import behavior locally.
- [ ] **Step 4:** Check `git status` for unintended files; report the expired OpenAI key and stopped Neo4j server as the remaining items for live classroom runs.
