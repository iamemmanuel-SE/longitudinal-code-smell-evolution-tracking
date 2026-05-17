from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
from git import Repo, InvalidGitRepositoryError, NoSuchPathError
from smell_tracker.main import run_pipeline



REPORTS_DIR = Path("reports")

REQUIRED_REPORTS = [
    "summary_metrics.csv",
    "instances.csv",
    "priority_ranking.csv",
    "recurring_instances.csv",
]


def reports_exist() -> bool:
    return all((REPORTS_DIR / file).exists() for file in REQUIRED_REPORTS)


def clear_old_reports():
    REPORTS_DIR.mkdir(exist_ok=True)
    for file in REQUIRED_REPORTS:
        path = REPORTS_DIR / file
        if path.exists():
            path.unlink()

st.set_page_config(
    page_title="Code Smell Evolution Tracker",
    layout="wide"
)

# ------- st.write("RUNNING FILE:", __file__)--------#
# -------st.write("CURRENT WORKING DIRECTORY:", Path.cwd())-------#
# -------st.write("REPORTS DIR:", REPORTS_DIR.resolve())-------#


st.title("Code Smell Evolution Tracker Dashboard")
st.caption("Longitudinal analysis of SonarQube smell instances across releases")


# ---------- Stage 1: repository/release controls ----------

st.sidebar.header("Analysis Controls")

REPOSITORIES = {
    "node-red-admin": "/Users/emma/Desktop/node-red-admin",
    "express": "/Users/emma/Desktop/express",
    "lodash": "/Users/emma/Desktop/lodash",
    "webpack": "/Users/emma/Desktop/webpack",
    "eslint": "/Users/emma/Desktop/eslint",
    "prettier": "/Users/emma/Desktop/prettier",
}

repo_option = st.sidebar.selectbox(
    "Select repository",
    list(REPOSITORIES.keys()) + ["Custom local path"]
)

if repo_option == "Custom local path":
    repo_path = st.sidebar.text_input(
        "Enter local repository path",
        placeholder="/Users/emma/Desktop/my-project"
    )
else:
    repo_path = REPOSITORIES[repo_option]


def detect_tagged_releases(repo_path: str) -> list[dict]:
    repo = Repo(repo_path)
    tags = sorted(repo.tags, key=lambda t: t.commit.committed_datetime)

    return [
        {
            "tag_name": tag.name,
            "commit_hash": tag.commit.hexsha,
            "released_at": tag.commit.committed_datetime.isoformat()
        }
        for tag in tags
    ]


if st.sidebar.button("Detect Releases"):
    if not repo_path:
        st.sidebar.error("Please enter a repository path.")
    else:
        try:
            releases = detect_tagged_releases(repo_path)
            st.session_state["available_releases"] = releases
            st.session_state["repo_path"] = repo_path

            if releases:
                st.sidebar.success(f"Detected {len(releases)} tagged releases.")
            else:
                st.sidebar.warning("No Git tags/releases found in this repository.")

        except (InvalidGitRepositoryError, NoSuchPathError):
            st.sidebar.error("Invalid Git repository path.")
        except Exception as e:
            st.sidebar.error(f"Could not detect releases: {e}")


if "available_releases" in st.session_state:
    releases = st.session_state["available_releases"]

    if releases:
        st.sidebar.write("Detected releases:")
        st.sidebar.dataframe(
            pd.DataFrame(releases)[["tag_name", "released_at"]],
            use_container_width=True
        )

        version_count = st.sidebar.slider(
            "Number of latest releases to scan",
            min_value=1,
            max_value=len(releases),
            value=min(10, len(releases)),
            step=1
        )

        st.session_state["selected_version_count"] = version_count

        selected_releases = releases[-version_count:]
        st.sidebar.info(
            f"Selected latest {version_count} releases "
            f"from {selected_releases[0]['tag_name']} "
            f"to {selected_releases[-1]['tag_name']}."
        )


        if st.sidebar.button("Run Evolution Analysis"):
            st.session_state["reports_ready"] = False

            clear_old_reports()

            with st.spinner("Running evolution analysis. This may take a while..."):
                run_pipeline(
                    repo_path=st.session_state["repo_path"],
                    release_limit=st.session_state["selected_version_count"]
                )

            if reports_exist():
                st.session_state["reports_ready"] = True
                st.success("Analysis complete. Dashboard updated.")
                st.rerun()
            else:
                st.error("Analysis finished, but reports were not generated.")
                st.stop()


