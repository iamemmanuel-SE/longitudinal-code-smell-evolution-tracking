import re
import time
import subprocess
import requests

from smell_tracker.config import (
    SONAR_URL,
    SONAR_TOKEN,
    SONAR_PROJECT_KEY,
    DEFAULT_REPO_PATH,
)


def wait_for_sonar_task(scanner_output: str, timeout_seconds: int = 120):
    match = re.search(r"/api/ce/task\?id=([A-Za-z0-9_\-]+)", scanner_output)

    if not match:
        print("Warning: Could not find SonarQube background task ID.")
        time.sleep(5)
        return

    task_id = match.group(1)
    task_url = f"{SONAR_URL}/api/ce/task"

    start_time = time.time()

    while time.time() - start_time < timeout_seconds:
        response = requests.get(
            task_url,
            params={"id": task_id},
            auth=(SONAR_TOKEN, "")
        )
        response.raise_for_status()

        task = response.json()["task"]
        status = task["status"]

        print(f"SonarQube background task status: {status}")

        if status == "SUCCESS":
            return

        if status in ["FAILED", "CANCELED"]:
            raise RuntimeError(f"SonarQube background task {status}")

        time.sleep(3)

    raise TimeoutError("Timed out waiting for SonarQube background task.")


def run_sonar_scan(repo_path: str | None = None, project_key: str | None = None):
    repo_path = repo_path or DEFAULT_REPO_PATH
    project_key = project_key or SONAR_PROJECT_KEY

    command = [
        "sonar-scanner",
        f"-Dsonar.projectKey={project_key}",
        "-Dsonar.sources=.",
        f"-Dsonar.host.url={SONAR_URL}",
        f"-Dsonar.login={SONAR_TOKEN}",
    ]

    result = subprocess.run(
        command,
        cwd=repo_path,
        capture_output=True,
        text=True,
    )

    print(result.stdout)

    if result.returncode != 0:
        error_message = result.stderr or result.stdout
        print(error_message)
        raise RuntimeError(f"Sonar scan failed:\n{error_message}")

    wait_for_sonar_task(result.stdout)
