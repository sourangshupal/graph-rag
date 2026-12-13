# Neo4j & Cypher: Step-by-Step Browser Guide

**KrishAI Technologies — Senior AI Consultant**

> **How to use this guide:**
> 1. Open **Neo4j Browser** (see Section 2 for setup options)
> 2. Paste each `cypher` code block into the editor at the top
> 3. Press **Ctrl+Enter** (Windows/Linux) or **Cmd+Enter** (Mac) — or click the ▶ Run button
> 4. Follow along section by section — every command builds on the last
> 5. Presenter notes are marked with 🎤 — these are talking points, not commands

---

## Table of Contents

1. [What is Neo4j?](#1-what-is-neo4j)
2. [Opening Neo4j Browser](#2-opening-neo4j-browser)
3. [Step 1 — Verify Connection](#3-step-1--verify-connection)
4. [Step 2 — CREATE Nodes](#4-step-2--create-nodes)
5. [Step 3 — CREATE Relationships](#5-step-3--create-relationships)
6. [Step 4 — MATCH & Query](#6-step-4--match--query)
7. [Step 5 — MERGE (Upsert)](#7-step-5--merge-upsert)
8. [Step 6 — UPDATE Properties](#8-step-6--update-properties-set)
9. [Step 7 — DELETE Nodes & Relationships](#9-step-7--delete-nodes-and-relationships)
10. [Step 8 — Aggregations & Count](#10-step-8--aggregations--count)
11. [Step 9 — Path Queries](#11-step-9--path-queries-advanced)
12. [Full Movie Graph Demo](#12-build-the-full-movie-graph-hands-on-demo)
13. [Cypher Quick Reference Card](#13-cypher-quick-reference-card)
14. [Next Steps](#14-next-steps)

---

## 1. What is Neo4j?

Neo4j is a **native graph database** that stores data as nodes, relationships, and properties — instead of tables and rows. It uses the **labeled property graph** (LPG) model, where every entity is a node with a label, every connection is a typed, directed relationship, and both can carry arbitrary key-value properties. You query it using **Cypher**, a declarative, pattern-matching language designed to feel like drawing the graph you want to find.

### The Labeled Property Graph Model

```
     ┌─────────────────────────────────┐
     │           NODE                  │
     │  Label:  :Person                │
     │  Props:  name = "Alice"         │
     │          age  = 30              │
     │          role = "Data Scientist"│
     └──────────────┬──────────────────┘
                    │
          RELATIONSHIP (directed)
          Type:   :WATCHED
          Props:  rating     = 5
                  watched_on = "2024-01-15"
                    │
     ┌──────────────▼──────────────────┐
     │           NODE                  │
     │  Label:  :Movie                 │
     │  Props:  title  = "The Matrix"  │
     │          year   = 1999          │
     │          rating = 8.7           │
     └─────────────────────────────────┘
```

**Four building blocks:**

| Concept | Symbol | Description |
|---------|--------|-------------|
| **Node** | `( )` | An entity — Person, Movie, Product |
| **Label** | `:Person` | A type tag on a node (can have multiple) |
| **Relationship** | `-[:TYPE]->` | A directed, typed connection between nodes |
| **Property** | `{key: value}` | Attribute on a node or relationship |

### SQL vs Cypher — A Quick Contrast

**SQL** (relational — finding friends of friends requires JOINs):
```sql
SELECT u2.name
FROM users u1
JOIN friendships f ON u1.id = f.user_id
JOIN users u2 ON f.friend_id = u2.id
WHERE u1.name = 'Alice';
```

**Cypher** (graph — traverse the pattern naturally):
```cypher
MATCH (alice:Person {name: "Alice"})-[:KNOWS]->(friend:Person)
RETURN friend.name
```

### When to Use Graph vs Relational

| Use Case | Graph DB ✅ | Relational DB ✅ |
|----------|------------|-----------------|
| Social networks / recommendations | ✅ Natural traversal | ❌ Deep JOINs get slow |
| Fraud detection (connected rings) | ✅ Pattern matching | ❌ Hard to express |
| Knowledge graphs / RAG | ✅ Entity relationships | ❌ Rigid schema |
| Simple tabular reporting | ❌ Overhead | ✅ Fast aggregations |
| Transactional CRUD (e-commerce) | ❌ Overhead | ✅ ACID optimized |
| Path finding / routing | ✅ Built-in algorithms | ❌ Recursive CTEs |

---

## 2. Opening Neo4j Browser

Neo4j Browser is the web-based GUI where you type and run Cypher queries. Choose the option that matches your setup:

### Option A — AuraDB (Free Cloud, Recommended for Beginners)

1. Go to [console.neo4j.io](https://console.neo4j.io)
2. Sign in (free account) → click **Open** on your instance
3. Click the **Query** tab (or "Browser" tab depending on version)
4. You'll be prompted for your password — use the one from your AuraDB credentials file

### Option B — Local Docker

Run this single command in your terminal:

```bash
docker run \
  --name neo4j-demo \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password123 \
  neo4j:latest
```

Then open **http://localhost:7474** in your browser and log in with `neo4j` / `password123`.

### Option C — Neo4j Desktop

1. Open Neo4j Desktop app
2. Click **Start** on your database
3. Click **Open** → **Neo4j Browser**

### What the Browser Looks Like

```
┌─────────────────────────────────────────────────────────────────┐
│  Neo4j Browser                                          [★] [?] │
├─────────────────────────────────────────────────────────────────┤
│  neo4j$  ┌──────────────────────────────────────────────────┐   │
│          │  MATCH (n) RETURN n                           ▶  │   │
│          └──────────────────────────────────────────────────┘   │
│                    ↑ Type Cypher here. Press ▶ or Ctrl+Enter    │
├─────────────────────────────────────────────────────────────────┤
│  Results appear here                                            │
│  [Graph] [Table] [Text] [Code]  ← toggle result views          │
│                                                                 │
│     (Alice) ──[:WATCHED]──► (The Matrix)                       │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

> 🎤 **Presenter note:** The **Graph** tab shows a visual node-link diagram. The **Table** tab shows results as rows. Switch between them to show how the same data looks different ways.

---

## 3. Step 1 — Verify Connection

Before anything else, confirm the database is alive and Cypher works.

```cypher
RETURN "Hello, Neo4j!" AS message, 1+1 AS math
```

> **Expected output (Table view):**
> | message | math |
> |---------|------|
> | Hello, Neo4j! | 2 |

> 🎤 **Presenter note:** This query has no MATCH — it just evaluates expressions. If you see this table, your connection is working and you're ready to go.

---

## 4. Step 2 — CREATE Nodes

Nodes are the entities in your graph. Let's build up a small social + movie graph step by step.

### 4a. Create a Single Person Node

```cypher
CREATE (p:Person {name: "Alice", age: 30, role: "Data Scientist"})
RETURN p
```

> **Expected output (Table view):**
> ```
> p
> ───────────────────────────────────────────────
> (:Person {name: "Alice", age: 30, role: "Data Scientist"})
> ```
> In **Graph view**, you'll see a single circle labelled "Alice".

> 🎤 `CREATE` writes to the database. `(p:Person {...})` declares a node pattern: `p` is a variable, `:Person` is the label, `{...}` are the properties. `RETURN p` sends the node back so we can see it.

### 4b. Create Multiple Nodes in One Query

```cypher
CREATE
  (b:Person {name: "Bob",     age: 28, role: "Engineer"}),
  (c:Person {name: "Charlie", age: 35, role: "Designer"})
RETURN b, c
```

> **Expected output:** Two nodes returned — Bob and Charlie. Graph view shows two circles.

> 🎤 You can comma-separate multiple patterns inside a single `CREATE`. All are written in one atomic operation.

### 4c. Create a Movie Node

```cypher
CREATE (m:Movie {title: "The Matrix", year: 1999, genre: "Sci-Fi", rating: 8.7})
RETURN m
```

> **Expected output:** A single Movie node with all four properties shown.

> 🎤 Notice `:Movie` is a different label from `:Person`. Labels let us distinguish entity types and filter queries efficiently — they work like type tags.

### 4d. See the Full Graph So Far

```cypher
MATCH (n) RETURN n
```

> **Expected output (Graph view):** Four circles — Alice, Bob, Charlie, and The Matrix — but no lines connecting them yet. That's what Step 3 is for.

> 🎤 `MATCH (n)` with no filter matches every node in the database. Switch to **Graph** tab — you'll see all four nodes floating separately. Properties appear when you click a node.

---

## 5. Step 3 — CREATE Relationships

Relationships are the edges — the *connections* that make a graph meaningful.

### 5a. Relationship Syntax

```
(a:Label) -[:RELATIONSHIP_TYPE {prop: value}]-> (b:Label)
  ↑ start node     ↑ type + direction + props         ↑ end node
```

- Relationships are **directed** (arrow shows direction)
- The type is always **UPPERCASE_WITH_UNDERSCORES** by convention
- Both nodes and relationships can carry properties

### 5b. Link Alice to The Matrix

```cypher
MATCH (p:Person {name: "Alice"}), (m:Movie {title: "The Matrix"})
CREATE (p)-[:WATCHED {rating: 5, watched_on: "2024-01-15"}]->(m)
RETURN p, m
```

> **Expected output (Graph view):** Alice and The Matrix circles connected by an arrow labelled `:WATCHED`.

> 🎤 We `MATCH` the existing nodes first (find what's already there), then `CREATE` the relationship between them. The relationship carries its own properties: `rating` and `watched_on`.

### 5c. Create a KNOWS Relationship Between People

```cypher
MATCH (a:Person {name: "Alice"}), (b:Person {name: "Bob"})
CREATE (a)-[:KNOWS {since: 2020}]->(b)
RETURN a, b
```

> **Expected output (Graph view):** Alice → Bob arrow labelled `:KNOWS {since: 2020}`.

### 5d. Visualize the Full Graph

```cypher
MATCH (n)-[r]->(m) RETURN n, r, m
```

> **Expected output (Graph view):** All nodes and relationships visible — Alice connected to The Matrix via `:WATCHED`, and Alice connected to Bob via `:KNOWS`. Charlie is still isolated (no relationships yet).

> 🎤 Click **Graph** tab. You can drag nodes around, click them to see properties, and double-click to expand neighbors. This visual is what makes Neo4j compelling for demos.

---

## 6. Step 4 — MATCH & Query

`MATCH` is how you read from the graph. Think of it as `SELECT` + pattern matching in one.

### 6a. Return All Nodes

```cypher
MATCH (n) RETURN n
```

> **What it does:** Returns every node in the database — all labels, all properties.

### 6b. Filter by Label and Property

```cypher
MATCH (p:Person) WHERE p.age > 28 RETURN p.name, p.age, p.role
```

> **Expected output (Table view):**
> | p.name | p.age | p.role |
> |--------|-------|--------|
> | Alice | 30 | Data Scientist |
> | Charlie | 35 | Designer |

> **What it does:** Finds only `:Person` nodes, filters to those older than 28, and returns specific properties as columns.

### 6c. Traverse a Relationship

```cypher
MATCH (p:Person)-[r:WATCHED]->(m:Movie)
RETURN p.name AS person, m.title AS movie, r.rating AS rating
```

> **Expected output (Table view):**
> | person | movie | rating |
> |--------|-------|--------|
> | Alice | The Matrix | 5 |

> **What it does:** Follows the `:WATCHED` relationship from Person to Movie and returns data from all three — the person, the movie, and the relationship property `rating`. The `AS` keyword renames columns.

### 6d. ORDER BY and LIMIT

```cypher
MATCH (p:Person)-[r:WATCHED]->(m:Movie)
RETURN p.name, m.title, r.rating
ORDER BY r.rating DESC
LIMIT 5
```

> **What it does:** Same traversal, but sorted by rating (highest first) and capped at 5 results. Useful when the graph gets large.

### 6e. Multi-Hop Traversal (Friends-of-Friends Pattern)

```cypher
MATCH (p:Person)-[:KNOWS]->(friend:Person)-[:WATCHED]->(m:Movie)
WHERE p.name = "Alice"
RETURN DISTINCT friend.name AS friend, m.title AS movie
```

> **What it does:** Starting from Alice, follows `:KNOWS` to her friends, then follows `:WATCHED` to movies *they* watched — discovering movies Alice hasn't seen herself but her network has. `DISTINCT` removes duplicates.

> 🎤 This two-hop traversal is the core of **collaborative filtering** (recommendation engines). In SQL this would be two JOINs with a WHERE; in Cypher it reads like the English sentence.

### 6f. Find Relationship Types Dynamically

```cypher
MATCH (a)-[r]->(b)
RETURN a.name AS from, type(r) AS relationship, b.name AS to, b.title AS title
```

> **What it does:** Returns all relationships in the graph without filtering by type. `type(r)` returns the string name of the relationship type (e.g., `"WATCHED"`, `"KNOWS"`). Useful for exploring an unfamiliar graph schema.

---

## 7. Step 5 — MERGE (Upsert)

`MERGE` = **create if not exists, match if it does**. It's the safe production alternative to `CREATE` — prevents duplicate data.

> 🎤 In production you almost always use `MERGE` instead of `CREATE`. `CREATE` will happily make a second Alice node if you run it twice. `MERGE` won't.

### 7a. MERGE with ON CREATE / ON MATCH

```cypher
MERGE (p:Person {name: "Diana"})
ON CREATE SET p.role = "Manager",   p.created_at = timestamp()
ON MATCH  SET p.last_seen = timestamp()
RETURN p
```

> **First run — Expected output:** A new Person node for Diana is created with `role` and `created_at` set.
>
> **Second run — Expected output:** The existing Diana node is found; `last_seen` is updated. No duplicate created.

> **What it does:**
> - `ON CREATE SET` — runs only when the node is **newly created**
> - `ON MATCH SET` — runs only when the node **already existed**

### 7b. MERGE a Relationship Safely

```cypher
MATCH (a:Person {name: "Alice"}), (b:Person {name: "Charlie"})
MERGE (a)-[:KNOWS]->(b)
RETURN a, b
```

> **What it does:** Creates the `:KNOWS` relationship from Alice to Charlie only if it doesn't already exist. Run it twice — only one relationship is ever created.

---

## 8. Step 6 — UPDATE Properties (SET)

Use `SET` to add or update properties on existing nodes and relationships.

### Update Node Properties

```cypher
MATCH (p:Person {name: "Alice"})
SET p.age = 31, p.role = "Senior Data Scientist"
RETURN p
```

> **Expected output:** Alice's node now shows `age: 31` and `role: "Senior Data Scientist"`. Properties are updated in-place — no duplicate node is created.

> 🎤 You can `SET` multiple properties in one statement with a comma. Existing properties are overwritten; new ones are added.

### Add a Property to a Relationship

```cypher
MATCH (:Person {name: "Alice"})-[r:WATCHED]->(:Movie {title: "The Matrix"})
SET r.rewatched = true
RETURN r
```

> **Expected output:** The `:WATCHED` relationship now has three properties: `rating`, `watched_on`, and `rewatched: true`.

> 🎤 Relationships are first-class citizens in Neo4j — they hold properties just like nodes do.

---

## 9. Step 7 — DELETE Nodes and Relationships

### 9a. Delete a Single Relationship

```cypher
MATCH (a:Person {name: "Alice"})-[r:KNOWS]->(b:Person {name: "Bob"})
DELETE r
```

> **Expected output:** `Deleted 1 relationship`. The Alice and Bob nodes remain; only the `:KNOWS` edge between them is removed.

### 9b. Delete a Node (DETACH DELETE)

```cypher
MATCH (p:Person {name: "Charlie"})
DETACH DELETE p
```

> **Expected output:** `Deleted 1 node, deleted N relationships`. Charlie is gone along with all relationships attached to him.

> 🎤 Plain `DELETE` on a node with relationships will throw an error — Neo4j protects you from leaving dangling edges. `DETACH DELETE` removes the node **and** all its relationships atomically. In production, prefer this.

### 9c. Clear the Entire Database (Demo Reset)

> ⚠️ **WARNING: This deletes all data permanently. Only use to reset your demo database.**

```cypher
MATCH (n) DETACH DELETE n
```

> **Expected output:** `Deleted N nodes, deleted M relationships`. The database is now empty.

> 🎤 You'll use this at the start of the full Movie Graph demo in Section 12 to start fresh.

---

## 10. Step 8 — Aggregations & Count

Cypher supports SQL-style aggregation functions: `COUNT`, `AVG`, `SUM`, `MAX`, `MIN`, `COLLECT`.

### Count Nodes by Label

```cypher
MATCH (n) RETURN labels(n)[0] AS label, count(n) AS count ORDER BY count DESC
```

> **What it does:** Groups all nodes by their first label and counts how many of each type exist. Good schema health check.

### Viewer Count and Average Rating per Movie

```cypher
MATCH (p:Person)-[r:WATCHED]->(m:Movie)
RETURN m.title, COUNT(p) AS viewers, AVG(r.rating) AS avg_rating
ORDER BY viewers DESC
```

> **What it does:** For each movie, counts how many people watched it and calculates the average rating across all their `:WATCHED` relationships.

### Collect Each Person's Watched Movies

```cypher
MATCH (p:Person)-[:WATCHED]->(m:Movie)
RETURN p.name, COLLECT(m.title) AS watched_movies, COUNT(m) AS total
```

> **Expected output (Table view):**
> | p.name | watched_movies | total |
> |--------|---------------|-------|
> | Alice | ["The Matrix"] | 1 |

> **What it does:** `COLLECT()` aggregates values into a list. Here it groups all movie titles per person into an array — one row per person.

### Min / Max / Avg on Movie Ratings

```cypher
MATCH (m:Movie) RETURN MAX(m.rating) AS best, MIN(m.rating) AS worst, AVG(m.rating) AS average
```

> **What it does:** Global statistics across all Movie nodes' `rating` property — no grouping, single row result.

---

## 11. Step 9 — Path Queries (Advanced)

Path queries let you find **how nodes are connected** — shortest routes, variable-length hops, reachability.

### Shortest Path Between Two Nodes

```cypher
MATCH path = shortestPath(
  (a:Person {name: "Alice"})-[*]-(b:Movie {title: "The Matrix"})
)
RETURN path, length(path) AS hops
```

> **What it does:** Finds the shortest path (fewest hops) between Alice and The Matrix, traversing any relationship type in either direction. `length(path)` returns the number of relationships in the path.

> 🎤 `[*]` means "any number of any relationship type." The `shortestPath()` function uses BFS internally. This is powerful for fraud rings, knowledge graph traversal, and recommendation paths.

### Variable-Length Traversal (Friends up to 3 Hops Away)

```cypher
MATCH (a:Person {name: "Alice"})-[:KNOWS*1..3]->(reachable:Person)
RETURN DISTINCT reachable.name, reachable.role
```

> **What it does:** Follows `:KNOWS` relationships between **1 and 3 hops** away from Alice, returning every reachable person. `DISTINCT` collapses duplicates if a person is reachable via multiple paths.

> 🎤 `*1..3` is the variable-length pattern syntax:
> - `*1..3` = between 1 and 3 hops
> - `*2` = exactly 2 hops
> - `*` = any number of hops (use with caution on large graphs — can be slow)

---

## 12. Build the Full Movie Graph — Hands-On Demo

This single block creates a complete Movie Knowledge Graph. **Paste and run it all at once.**

> 🎤 First, reset your database so we start clean:
> ```cypher
> MATCH (n) DETACH DELETE n
> ```
> Then paste the block below.

```cypher
// ============================================================
// FULL MOVIE KNOWLEDGE GRAPH — KrishAI Technologies Demo
// ============================================================

// --- People ---
CREATE
  (alice:Person   {name: "Alice",   age: 30, role: "Data Scientist"}),
  (bob:Person     {name: "Bob",     age: 28, role: "Engineer"}),
  (carol:Person   {name: "Carol",   age: 34, role: "Product Manager"}),
  (dave:Person    {name: "Dave",    age: 26, role: "Designer"}),
  (eve:Person     {name: "Eve",     age: 31, role: "ML Engineer"}),
  (frank:Person   {name: "Frank",   age: 40, role: "Director"}),
  (grace:Person   {name: "Grace",   age: 29, role: "Data Analyst"}),
  (henry:Person   {name: "Henry",   age: 45, role: "CEO"}),

// --- Movies ---
  (matrix:Movie   {title: "The Matrix",           year: 1999, rating: 8.7}),
  (inception:Movie{title: "Inception",            year: 2010, rating: 8.8}),
  (interstellar:Movie{title: "Interstellar",      year: 2014, rating: 8.6}),
  (dune:Movie     {title: "Dune",                 year: 2021, rating: 8.0}),
  (oppenheimer:Movie{title: "Oppenheimer",        year: 2023, rating: 8.9}),

// --- Genres ---
  (scifi:Genre    {name: "Sci-Fi"}),
  (thriller:Genre {name: "Thriller"}),
  (drama:Genre    {name: "Drama"}),
  (action:Genre   {name: "Action"}),

// --- Directors ---
  (wachowski:Director {name: "Lana Wachowski"}),
  (nolan:Director     {name: "Christopher Nolan"}),
  (villeneuve:Director{name: "Denis Villeneuve"})

// --- WATCHED relationships ---
WITH alice, bob, carol, dave, eve, frank, grace, henry,
     matrix, inception, interstellar, dune, oppenheimer,
     scifi, thriller, drama, action,
     wachowski, nolan, villeneuve

CREATE
  (alice)-[:WATCHED  {rating: 5}]->(matrix),
  (alice)-[:WATCHED  {rating: 5}]->(inception),
  (alice)-[:WATCHED  {rating: 4}]->(interstellar),
  (bob)-[:WATCHED    {rating: 4}]->(matrix),
  (bob)-[:WATCHED    {rating: 5}]->(inception),
  (bob)-[:WATCHED    {rating: 5}]->(dune),
  (carol)-[:WATCHED  {rating: 3}]->(interstellar),
  (carol)-[:WATCHED  {rating: 5}]->(oppenheimer),
  (dave)-[:WATCHED   {rating: 4}]->(dune),
  (dave)-[:WATCHED   {rating: 4}]->(oppenheimer),
  (eve)-[:WATCHED    {rating: 5}]->(matrix),
  (eve)-[:WATCHED    {rating: 5}]->(inception),
  (eve)-[:WATCHED    {rating: 5}]->(interstellar),
  (frank)-[:WATCHED  {rating: 5}]->(oppenheimer),
  (grace)-[:WATCHED  {rating: 4}]->(dune),
  (henry)-[:WATCHED  {rating: 3}]->(matrix),

// --- KNOWS relationships (social graph) ---
  (alice)-[:KNOWS {since: 2020}]->(bob),
  (alice)-[:KNOWS {since: 2019}]->(eve),
  (bob)-[:KNOWS   {since: 2021}]->(carol),
  (carol)-[:KNOWS {since: 2022}]->(dave),
  (eve)-[:KNOWS   {since: 2020}]->(frank),
  (frank)-[:KNOWS {since: 2018}]->(henry),
  (grace)-[:KNOWS {since: 2023}]->(alice),

// --- IN_GENRE relationships ---
  (matrix)-[:IN_GENRE]->(scifi),
  (matrix)-[:IN_GENRE]->(action),
  (inception)-[:IN_GENRE]->(scifi),
  (inception)-[:IN_GENRE]->(thriller),
  (interstellar)-[:IN_GENRE]->(scifi),
  (interstellar)-[:IN_GENRE]->(drama),
  (dune)-[:IN_GENRE]->(scifi),
  (oppenheimer)-[:IN_GENRE]->(drama),
  (oppenheimer)-[:IN_GENRE]->(thriller),

// --- DIRECTED relationships ---
  (wachowski)-[:DIRECTED]->(matrix),
  (nolan)-[:DIRECTED]->(inception),
  (nolan)-[:DIRECTED]->(interstellar),
  (nolan)-[:DIRECTED]->(oppenheimer),
  (villeneuve)-[:DIRECTED]->(dune)

RETURN "Movie Knowledge Graph created!" AS status
```

> **Expected output:** `"Movie Knowledge Graph created!"` — and the graph now has 8 people, 5 movies, 4 genres, 3 directors, and all their relationships.

> 🎤 Switch to **Graph view** and zoom out to see the full structure. Click nodes to explore properties. The graph should show three distinct clusters — social (people), content (movies + genres), and creative (directors).

---

### Interesting Queries on the Full Graph

**Query 1 — What did Alice's network watch? (Recommendation Engine)**

```cypher
MATCH (alice:Person {name: "Alice"})-[:KNOWS*1..2]->(friend:Person)-[r:WATCHED]->(m:Movie)
WHERE NOT (alice)-[:WATCHED]->(m)
RETURN DISTINCT m.title AS recommended, COUNT(friend) AS friends_who_watched, AVG(r.rating) AS avg_friend_rating
ORDER BY friends_who_watched DESC, avg_friend_rating DESC
```

> **What it does:** Finds movies Alice hasn't seen but that her friends (up to 2 hops away) have watched — collaborative filtering in Cypher.

---

**Query 2 — Top-rated movies with viewer count**

```cypher
MATCH (p:Person)-[r:WATCHED]->(m:Movie)<-[:DIRECTED]-(d:Director)
RETURN m.title AS movie,
       d.name  AS director,
       COUNT(p) AS viewers,
       ROUND(AVG(r.rating), 1) AS avg_rating
ORDER BY avg_rating DESC
```

> **What it does:** Joins movies, their directors, and viewer ratings in a single traversal — what would be 3 SQL JOINs.

---

**Query 3 — Genre popularity**

```cypher
MATCH (p:Person)-[:WATCHED]->(m:Movie)-[:IN_GENRE]->(g:Genre)
RETURN g.name AS genre, COUNT(DISTINCT m) AS movies, COUNT(p) AS total_watches
ORDER BY total_watches DESC
```

> **What it does:** Traverses Person → Movie → Genre to rank genres by how many times their movies were watched.

---

**Query 4 — Who are the most influential watchers? (by connections)**

```cypher
MATCH (p:Person)-[:KNOWS]->(friend:Person)
WITH p, COUNT(friend) AS connections
MATCH (p)-[:WATCHED]->(m:Movie)
RETURN p.name AS person, connections, COUNT(m) AS movies_watched
ORDER BY connections DESC
```

> **What it does:** Combines social network degree (number of KNOWS connections) with viewing activity — useful for identifying influencers in the graph.

---

**Query 5 — Shortest path between two people through movies**

```cypher
MATCH path = shortestPath(
  (a:Person {name: "Henry"})-[*]-(b:Person {name: "Dave"})
)
RETURN [node IN nodes(path) | coalesce(node.name, node.title)] AS path_nodes,
       length(path) AS hops
```

> **What it does:** Finds the shortest social/content path between Henry and Dave, listing every node by name or title. Shows how the graph connects people through shared movies, genres, or direct relationships.

---

## 13. Cypher Quick Reference Card

| Keyword | Purpose | Example Syntax |
|---------|---------|----------------|
| `CREATE` | Write new nodes or relationships | `CREATE (n:Label {key: value})` |
| `MATCH` | Find patterns in the graph | `MATCH (n:Label) WHERE n.prop = val` |
| `RETURN` | Output results | `RETURN n.name AS name, count(n)` |
| `WHERE` | Filter results | `WHERE n.age > 25 AND n.role = "Eng"` |
| `MERGE` | Create if not exists, match if it does | `MERGE (n:Label {key: val})` |
| `ON CREATE SET` | Set props only on new nodes (used with MERGE) | `ON CREATE SET n.created = timestamp()` |
| `ON MATCH SET` | Set props only on matched nodes (used with MERGE) | `ON MATCH SET n.updated = timestamp()` |
| `SET` | Add or update properties | `SET n.role = "Senior", n.age = 31` |
| `DELETE` | Remove a relationship (not a node with edges) | `MATCH ()-[r:TYPE]->() DELETE r` |
| `DETACH DELETE` | Remove a node + all its relationships | `MATCH (n:Label) DETACH DELETE n` |
| `ORDER BY` | Sort results | `ORDER BY n.age DESC` |
| `LIMIT` | Cap number of rows returned | `LIMIT 10` |
| `COUNT()` | Count rows or values | `RETURN COUNT(n) AS total` |
| `COLLECT()` | Aggregate values into a list | `RETURN COLLECT(m.title) AS movies` |
| `AVG() / SUM()` | Numeric aggregation | `RETURN AVG(r.rating)` |
| `MAX() / MIN()` | Extreme values | `RETURN MAX(m.year)` |
| `type(r)` | Get string name of a relationship type | `RETURN type(r) AS rel_type` |
| `labels(n)` | Get list of labels on a node | `RETURN labels(n)[0] AS label` |
| `shortestPath()` | Find shortest path between two nodes | `shortestPath((a)-[*]-(b))` |
| `*1..n` | Variable-length hop range | `MATCH (a)-[:KNOWS*1..3]->(b)` |
| `DISTINCT` | Remove duplicate rows | `RETURN DISTINCT m.title` |
| `AS` | Rename output column | `RETURN n.name AS person_name` |
| `coalesce()` | Return first non-null value | `coalesce(n.name, n.title, "unknown")` |
| `timestamp()` | Current time in milliseconds | `SET n.updated = timestamp()` |

---

## 14. Next Steps

You've covered the full Cypher CRUD lifecycle in Neo4j Browser. Here's where to go next:

### 🐍 Add Python Integration
See **[`graph_databases_fundamentals.ipynb`](./graph_databases_fundamentals.ipynb)** — runs the same Cypher queries programmatically using the Python Neo4j driver and `langchain-neo4j`. Includes:
- `GraphDatabase.driver()` connection setup
- Parameterized Cypher via `session.run()`
- `yfiles_jupyter_graphs` for rich in-notebook visualization
- Building an AI Knowledge Graph from scratch

### 🤖 LLM-Powered Graph RAG with LangChain
See **[`graphrag_langchain.ipynb`](./graphrag_langchain.ipynb)** — connect an LLM to your Neo4j graph for natural-language querying (Text2Cypher), hybrid vector + graph retrieval, and a full RAG pipeline using LangGraph.

### 🦙 Graph RAG with LlamaIndex
See **[`graphrag_llamaindex.ipynb`](./graphrag_llamaindex.ipynb)** — community detection with the Leiden algorithm, entity extraction, and graph-enhanced retrieval using LlamaIndex's `KnowledgeGraphIndex`.

### 📖 Architecture Overview
See **[`GraphRAG_Complete_Guide.md`](./GraphRAG_Complete_Guide.md)** — high-level reference covering GraphRAG architecture, retrieval strategies, and how graph structure improves LLM reasoning.

---

*KrishAI Technologies — Senior AI Consultant | Neo4j Browser Guide v2026*
