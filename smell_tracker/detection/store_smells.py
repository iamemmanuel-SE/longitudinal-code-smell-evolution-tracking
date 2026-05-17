from smell_tracker.db.schema import get_conn
from smell_tracker.detection.fetch_smells import simplify_smell


def delete_smells_for_release(release_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM smells WHERE release_id = ?", (release_id,))
        conn.commit()


def save_smells_for_release(release_id: int, raw_issues: list[dict]) -> None:
    with get_conn() as conn:
        for issue in raw_issues:
            smell = simplify_smell(issue)

            conn.execute(
                """
                INSERT INTO smells (
                    release_id,
                    sonar_issue_key,
                    rule_id,
                    severity,
                    file_path,
                    line,
                    message,
                    effort,
                    debt,
                    creation_date,
                    update_date,
                    tags
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    release_id,
                    smell["sonar_issue_key"],
                    smell["rule_id"],
                    smell["severity"],
                    smell["file_path"],
                    smell["line"],
                    smell["message"],
                    smell["effort"],
                    smell["debt"],
                    smell["creation_date"],
                    smell["update_date"],
                    smell["tags"],
                )
            )
        conn.commit()
