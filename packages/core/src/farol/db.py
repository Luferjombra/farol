from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool


def create_pool(dsn: str, **kwargs) -> AsyncConnectionPool:
    """Connection pool safe for Supabase's transaction pooler.

    prepare_threshold=None disables server-side prepared statements, which the
    transaction pooler (Supavisor, port 6543) cannot keep across transactions.
    """
    return AsyncConnectionPool(
        dsn,
        open=False,
        kwargs={"row_factory": dict_row, "prepare_threshold": None, "autocommit": True},
        **kwargs,
    )
