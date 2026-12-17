"""EXPLAIN QUERY PLAN auditor."""

from .core import audit_database, audit_query, suggest_indexes

__version__ = "0.1.0"
__all__ = ["audit_database", "audit_query", "suggest_indexes"]
