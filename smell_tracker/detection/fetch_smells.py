import time
import requests
from smell_tracker.config import SONAR_URL, SONAR_TOKEN, SONAR_PROJECT_KEY


def fetch_code_smells(project_key: str | None = None, retries: int = 10, delay: int = 3) -> list[dict]:
    project_key = project_key or SONAR_PROJECT_KEY

    url = f"{SONAR_URL}/api/issues/search"
    all_issues = []
    page = 1
    page_size = 100

    for attempt in range(1, retries + 1):
        try:
            while True:
                params = {
                    "componentKeys": project_key,
                    "types": "CODE_SMELL",
                    "p": page,
                    "ps": page_size,
                }

                response = requests.get(
                    url,
                    params=params,
                    auth=(SONAR_TOKEN, "")
                )

                if response.status_code == 400:
                    raise RuntimeError(
                        f"SonarQube project/issues not ready for key '{project_key}'. "
                        f"Response: {response.text}"
                    )

                response.raise_for_status()

                data = response.json()
                issues = data.get("issues", [])
                all_issues.extend(issues)

                paging = data.get("paging", {})
                total = paging.get("total", 0)

                if page * page_size >= total:
                    return all_issues

                page += 1

        except Exception as e:
            if attempt == retries:
                raise

            print(f"Fetch attempt {attempt}/{retries} failed: {e}")
            print(f"Waiting {delay} seconds before retrying...")
            time.sleep(delay)

            all_issues = []
            page = 1

    return all_issues


def simplify_smell(issue: dict) -> dict:
    component = issue.get("component", "")
    file_path = component.split(":", 1)[-1] if ":" in component else component

    return {
        "sonar_issue_key": issue.get("key"),
        "rule_id": issue.get("rule"),
        "severity": issue.get("severity"),
        "file_path": file_path,
        "line": issue.get("line"),
        "message": issue.get("message"),
        "effort": issue.get("effort"),
        "debt": issue.get("debt"),
        "creation_date": issue.get("creationDate"),
        "update_date": issue.get("updateDate"),
        "tags": ",".join(issue.get("tags", [])),
    }
