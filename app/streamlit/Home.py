import sys
from pathlib import Path

# Resolve project root and add to sys.path
root = Path(__file__).resolve()
while root.name and not (root / "app").exists():
    root = root.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

import streamlit as st
from app.streamlit.utils import apply_theme, ingest_repository, get_repositories

st.set_page_config(
    page_title="RepoSage - AI Repository Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply premium visual design system
apply_theme()

st.title("🤖 RepoSage")
st.markdown('<div class="header-bar"></div>', unsafe_allow_html=True)

st.markdown(
    """
    ### Welcome to RepoSage! 
    RepoSage is an advanced, AI-powered codebase exploration tool.
    Input a GitHub URL or a repository name to clone, parse, index, and explore its code structure using hybrid vector + keyword semantic search.
    """
)

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("Ingest a New Repository")

    repo_input = st.text_input(
        "GitHub Repository URL or Owner/Name:",
        placeholder="https://github.com/pallets/flask OR pallets/flask",
        help="Paste a full GitHub HTTPS URL or just the username/repository format."
    )

    submit_button = st.button("Ingest & Index Codebase")
    st.markdown('</div>', unsafe_allow_html=True)

    if submit_button and repo_input:
        with st.status("Ingesting repository...", expanded=True) as status:
            st.write("1. Fetching metadata from GitHub & cloning codebase...")
            # Trigger backend ingestion
            repo_data = ingest_repository(repo_input)

            if repo_data:
                st.write("2. Parsing files & generating FAISS vector store chunks...")
                st.write("3. Running AI summarization and architecture outline...")
                status.update(
                    label=f"Ingestion and indexing complete! Repository: {repo_data['owner']}/{repo_data['name']}",
                    state="complete",
                    expanded=False
                )
                st.success(f"🎉 **{repo_data['owner']}/{repo_data['name']}** has been fully processed and indexed!")
                st.balloons()
            else:
                status.update(label="Ingestion failed. Check logs/inputs.", state="error")

with col2:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("Available Codebases")

    repos = get_repositories()
    if repos:
        st.write(f"Currently monitoring **{len(repos)}** codebases:")
        for r in repos:
            st.markdown(
                f"""
                <div style="margin-bottom:12px; padding-bottom:8px; border-bottom:1px solid rgba(255,255,255,0.05)">
                    <strong>{r['owner']}/{r['name']}</strong><br/>
                    <span class="metric-badge">⭐ {r['stars']} stars</span>
                    <span class="metric-badge">🍴 {r['forks']} forks</span>
                </div>
                """,
                unsafe_allow_html=True
            )
        st.info("👈 Navigate to the Dashboard or Chat page in the sidebar to explore them!")
    else:
        st.write("No codebases currently indexed. Ingest one to get started!")
    st.markdown('</div>', unsafe_allow_html=True)