# ---------- helpers ----------

def load_csv(filename: str, dtype: dict | None = None) -> pd.DataFrame:
    path = REPORTS_DIR / filename
    if not path.exists():
        st.warning(
            f"Missing file: {path}. Run the analysis pipeline first to generate reports."
        )
        st.stop()
    return pd.read_csv(path, dtype=dtype)


# ---------- stop dashboard until user starts workflow ----------

if "available_releases" not in st.session_state:
    st.info(
        "Use the sidebar to select a repository and click 'Detect Releases' "
        "before viewing or running analysis."
    )
    st.stop()

if not st.session_state.get("reports_ready", False):
    st.info(
        "Select a repository, detect releases, choose the number of releases, "
        "then click 'Run Evolution Analysis' to generate dashboard results."
    )
    st.stop()    

# ---------- load data ----------

summary_df = load_csv("summary_metrics.csv")
instances_df = load_csv("instances.csv")
priority_df = load_csv(
    "priority_ranking.csv",
    dtype={
        "instance_key": "string",
        "rule_id": "string",
        "file_path": "string",
        "presence_sequence": "string",
    },
)
recurring_df = load_csv(
    "recurring_instances.csv",
    dtype={
        "instance_key": "string",
        "rule_id": "string",
        "file_path": "string",
        "presence_sequence": "string",
    },
)


# ---------- summary metrics ----------

st.subheader("Summary Metrics")

summary_map = dict(zip(summary_df["Metric"], summary_df["Value"]))

col1, col2, col3, col4 = st.columns(4)
col1.metric("Releases", summary_map.get("Total Releases", 0))
col2.metric("Smell Records", summary_map.get("Total Smell Records", 0))
col3.metric("Unique Instances", summary_map.get("Total Unique Instances", 0))
col4.metric("Persistent Instances", summary_map.get("Persistent Instances", 0))

col5, col6, col7 = st.columns(3)
col5.metric("Transient Instances", summary_map.get("Transient Instances", 0))
col6.metric("Recurring Instances", summary_map.get("Recurring Instances", 0))
col7.metric("Average Lifespan", summary_map.get("Average Lifespan", 0))

st.divider()


# ---------- Lifecycle Categories ----------

st.subheader("Lifecycle Categories")

lifecycle_df = pd.DataFrame({
    "category": ["Persistent", "Transient", "Recurring"],
    "count": [
        int(summary_map.get("Persistent Instances", 0)),
        int(summary_map.get("Transient Instances", 0)),
        int(summary_map.get("Recurring Instances", 0)),
    ]
})

fig_lifecycle = px.pie(
    lifecycle_df,
    names="category",
    values="count",
    title="Lifecycle Distribution of Smell Instances"
)
st.plotly_chart(fig_lifecycle, use_container_width=True)

st.divider()


# ---------- top rules ----------

st.subheader("Top Persistent Rules")

top_rules = (
    priority_df.groupby("rule_id")
    .size()
    .reset_index(name="count")
    .sort_values("count", ascending=False)
    .head(10)
)

fig_rules = px.bar(
    top_rules,
    x="rule_id",
    y="count",
    title="Top Persistent Rules"
)
st.plotly_chart(fig_rules, use_container_width=True)


# ---------- top files ----------

st.subheader("Top Hotspot Files")

top_files = (
    priority_df.groupby("file_path")
    .size()
    .reset_index(name="count")
    .sort_values("count", ascending=False)
    .head(10)
)

