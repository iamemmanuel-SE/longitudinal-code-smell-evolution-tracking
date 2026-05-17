from git import Repo
from git.exc import GitCommandError
from smell_tracker.config import DEFAULT_REPO_PATH
from smell_tracker.db.schema import get_conn


def extract_tagged_releases(limit: int | None = 10, repo_path: str | None = None):
    repo_path = repo_path or DEFAULT_REPO_PATH
    repo = Repo(repo_path)

    tags = sorted(repo.tags, key=lambda t: t.commit.committed_datetime)

    if limit is not None:
        tags = tags[-limit:]

    return [
        {
            "tag_name": tag.name,
            "commit_hash": tag.commit.hexsha,
            "released_at": tag.commit.committed_datetime.isoformat()
        }
        for tag in tags
    ]


def get_total_tag_count(repo_path: str | None = None) -> int:
    repo_path = repo_path or DEFAULT_REPO_PATH
    repo = Repo(repo_path)
    return len(repo.tags)


def save_releases(releases):
    with get_conn() as conn:
        for release in releases:
            conn.execute(
                """
                INSERT OR IGNORE INTO releases (tag_name, commit_hash, released_at)
                VALUES (?, ?, ?)
                """,
                (
                    release["tag_name"],
                    release["commit_hash"],
                    release["released_at"]
                )
            )
        conn.commit()


def get_release_id(tag_name: str):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id FROM releases WHERE tag_name = ?",
            (tag_name,)
        ).fetchone()
        return row[0] if row else None


def checkout_release(tag_name: str, repo_path: str | None = None):
    repo_path = repo_path or DEFAULT_REPO_PATH
    repo = Repo(repo_path)
    repo.git.checkout(tag_name)


def get_current_branch_name(repo_path: str | None = None):
    repo_path = repo_path or DEFAULT_REPO_PATH
    repo = Repo(repo_path)

    try:
        return repo.active_branch.name
    except TypeError:
        return None


def restore_branch(branch_name: str | None, repo_path: str | None = None):
    if not branch_name:
        return

    repo_path = repo_path or DEFAULT_REPO_PATH
    repo = Repo(repo_path)

    try:
        repo.git.checkout(branch_name)
    except GitCommandError as e:
        print(f"Warning: could not restore branch '{branch_name}': {e}")
