#!/usr/bin/env python3
"""
neo4j_connection.py - a small connection wrapper around the official
`neo4j` Python driver (Task 2: "Connect Python to Neo4j").

Credentials are read from environment variables so they are never hard-coded:

    NEO4J_URI       default: bolt://localhost:7687
    NEO4J_USER      default: neo4j
    NEO4J_PASSWORD  no default -- must be set

Usage:

    from graph.neo4j_connection import Neo4jConnection

    with Neo4jConnection() as conn:
        conn.verify()
        results = conn.query("MATCH (p:Professor) RETURN p.name AS name")
"""
import os

from neo4j import GraphDatabase
from neo4j.exceptions import ServiceUnavailable, AuthError


class Neo4jConnectionError(RuntimeError):
    """Raised when the driver cannot reach or authenticate with Neo4j."""


class Neo4jConnection:
    def __init__(self, uri=None, user=None, password=None):
        self.uri = uri or os.environ.get("NEO4J_URI", "bolt://localhost:7687")
        self.user = user or os.environ.get("NEO4J_USER", "neo4j")
        self.password = password or os.environ.get("NEO4J_PASSWORD")

        if not self.password:
            raise Neo4jConnectionError(
                "NEO4J_PASSWORD is not set. Export it before connecting, e.g.:\n"
                "  export NEO4J_PASSWORD=your-password"
            )

        self._driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))

    def verify(self):
        """Raises Neo4jConnectionError if the database can't be reached."""
        try:
            self._driver.verify_connectivity()
        except (ServiceUnavailable, AuthError) as exc:
            raise Neo4jConnectionError(
                f"Could not connect to Neo4j at {self.uri}: {exc}"
            ) from exc

    def session(self):
        return self._driver.session()

    def query(self, cypher, parameters=None):
        """Runs one Cypher statement and returns a list of plain dicts."""
        with self._driver.session() as session:
            result = session.run(cypher, parameters or {})
            return [record.data() for record in result]

    def write(self, cypher, parameters=None):
        """Runs one write (MERGE/CREATE/SET) statement inside an explicit
        write transaction and returns its summary counters."""
        with self._driver.session() as session:
            summary = session.execute_write(
                lambda tx: tx.run(cypher, parameters or {}).consume()
            )
            return summary.counters

    def close(self):
        self._driver.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()


if __name__ == "__main__":
    with Neo4jConnection() as conn:
        conn.verify()
        print(f"Connected to Neo4j at {conn.uri}")
