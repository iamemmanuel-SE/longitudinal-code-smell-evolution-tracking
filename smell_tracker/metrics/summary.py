from smell_tracker.db.schema import get_conn


def total_releases_processed() -> int:
    with get_conn() as conn:
        row = conn.execute("SELECT COUNT(*) FROM releases").fetchone()
    return row[0]


def total_smell_records() -> int:
    with get_conn() as conn:
        row = conn.execute("SELECT COUNT(*) FROM smells").fetchone()
    return row[0]


def total_unique_instances() -> int:
    with get_conn() as conn:
        row = conn.execute("SELECT COUNT(*) FROM smell_instances").fetchone()
    return row[0]


def persistent_instance_count() -> int:
    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT COUNT(*)
            FROM (
                SELECT instance_id
                FROM smell_occurrences
                GROUP BY instance_id
                HAVING COUNT(DISTINCT release_id) > 1
            ) t
            """
        ).fetchone()
    return row[0]


def top_persistent_rules(limit: int = 10):
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT
                si.rule_id,
                COUNT(DISTINCT si.id) AS instance_count
            FROM smell_instances si
            JOIN smell_occurrences so ON si.id = so.instance_id
            GROUP BY si.rule_id
            ORDER BY instance_count DESC, si.rule_id
            LIMIT ?
            """,
            (limit,)
        ).fetchall()
    return rows


def top_persistent_files(limit: int = 10):
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT
                si.file_path,
                COUNT(DISTINCT si.id) AS instance_count
            FROM smell_instances si
            JOIN smell_occurrences so ON si.id = so.instance_id
            GROUP BY si.file_path
            ORDER BY instance_count DESC, si.file_path
            LIMIT ?
            """,
            (limit,)
        ).fetchall()
    return rows

def transient_instance_count() -> int:
    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT COUNT(*)
            FROM (
                SELECT instance_id
                FROM smell_occurrences
                GROUP BY instance_id
                HAVING COUNT(DISTINCT release_id) = 1
            ) t
            """
        ).fetchone()
    return row[0]
