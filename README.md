# GraphRAG with LangChain 1.x, Neo4j, LlamaIndex & Graphiti

A hands-on GraphRAG course and reference repository (December 2026 standard): PDF/CSV/Text → Knowledge Graph → Hybrid Retrieval → LangGraph Routing / Global Community Search / Bi-Temporal Agent Memory.

---

## Architecture (Main Pipeline)

```
PDF → PyMuPDF Loader → Text Chunks
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
     OpenAI Embeddings         LLMGraphTransformer (langchain-neo4j)
     Neo4j Vector Index         Neo4j Property Graph
              │                           │
              └─────────────┬─────────────┘
                            ▼
                   EnsembleRetriever (RRF)
                            │
                   LangGraph Router
                   ├── simple     → Vector Search
                   ├── relational → Read-Only Text-to-Cypher
                   └── complex    → Hybrid (both)
                            │
                       GPT-4o Answer
```

December 2026 also adds Neo4j's official **`neo4j-graphrag` 1.24** SDK (`HybridCypherRetriever`, `Text2CypherRetriever`, `ToolsRetriever`, `SimpleKGPipeline`) as the production-first alternative to hand-written retrieval classes.

---

## Stack (December 2026)

| Component | Library |
|-----------|---------|
| Graph Extraction | `langchain-neo4j` — `LLMGraphTransformer` (moved from `langchain-experimental`) |
| Official GraphRAG SDK | `neo4j-graphrag` 1.24 — `HybridCypherRetriever`, `Text2CypherRetriever`, `ToolsRetriever` |
| Graph Storage | `langchain-neo4j` — `Neo4jGraph` + `neo4j` 6.4 driver |
| Vector Index | `langchain-neo4j` — `Neo4jVector` (vector + BM25 hybrid) |
| Retrieval Fusion | `langchain-classic` — `EnsembleRetriever` (RRF) |
| Workflow | `langgraph` 1.3 — `StateGraph` with conditional routing |
| Community GraphRAG | `llama-index` 0.14.26 — `PropertyGraphIndex` + `igraph` / `leidenalg` |
| Temporal Memory | `graphiti-core[falkordb]` 0.32.1 + FalkorDB 1.8 |
| Evaluation | `ragas` 0.4.4 (`ragas.metrics.collections`), `deepeval` 4.3 |
| LLM | `langchain-openai` / `openai` 3.x — `gpt-4.1-mini` (extraction), `gpt-4o` (generation) |

---

## Setup

**1. Install dependencies (recommended: `uv`)**
```bash
uv sync
```
This installs the locked stack into `.venv` and applies the `neo4j>=6.3.1,<7` override in `pyproject.toml` (required because `llama-index-graph-stores-neo4j` 0.9.0 still declares `neo4j<6` in its metadata, though it only uses driver APIs unchanged in 6.x).

If you use `pip` instead:
```bash
pip install -r requirements.txt
```

**2. Configure `.env`**
```bash
cp .env.example .env
```
Fill in `OPENAI_API_KEY`, `NEO4J_URI`, `NEO4J_USERNAME`, and `NEO4J_PASSWORD`.

**3. Start a graph database**

- **Neo4j 2025.x / 2026.x** (required for vector + full-text indexes; 2026.01+ adds native `SEARCH` in-index vector filtering):
  ```bash
  docker run --name neo4j -p 7474:7474 -p 7687:7687 \
    -e NEO4J_AUTH=neo4j/password neo4j:latest
  ```
  Or use [Neo4j AuraDB](https://neo4j.com/cloud/aura/) (free tier).
- **Optional — FalkorDB** (for the Graphiti temporal-memory demo):
  ```bash
  docker run --name falkordb -p 6379:6379 falkordb/falkordb:latest
  ```

**4. Add course PDFs (optional)**

`data/` is git-ignored. Place `Understanding_Climate_Change.pdf` or `attention_is_all_you_need.pdf` in `data/`, or use the built-in in-memory documents in `Getting_Started_GraphRAG.ipynb` and `extras/kg_from_documents.ipynb`.

---

## Course Sequence

| # | Notebook | Level | Focus |
|---|----------|-------|-------|
| 0 | `extras/graph_databases_fundamentals.ipynb` | Beginner | Nodes/edges, Neo4j + APOC, Cypher CRUD, Movie KG, multi-hop AI KG |
| 0b | `neo4j_browser_guide.md` / `extras/csv_to_kg.py` | Beginner | Browser walkthrough and standalone CSV → Neo4j loader |
| 1 | `Getting_Started_GraphRAG.ipynb` | Beginner | `LLMGraphTransformer` quick-start + `neo4j-graphrag` Text2Cypher Q&A |
| 2 | `extras/kg_from_documents.ipynb` | Intermediate | PDF/Text/JSON → schema-constrained extraction → 3-stage entity deduplication → KG quality metrics |
| 3 | `graphrag_langchain.ipynb` | Intermediate | **Main session**: Hybrid retrieval, RRF ensemble, LangGraph router, `ToolsRetriever`, RAGAS eval |
| 4 | `extras/graphrag_llamaindex.ipynb` | Intermediate | `PropertyGraphIndex`, hierarchical Leiden communities, Local / Global / Hybrid query engine |
| 5 | `Falkordb_Graphiti_Demo26.ipynb` | Advanced | Bi-temporal GraphRAG / agent memory (`valid_at` / `invalid_at`) with Graphiti + FalkorDB |

**Reference guides**
- `extras/database_evolution_guide.md` — Relational → NoSQL → Graph narrative and decision framework
- `graphrag_ontologies.md` — Production domain ontologies (Financial & Social Media) with Mermaid diagrams
- `extras/GraphRAG_Complete_Guide.md` — Research background, Local/Global/DRIFT/LazyGraphRAG, pros/cons, benchmarks

---

## December 2026 Migration Notes

- **`LLMGraphTransformer`**: import from `langchain_neo4j`, not `langchain_experimental`.
- **LangChain 1.x**: legacy chains/retrievers (`EnsembleRetriever`, `GraphCypherQAChain` base) live in `langchain-classic`; core interfaces (`BaseRetriever`, `Document`) live in `langchain-core`.
- **RAGAS v1**: import metrics from `ragas.metrics.collections` (`Faithfulness`, `AnswerRelevancy`) instead of `ragas.metrics`.
- **Leiden clustering**: `igraph` + `leidenalg` replaces unmaintained `graspologic` (which pinned `numpy<2` and `python<3.13`).
- **Graphiti**: pinned to `>=0.32.1` (patches CVE-2026-32247 in `<0.28.2`); use `await graphiti.search_()` rather than private `graphiti._search()`.
- **GPT-5 reasoning models**: reject `temperature=0` and `max_tokens`; use default `temperature=1`, `max_completion_tokens`, and `reasoning_effort="low"`.

---

## Requirements

- Python ≥ 3.12 (`.python-version`: `3.12`)
- Neo4j server 2025.x / 2026.x or AuraDB
- OpenAI API key

---

*KrishAI Technologies — Senior AI Consultant | Updated December 2026*