fig_files = px.bar(
    top_files,
    x="file_path",
    y="count",
    title="Top Files with Persistent Smells"
)
st.plotly_chart(fig_files, use_container_width=True)

st.divider()


# ---------- lifespan distribution ----------

st.subheader("Lifespan Distribution")

fig_lifespan = px.histogram(
    instances_df,
    x="lifespan",
    nbins=20,
    title="Distribution of Smell Lifespans"
)
st.plotly_chart(fig_lifespan, use_container_width=True)


# ---------- recurrence overview ----------

st.subheader("Recurring Smell Instances")

if recurring_df.empty:
    st.info("No recurring instances found.")
else:
    st.dataframe(
        recurring_df[[
            "instance_id",
            "rule_id",
            "file_path",
            "recurrence_count",
            "presence_sequence"
        ]],
        use_container_width=True
    )

st.divider()


# ---------- priority ranking ----------

st.subheader("Priority Ranking")

top_n = st.slider("Show top priority smells", min_value=5, max_value=50, value=10, step=5)

priority_view = priority_df.sort_values(
    by=["priority_score", "lifespan", "recurrence_count"],
    ascending=[False, False, False]
).head(top_n)

st.dataframe(priority_view, use_container_width=True)

priority_chart_df = priority_view.copy()
priority_chart_df["label"] = (
    priority_chart_df["rule_id"].astype(str) + " | " +
    priority_chart_df["file_path"].astype(str)
)

fig_priority = px.bar(
    priority_chart_df,
    x="label",
    y="priority_score",
    hover_data=["instance_key", "lifespan", "recurrence_count"],
    title="Top Priority Smell Instances"
)
st.plotly_chart(fig_priority, use_container_width=True)

st.divider()


# ---------- explorer ----------

st.subheader("Instance Explorer")

search_text = st.text_input("Search by rule ID or file path")

filtered_df = priority_df.copy()

if search_text:
    mask = (
        filtered_df["rule_id"].astype(str).str.contains(search_text, case=False, na=False) |
        filtered_df["file_path"].astype(str).str.contains(search_text, case=False, na=False) |
        filtered_df["instance_key"].astype(str).str.contains(search_text, case=False, na=False)
    )
    filtered_df = filtered_df[mask]

st.dataframe(filtered_df, use_container_width=True)

st.divider()


# ---------- sequence viewer ----------

st.subheader("Selected Smell Sequence Viewer")

if not priority_df.empty:
    selectable_df = priority_df.copy()
    selectable_df["display_label"] = (
        selectable_df["rule_id"].astype(str)
        + " | "
        + selectable_df["file_path"].astype(str)
        + " | priority="
        + selectable_df["priority_score"].astype(str)
    )

    selected_label = st.selectbox(
        "Choose a smell instance",
        options=selectable_df["display_label"].tolist()
    )

    selected_row = selectable_df[selectable_df["display_label"] == selected_label].iloc[0]

    st.markdown("### Selected Instance Details")
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Rule", selected_row["rule_id"])
    col_b.metric("Lifespan", int(selected_row["lifespan"]))
    col_c.metric("Recurrence", int(selected_row["recurrence_count"]))

    st.write("**File Path:**", selected_row["file_path"])
    st.write("**Instance Key:**", selected_row["instance_key"])
    st.write("**Presence Sequence:**", selected_row["presence_sequence"])

    seq = str(selected_row["presence_sequence"])
    seq_df = pd.DataFrame({
        "release_position": list(range(1, len(seq) + 1)),
        "present": [int(ch) for ch in seq]
    })

    fig_seq = px.bar(
        seq_df,
        x="release_position",
        y="present",
        title="Presence Across Releases"
    )
    fig_seq.update_yaxes(tickvals=[0, 1], title="Presence (1=yes, 0=no)")
    fig_seq.update_xaxes(title="Release Order")
    st.plotly_chart(fig_seq, use_container_width=True)
else:
    st.info("No priority data available.")
