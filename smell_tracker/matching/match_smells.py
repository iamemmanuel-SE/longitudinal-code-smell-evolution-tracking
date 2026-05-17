import re
from smell_tracker.db.schema import get_conn


def normalize_message(message: str | None) -> str:
    if not message:
        return "no_message"

    text = message.lower().strip()

    # Replace numbers to reduce unstable message differences
    text = re.sub(r"\d+", "<num>", text)

    # Replace extra spaces
    text = re.sub(r"\s+", " ", text)

    return text


def build_instance_key(rule_id: str, file_path: str, line: int | None, message: str | None) -> str:
    """
    Identity model:
    - If line exists: rule + file + line
    - If line missing: rule + file + normalized message
    """
    if line is not None and line != -1:
        return f"{rule_id}::{file_path}::line::{line}"

    normalized = normalize_message(message)
    return f"{rule_id}::{file_path}::msg::{normalized}"


def get_smells_for_release(release_id: int) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT id, rule_id, file_path, line, message
            FROM smells
            WHERE release_id = ?
            """,
            (release_id,)
        ).fetchall()

    return [
        {
            "smell_id": row[0],
            "rule_id": row[1],
            "file_path": row[2],
            "line": row[3],
            "message": row[4],
        }
        for row in rows
    ]


def get_or_create_instance(conn, rule_id: str, file_path: str, line: int | None, message: str | None, release_id: int) -> int:
    instance_key = build_instance_key(rule_id, file_path, line, message)

    row = conn.execute(
        """
        SELECT id FROM smell_instances WHERE instance_key = ?
        """,
        (instance_key,)
    ).fetchone()

    if row:
        instance_id = row[0]
        conn.execute(
            """
            UPDATE smell_instances
            SET last_release_id = ?
            WHERE id = ?
            """,
            (release_id, instance_id)
        )
        return instance_id

    conn.execute(
        """
        INSERT INTO smell_instances (
            instance_key, rule_id, file_path, first_release_id, last_release_id, status
        )
        VALUES (?, ?, ?, ?, ?, 'active')
        """,
        (instance_key, rule_id, file_path, release_id, release_id)
    )

    row = conn.execute(
        """
        SELECT id FROM smell_instances WHERE instance_key = ?
        """,
        (instance_key,)
    ).fetchone()

    return row[0]


def link_release_smells_to_instances(release_id: int):
    smells = get_smells_for_release(release_id)

    with get_conn() as conn:
        for order_index, smell in enumerate(smells, start=1):
            instance_id = get_or_create_instance(
                conn,
                smell["rule_id"],
                smell["file_path"],
                smell["line"],
                smell["message"],
                release_id
            )

            conn.execute(
                """
                INSERT INTO smell_occurrences (instance_id, smell_id, release_id, occurrence_order)
                VALUES (?, ?, ?, ?)
                """,
                (instance_id, smell["smell_id"], release_id, order_index)
            )

        conn.commit()
