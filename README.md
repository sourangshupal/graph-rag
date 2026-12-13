<div align="center">

# 🕸️ GraphRAG: From Documents to Knowledge Graphs

**A hands-on, production-oriented GraphRAG curriculum built on LangChain 1.x, LangGraph, LlamaIndex, and Neo4j 2026.x.**

[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-1.6-1C3C3C?logo=langchain&logoColor=white)](https://python.langchain.com/)
[![Neo4j](https://img.shields.io/badge/Neo4j-2026.x-4581C3?logo=neo4j&logoColor=white)](https://neo4j.com/)
[![LlamaIndex](https://img.shields.io/badge/LlamaIndex-0.14.26-7C3AED)](https://docs.llamaindex.ai/)
[![GraphRAG SDK](https://img.shields.io/badge/neo4j--graphrag-1.24-F97316)](https://neo4j.com/docs/neo4j-graphrag-python/)
[![Branch](https://img.shields.io/badge/Branch-GraphRAG-22C55E)](https://github.com/sourangshupal/graph-rag/tree/GraphRAG)

[Overview](#-overview) · [Curriculum](#️-class-curriculum) · [Quickstart](#-quickstart) · [Notebooks](#-notebook-walkthrough) · [Troubleshooting](#-troubleshooting)

</div>

![GraphRAG Architecture](assets/graphrag_pipeline.png)

---

## 📖 Overview

Traditional vector RAG retrieves text chunks by semantic similarity — and struggles the moment a question requires **connecting the dots across entities** (*"How does X relate to Y via Z?"*) or **summarizing an entire corpus** (*"What are the main themes in this document?"*).

This repository walks through **GraphRAG (Graph Retrieval-Augmented Generation)** end-to-end: extracting structured knowledge graphs from unstructured documents, combining graph traversal with vector + keyword search, and clustering entities into thematic communities for global sensemaking.

> [!NOTE]
> **Focus on the graph, not the framework plumbing.** Every notebook is designed to teach ontology design, entity resolution, multi-hop traversal, reciprocal rank fusion, and Leiden communities — using the **December 2026** stable library stack.

---

## 🗺️ Class Curriculum

```mermaid
flowchart LR
    A["📄 Raw Documents<br/>PDF · Text · JSON"] --> B["01 · Build the KG<br/>Extract → Deduplicate → Neo4j"]
    B --> C["02 · Hybrid Retrieval<br/>Vector + BM25 + k-Hop Cypher"]
    C --> D["03 · Global GraphRAG<br/>Leiden Communities → Summaries"]
    D --> E["🧠 Grounded, Explainable<br/>LLM Answers"]
```

| # | File | Duration | Core Focus |
|---|------|----------|------------|
| **01** | [`01_kg_from_documents.ipynb`](01_kg_from_documents.ipynb) | 35–40 min | **Knowledge Graph Construction** — chunking trade-offs, schema-constrained `LLMGraphTransformer`, inspecting raw triples, 3-stage entity deduplication, provenance, and graph quality metrics. |
| **02** | [`02_graphrag_langchain.ipynb`](02_graphrag_langchain.ipynb) | 45 min | **Hybrid Retrieval & Routing** — `Neo4jVector` (vector + BM25), k-hop `GraphRetriever`, `EnsembleRetriever` (RRF), LangGraph router, official `neo4j-graphrag` `ToolsRetriever`, and RAGAS evaluation. |
| **03** | [`03_graphrag_llamaindex.ipynb`](03_graphrag_llamaindex.ipynb) | 25–30 min | **Global GraphRAG** — `PropertyGraphIndex`, hierarchical Leiden community detection (`igraph` + `leidenalg`), LLM community summaries, and Local vs Global vs Hybrid query modes. |
| 📚 | [`04_graphrag_complete_guide.md`](04_graphrag_complete_guide.md) | Reference | Why vector RAG fails, Local / Global / DRIFT / Basic search, LazyGraphRAG, pros/cons, and decision matrix. |
| 📚 | [`05_graphrag_ontologies.md`](05_graphrag_ontologies.md) | Reference | Production domain ontologies for Financial Documents and Social Media with Mermaid diagrams. |

> [!TIP]
> **Zero manual resets:** All three notebooks reset the Neo4j database automatically before building their graph, so you can run `01 → 02 → 03` back-to-back without opening the Neo4j console:
> - **01** clears the DB in Cell 4 (builds the ML/Attention-paper graph).
> - **02** clears the DB right after connecting (set `RESET_DATABASE = True` in the reset cell; set it to `False` if you want to reuse an existing graph and skip Section 3).
> - **03** clears the DB in Cell 7 to avoid LangChain/LlamaIndex `:__Entity__` schema collisions.

---

## 🛠️ Tech Stack (December 2026)

| Layer | Library / Version | Role |
|-------|-------------------|------|
| **Graph Extraction** | `langchain-neo4j` ≥ 0.11 | `LLMGraphTransformer` for schema-constrained entity & relationship extraction |
| **Official GraphRAG SDK** | `neo4j-graphrag` ≥ 1.24 | `HybridCypherRetriever`, `Text2CypherRetriever`, `ToolsRetriever`, `SimpleKGPipeline` |
| **Graph Database** | `neo4j` ≥ 6.3 (Neo4j 2025.x / 2026.x) | Property graph storage, Cypher traversal, vector + full-text indexes |
| **Hybrid Retrieval** | `langchain-classic` ≥ 1.1 | `EnsembleRetriever` with Reciprocal Rank Fusion (RRF) |
| **Workflow Routing** | `langgraph` ≥ 1.3 | `StateGraph` conditional routing (simple / relational / complex) |
| **Community GraphRAG** | `llama-index` ≥ 0.14.26 | `PropertyGraphIndex` + `SchemaLLMPathExtractor` |
| **Community Detection** | `igraph` ≥ 1.0 + `leidenalg` ≥ 0.12 | Hierarchical Leiden clustering (replaces unmaintained `graspologic`) |
| **Evaluation** | `ragas` ≥ 0.4.4 · `deepeval` ≥ 4.3 | Reference-free Faithfulness and Answer Relevancy |
| **Models** | OpenAI `gpt-4.1-mini` · `gpt-4o` | Cost-efficient extraction (`gpt-4.1-mini`) + synthesis (`gpt-4o`) |

---

## 🚀 Quickstart

### 1. Prerequisites

- **Python ≥ 3.12** (pinned in `.python-version`)
- **[`uv`](https://docs.astral.sh/uv/getting-started/installation/)** (recommended) or `pip`
- **Docker** (for local Neo4j) or a free **[Neo4j AuraDB](https://neo4j.com/cloud/aura/)** instance
- An **[OpenAI API key](https://platform.openai.com/api-keys)**

### 2. Clone the Repository

```bash
git clone --branch GraphRAG https://github.com/sourangshupal/graph-rag.git
cd graph-rag
```

### 3. Install Dependencies

**Option A — `uv` (recommended, uses the locked `uv.lock`)**
```bash
uv sync
```

**Option B — standard `pip` + `venv`**
```bash
python3.12 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

> [!IMPORTANT]
> `llama-index-graph-stores-neo4j` 0.9.0 still declares `neo4j<6` in its package metadata. `uv sync` automatically applies the documented `neo4j>=6.3.1,<7` override from `pyproject.toml` (LlamaIndex only uses driver APIs unchanged in 6.x). If you run `uv pip check`, you will see one informational warning for that upstream pin — it is expected and safe.

### 4. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | ✅ | — | Your OpenAI API key (`sk-...`) |
| `NEO4J_URI` | ✅ | `bolt://localhost:7687` | Local Bolt URI, or `neo4j+s://<id>.databases.neo4j.io` for AuraDB |
| `NEO4J_USERNAME` | ✅ | `neo4j` | Neo4j username |
| `NEO4J_PASSWORD` | ✅ | — | Neo4j password |
| `NEO4J_DATABASE` | ➖ | `neo4j` | Target database name |
| `MODEL_EXTRACT` | ➖ | `gpt-4.1-mini` | Model used for bulk entity/relationship extraction |
| `MODEL_GENERATE` | ➖ | `gpt-4o` | Model used for final answer synthesis |
| `LLAMA_CLOUD_API_KEY` | ➖ | *(empty)* | Optional LlamaParse key for layout-aware PDF parsing |

### 5. Start Neo4j (Choose Local Docker or Cloud)

You can run Neo4j locally with Docker **or** use **Neo4j AuraDB** in the cloud with zero local installation. All notebooks work with both — just update `NEO4J_URI` in `.env`.

<details open>
<summary><strong>☁️ Option A: Neo4j AuraDB Free (Cloud — Recommended for Students)</strong></summary>

1. Go to the **[Neo4j Aura Console](https://console.neo4j.io/)** and sign up / log in (GitHub or Google login works; no credit card required for Free).
2. Click **Create Instance** → choose **AuraDB Free** → pick a region close to you and click **Create**.
3. On the **Connection Details** screen (shown once), copy or download your credentials:
   - **Connection URI:** `neo4j+s://<your-instance-id>.databases.neo4j.io`
   - **Username:** on the current Aura console this defaults to **your instance ID** (e.g. `efa3ecda`); older instances use `neo4j`
   - **Password:** the generated password (save the `.txt` credentials file if offered)
4. Update your `.env` file using the exact values from the downloaded credentials file:
   ```env
   NEO4J_URI=neo4j+s://<your-instance-id>.databases.neo4j.io
   NEO4J_USERNAME=<from credentials file — often your instance ID>
   NEO4J_PASSWORD=<your-generated-password>
   NEO4J_DATABASE=<from credentials file — on the current Aura console, your instance ID>
   ```
   > [!IMPORTANT]
   > On the current Aura console, the default user database is named after **your instance ID** (e.g. `efa3ecda`), not `neo4j`. If `NEO4J_DATABASE` is unset or set to `neo4j` on a new instance, queries fail with `DatabaseNotFound`. Always copy `NEO4J_USERNAME` and `NEO4J_DATABASE` from your downloaded AuraDB credentials file. On macOS, if Python raises an SSL certificate error, run Jupyter with `SSL_CERT_FILE=$(uv run python -c 'import certifi; print(certifi.where())') uv run jupyter lab`.
5. Wait ~30–60 seconds until the instance status turns **Running** (green) in the console, then open **Explore** / **Query** in the Aura Console to verify connectivity (`RETURN 1;`).

AuraDB Free includes native vector indexes, full-text search, and **APOC Core** pre-installed — everything Notebooks **01–03** need.

> [!WARNING]
> **Classroom sharing tip:** Avoid having an entire class write to one shared AuraDB instance at the same time. `01_kg_from_documents.ipynb` runs `MATCH (n) DETACH DELETE n` to reset the graph, which would wipe other students' data. Have each student create their own free instance (takes ~1 minute), or use one shared AuraDB instance solely for instructor-led demos.
</details>

<details>
<summary><strong>🐳 Option B: Local Docker (Neo4j 2026.x)</strong></summary>

```bash
docker run --name neo4j -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password neo4j:latest
```
Open **Neo4j Browser** at [http://localhost:7474](http://localhost:7474) and log in with `neo4j` / `password`. Keep the default `.env` values:
```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=password
```
</details>

### 6. Sample Documents (Included in the Repo)

Both course PDFs are bundled in [`data/`](data/), so **no manual download is required** after cloning:

| File | Used in | Description |
|------|---------|-------------|
| `data/attention_is_all_you_need.pdf` | **01** | *Attention Is All You Need* (Vaswani et al., 2017) — 15-page ML research paper for schema-constrained KG extraction and entity deduplication. |
| `data/Understanding_Climate_Change.pdf` | **02**, **03** | 33-page climate-change guide matching the climate ontology and sample questions in the LangChain and LlamaIndex pipelines. |

> [!TIP]
> **Want to use your own PDF?** Drop it into `data/` and update `PDF_PATH` in Cell 3 of the notebook. Notebook 01 also has a built-in in-memory fallback if its PDF is ever missing.

### 7. Launch Jupyter

```bash
uv run jupyter lab
# or, with an activated venv:
jupyter lab
```

Open the notebooks in order: **`01` → `02` → `03`**.

---

## 📓 Notebook Walkthrough

### `01_kg_from_documents.ipynb` — Build a High-Quality Knowledge Graph
- Load **PDF**, **Markdown/Text**, and **JSON** (flattened to natural-language prose) into a unified chunk stream.
- Compare chunk sizes (512 vs 1024+ tokens) and inspect raw `GraphDocument` triples before cleaning.
- Solve the **entity fragmentation problem** (`"Ashish Vaswani"` vs `"A. Vaswani"` vs `"Vaswani et al."`) with a 3-stage pipeline: string normalization → embedding cosine similarity (≥ 0.92) → triple consolidation.
- Store in Neo4j with `baseEntityLabel=True` and `include_source=True` (`(:__Entity__)-[:MENTIONED_IN]->(:Document)`), then measure isolation rate, average degree, and hub nodes.

### `02_graphrag_langchain.ipynb` — Hybrid Retrieval & Agentic Routing
- Build a dual index on Neo4j: **vector + BM25 keyword** over source chunks, and **full-text + k-hop traversal** over graph entities.
- Merge ranked lists with `EnsembleRetriever` (60% structural / 40% semantic) using Reciprocal Rank Fusion.
- Route queries with **LangGraph**:
  - `simple` → Vector search
  - `relational` → Read-only Text-to-Cypher (with write-keyword guardrails)
  - `complex` → Hybrid ensemble
- Compare hand-written routing with Neo4j's official **`ToolsRetriever`**, which exposes `HybridCypherRetriever` and `Text2CypherRetriever` as LLM tools.
- Evaluate grounding and relevance with RAGAS (`ragas.metrics.collections`).

### `03_graphrag_llamaindex.ipynb` — Global GraphRAG with Community Summaries
- Extract typed triples with `SchemaLLMPathExtractor` and index them via `PropertyGraphIndex`.
- Export triplets to NetworkX and run **hierarchical Leiden community detection** (`igraph` + `leidenalg`).
- Generate LLM summaries per community and query in **Local**, **Global**, or **Hybrid** mode — answering corpus-wide thematic questions that top-K vector search misses.

---

## 📁 Repository Structure

```text
graph-rag/
├── 01_kg_from_documents.ipynb        # Step 1: KG construction & deduplication
├── 02_graphrag_langchain.ipynb       # Step 2: Hybrid retrieval & LangGraph routing
├── 03_graphrag_llamaindex.ipynb      # Step 3: Global GraphRAG & Leiden communities
├── 04_graphrag_complete_guide.md     # Reference: theory, modes & decision matrix
├── 05_graphrag_ontologies.md         # Reference: domain ontology templates
├── assets/
│   └── graphrag_pipeline.png         # Architecture diagram
├── data/                             # Bundled course PDFs (Attention paper + Climate guide)
├── .env.example                      # Environment template
├── pyproject.toml                    # uv project + neo4j>=6.3.1 override
├── requirements.txt                  # pip-compatible dependency list
└── uv.lock                           # Reproducible lockfile
```

---

## 🧠 Key Takeaways

1. **Garbage in, garbage out:** Entity deduplication before Neo4j storage is what makes multi-hop traversal reliable.
2. **Hybrid beats either signal alone:** BM25 finds exact terms, vectors capture paraphrases, and graph edges capture explicit relationships.
3. **Explainability is a first-class feature:** Print the generated Cypher and traversed graph paths alongside the final answer.
4. **Match the tool to the question:** Use vector RAG for simple lookups, local graph traversal for relationships, and community summaries for global themes.

---

## 🩺 Troubleshooting

<details>
<summary><strong>❌ <code>AuthenticationError: 401 - Incorrect API key provided</code></strong></summary>

Your `OPENAI_API_KEY` in `.env` is missing, expired, or revoked. Generate a new key at [platform.openai.com/api-keys](https://platform.openai.com/api-keys) and restart the Jupyter kernel after saving `.env`.
</details>

<details>
<summary><strong>❌ <code>ConnectionRefusedError: [Errno 61] Connection refused</code> on port 7687</strong></summary>

Neo4j is not running locally. Start Docker Desktop and run the `docker run --name neo4j ...` command from Step 5, or switch `NEO4J_URI` to your AuraDB `neo4j+s://` endpoint.
</details>

<details>
<summary><strong>❌ <code>FileNotFoundError: PDF not found at 'data/...'</code></strong></summary>

The sample PDFs are included in `data/` on the `GraphRAG` branch — make sure you cloned with `--branch GraphRAG` (or pulled the latest commit). If you are using your own PDF, place it inside `data/` and update `PDF_PATH` in the configuration cell.
</details>

<details>
<summary><strong>⚠️ GPT-5 reasoning models reject <code>temperature=0</code> or <code>max_tokens</code></strong></summary>

The default models (`gpt-4.1-mini` and `gpt-4o`) accept `temperature=0`. If you switch to a GPT-5 reasoning model, omit `temperature` (use default `1`), use `max_completion_tokens` instead of `max_tokens`, and set `reasoning_effort="low"` for extraction tasks.
</details>

---

## 📚 References

- **Microsoft Research:** [From Local to Global: A Graph RAG Approach to Query-Focused Summarization](https://arxiv.org/abs/2404.16130) (Edge et al., 2024)
- **Neo4j:** [GraphRAG Python Package Documentation](https://neo4j.com/docs/neo4j-graphrag-python/) · [GraphRAG Manifesto](https://neo4j.com/blog/genai/graphrag-manifesto/)
- **LangChain:** [Neo4j Integration Docs](https://python.langchain.com/docs/integrations/graphs/neo4j_cypher)
- **LlamaIndex:** [Property Graph Index Guide](https://docs.llamaindex.ai/en/stable/module_guides/indexing/lpg_index_guide/)

---

<div align="center">

Built with ❤️ by **KrishAI Technologies** · Senior AI Consultant · Updated December 2026

</div>
