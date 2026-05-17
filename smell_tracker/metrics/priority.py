from smell_tracker.db.schema import get_conn
from smell_tracker.metrics.recurrence import (
    get_release_ids_in_order,
    get_instance_release_map,
    count_gaps_in_sequence,
)


def get_priority_rankings(limit: int = 20):
    full_release_order = get_release_ids_in_order()
    instance_map = get_instance_release_map()

    rankings = []

    with get_conn() as conn:
        for instance_id, data in instance_map.items():
            recurrence_count, binary_sequence = count_gaps_in_sequence(
                full_release_order,
                data["release_ids"]
            )

            row = conn.execute(
                """
                SELECT
                    si.instance_key,
                    si.rule_id,
                    si.file_path,
                    COUNT(DISTINCT so.release_id) AS lifespan
                FROM smell_instances si
                JOIN smell_occurrences so ON si.id = so.instance_id
                WHERE si.id = ?
                GROUP BY si.id
                """,
                (instance_id,)
            ).fetchone()

            if not row:
                continue

            instance_key, rule_id, file_path, lifespan = row
            priority_score = lifespan + (2 * recurrence_count)

            rankings.append((
                instance_id,
                instance_key,
                rule_id,
                file_path,
                lifespan,
                recurrence_count,
                priority_score,
                "".join(str(x) for x in binary_sequence)
            ))

    rankings.sort(key=lambda x: (-x[6], -x[4], -x[5], x[2], x[3]))
    return rankings[:limit]
