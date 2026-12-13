# GraphRAG Class — December 2026

A focused, hands-on GraphRAG session: **Documents → Knowledge Graph → Hybrid Retrieval → Global Community Summaries** using LangChain 1.x, LangGraph, LlamaIndex, and Neo4j 2026.x.

---

## Class Materials (in teaching order)

| Order | File | Time | What you will learn |
|-------|------|------|---------------------|
| **01** | `01_kg_from_documents.ipynb` | 35–40 min | **Build the Knowledge Graph**: PDF/Text/JSON loading, chunk size trade-offs, schema-constrained `LLMGraphTransformer`, inspecting raw triples, 3-stage entity deduplication, provenance (`MENTIONED_IN`), and graph quality metrics. |
| **02** | `02_graphrag_langchain.ipynb` | 45 min | **Hybrid GraphRAG Retrieval**: Vector + BM25 search (`Neo4jVector`), entity → k-hop Cypher traversal (`GraphRetriever`), RRF fusion (`EnsembleRetriever`), LangGraph routing (simple / relational / complex), official `neo4j-graphrag` `ToolsRetriever`, and RAGAS evaluation. |
| **03** | `03_graphrag_llamaindex.ipynb` | 25–30 min | **Global GraphRAG**: `PropertyGraphIndex`, hierarchical Leiden community detection (`igraph` + `leidenalg`), LLM community summaries, and Local vs Global vs Hybrid query modes. |
| Ref | `04_graphrag_complete_guide.md` | Reference | Why Vector RAG fails, Local / Global / DRIFT / Basic search, LazyGraphRAG, pros/cons, and when to use GraphRAG. |
| Ref | `05_graphrag_ontologies.md` | Reference | Production domain ontologies (Financial Documents & Social Media) with Mermaid diagrams. |

> **Teaching tip**: Keep the focus on the **graph concepts** (ontology, entity resolution, multi-hop traversal, RRF fusion, Leiden communities) rather than LangChain/LlamaIndex boilerplate. In **02**, skip re-running Section 3 (KG Construction) if you already built the graph in **01** — start from Section 4.

---

## Setup

**1. Install dependencies (recommended: `uv`)**
```bash
uv sync
```
This creates `.venv` with the locked December 2026 stack and applies the `neo4j>=6.3.1,<7` override in `pyproject.toml` (needed because `llama-index-graph-stores-neo4j` 0.9.0 still declares `neo4j<6` in its metadata, though it uses APIs unchanged in driver 6.x).

If using `pip` instead:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**2. Configure `.env`**
```bash
cp .env.example .env
```
Fill in:
- `OPENAI_API_KEY` — your OpenAI API key
- `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD` — local Neo4j or AuraDB connection
- Optional: `MODEL_EXTRACT` (default `gpt-4.1-mini`) and `MODEL_GENERATE` (default `gpt-4o`)

**3. Start Neo4j**
- **Local Docker (Neo4j 2025.x / 2026.x)**:
  ```bash
  docker run --name neo4j -p 7474:7474 -p 7687:7687 \
    -e NEO4J_AUTH=neo4j/password neo4j:latest
  ```
  Browser UI: http://localhost:7474 (login: `neo4j` / `password`).
- **Cloud**: [Neo4j AuraDB Free](https://neo4j.com/cloud/aura/) — use the `neo4j+s://...` URI from the Aura console.

**4. Add a PDF (optional)**
- `01_kg_from_documents.ipynb` uses an in-memory Attention paper fallback if `./data/attention_is_all_you_need.pdf` is missing, so it runs out of the box.
- For `02` and `03`, place your PDF in `./data/` and set `PDF_PATH` (e.g. `data/Understanding_Climate_Change.pdf`).

---

## Key Concepts to Watch For
1. **Why vector RAG fails**: Multi-hop relationship queries (*"How does X relate to Y?"*) and corpus-wide themes (*"What are the main topics?"*).
2. **Entity deduplication**: Why `"Ashish Vaswani"` and `"A. Vaswani"` must be merged before storage or multi-hop paths break.
3. **Hybrid beats either alone**: BM25 catches exact terms, vectors catch paraphrases, and graph traversal follows explicit relationships.
4. **Explainability**: Always print the retrieved graph path / generated Cypher before the final LLM answer.

---

*KrishAI Technologies — Senior AI Consultant | December 2026*
