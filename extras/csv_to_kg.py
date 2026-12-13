"""
csv_to_kg.py — Build a Knowledge Graph from a CSV file using Neo4j

Dataset: Movies CSV (tomasonjo/blog-datasets)
  Columns: movieId | released | title | actors | director | genres | imdbRating

Graph schema produced:
  (:Movie)   -[:IN_GENRE]->   (:Genre)
  (:Actor)   -[:ACTED_IN]->   (:Movie)
  (:Director)-[:DIRECTED]->   (:Movie)

Usage:
  1. Set NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD in a .env file (or export them)
  2. pip install neo4j pandas python-dotenv requests
  3. python csv_to_kg.py

Author: KrishAI Technologies — Senior AI Consultant
Version: 2026
"""

import os
import csv
import io
import requests
from dotenv import load_dotenv
from neo4j import GraphDatabase

# ── 1. Configuration ──────────────────────────────────────────────────────────

load_dotenv()  # Load NEO4J_* and OPENAI_API_KEY from .env

# Source CSV — fetched directly from GitHub (no local download needed)
CSV_URL = (
    "https://raw.githubusercontent.com/tomasonjo/blog-datasets"
    "/main/movies/movies_small.csv"
)

# Neo4j connection — works with both AuraDB and local Docker/Desktop
NEO4J_URI      = os.getenv("NEO4J_URI",      "bolt://localhost:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

# Actors and genres in this CSV are pipe-separated: "Tom Hanks|Tim Allen|..."
PIPE_SEPARATOR = "|"

# ── 2. Neo4j Helper ───────────────────────────────────────────────────────────

def connect(uri, user, password):
    """Create and verify a Neo4j driver connection."""
    driver = GraphDatabase.driver(uri, auth=(user, password))
    driver.verify_connectivity()
    print(f"✅ Connected to Neo4j at {uri}")
    return driver


def run_cypher(driver, query, params=None):
    """Execute a single Cypher query and return results as a list of dicts."""
    with driver.session() as session:
        result = session.run(query, params or {})
        return result.data()


def run_cypher_many(driver, query, rows):
    """Execute a Cypher query for each row in a list using a single session.
    More efficient than calling run_cypher() once per row.
    """
    with driver.session() as session:
        for row in rows:
            session.run(query, row)

# ── 3. Load CSV ───────────────────────────────────────────────────────────────

def load_csv_from_url(url):
    """Download a CSV from a URL and return rows as a list of dicts."""
    print(f"📥 Downloading CSV from:\n   {url}")
    response = requests.get(url, timeout=30)
    response.raise_for_status()  # Raises on 4xx/5xx
    reader = csv.DictReader(io.StringIO(response.text))
    rows = list(reader)
    print(f"✅ Loaded {len(rows)} rows")
    return rows


def parse_row(row):
    """Clean and parse one CSV row into typed Python values.

    Raw CSV fields:
      actors  → pipe-separated string  e.g. "Tom Hanks|Tim Allen|..."
      genres  → pipe-separated string  e.g. "Adventure|Animation|..."
      imdbRating → string float        e.g. "8.3"
    """
    return {
        "movieId":    int(row["movieId"]),
        "title":      row["title"].strip(),
        "released":   row["released"].strip(),          # Keep as ISO date string
        "director":   row["director"].strip(),
        "actors":     [a.strip() for a in row["actors"].split(PIPE_SEPARATOR)],
        "genres":     [g.strip() for g in row["genres"].split(PIPE_SEPARATOR)],
        "imdbRating": float(row["imdbRating"]) if row["imdbRating"] else None,
    }

# ── 4. Schema Setup ───────────────────────────────────────────────────────────

def create_constraints(driver):
    """Create uniqueness constraints so MERGE is fast and idempotent.

    A constraint on (n:Movie {movieId}) means:
      - MERGE (m:Movie {movieId: 1}) will never create duplicates
      - Neo4j automatically builds a backing index for free
    """
    constraints = [
        # Unique node key per type
        "CREATE CONSTRAINT movie_id    IF NOT EXISTS FOR (m:Movie)    REQUIRE m.movieId IS UNIQUE",
        "CREATE CONSTRAINT actor_name  IF NOT EXISTS FOR (a:Actor)    REQUIRE a.name    IS UNIQUE",
        "CREATE CONSTRAINT dir_name    IF NOT EXISTS FOR (d:Director) REQUIRE d.name    IS UNIQUE",
        "CREATE CONSTRAINT genre_name  IF NOT EXISTS FOR (g:Genre)    REQUIRE g.name    IS UNIQUE",
    ]
    for c in constraints:
        run_cypher(driver, c)
    print("✅ Constraints created (Movie, Actor, Director, Genre)")

# ── 5. Ingest Data ────────────────────────────────────────────────────────────

# Each Cypher block below uses MERGE — not CREATE.
# MERGE = "create if not exists, else match".
# This makes the script safe to re-run without duplicating data.

MERGE_MOVIE = """
MERGE (m:Movie {movieId: $movieId})
SET   m.title      = $title,
      m.released   = $released,
      m.imdbRating = $imdbRating
"""
# Sets movie properties every run — safe because values don't change.

MERGE_DIRECTOR_AND_EDGE = """
MERGE (d:Director {name: $director})
MERGE (m:Movie    {movieId: $movieId})
MERGE (d)-[:DIRECTED]->(m)
"""
# Creates the Director node and a DIRECTED edge to the existing Movie.

MERGE_ACTOR_AND_EDGE = """
MERGE (a:Actor {name: $actor})
MERGE (m:Movie {movieId: $movieId})
MERGE (a)-[:ACTED_IN]->(m)
"""
# One query per actor (actors are a list — see ingest_rows loop below).

MERGE_GENRE_AND_EDGE = """
MERGE (g:Genre {name: $genre})
MERGE (m:Movie {movieId: $movieId})
MERGE (m)-[:IN_GENRE]->(g)
"""
# One query per genre.


def ingest_rows(driver, rows):
    """Write all rows to Neo4j as a property graph.

    For each movie row we run 4 types of Cypher:
      1. Create/update the Movie node
      2. Create the Director node + DIRECTED edge
      3. Create Actor nodes + ACTED_IN edges (one per actor)
      4. Create Genre nodes + IN_GENRE edges (one per genre)
    """
    total = len(rows)
    print(f"\n⏳ Ingesting {total} movies into Neo4j...")

    for i, raw_row in enumerate(rows, start=1):
        movie = parse_row(raw_row)

        # 1. Movie node
        run_cypher(driver, MERGE_MOVIE, {
            "movieId":    movie["movieId"],
            "title":      movie["title"],
            "released":   movie["released"],
            "imdbRating": movie["imdbRating"],
        })

        # 2. Director → Movie
        run_cypher(driver, MERGE_DIRECTOR_AND_EDGE, {
            "director": movie["director"],
            "movieId":  movie["movieId"],
        })

        # 3. Actor → Movie (one MERGE per actor in the pipe-separated list)
        for actor in movie["actors"]:
            if actor:   # Skip empty strings from malformed data
                run_cypher(driver, MERGE_ACTOR_AND_EDGE, {
                    "actor":   actor,
                    "movieId": movie["movieId"],
                })

        # 4. Movie → Genre (one MERGE per genre)
        for genre in movie["genres"]:
            if genre:
                run_cypher(driver, MERGE_GENRE_AND_EDGE, {
                    "genre":   genre,
                    "movieId": movie["movieId"],
                })

        # Progress indicator every 50 movies
        if i % 50 == 0 or i == total:
            print(f"   [{i}/{total}] processed")

    print("✅ Ingestion complete")

# ── 6. Verify & Inspect ───────────────────────────────────────────────────────

def print_stats(driver):
    """Print a summary of what was written to Neo4j."""

    # Node counts by label
    node_counts = run_cypher(driver, """
        CALL apoc.meta.stats()
        YIELD labels
        RETURN labels
    """)

    # Fallback if APOC is not installed — use individual count queries
    labels = ["Movie", "Actor", "Director", "Genre"]
    print("\n📊 Graph Statistics:")
    print("─" * 40)
    for label in labels:
        result = run_cypher(driver, f"MATCH (n:{label}) RETURN count(n) AS cnt")
        cnt = result[0]["cnt"] if result else 0
        print(f"   {label:<12} {cnt:>6} nodes")

    # Relationship counts
    rel_types = ["ACTED_IN", "DIRECTED", "IN_GENRE"]
    print()
    for rel in rel_types:
        result = run_cypher(driver, f"MATCH ()-[r:{rel}]->() RETURN count(r) AS cnt")
        cnt = result[0]["cnt"] if result else 0
        print(f"   {rel:<12} {cnt:>6} relationships")

    # Sample: top 5 most-acted-in movies
    print("\n🎬 Top 5 movies by cast size:")
    top_cast = run_cypher(driver, """
        MATCH (a:Actor)-[:ACTED_IN]->(m:Movie)
        RETURN m.title AS title, count(a) AS cast_size
        ORDER BY cast_size DESC
        LIMIT 5
    """)
    for row in top_cast:
        print(f"   {row['title']:<40} {row['cast_size']} actors")

    # Sample: genres with most movies
    print("\n🎭 Top 5 genres by movie count:")
    top_genres = run_cypher(driver, """
        MATCH (m:Movie)-[:IN_GENRE]->(g:Genre)
        RETURN g.name AS genre, count(m) AS movies
        ORDER BY movies DESC
        LIMIT 5
    """)
    for row in top_genres:
        print(f"   {row['genre']:<20} {row['movies']} movies")

    # Sample: a 2-hop query — directors who also share actors
    print("\n🔗 Sample 2-hop query: Directors who share an actor with John Lasseter:")
    shared_actor = run_cypher(driver, """
        MATCH (d1:Director {name: 'John Lasseter'})-[:DIRECTED]->(m1:Movie)
              <-[:ACTED_IN]-(a:Actor)-[:ACTED_IN]->(m2:Movie)
              <-[:DIRECTED]-(d2:Director)
        WHERE d1 <> d2
        RETURN DISTINCT d2.name AS other_director, a.name AS shared_actor
        LIMIT 5
    """)
    if shared_actor:
        for row in shared_actor:
            print(f"   {row['other_director']:<30} via actor: {row['shared_actor']}")
    else:
        print("   (no results — John Lasseter may not be in this subset)")

# ── 7. Main ───────────────────────────────────────────────────────────────────

def main():
    print("=" * 55)
    print("  CSV → Knowledge Graph Pipeline")
    print("  Dataset: Movies (tomasonjo/blog-datasets)")
    print("=" * 55)

    # Connect to Neo4j
    driver = connect(NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD)

    try:
        # Set up schema constraints (idempotent — safe to run multiple times)
        create_constraints(driver)

        # Download and parse CSV
        raw_rows = load_csv_from_url(CSV_URL)

        # Write to Neo4j
        ingest_rows(driver, raw_rows)

        # Verify and explore
        print_stats(driver)

        print("\n✅ Done! Open Neo4j Browser to explore:")
        print("   http://localhost:7474  (local)")
        print("   MATCH (n) RETURN n LIMIT 50  ← quick visual")
        print("   MATCH p=(:Actor)-[:ACTED_IN]->(:Movie)<-[:DIRECTED]-(:Director)")
        print("         RETURN p LIMIT 20       ← actor-movie-director paths")

    finally:
        driver.close()


if __name__ == "__main__":
    main()
