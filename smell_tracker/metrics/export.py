import csv
from pathlib import Path

from smell_tracker.db.schema import get_conn
from smell_tracker.metrics.summary import (
    total_releases_processed,
    total_smell_records,
    total_unique_instances,
    persistent_instance_count,
    transient_instance_count,
)
from smell_tracker.metrics.lifespan import average_lifespan_in_releases
from smell_tracker.metrics.recurrence import (
    recurring_instance_count,
    recurrence_summary,
    get_recurring_instances,
)
from smell_tracker.metrics.priority import get_priority_rankings


REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(exist_ok=True)


def export_summary():
    file_path = REPORT_DIR / "summary_metrics.csv"

    recurrence_info = recurrence_summary()

    with open(file_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Metric", "Value"])
        writer.writerow(["Total Releases", total_releases_processed()])
        writer.writerow(["Total Smell Records", total_smell_records()])
        writer.writerow(["Total Unique Instances", total_unique_instances()])
        writer.writerow(["Persistent Instances", persistent_instance_count()])
        writer.writerow(["Transient Instances", transient_instance_count()])
        writer.writerow(["Recurring Instances", recurring_instance_count()])
        writer.writerow(["Total Recurrence Events", recurrence_info["total_recurrence_events"]])
        writer.writerow(["Max Recurrence Count", recurrence_info["max_recurrence_count_for_single_instance"]])
        writer.writerow(["Average Lifespan", round(average_lifespan_in_releases(), 2)])


def export_instances():
    file_path = REPORT_DIR / "instances.csv"

    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT
                si.id,
                si.instance_key,
                si.rule_id,
                si.file_path,
                si.first_release_id,
                si.last_release_id,
                COUNT(DISTINCT so.release_id) AS lifespan
            FROM smell_instances si
            JOIN smell_occurrences so ON si.id = so.instance_id
            GROUP BY si.id
            """
        ).fetchall()

    with open(file_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "instance_id",
            "instance_key",
            "rule_id",
            "file_path",
            "first_release",
            "last_release",
            "lifespan"
        ])
        writer.writerows(rows)


def export_priority():
    file_path = REPORT_DIR / "priority_ranking.csv"
    data = get_priority_rankings(1000)

    with open(file_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "instance_id",
            "instance_key",
            "rule_id",
            "file_path",
            "lifespan",
            "recurrence_count",
            "priority_score",
            "presence_sequence"
        ])
        writer.writerows(data)


def export_recurring():
    file_path = REPORT_DIR / "recurring_instances.csv"
    data = get_recurring_instances(1000)

    with open(file_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "instance_id",
            "instance_key",
            "rule_id",
            "file_path",
            "recurrence_count",
            "presence_sequence"
        ])
        writer.writerows(data)


def export_all():
    print("\nExporting CSV reports...")
    export_summary()
    export_instances()
    export_priority()
    export_recurring()
    print("Reports saved in /reports folder")
