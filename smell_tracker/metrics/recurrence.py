from smell_tracker.db.schema import get_conn


def get_release_ids_in_order():
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT id
            FROM releases
            ORDER BY released_at
            """
        ).fetchall()

    return [row[0] for row in rows]


def get_instance_release_map():
    """
    Returns:
        {
            instance_id: {
                "instance_key": ...,
                "rule_id": ...,
                "file_path": ...,
                "release_ids": [1, 2, 4, 5]
            }
        }
    """
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT
                si.id,
                si.instance_key,
                si.rule_id,
                si.file_path,
                so.release_id
            FROM smell_instances si
            JOIN smell_occurrences so ON si.id = so.instance_id
            ORDER BY si.id, so.release_id
            """
        ).fetchall()

    result = {}
    for row in rows:
        instance_id, instance_key, rule_id, file_path, release_id = row

        if instance_id not in result:
            result[instance_id] = {
                "instance_key": instance_key,
                "rule_id": rule_id,
                "file_path": file_path,
                "release_ids": []
            }

        result[instance_id]["release_ids"].append(release_id)

    return result


def count_gaps_in_sequence(full_release_order, observed_release_ids):
    """
    Count how many times an instance disappears and later reappears.
    Example:
        full releases = [1,2,3,4,5]
        observed      = [1,2,4,5]
    sequence = [1,1,0,1,1]
    recurrence count = 1
    """
    observed_set = set(observed_release_ids)
    binary_sequence = [1 if rid in observed_set else 0 for rid in full_release_order]

    recurrence_count = 0
    seen_presence = False
    seen_gap = False

    for value in binary_sequence:
        if value == 1:
            if seen_presence and seen_gap:
                recurrence_count += 1
                seen_gap = False
            seen_presence = True
        else:
            if seen_presence:
                seen_gap = True

    return recurrence_count, binary_sequence


def get_recurring_instances(limit: int = 20):
    full_release_order = get_release_ids_in_order()
    instance_map = get_instance_release_map()

    recurring = []

    for instance_id, data in instance_map.items():
        recurrence_count, binary_sequence = count_gaps_in_sequence(
            full_release_order,
            data["release_ids"]
        )

        if recurrence_count > 0:
            recurring.append((
                instance_id,
                data["instance_key"],
                data["rule_id"],
                data["file_path"],
                recurrence_count,
                "".join(str(x) for x in binary_sequence)
            ))

    recurring.sort(key=lambda x: (-x[4], x[2], x[3]))
    return recurring[:limit]


def recurring_instance_count():
    full_release_order = get_release_ids_in_order()
    instance_map = get_instance_release_map()

    count = 0
    for _, data in instance_map.items():
        recurrence_count, _ = count_gaps_in_sequence(
            full_release_order,
            data["release_ids"]
        )
        if recurrence_count > 0:
            count += 1

    return count


def recurrence_summary():
    full_release_order = get_release_ids_in_order()
    instance_map = get_instance_release_map()

    total_recurrences = 0
    max_recurrence = 0

    for _, data in instance_map.items():
        recurrence_count, _ = count_gaps_in_sequence(
            full_release_order,
            data["release_ids"]
        )
        total_recurrences += recurrence_count
        max_recurrence = max(max_recurrence, recurrence_count)

    return {
        "total_recurrence_events": total_recurrences,
        "max_recurrence_count_for_single_instance": max_recurrence
    }
