from smell_tracker.db.schema import get_conn


def count_instances_seen_in_multiple_releases():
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


def get_persistent_instances(limit: int = 20):
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT
                si.instance_key,
                si.rule_id,
                si.file_path,
                COUNT(DISTINCT so.release_id) AS release_count
            FROM smell_instances si
            JOIN smell_occurrences so ON si.id = so.instance_id
            GROUP BY si.id
            HAVING COUNT(DISTINCT so.release_id) > 1
            ORDER BY release_count DESC, si.rule_id
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    return rows
