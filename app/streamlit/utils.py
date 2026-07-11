import requests
import streamlit as st
from typing import List, Dict, Any, Optional

# API Base URL
API_URL = "http://127.0.0.1:8000/api"


def apply_theme():
    """
    Apply a premium dark glassmorphism theme and custom typography to the Streamlit app.
    """
    st.markdown(
        """
        <style>
        /* Import Google Fonts */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap');

        /* Global Font Assignments */
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }
        h1, h2, h3, h4, h5, h6 {
            font-family: 'Outfit', sans-serif;
            font-weight: 700;
            color: #ffffff !important;
            letter-spacing: -0.02em;
        }

        /* Glassmorphism Layout Panels */
        div[data-testid="stSidebar"] {
            background-color: #0c0f1d !important;
            border-right: 1px solid rgba(255, 255, 255, 0.05);
        }

        /* Custom Cards styling */
        .glass-card {
            background: rgba(23, 28, 48, 0.5) !important;
            border: 1px solid rgba(255, 255, 255, 0.06) !important;
            border-radius: 16px !important;
            padding: 24px !important;
            backdrop-filter: blur(12px) !important;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3) !important;
            margin-bottom: 20px !important;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
            animation: fadeInUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) forwards !important;
        }
        .glass-card:hover {
            transform: translateY(-2px) !important;
            border-color: rgba(99, 102, 241, 0.4) !important;
            box-shadow: 0 12px 40px 0 rgba(99, 102, 241, 0.15) !important;
        }

        /* Keyframes for premium animations */
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(15px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        @keyframes pulseGlow {
            0% {
                box-shadow: 0 0 0 0 rgba(99, 102, 241, 0.4);
            }
            70% {
                box-shadow: 0 0 0 10px rgba(99, 102, 241, 0);
            }
            100% {
                box-shadow: 0 0 0 0 rgba(99, 102, 241, 0);
            }
        }

        /* Custom Metrics Styling */
        .metric-card {
            background: linear-gradient(135deg, rgba(23, 28, 48, 0.6) 0%, rgba(13, 17, 33, 0.8) 100%) !important;
            border: 1px solid rgba(255, 255, 255, 0.07) !important;
            border-radius: 16px !important;
            padding: 20px !important;
            text-align: center !important;
            transition: all 0.3s ease !important;
            animation: fadeInUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards !important;
        }
        .metric-card:hover {
            border-color: rgba(99, 102, 241, 0.3) !important;
            box-shadow: 0 10px 30px -10px rgba(99, 102, 241, 0.25) !important;
            transform: translateY(-2px) !important;
        }
        .metric-value {
            font-size: 2.2rem !important;
            font-weight: 800 !important;
            font-family: 'Outfit', sans-serif !important;
            background: linear-gradient(90deg, #818cf8 0%, #c084fc 100%) !important;
            -webkit-background-clip: text !important;
            -webkit-text-fill-color: transparent !important;
            margin: 10px 0 5px 0 !important;
        }
        .metric-label {
            font-size: 0.8rem !important;
            color: #94a3b8 !important;
            font-weight: 500 !important;
            text-transform: uppercase !important;
            letter-spacing: 0.05em !important;
        }

        /* Pulsing prediction label badges */
        .pulse-badge {
            padding: 10px 20px !important;
            border-radius: 8px !important;
            display: inline-block !important;
            font-weight: bold !important;
            letter-spacing: 1px !important;
            color: white !important;
            animation: pulseGlow 2s infinite !important;
        }

        /* Metric / Tag badges */
        .metric-badge {
            background: rgba(99, 102, 241, 0.15);
            border: 1px solid rgba(99, 102, 241, 0.3);
            color: #a5b4fc;
            padding: 4px 12px;
            border-radius: 9999px;
            font-size: 0.85rem;
            font-weight: 500;
            display: inline-flex;
            align-items: center;
            margin-right: 8px;
            margin-top: 4px;
        }

        /* Buttons Neon Gradient styling */
        .stButton>button {
            background: linear-gradient(90deg, #4f46e5 0%, #7c3aed 100%) !important;
            color: white !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 12px 28px !important;
            font-weight: 600 !important;
            font-family: 'Outfit', sans-serif !important;
            box-shadow: 0 4px 14px 0 rgba(99, 102, 241, 0.3) !important;
            transition: all 0.2s ease !important;
        }
        .stButton>button:hover {
            transform: translateY(-1px) !important;
            box-shadow: 0 6px 20px 0 rgba(99, 102, 241, 0.5) !important;
            background: linear-gradient(90deg, #6366f1 0%, #8b5cf6 100%) !important;
        }

        /* Decorative gradient bar */
        .header-bar {
            height: 4px;
            background: linear-gradient(90deg, #4f46e5 0%, #ec4899 50%, #8b5cf6 100%);
            border-radius: 2px;
            margin-bottom: 24px;
        }
        
        /* Custom Chat Elements */
        .bot-bubble {
            background: rgba(30, 41, 59, 0.45);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px 16px 16px 0px;
            padding: 14px;
            margin-bottom: 12px;
            color: #e2e8f0;
            animation: fadeInUp 0.4s ease-out !important;
        }
        
        .user-bubble {
            background: rgba(79, 70, 229, 0.25);
            border: 1px solid rgba(79, 70, 229, 0.5);
            border-radius: 16px 16px 0px 16px;
            padding: 14px;
            margin-bottom: 12px;
            color: #ffffff;
            animation: fadeInUp 0.4s ease-out !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


# API CLIENT UTILS

def get_repositories() -> List[Dict[str, Any]]:
    try:
        response = requests.get(f"{API_URL}/repositories", timeout=15)
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        st.error(f"Error fetching repositories: {e}")
        return []


def get_repository_details(repo_id: int) -> Optional[Dict[str, Any]]:
    try:
        response = requests.get(f"{API_URL}/repositories/{repo_id}", timeout=15)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error fetching repository details: {e}")
        return None


def ingest_repository(repo_url_or_name: str) -> Optional[Dict[str, Any]]:
    try:
        response = requests.post(
            f"{API_URL}/repositories/ingest",
            json={"repo_url_or_name": repo_url_or_name},
            timeout=120  # High timeout for cloning + indexing + summarization
        )
        if response.status_code == 200:
            return response.json()
        else:
            detail = response.json().get("detail", "Unknown server error")
            st.error(f"Ingestion failed: {detail}")
            return None
    except Exception as e:
        st.error(f"API Connection error: {e}")
        return None


def chat_with_repo(repo_id: int, question: str) -> Optional[Dict[str, Any]]:
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={"repo_id": repo_id, "question": question},
            timeout=45
        )
        if response.status_code == 200:
            return response.json()
        else:
            detail = response.json().get("detail", "Error generated in chat")
            st.error(f"Chat failed: {detail}")
            return None
    except Exception as e:
        st.error(f"API Connection error: {e}")
        return None


def explain_code(repo_id: int, file_path: str, symbol: Optional[str] = None) -> Optional[str]:
    try:
        response = requests.post(
            f"{API_URL}/explain",
            json={"repo_id": repo_id, "file_path": file_path, "symbol": symbol},
            timeout=45
        )
        if response.status_code == 200:
            return response.json().get("explanation")
        else:
            detail = response.json().get("detail", "Error generating code explanation")
            st.error(f"Explanation failed: {detail}")
            return None
    except Exception as e:
        st.error(f"API Connection error: {e}")
        return None


def list_repo_files(repo_id: int) -> List[str]:
    try:
        response = requests.get(f"{API_URL}/files/{repo_id}", timeout=15)
        if response.status_code == 200:
            return response.json().get("files", [])
        return []
    except Exception as e:
        st.error(f"Error fetching repo files: {e}")
        return []


def get_repository_analytics(repo_id: int) -> Optional[Dict[str, Any]]:
    try:
        response = requests.get(f"{API_URL}/repositories/{repo_id}/analytics", timeout=15)
        if response.status_code == 200:
            return response.json()
        else:
            detail = response.json().get("detail", "Error fetching repository analytics")
            st.error(f"Analytics failed: {detail}")
            return None
    except Exception as e:
        st.error(f"API Connection error: {e}")
        return None


def predict_issue(repo_id: int, title: str, body: str) -> Optional[Dict[str, Any]]:
    try:
        response = requests.post(
            f"{API_URL}/repositories/{repo_id}/predict",
            json={"title": title, "body": body},
            timeout=15
        )
        if response.status_code == 200:
            return response.json()
        else:
            detail = response.json().get("detail", "Error predicting issue metrics")
            st.error(f"Prediction failed: {detail}")
            return None
    except Exception as e:
        st.error(f"API Connection error: {e}")
        return None
