import re
import sqlparse
from typing import List

BLACKLIST_KEYWORDS = [
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE",
    "CREATE", "GRANT", "REVOKE", "COPY", "EXECUTE", "REPLACE",
    "MERGE", "CALL", "ANALYZE", "EXPLAIN", "VACUUM", "LOCK",
    "COMMIT", "ROLLBACK", "SAVEPOINT", "SET"
]


class SQLValidator:
    """Implements Regex and Abstract Syntax Tree (AST) validation for security checks on query strings."""

    @classmethod
    def validate_query(cls, sql_query: str) -> List[str]:
        """Validates query strings against SQL injections and write-blacklists, returning a list of validation errors."""
        errors: List[str] = []
        sql_stripped = sql_query.strip()

        if not sql_stripped:
            return ["SQL Query cannot be empty."]

        # 1. Regex Keyword Blacklist matching word boundaries (case-insensitive)
        for keyword in BLACKLIST_KEYWORDS:
            pattern = rf"\b{keyword}\b"
            if re.search(pattern, sql_stripped, re.IGNORECASE):
                errors.append(f"Blocked SQL syntax: keyword '{keyword}' is forbidden.")

        # 2. AST parsing validation using sqlparse
        try:
            parsed = sqlparse.parse(sql_query)
            if not parsed:
                errors.append("Invalid SQL query syntax.")
                return errors

            for statement in parsed:
                stmt_type = statement.get_type()
                if stmt_type != "SELECT":
                    errors.append(f"Only SELECT queries are allowed. Found: {stmt_type}")
        except Exception as e:
            errors.append(f"SQL parsing error: {str(e)}")

        return errors
