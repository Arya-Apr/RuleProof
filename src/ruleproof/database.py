"""Database access."""

import logging

import psycopg

log = logging.getLogger(__name__)


def is_reachable(database_url: str) -> bool:
    """Return True if the database answers a trivial query within a few seconds."""
    try:
        with psycopg.connect(database_url, connect_timeout=3) as connection:
            connection.execute("SELECT 1")
        return True
    except psycopg.Error as error:
        # Log the kind of error only: the full message can contain the address and user.
        log.warning("Database check failed: %s", type(error).__name__)
        return False
