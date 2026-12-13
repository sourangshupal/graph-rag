# 📊 GraphRAG: The Complete Research & Implementation Guide

> **A comprehensive reference for AI practitioners, researchers, and engineers building next-generation RAG systems with Knowledge Graphs.**

---

## Table of Contents

1. [What Is GraphRAG?](#what-is-graphrag)
2. [Why People Are Adopting GraphRAG](#why-people-are-adopting-graphrag)
3. [How GraphRAG Works](#how-graphrag-works)
4. [GraphRAG vs. Vector RAG — Deep Comparison](#graphrag-vs-vector-rag)
5. [When to Use GraphRAG](#when-to-use-graphrag)
6. [When NOT to Use GraphRAG](#when-not-to-use-graphrag)
7. [Pros & Cons](#pros--cons)
8. [Graph DB vs. Vector DB — Which Is Better?](#graph-db-vs-vector-db)
9. [How It Is Helpful — Real-World Use Cases](#how-it-is-helpful)
10. [Architecture Patterns](#architecture-patterns)
11. [Key Libraries & Ecosystem (2026)](#key-libraries--ecosystem-2026)
12. [Research Papers & References](#research-papers--references)
13. [Summary Decision Matrix](#summary-decision-matrix)

---

## What Is GraphRAG?

**GraphRAG** (Graph Retrieval-Augmented Generation) is an advanced RAG architecture that augments the standard LLM retrieval pipeline by incorporating **Knowledge Graphs** alongside (or instead of) pure vector similarity search.

Introduced formally by **Microsoft Research in April 2024** (Edge et al., arXiv:2404.16130), GraphRAG addresses two fundamental failures of baseline vector RAG:

1. **"Connecting the dots" failure** — when answering a question requires traversing disparate pieces of information through their shared attributes to synthesize new insights.
2. **"Holistic understanding" failure** — when queries ask for aggregated or thematic answers over an entire dataset (e.g., *"What are the top 5 themes in the data?"*), which vector search fundamentally cannot do.

### Core Idea

```
Documents → Entity & Relationship Extraction → Knowledge Graph (Neo4j)
                                                        ↓
User Query → Graph Traversal + Optional Vector Search → LLM → Answer
```

Instead of treating documents as isolated vector chunks, GraphRAG represents your data as **nodes (entities)** and **edges (relationships)**, enabling multi-hop reasoning, community detection, and structural context that flat vector embeddings cannot capture.

---

## Why People Are Adopting GraphRAG

### 1. Failure of Baseline RAG on Complex Questions

Baseline RAG embeds text chunks and retrieves the top-K most semantically similar results. This approach fails when:

- The answer requires **connecting information across multiple documents**.
- The query is about **relationships** rather than keyword proximity.
- Questions are **global/aggregate** in nature (*"What are the main themes?"*, *"How is X related to Y?"*).

Microsoft Research demonstrated this clearly: when asked *"What are the top 5 themes in the dataset?"*, baseline RAG returned irrelevant results because vector search finds similar text, not themes. GraphRAG answered correctly by detecting graph communities and summarizing them.

### 2. Quantified Performance Improvements

- **3x accuracy improvement** across 43 business questions (Data.world benchmark).
- **26–97% fewer tokens** required vs. alternative approaches (Microsoft Research).
- **GraphRAG consistently outperforms** vanilla RAG on complex reasoning and contextual summarization (GraphRAG-Bench, 2025).
- **92% Cypher query accuracy** on Spider-Graph benchmarks — 3x better than vector-only retrieval on relational tasks (2025 GraphML Summit).

### 3. Enterprise Explainability Requirements

In regulated industries (finance, healthcare, legal), organizations need to **explain** why an answer was given. Graph relationships provide a clear, auditable reasoning chain: *"This answer came from Entity A → connected to Entity B via RELATIONSHIP C."*

### 4. Multi-hop Reasoning

GraphRAG enables traversal across multiple relationship hops:
- *"Who are the colleagues of the author of the paper that cites study X?"*  
- Pure vector search cannot reason across these entity chains.

### 5. Google Validated This Years Ago

The GraphRAG Manifesto (Neo4j, 2024) draws a compelling parallel: Google broke through the ceiling of keyword-only web search by adding **PageRank** — knowledge about *how documents relate to each other*. AI is now going through the same evolution, where structure + statistics beats statistics alone.

---

## How GraphRAG Works

### Indexing Phase

```
Raw Documents
    │
    ▼
Text Chunking (TextUnit segmentation)
    │
    ▼
LLM-based Entity & Relationship Extraction
    │
    ├─── Entities → Nodes (PERSON, ORG, CONCEPT, EVENT...)
    └─── Relationships → Edges (WORKED_AT, CAUSED, RELATED_TO...)
         │
         ▼
    Knowledge Graph (Neo4j)
         │
         ├─── Vector Index (on node properties / text chunks)
         └─── Community Detection (Leiden Algorithm)
                    │
                    ▼
              Community Summaries (LLM-generated)
```

### Query Phase

```
User Query
    │
    ├─── Local Search: Entity recognition → Graph traversal (k-hops) → Context assembly
    │
    ├─── Global Search: Community summaries → Partial responses → Final synthesis
    │
    └─── Hybrid Search: Vector similarity + Graph traversal (combined)
         │
         ▼
    LLM → Grounded, explainable answer
```

### Four Retrieval Modes (Microsoft GraphRAG — December 2026)

| Mode | Best For | Mechanism |
|------|----------|-----------|
| **Local Search** | Specific entity questions | Entity recognition → neighborhood traversal |
| **Global Search** | Thematic, aggregate questions | Community summaries → map-reduce synthesis |
| **DRIFT Search** | Complex multi-hop questions | Dynamic Reasoning and Inference with Flexible Traversal: blends global community context with local entity follow-ups |
| **Basic Search** | Simple factual lookups | Standard top-K vector search |

> **Cost note (LazyGraphRAG)**: Full GraphRAG indexing requires many LLM extraction + summary calls. Microsoft's **LazyGraphRAG** defers expensive LLM work to query time, cutting indexing cost to ~0.1% of full GraphRAG while matching or beating global/local quality on complex queries.

---

## GraphRAG vs. Vector RAG

### Conceptual Difference

| Dimension | Vector RAG | GraphRAG |
|-----------|------------|----------|
| **Data model** | Flat chunks → embeddings | Nodes + Edges + Properties |
| **Retrieval signal** | Semantic similarity (cosine distance) | Structural traversal + semantic |
| **Relationship handling** | Implicit, buried in text | Explicit, queryable |
| **Multi-hop reasoning** | ❌ Not supported natively | ✅ Native (k-hop traversal) |
| **Aggregate/global queries** | ❌ Fails on "what are all themes" | ✅ Community summaries handle this |
| **Explainability** | ❌ Black-box similarity | ✅ Graph path is auditable |
| **Hallucination rate** | Higher | Lower (grounded in explicit facts) |
| **Setup complexity** | Low | High |
| **Indexing cost** | Low–Medium | High (LLM extraction + graph build) |
| **Query latency** | Fast | Slower (graph traversal overhead) |
| **Scalability** | High | Moderate–High (Neo4j scales well) |
| **Update/incremental** | Easy | Complex (graph must be updated) |

### What Vector RAG is Good At

- Simple factual retrieval: *"What does the contract say about termination?"*
- Semantic search within a document collection.
- High-throughput, low-latency applications.
- When data has no inherent relational structure.

### What GraphRAG Adds

- **Relational reasoning**: *"How does policy X relate to regulation Y via intermediary Z?"*
- **Thematic discovery**: *"What are the key themes across 10,000 research papers?"*
- **Connected data**: fraud detection, supply chain, organizational knowledge.
- **Explainability**: Show the exact path through the knowledge graph.

### Hybrid is the Practical Answer

Most production systems use **Hybrid GraphRAG** — combining vector similarity (semantic) with graph traversal (structural). Neo4j supports both natively: `search_type="hybrid"` combines vector + keyword indexes. LangChain's `EnsembleRetriever` can merge graph + vector results, showing +15% F1 improvement vs. either alone.

```
Query
  ├── Vector Index → Top-K semantically similar chunks
  └── Graph Traversal → Structurally related entities
           ↓
    EnsembleRetriever (merge + re-rank)
           ↓
    LLM Context Window → Answer
```

---

## When to Use GraphRAG

✅ **Use GraphRAG when your use case has:**

- **Highly interconnected data**: org charts, research citations, medical records, supply chains, financial networks.
- **Multi-hop questions**: *"Who collaborated with the author who influenced the policy that affects company X?"*
- **Aggregate/global questions**: *"What are the main regulatory themes across all EU compliance documents?"*
- **Explainability requirements**: Legal, healthcare, finance, auditing.
- **Entity-centric queries**: Questions about specific people, orgs, events and how they relate.
- **Long documents with cross-references**: Reports, contracts, research papers.
- **Fraud detection**: Pattern detection across transaction graphs.

---

## When NOT to Use GraphRAG

❌ **Avoid or deprioritize GraphRAG when:**

- **Simple, direct Q&A**: User asks for a specific fact from a short document — vector search is faster and cheaper.
- **Unstructured, unconnected content**: Blog posts, marketing copy with no entity relationships.
- **Tight latency requirements**: Real-time chat bots where <200ms is required — graph traversal adds overhead.
- **Limited engineering resources**: GraphRAG requires significant setup, schema design, and maintenance.
- **Small document sets**: The complexity overhead rarely pays off for <50 documents.
- **Cost constraints**: Entity extraction at indexing time requires many LLM calls — expensive at scale.

---

## Pros & Cons

### ✅ Pros

1. **Superior on complex, relational queries** — handles multi-hop, thematic, and aggregate questions.
2. **Dramatically reduces hallucinations** — LLM is grounded in explicit facts (nodes/edges), not fuzzy similarity.
3. **Explainable & auditable** — reasoning paths through the graph can be shown to end users or auditors.
4. **Context-rich retrieval** — graph traversal provides richer context than top-K chunks.
5. **Handles global understanding** — community summaries enable dataset-level insights.
6. **Combines with vectors** — hybrid retrieval gets the best of both worlds.
7. **Persistent, updatable knowledge base** — the knowledge graph grows incrementally.
8. **Industry validated** — Microsoft, Lyft, LinkedIn, and major enterprises use it in production.
9. **Token efficiency** — Microsoft Research found 26–97% fewer tokens needed vs. naive approaches.
10. **Schema flexibility** — property graphs support heterogeneous, evolving schemas.

### ❌ Cons

1. **Higher indexing cost** — LLM-based entity extraction is expensive (many API calls during build phase).
2. **Complex to build & maintain** — requires graph schema design, Cypher query knowledge, and NER pipelines.
3. **Slower queries** — graph traversal (BFS/DFS across hops) is inherently slower than ANN vector search.
4. **Entity extraction quality is critical** — poor extraction leads to noisy, unhelpful graphs.
5. **Schema design is hard** — choosing the right node types and relationship types requires domain expertise.
6. **Graph quality degrades over time** — entities drift, relationships become stale, deduplication is hard.
7. **Incremental updates are complex** — adding new documents requires re-extraction and graph reconciliation.
8. **Overkill for simple use cases** — significant engineering overhead for problems vector RAG solves easily.
9. **Steep learning curve** — teams need both LLM and graph database expertise.
10. **Community detection is expensive** — running Leiden algorithm on large graphs takes time.

---

## Graph DB vs. Vector DB — Which Is Better?

### The Short Answer: **Neither — they solve different problems. Use both.**

| Criterion | Graph DB (Neo4j) | Vector DB (Pinecone, Weaviate, Zilliz/Milvus) |
|-----------|------------------|------------------------------------------------|
| **Primary purpose** | Model relationships between entities | Store and search high-dimensional embeddings |
| **Query type** | Structural/relational traversal | Approximate nearest neighbor (ANN) search |
| **Best for** | Connected, relational data | Semantic similarity over unstructured text |
| **Scalability** | Excellent for connected data | Excellent for large embedding collections |
| **Query language** | Cypher (Neo4j), Gremlin | Custom SDK / REST API |
| **Latency** | Higher for complex traversals | Very low (optimized HNSW/FAISS indexes) |
| **Native vectors** | Neo4j has built-in vector index (v5.11+) | Core capability |
| **Explainability** | High (paths are readable) | Low (cosine scores, no interpretability) |
| **Schema** | Semi-structured (property graph) | Schema-less (just embeddings + metadata) |
| **Hallucination reduction** | High (explicit facts) | Moderate (semantic proximity ≠ factual accuracy) |

### Neo4j's Unique Advantage in 2026

Neo4j now supports **both** graph traversal AND native vector indexes, making it the go-to database for GraphRAG:

- `Neo4jVector.from_existing_graph()` with `search_type="hybrid"` enables vector + keyword + graph retrieval from a single database.
- Eliminates the need to sync two separate databases.
- Property graph model supports richer metadata than flat vector stores.

### Recommendation for GraphRAG

```
Production GraphRAG Stack (2026):
├── Neo4j (graph + vector) ← primary knowledge store
├── Optional: Zilliz/Milvus ← for high-scale pure vector search layer
└── Redis ← caching layer for repeated graph queries
```

---

## How It Is Helpful — Real-World Use Cases

### 1. Healthcare & Biomedical Research
- Map drug → gene → disease → clinical trial relationships.
- Answer: *"What drugs target the BRCA2 pathway that have completed Phase 3 trials?"*
- Multi-hop traversal across PubMed, clinical trial databases, and drug ontologies.

### 2. Financial Services & Fraud Detection
- Model transaction → account → entity → organization graphs.
- Detect circular payment fraud, shell company networks.
- FinGraph Solutions case study: 93% fraud detection F1 (vs 76% baseline), $2.4M ROI in 6 months.

### 3. Legal & Compliance
- Map regulation → clause → entity → obligation relationships.
- Answer: *"Which contracts have termination clauses that conflict with GDPR Article 17?"*
- Provides auditable reasoning path for legal review.

### 4. Enterprise Knowledge Management
- Org charts, project relationships, expertise networks.
- Answer: *"Who in our organization has worked on RAG projects with AWS clients?"*
- Cross-references HR, project management, and CRM data.

### 5. Scientific Literature Analysis
- Citation networks, co-authorship graphs, concept relationships.
- Answer: *"What are the emerging themes in LLM alignment research over the past 3 years?"*
- GraphRAG's community summaries handle this naturally.

### 6. Supply Chain Intelligence
- Supplier → component → manufacturer → distributor relationships.
- Identify single points of failure, multi-tier supplier risks.

### 7. DevOps & Security
- Infrastructure graphs: service → dependency → vulnerability relationships.
- Answer: *"Which services are affected if the authentication microservice fails?"*

---

## Architecture Patterns

### Pattern 1: Pure GraphRAG (Entity-Centric)
```
PDF → Chunking → LLM Entity Extraction → Neo4j Graph
                                                ↓
Query → NER → Cypher Traversal → Context → LLM → Answer
```
Best for: Highly relational data, compliance, medical records.

### Pattern 2: Hybrid GraphRAG (Most Common in Production)
```
PDF → Chunks → Embeddings → Neo4jVector (vector index)
             → Entity Extraction → Neo4j (graph)
                                        ↓
Query → [Vector Search ∥ Graph Traversal] → EnsembleRetriever → LLM
```
Best for: General enterprise knowledge bases.

### Pattern 3: Microsoft GraphRAG (Community-Based)
```
Corpus → TextUnits → Entity/Relationship Extraction → Knowledge Graph
                                                            ↓
                                              Leiden Community Detection
                                                            ↓
                                             LLM Community Summaries
                                                            ↓
Global Query → Summary Aggregation → Final LLM Synthesis → Answer
Local Query  → Entity Neighborhood → Context Assembly → Answer
```
Best for: Large datasets with thematic/global questions.

### Pattern 4: Agentic GraphRAG (LangGraph / LlamaIndex Workflows)
```
Query → Conditional Router
          ├── Simple? → Vector Search → LLM
          └── Complex? → Decomposer → Sub-queries
                              ↓
                    [Graph Traversal + Vector Search]
                              ↓
                    LangGraph State Machine → Agent → Final Answer
```
Best for: Complex, multi-step queries requiring dynamic routing.

---

## Key Libraries & Ecosystem (December 2026)

### Core Dependencies

```bash
# Preferred: uv sync (applies neo4j>=6.3.1,<7 override for llama-index-graph-stores-neo4j)
uv sync

# Or via pip:
pip install "langchain>=1.6.0,<2" "langchain-core>=1.9.4,<2" "langchain-classic>=1.1.0,<2"
pip install "langchain-neo4j>=0.11.0,<1" "langchain-openai>=1.8.9,<2" "langgraph>=1.3.3,<2"
pip install "neo4j>=6.3.1,<7" "neo4j-graphrag[openai,experimental]>=1.24.0,<2"
pip install "llama-index>=0.14.26,<1" "llama-index-graph-stores-neo4j>=0.9.0,<1"
pip install "igraph>=1.0.0,<2" "leidenalg>=0.12.0,<1" "networkx>=3.6.1"
pip install "graphiti-core[falkordb]>=0.32.1,<1"  # Patches CVE-2026-32247 (<0.28.2)
pip install "pypdf>=6.19.0" "pymupdf>=2.2" "unstructured[all-docs]>=0.27.39"
pip install "ragas>=0.4.4,<1" "deepeval>=4.3.7,<5"
pip install "yfiles-jupyter-graphs>=2.0.0"
```

### LangChain & Official Neo4j Components

| Component | Role |
|-----------|------|
| `LLMGraphTransformer` (`langchain_neo4j`) | Extracts entities/relationships from text using LLM (moved out of `langchain-experimental`) |
| `Neo4jGraph` | Graph database connection and schema introspection |
| `Neo4jVector` | Vector + BM25 hybrid search on Neo4j |
| `neo4j_graphrag.retrievers.VectorCypherRetriever` | Vector search + Cypher neighborhood expansion |
| `neo4j_graphrag.retrievers.HybridCypherRetriever` | Vector + BM25 search + Cypher neighborhood expansion |
| `neo4j_graphrag.retrievers.Text2CypherRetriever` | Natural language → read-only Cypher → Answer |
| `neo4j_graphrag.retrievers.ToolsRetriever` | Exposes multiple retrievers as LLM tools (`convert_to_tool()`) |
| `GraphCypherQAChain` | Legacy LangChain Classic chain wrapper (kept for backward compatibility) |
| `LangGraph` (`StateGraph`) | Stateful, deterministic agentic workflow orchestration |
| `EnsembleRetriever` (`langchain_classic`) | RRF merge of graph + vector results |

### Ecosystem Status Notes (December 2026)

- **Microsoft `graphrag`**: v3.3.0 (Oct 2026) is in maintenance mode (security/bug fixes only). Use it for the reference architecture (Local / Global / DRIFT / Basic); LazyGraphRAG remains the low-cost research direction.
- **Temporal / Agent Memory**: `graphiti-core` 0.32.1 + FalkorDB 1.8 provides bi-temporal knowledge graphs (`valid_at` / `invalid_at`) for streaming facts and agent memory.
- **Neo4j 2026.01+**: supports native in-index vector pre-filtering via the Cypher `SEARCH` clause with `filterable_properties`.
- **Community Detection**: `igraph` + `leidenalg` replaces unmaintained `graspologic` (which pinned `numpy<2` and `python<3.13`).

### LlamaIndex Key Components

| Component | Role |
|-----------|------|
| `PropertyGraphIndex` | Core graph index abstraction |
| `Neo4jPropertyGraphStore` | Neo4j backend for PropertyGraph |
| `SchemaLLMPathExtractor` | Schema-constrained entity extraction |
| `ImplicitPathExtractor` | Schema-free extraction |
| `GraphRAGStore` | Extended store with community detection |
| `GraphRAGQueryEngine` | GraphRAG-specific query engine |

---

## Research Papers & References

### Primary Research Papers

1. **"From Local to Global: A Graph RAG Approach to Query-Focused Summarization"**
   - **Authors**: Darren Edge, Ha Trinh, Newman Cheng, Joshua Bradley, et al. (Microsoft Research)
   - **Published**: arXiv:2404.16130 (April 2024, updated February 2025)
   - **Key Findings**: GraphRAG shows substantial improvements over baseline RAG in comprehensiveness and diversity for global sensemaking questions over 1M token datasets.
   - **Link**: https://arxiv.org/abs/2404.16130
   - **Code**: https://github.com/microsoft/graphrag

2. **"Graph Retrieval-Augmented Generation: A Survey"**
   - **Published in**: ACM Transactions on Information Systems (2024)
   - **DOI**: https://dl.acm.org/doi/10.1145/3777378
   - **Key Findings**: First comprehensive survey of GraphRAG methodologies, categorizing them into G-Indexing, G-Retrieval, and G-Generation stages.

3. **"GraphRAG on Technical Documents: Impact of Knowledge Graph Schema"**
   - **Published**: TGDK (Transactions on Graph Data and Knowledge), 2024
   - **DOI**: https://drops.dagstuhl.de/entities/document/10.4230/TGDK.3.2.3
   - **Key Findings**: Domain-specific schema extracts ~10% more entities; produces most factually correct answers with fewest hallucinations vs. schema-less approaches.

4. **"RAGAS: Automated Evaluation of Retrieval Augmented Generation"**
   - **Authors**: Shahul Es, Jithin James, Luis Espinosa-Anke, Steven Schockaert
   - **arXiv**: 2309.15217 (2023)
   - **Relevance**: Standard evaluation framework used to benchmark GraphRAG vs. vector RAG.

5. **"A Survey on Evaluation of Large Language Models"**
   - **Authors**: Yupeng Chang et al.
   - **Published**: ACM Transactions on Intelligent Systems and Technology, 15(3):1-45 (2024)
   - **DOI**: https://doi.org/10.1145/3641289

### Industry References

6. **Neo4j GraphRAG Manifesto** (2024/2025)
   - https://neo4j.com/blog/genai/graphrag-manifesto/
   - Comprehensive practitioner guide on why GraphRAG will supersede pure vector RAG.

7. **Microsoft GraphRAG Official Documentation**
   - https://microsoft.github.io/graphrag/
   - Open-source implementation with local and global search modes.

8. **Weaviate: Exploring RAG and GraphRAG**
   - https://weaviate.io/blog/graph-rag
   - Practical hybrid RAG implementation guide.

9. **IBM: What is GraphRAG?**
   - https://www.ibm.com/think/topics/graphrag
   - Enterprise perspective on GraphRAG adoption.

10. **LlamaIndex GraphRAG V2 Cookbook**
    - https://docs.llamaindex.ai/en/stable/examples/cookbooks/GraphRAG_v2/
    - Official reference implementation with community detection via Leiden algorithm.

### Benchmarks & Datasets

- **VIINA Dataset** — Used in Microsoft GraphRAG paper; complex real-world news articles.
- **GraphRAG-Bench (2025)** — Confirms GraphRAG outperforms on complex reasoning; gap narrows for simple retrieval.
- **Spider-Graph** — 92% Cypher generation accuracy with LangChain + Neo4j (2025 GraphML Summit).
- **Data.world Benchmark** — 3x accuracy improvement across 43 business questions.

---

## Summary Decision Matrix

```
┌─────────────────────────────────────────────────────────────────┐
│                    GRAPHRAG DECISION GUIDE                       │
├──────────────────────────┬──────────────────────────────────────┤
│ YOUR USE CASE            │ RECOMMENDATION                        │
├──────────────────────────┼──────────────────────────────────────┤
│ Simple Q&A / chatbot     │ ✅ Vector RAG (faster, cheaper)       │
│ Document summarization   │ ✅ Vector RAG                         │
│ Entity relationship Q&A  │ ✅ GraphRAG                           │
│ Fraud / anomaly detection│ ✅ GraphRAG                           │
│ Compliance & audit trails│ ✅ GraphRAG                           │
│ Global thematic queries  │ ✅ GraphRAG (community summaries)     │
│ Multi-hop reasoning      │ ✅ GraphRAG                           │
│ Real-time chat (<200ms)  │ ✅ Vector RAG or Hybrid               │
│ Large enterprise KB      │ ✅ Hybrid GraphRAG (graph + vector)   │
│ Research literature      │ ✅ GraphRAG (citation networks)       │
│ Product catalog search   │ ✅ Vector RAG                         │
│ Knowledge management     │ ✅ Hybrid GraphRAG                    │
└──────────────────────────┴──────────────────────────────────────┘
```

### The Final Word

> *"The future of AI does not belong to LLMs alone, nor to symbolic systems in isolation. It belongs to hybrid architectures that combine neural language understanding with symbolic reasoning and structured knowledge. Graph databases provide memory. Knowledge graphs provide meaning. GraphRAG provides reasoning. LLMs provide language. Together, they form the foundation of next-generation, enterprise-grade AI systems."*  
> — Towards AI, 2025

**GraphRAG is not a replacement for vector RAG — it is its evolution.** For production systems handling complex, relationship-rich enterprise data, GraphRAG (particularly in hybrid form) consistently delivers superior accuracy, explainability, and coverage. The overhead is real, but for the right use case, so are the results.

---

*Document compiled from: Microsoft Research (2024), Neo4j Labs, LlamaIndex Docs, LangChain Blog, arXiv papers, ACM Transactions on Information Systems, Weaviate Blog, IBM Think, Towards AI — Updated December 2026.*
