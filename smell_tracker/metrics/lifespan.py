from smell_tracker.db.schema import get_conn


def get_instance_lifespans(limit: int = 20):
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT
                si.instance_key,
                si.rule_id,
                si.file_path,
                si.first_release_id,
                si.last_release_id,
                COUNT(DISTINCT so.release_id) AS release_count
            FROM smell_instances si
            JOIN smell_occurrences so ON si.id = so.instance_id
            GROUP BY si.id
            ORDER BY release_count DESC, si.rule_id
            LIMIT ?
            """,
            (limit,)
        ).fetchall()
    return rows


def average_lifespan_in_releases():
    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT AVG(release_count)
            FROM (
                SELECT COUNT(DISTINCT release_id) AS release_count
                FROM smell_occurrences
                GROUP BY instance_id
            ) t
            """
        ).fetchone()
    return row[0] if row and row[0] is not None else 0
