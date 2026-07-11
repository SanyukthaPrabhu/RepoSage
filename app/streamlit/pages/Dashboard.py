import sys
from pathlib import Path

# Resolve project root and add to sys.path
root = Path(__file__).resolve()
while root.name and not (root / "app").exists():
    root = root.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

import streamlit as st
from app.streamlit.utils import (
    apply_theme, get_repositories, get_repository_details, 
    list_repo_files, explain_code, get_repository_analytics, predict_issue
)
import os
import pandas as pd

st.set_page_config(
    page_title="RepoSage - Repository Dashboard",
    page_icon="📊",
    layout="wide"
)

# Apply premium visual design system
apply_theme()

st.title("📊 Repository Dashboard")
st.markdown('<div class="header-bar"></div>', unsafe_allow_html=True)

# Fetch repositories list
repos = get_repositories()

if not repos:
    st.info("No repositories have been ingested yet. Go back to Home and ingest a codebase!")
else:
    # Select repo
    repo_options = {f"{r['owner']}/{r['name']}": r for r in repos}
    selected_repo_name = st.selectbox("Select a Repository:", list(repo_options.keys()))

    selected_repo = repo_options[selected_repo_name]

    # Reload detailed details
    repo_details = get_repository_details(selected_repo["id"])

    if repo_details:
        # Create Tabs
        tab_summary, tab_code, tab_analytics, tab_predictor = st.tabs([
            "📝 Overview & Summary",
            "💻 Code Explorer",
            "📊 Issue & Commit Analytics",
            "🔮 AI Issue Triage & Predictions"
        ])

        # Tab 1: Overview & Summary
        with tab_summary:
            col1, col2 = st.columns([1, 2])
            with col1:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                st.subheader("Repository Details")
                st.write(f"👤 **Owner:** {repo_details['owner']}")
                st.write(f"📦 **Name:** {repo_details['name']}")
                st.write(f"🌐 **Language:** {repo_details['language']}")
                st.write(f"🔗 **Clone URL:** `{repo_details['clone_url']}`")
                st.markdown('</div>', unsafe_allow_html=True)

                st.markdown(
                    f"""
                    <div class="metric-card" style="margin-bottom: 12px;">
                        <div class="metric-label">⭐ Stars</div>
                        <div class="metric-value">{repo_details['stars']}</div>
                    </div>
                    <div class="metric-card" style="margin-bottom: 12px;">
                        <div class="metric-label">🍴 Forks</div>
                        <div class="metric-value">{repo_details['forks']}</div>
                    </div>
                    <div class="metric-card" style="margin-bottom: 12px;">
                        <div class="metric-label">🐛 Open Issues</div>
                        <div class="metric-value">{repo_details['open_issues']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            
            with col2:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                st.subheader("AI Repository Summary")
                if repo_details.get("summary"):
                    st.markdown(repo_details["summary"])
                else:
                    st.info("No summary generated yet.")
                st.markdown('</div>', unsafe_allow_html=True)

        # Tab 2: Code Explorer
        with tab_code:
            col_list, col_view = st.columns([1, 2])
            with col_list:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                st.subheader("Codebase Files")
                files = list_repo_files(repo_details["id"])
                if files:
                    selected_file = st.selectbox("Select file to view:", files)
                else:
                    st.write("No files indexed.")
                    selected_file = None
                st.markdown('</div>', unsafe_allow_html=True)
                
            with col_view:
                if selected_file:
                    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                    st.subheader(f"Code Viewer: {selected_file}")

                    repo_path = os.path.join("data", "repositories", repo_details["name"], selected_file)

                    try:
                        with open(repo_path, "r", encoding="utf-8", errors="ignore") as f:
                            code_content = f.read()

                        ext = os.path.splitext(selected_file)[1].lower()
                        lang = "python" if ext == ".py" else ("javascript" if ext in [".js", ".jsx"] else "text")
                        st.code(code_content, language=lang)

                        explain_btn = st.button("Generate AI Explanation for File")
                        if explain_btn:
                            with st.spinner("AI is analyzing file logic..."):
                                explanation = explain_code(repo_details["id"], selected_file)
                                if explanation:
                                    st.markdown("### AI Code Explanation")
                                    st.markdown(explanation)
                    except Exception as e:
                        st.error(f"Could not load file contents: {e}")

                    st.markdown('</div>', unsafe_allow_html=True)

        # Tab 3: Issue & Commit Analytics
        with tab_analytics:
            with st.spinner("Loading repository analytics..."):
                analytics = get_repository_analytics(repo_details["id"])
                
            if analytics:
                col_m1, col_m2 = st.columns(2)
                with col_m1:
                    st.markdown(
                        f"""
                        <div class="metric-card">
                            <div class="metric-label">📂 Total Issues Tracked</div>
                            <div class="metric-value">{analytics.get("issues_count", 0)}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                with col_m2:
                    st.markdown(
                        f"""
                        <div class="metric-card">
                            <div class="metric-label">💻 Total Commits Analyzed</div>
                            <div class="metric-value">{analytics.get("commits_count", 0)}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                col_chart, col_clusters = st.columns([1, 1])
                
                with col_chart:
                    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                    st.subheader("🔥 Hot Files (Touched in Bug Fixes)")
                    hot_files_list = analytics.get("hot_files", [])
                    if hot_files_list:
                        df = pd.DataFrame(hot_files_list)
                        # Display bar chart
                        st.bar_chart(data=df, x="file_path", y="bug_fixes")
                    else:
                        st.info("No bug-fixing commits identified in git history.")
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                with col_clusters:
                    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                    st.subheader("🏷️ Issue Themes (Unsupervised KMeans Clusters)")
                    clusters_list = analytics.get("clusters", [])
                    if clusters_list:
                        for cluster in clusters_list:
                            with st.expander(f"📁 {cluster['theme']} ({len(cluster['issues'])} issues)"):
                                for issue in cluster["issues"]:
                                    status_badge = "🟢" if issue["state"] == "open" else "🔴"
                                    st.markdown(f"{status_badge} `{issue['id']}` - {issue['title']}")
                    else:
                        st.info("No issues fetched for clustering.")
                    st.markdown('</div>', unsafe_allow_html=True)

        # Tab 4: AI Issue Triage & Predictions
        with tab_predictor:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.subheader("🔮 AI Incoming Issue Triage Predictor")
            st.markdown("Paste an issue's details below to automatically categorize its type and predict resolution effort.")
            
            p_title = st.text_input("New Issue Title:", placeholder="e.g. Database connection pool connection timeout under heavy load")
            p_body = st.text_area("New Issue Description:", placeholder="e.g. Users see operational errors when requesting dashboard pages simultaneously. The sqlalchemy database pool is exhausted.")
            
            predict_btn = st.button("Predict Triage Attributes")
            
            if predict_btn and p_title:
                with st.spinner("Evaluating features against trained ML models..."):
                    pred = predict_issue(repo_details["id"], p_title, p_body)
                    
                if pred:
                    col_res1, col_res2 = st.columns(2)
                    with col_res1:
                        st.markdown("#### Predicted Category Label")
                        lbl = pred["label"].upper()
                        # Color label based on type
                        color = "#ef4444" if lbl == "BUG" else ("#10b981" if lbl == "FEATURE" else "#3b82f6")
                        st.markdown(
                            f'<div class="pulse-badge" style="background-color:{color};">{lbl}</div>', 
                            unsafe_allow_html=True
                        )
                        
                    with col_res2:
                        st.markdown("#### Estimated Time-To-Close")
                        hours = pred["estimated_hours"]
                        days = round(hours / 24.0, 1)
                        time_desc = f"{hours} hours (~{days} days)" if hours >= 24 else f"{hours} hours"
                        st.markdown(f"### ⏱️ {time_desc}")
                        st.caption("Estimation based on description length, complexity, and historical closed timelines.")
                    
                    if pred.get("is_fallback"):
                        st.caption("ℹ️ *Note: Model running in fallback heuristic mode due to insufficient training issues in codebase.*")
            st.markdown('</div>', unsafe_allow_html=True)

