import sys
from pathlib import Path

# Resolve project root and add to sys.path
root = Path(__file__).resolve()
while root.name and not (root / "app").exists():
    root = root.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

import streamlit as st
from app.streamlit.utils import apply_theme, get_repositories, chat_with_repo

st.set_page_config(
    page_title="RepoSage - Chat",
    page_icon="💬",
    layout="wide"
)

# Apply premium visual design system
apply_theme()

st.title("💬 Chat with Repository")
st.markdown('<div class="header-bar"></div>', unsafe_allow_html=True)

repos = get_repositories()

if not repos:
    st.info("No repositories have been ingested yet. Go back to Home and ingest a codebase!")
else:
    # Select repo
    repo_options = {f"{r['owner']}/{r['name']}": r for r in repos}

    # Initialize session state for selected repository and chat history
    if "selected_repo_name" not in st.session_state:
        st.session_state.selected_repo_name = list(repo_options.keys())[0]
        st.session_state.chat_history = []
        st.session_state.last_sources = []

    selected_repo_name = st.selectbox(
        "Select a Repository:",
        list(repo_options.keys()),
        index=list(repo_options.keys()).index(st.session_state.selected_repo_name)
    )

    # If selected repository changes, clear chat history
    if selected_repo_name != st.session_state.selected_repo_name:
        st.session_state.selected_repo_name = selected_repo_name
        st.session_state.chat_history = []
        st.session_state.last_sources = []
        st.rerun()

    selected_repo = repo_options[selected_repo_name]

    # Layout: chat on the left, retrieved context sources on the right
    col_chat, col_sources = st.columns([2, 1])

    with col_chat:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader(f"Conversation: {selected_repo_name}")

        # Display chat history
        chat_container = st.container(height=500)
        with chat_container:
            for message in st.session_state.chat_history:
                if message["role"] == "user":
                    st.markdown(
                        f'<div class="user-bubble">🧑‍💻 <strong>You:</strong><br/>{message["content"]}</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f'<div class="bot-bubble">🤖 <strong>RepoSage:</strong><br/>{message["content"]}</div>',
                        unsafe_allow_html=True
                    )

        # Chat input
        if question := st.chat_input("Ask a question about the repository..."):
            # Display user message instantly
            st.session_state.chat_history.append({"role": "user", "content": question})
            st.rerun()

        # Generate bot response if user just asked a question
        if st.session_state.chat_history and st.session_state.chat_history[-1]["role"] == "user":
            user_msg = st.session_state.chat_history[-1]["content"]
            with st.spinner("Analyzing codebase & generating response..."):
                response = chat_with_repo(selected_repo["id"], user_msg)

                if response:
                    answer = response["answer"]
                    sources = response["sources"]
                    st.session_state.chat_history.append({"role": "assistant", "content": answer})
                    st.session_state.last_sources = sources
                else:
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": "Sorry, I had trouble processing your question. Please verify your connection/API key."
                    })
                    st.session_state.last_sources = []
            st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    with col_sources:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("Retrieved Code Context")

        if st.session_state.last_sources:
            st.write(f"Showing **{len(st.session_state.last_sources)}** context segments used to answer your last question:")
            for idx, source in enumerate(st.session_state.last_sources):
                with st.expander(f"📄 {source['name']} ({source['doc_type']}) - lines {source['start_line']}-{source['end_line']}"):
                    st.caption(f"Path: `{source['file_path']}`")
                    # Highlight code snippet
                    st.code(source["content"], language=source["language"])
        else:
            st.info("Retrieved codebase snippets will appear here when you chat.")
        st.markdown('</div>', unsafe_allow_html=True)
