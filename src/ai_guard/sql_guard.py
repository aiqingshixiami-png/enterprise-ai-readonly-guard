"""Strict read-only SQL statement guard for enterprise AI data connectors."""
from __future__ import annotations

import re
from dataclasses import dataclass

_FORBIDDEN_KEYWORDS = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "TRUNCATE",
    "CREATE",
    "REPLACE",
    "MERGE",
    "EXEC",
    "EXECUTE",
    "CALL",
    "GRANT",
    "REVOKE",
    "INTO",
    "ATTACH",
    "DETACH",
    "PRAGMA",
    "VACUUM",
    "XP_CMDSHELL",
}


@dataclass(frozen=True)
class SqlCheckResult:
    allowed: bool
    reason: str


def _strip_comments_and_literals(sql: str) -> str:
    # Remove /* ... */ block comments and -- line comments
    cleaned = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    cleaned = re.sub(r"--[^\n]*", " ", cleaned)
    # Mask single-quoted and double-quoted string literals so words inside strings do not confuse checks
    cleaned = re.sub(r"'(?:''|[^'])*'", "''", cleaned)
    cleaned = re.sub(r'"(?:""|[^"])*"', '""', cleaned)
    return cleaned.strip()


def validate_readonly_sql(sql: str) -> SqlCheckResult:
    """Ensure SQL is a single read-only SELECT/WITH query with zero mutation tokens."""
    if not sql or not sql.strip():
        return SqlCheckResult(False, "Empty SQL statement rejected")

    cleaned = _strip_comments_and_literals(sql)
    # Reject multi-statement chaining (allow at most one trailing semicolon)
    body = cleaned[:-1].strip() if cleaned.endswith(";") else cleaned
    if ";" in body:
        return SqlCheckResult(False, "Multiple SQL statements / semicolon chaining rejected")

    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", body.upper())
    if not tokens:
        return SqlCheckResult(False, "No executable SQL tokens found")

    if tokens[0] not in {"SELECT", "WITH"}:
        return SqlCheckResult(False, f"Statement must start with SELECT or WITH, got '{tokens[0]}'")

    for tok in tokens:
        if tok in _FORBIDDEN_KEYWORDS:
            return SqlCheckResult(False, f"Forbidden write/DDL keyword detected: '{tok}'")

    return SqlCheckResult(True, "Verified single read-only SELECT/WITH query")
