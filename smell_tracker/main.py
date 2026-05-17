from pathlib import Path

from smell_tracker.mining.releases import (
    extract_tagged_releases,
    save_releases,
    get_release_id,
    checkout_release,
    get_current_branch_name,
    restore_branch,
)
from smell_tracker.detection.sonar_runner import run_sonar_scan
from smell_tracker.detection.fetch_smells import fetch_code_smells
from smell_tracker.detection.store_smells import save_smells_for_release, delete_smells_for_release
from smell_tracker.matching.match_smells import link_release_smells_to_instances
from smell_tracker.metrics.persistence import (
    count_instances_seen_in_multiple_releases,
    get_persistent_instances,
)
from smell_tracker.metrics.summary import (
    total_releases_processed,
    total_smell_records,
    total_unique_instances,
    persistent_instance_count,
    transient_instance_count,
    top_persistent_rules,
    top_persistent_files,
)
from smell_tracker.metrics.lifespan import (
    get_instance_lifespans,
    average_lifespan_in_releases,
)
from smell_tracker.metrics.recurrence import (
    recurring_instance_count,
    recurrence_summary,
    get_recurring_instances,
)
from smell_tracker.db.schema import init_db, reset_database
from smell_tracker.metrics.priority import get_priority_rankings
from smell_tracker.metrics.export import export_all
from smell_tracker.config import DEFAULT_REPO_PATH


def make_project_key(repo_path: str) -> str:
    repo_name = Path(repo_path).name.lower()
    safe_name = repo_name.replace(" ", "-").replace("_", "-")
    return f"smell-tracker-{safe_name}"


def run_pipeline(repo_path: str | None = None, release_limit: int | None = 10):
    repo_path = repo_path or DEFAULT_REPO_PATH
    project_key = make_project_key(repo_path)

    init_db()
    reset_database()

    original_branch = get_current_branch_name(repo_path)
    print(f"Original branch: {original_branch}")
    print(f"Repository path: {repo_path}")
    print(f"SonarQube project key: {project_key}")

    releases = extract_tagged_releases(
        limit=release_limit,
        repo_path=repo_path
    )

    save_releases(releases)

    print(f"Processing {len(releases)} releases:")

    try:
        for release in releases:
            tag = release["tag_name"]
            release_id = get_release_id(tag)

            print(f"\n--- Checking out {tag} ---")
            checkout_release(tag, repo_path)

            print(f"Running SonarQube scan for {tag}...")
            run_sonar_scan(repo_path=repo_path, project_key=project_key)

            print(f"Fetching smells for {tag}...")
            raw_issues = fetch_code_smells(project_key=project_key)

            print(f"Fetched {len(raw_issues)} smells for {tag}")

            delete_smells_for_release(release_id)
            save_smells_for_release(release_id, raw_issues)
            print(f"Saved smells for release {tag} (release_id={release_id})")

            link_release_smells_to_instances(release_id)
            print(f"Linked smells to instances for release {tag}")

    finally:
        restore_branch(original_branch, repo_path)
        print(f"Restored branch: {original_branch}")

    print_results()
    export_all()


def print_results():
    print("\n=== SUMMARY METRICS ===")
    print(f"Total releases processed: {total_releases_processed()}")
    print(f"Total smell records: {total_smell_records()}")
    print(f"Total unique instances: {total_unique_instances()}")
    print(f"Persistent instances: {persistent_instance_count()}")
    print(f"Transient instances: {transient_instance_count()}")
    print(f"Average lifespan (in releases): {average_lifespan_in_releases():.2f}")

    persistent_count = count_instances_seen_in_multiple_releases()
    print(f"\nPersistent instances across releases: {persistent_count}")

    print("\nTop persistent instances:")
    for row in get_persistent_instances(10):
        print(row)

    print("\nTop persistent rules:")
    for row in top_persistent_rules(10):
        print(row)

    print("\nTop persistent files:")
    for row in top_persistent_files(10):
        print(row)

    print("\nTop lifespans:")
    for row in get_instance_lifespans(10):
        print(row)

    print("\n=== RECURRENCE METRICS ===")
    print(f"Recurring instances: {recurring_instance_count()}")

    recurrence_info = recurrence_summary()
    print(f"Total recurrence events: {recurrence_info['total_recurrence_events']}")
    print(
        "Max recurrence count for a single instance: "
        f"{recurrence_info['max_recurrence_count_for_single_instance']}"
    )

    print("\nTop recurring instances:")
    for row in get_recurring_instances(10):
        print(row)

    print("\n=== PRIORITY RANKING ===")
    print("Top priority smell instances:")
    for row in get_priority_rankings(10):
        print(row)


def main():
    run_pipeline(
        repo_path=DEFAULT_REPO_PATH,
        release_limit=10
    )


if __name__ == "__main__":
    main()
