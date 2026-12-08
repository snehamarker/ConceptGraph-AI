"""
=============================================================================
ConceptGraph AI: Student Edition
=============================================================================
AI-Powered PDF to Interactive Knowledge Graph Generator & Study Studio.
A modern, aesthetic, student-friendly learning platform featuring:
- Soft pastel aesthetics (cream, mint green, lavender, light purple)
- Clean scrollable landing page with educational illustration
- Physics-driven semantic knowledge graph (NetworkX + PyVis)
- Clickable concept cards & detailed explanations with page citations
- Grounded document Q&A (Ask Your PDF) with verifiable sources
- Step-by-step smart learning path progression with completion tracking
- Auto-generated 4-option quizzes and interactive flip flashcards
- Smart revision mode targeting unmastered concepts
- Persistent personal study library (SQLite)
- Downloadable study guides, flashcard decks, graphs, and concept dictionaries
=============================================================================
"""

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import os
import sys
from datetime import datetime

import streamlit as st

# LOGIN SYSTEM

# def login_page():

#     st.markdown("""
#         <style>
#         .stApp {
#             background: linear-gradient(135deg, #F5F0FF, #F0FFF8);
#         }
#         </style>
#     """, unsafe_allow_html=True)

#     st.markdown(
#         "<h1 style='text-align:center;color:#4C1D95;'>🧠 ConceptGraph AI</h1>",
#         unsafe_allow_html=True
#     )

#     st.markdown(
#         "<p style='text-align:center;color:#64748B;'>Student Edition • Your AI Study Companion</p>",
#         unsafe_allow_html=True
#     )

#     st.markdown("<br>", unsafe_allow_html=True)

#     col1, col2, col3 = st.columns([1, 1.5, 1])

#     with col2:
#         st.markdown("## Welcome Back! 👋")
#         st.write("Login to continue your learning journey.")

#         with st.form("login_form"):
#             username = st.text_input("Username")
#             password = st.text_input(
#                 "Password",
#                 type="password"
#             )

#             login_btn = st.form_submit_button(
#                 "Login",
#                 use_container_width=True
#             )

#         if login_btn:
#             correct_user = st.secrets["auth"]["username"]
#             correct_pass = st.secrets["auth"]["password"]

#             if username == correct_user and password == correct_pass:
#                 st.session_state.authenticated = True
#                 st.rerun()
#             else:
#                 st.error("Invalid username or password!")

#         st.caption("🔒 Secure access to your personal study workspace.")


# if "authenticated" not in st.session_state:
#     st.session_state.authenticated = False

# if not st.session_state.authenticated:
#     login_page()
#     st.stop()

# Ensure local src directory is on Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Core and utility imports with defensive fallbacks
try:
    from src.pdf_processor import extract_pdf_data, get_preview_snippet, format_file_size
except ImportError:
    try:
        from src import extract_pdf_data, get_preview_snippet, format_file_size
    except ImportError:
        from src.pdf_processor import extract_pdf_data, get_preview_snippet
        def format_file_size(num_bytes: int) -> str:
            if num_bytes <= 0:
                return "0 B"
            if num_bytes < 1024:
                return f"{num_bytes} B"
            elif num_bytes < 1024 * 1024:
                return f"{num_bytes / 1024:.2f} KB"
            elif num_bytes < 1024 * 1024 * 1024:
                return f"{num_bytes / (1024 * 1024):.2f} MB"
            else:
                return f"{num_bytes / (1024 * 1024 * 1024):.2f} GB"

from src.concept_extractor import extract_all_concepts, SPACY_INSTALLED, SKLEARN_INSTALLED
from src.graph_builder import build_networkx_graph, generate_pyvis_html, NETWORKX_INSTALLED, PYVIS_INSTALLED
from src.analytics import calculate_graph_metrics, get_top_connected_pairs
from src.concept_explainer import generate_concept_explanation
from src.document_qa import answer_document_query, answer_nova_query
from src.learning_path import generate_learning_path
from src.quiz_generator import generate_study_package
from src.storage import (
    init_db,
    save_study_document,
    list_saved_documents,
    load_study_document,
    delete_study_document
)
from src.export_manager import (
    export_concepts_to_csv,
    export_flashcards_to_csv,
    export_learning_path_to_json,
    export_study_guide_markdown,
    export_graph_to_graphml
)


# -----------------------------------------------------------------------------
# Streamlit Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="ConceptGraph AI | Student Edition",
    page_icon="📓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Consistent Purple & Mint Open-Notebook Brand Logo SVG
NOTEBOOK_LOGO_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36" width="32" height="32" style="flex-shrink: 0;">
  <rect x="2" y="2" width="32" height="32" rx="9" fill="#EDE9FE" stroke="#C4B5FD" stroke-width="1.5"/>
  <path d="M9 11.5C9 10.4 9.9 9.5 11 9.5H17.5V26.5H11C9.9 26.5 9 25.6 9 24.5V11.5Z" fill="#8B5CF6"/>
  <path d="M18.5 9.5H25C26.1 9.5 27 10.4 27 11.5V24.5C27 25.6 26.1 26.5 25 26.5H18.5V9.5Z" fill="#34D399"/>
  <line x1="18" y1="9.5" x2="18" y2="26.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <line x1="11.5" y1="14" x2="15.5" y2="14" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round"/>
  <line x1="11.5" y1="18" x2="15.5" y2="18" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round"/>
  <line x1="20.5" y1="14" x2="24.5" y2="14" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round"/>
  <line x1="20.5" y1="18" x2="24.5" y2="18" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round"/>
</svg>
"""


# -----------------------------------------------------------------------------
# Load Custom Pastel Theme Stylesheet
# -----------------------------------------------------------------------------
def load_css(css_file_path: str):
    """Injects custom CSS styling for soft pastel aesthetics."""
    if os.path.exists(css_file_path):
        with open(css_file_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


css_path = os.path.join(os.path.dirname(__file__), "assets", "style.css")
load_css(css_path)

# -----------------------------------------------------------------------------
# Sidebar design: brain logo, icon navigation, promo card
# -----------------------------------------------------------------------------
from urllib.parse import quote


def _sparkle(x, y, s=6, color="#A78BFA"):
    k = s * 0.27
    return (
        f'<path d="M{x} {y-s} L{x+k} {y-k} L{x+s} {y} L{x+k} {y+k} L{x} {y+s} '
        f'L{x-k} {y+k} L{x-s} {y} L{x-k} {y-k} Z" fill="{color}"/>'
    )


_BRAIN_HALF = (
    '<path d="M45 18c-3-7-14-8-19-2-6 0-11 5-10 11-5 3-6 10-2 15-2 6 2 12 8 13 3 5 11 6 15 1 2 2 5 3 8 3"/>'
    '<path d="M30 30c4 0 7 3 7 7"/><path d="M24 46c5-1 9 2 10 6"/><path d="M22 36c-3 1-4 4-3 6"/>'
)
BRAIN_LOGO_SVG = (
    '<svg viewBox="0 0 90 76" width="88" height="74" xmlns="http://www.w3.org/2000/svg">'
    '<g fill="none" stroke="#7C3AED" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'
    f'<g>{_BRAIN_HALF}</g>'
    f'<g transform="translate(90 0) scale(-1 1)">{_BRAIN_HALF}</g>'
    '<path d="M45 18V59"/>'
    '</g>'
    + _sparkle(10, 16, 6) + _sparkle(80, 12, 5) + _sparkle(82, 50, 4, "#C4B5FD")
    + '</svg>'
)

_SHIELD_SVG = (
    '<svg viewBox="0 0 24 24" width="18" height="18" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M12 2l8 3v6c0 5-3.4 9.3-8 11-4.6-1.7-8-6-8-11V5z" fill="#10B981"/>'
    '<path d="M8 12l3 3 5-6" fill="none" stroke="#FFFFFF" stroke-width="2.2" '
    'stroke-linecap="round" stroke-linejoin="round"/></svg>'
)

SIDEBAR_HEADER_HTML = (
    '<div style="text-align:center;padding:0.2rem 0 0.8rem 0;">'
    + BRAIN_LOGO_SVG +
    '<div style="font-size:1.5rem;font-weight:900;color:#2E1065;line-height:1.15;margin-top:0.3rem;">'
    'ConceptGraph<br>AI</div>'
    '<div style="margin-top:0.7rem;display:flex;flex-direction:column;align-items:center;gap:0.5rem;">'
    '<span style="background:#D1FAE5;color:#065F46;border-radius:999px;padding:0.28rem 1rem;'
    'font-weight:700;font-size:0.85rem;">Student Edition 🎓</span>'
    '<span style="background:#D1FAE5;color:#065F46;border-radius:999px;padding:0.28rem 0.9rem;'
    'font-weight:700;font-size:0.85rem;display:inline-flex;align-items:center;gap:0.4rem;">'
    + _SHIELD_SVG + '100% Local</span>'
    '</div></div>'
)

SIDEBAR_PROMO_HTML = (
    '<div style="margin-top:1rem;border-radius:18px;overflow:hidden;position:relative;height:150px;'
    'background:linear-gradient(160deg,#F5F3FF 0%,#EDE9FE 100%);border:1.5px solid #DDD6FE;">'
    '<div style="padding:0.9rem 1rem;font-weight:800;color:#2E1065;font-size:1.02rem;line-height:1.3;'
    'position:relative;z-index:2;">Learn Smarter,<br>Not Harder ✨</div>'
    '<svg viewBox="0 0 220 90" xmlns="http://www.w3.org/2000/svg" '
    'style="position:absolute;bottom:0;left:0;width:100%;height:auto;">'
    '<path d="M0 60 Q60 35 120 58 T220 50 V90 H0Z" fill="#DDD6FE"/>'
    '<path d="M0 74 Q70 54 140 74 T220 68 V90 H0Z" fill="#A7F3D0" opacity="0.85"/>'
    '<g transform="translate(168 40) rotate(40)">'
    '<path d="M-3 17 Q0 32 3 17Z" fill="#FBBF24"/>'
    '<path d="M-6 8 L-14 19 L-6 15Z" fill="#8B5CF6"/><path d="M6 8 L14 19 L6 15Z" fill="#8B5CF6"/>'
    '<path d="M0 -22 C10 -12 10 8 6 16 L-6 16 C-10 8 -10 -12 0 -22Z" fill="#FFFFFF" stroke="#8B5CF6" stroke-width="2"/>'
    '<circle cx="0" cy="-4" r="4" fill="#C4B5FD" stroke="#8B5CF6" stroke-width="1.5"/>'
    '</g>'
    + _sparkle(120, 28, 4, "#FBBF24") + _sparkle(24, 40, 3, "#C4B5FD")
    + '</svg></div>'
    '<div style="text-align:center;margin-top:0.8rem;font-size:0.82rem;color:#475569;font-weight:600;line-height:1.4;">'
    'ConceptGraph AI<br>v1.0.0</div>'
)

# One outline icon per navigation item, in the same order as nav_options.
_NAV_ICON_BODIES = [
    '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h5v-6h4v6h5V10"/>',
    '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h6"/>',
    '<circle cx="12" cy="12" r="2.5"/><circle cx="5" cy="5" r="2"/><circle cx="19" cy="5" r="2"/>'
    '<circle cx="5" cy="19" r="2"/><circle cx="19" cy="19" r="2"/><path d="M10 10L6.5 6.5M14 10l3.5-3.5M10 14l-3.5 3.5M14 14l3.5 3.5"/>',
    '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
    '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1.1-4.6A8 8 0 1 1 21 12z"/><path d="M8.5 11h.01M12 11h.01M15.5 11h.01"/>',
    '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 12l9 5 9-5"/><path d="M3 16l9 5 9-5"/>',
    '<path d="M8 21h8M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M7 6H4v1a3 3 0 0 0 3 3M17 6h3v1a3 3 0 0 1-3 3"/>',
    '<path d="M20 11a8 8 0 0 0-14.5-3.5L4 9"/><path d="M4 4v5h5"/><path d="M4 13a8 8 0 0 0 14.5 3.5L20 15"/><path d="M20 20v-5h-5"/>',
    '<path d="M6 3h12v18l-6-4-6 4z"/>',
    '<circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="7"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/>',
]


def _build_sidebar_css() -> str:
    base = """
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #FFFFFF 0%, #F5F3FF 100%); }
    [data-testid="stSidebar"] div[role="radiogroup"] { gap: 4px; }
    [data-testid="stSidebar"] div[role="radiogroup"] > label {
        display: flex; align-items: center; gap: 0.9rem;
        width: 100%; margin: 0; padding: 0.62rem 1rem;
        border-radius: 16px; cursor: pointer; color: #3B2A7A;
        transition: background 0.15s ease, color 0.15s ease;
    }
    /* hide the round radio indicator */
    [data-testid="stSidebar"] div[role="radiogroup"] > label > div:has(+ input) { display: none !important; }
    [data-testid="stSidebar"] div[role="radiogroup"] > label::before {
        content: ""; width: 22px; height: 22px; flex-shrink: 0;
        background-color: currentColor;
        -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat;
        -webkit-mask-position: center; mask-position: center;
        -webkit-mask-size: contain; mask-size: contain;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label p {
        color: inherit !important; font-weight: 600; font-size: 1rem; margin: 0;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:hover { background: #F3EFFF; }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
        background: #EDE9FE; color: #7C3AED;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p { font-weight: 800; }
    """
    icon_rules = []
    for i, body in enumerate(_NAV_ICON_BODIES, start=1):
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="black" '
            'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">' + body + '</svg>'
        )
        url = "data:image/svg+xml;utf8," + quote(svg)
        icon_rules.append(
            f'[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-of-type({i})::before '
            f'{{ -webkit-mask-image: url("{url}"); mask-image: url("{url}"); }}'
        )
    return base + "\n".join(icon_rules)


st.markdown(f"<style>{_build_sidebar_css()}</style>", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Session State Initialization (Persistent Across Page Navigation)
# -----------------------------------------------------------------------------
if "raw_pdf_bytes" not in st.session_state:
    st.session_state.raw_pdf_bytes = None
if "uploaded_file_name" not in st.session_state:
    st.session_state.uploaded_file_name = None
if "uploaded_file_size" not in st.session_state:
    st.session_state.uploaded_file_size = 0
if "uploaded_file_size_formatted" not in st.session_state:
    st.session_state.uploaded_file_size_formatted = "0 B"
if "pdf_data" not in st.session_state:
    st.session_state.pdf_data = None
if "concepts_data" not in st.session_state:
    st.session_state.concepts_data = None
if "graph" not in st.session_state:
    st.session_state.graph = None
if "analytics_data" not in st.session_state:
    st.session_state.analytics_data = None
if "pyvis_html" not in st.session_state:
    st.session_state.pyvis_html = None
if "processed_filename" not in st.session_state:
    st.session_state.processed_filename = None
if "concept_details_map" not in st.session_state:
    st.session_state.concept_details_map = {}

# Advanced Features Session States
if "selected_concept" not in st.session_state:
    st.session_state.selected_concept = None
if "qa_history" not in st.session_state:
    st.session_state.qa_history = []
if "completed_learning_concepts" not in st.session_state:
    st.session_state.completed_learning_concepts = set()
if "learning_path" not in st.session_state:
    st.session_state.learning_path = []
if "study_package" not in st.session_state:
    st.session_state.study_package = None
if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False
if "graph_hide_unrelated" not in st.session_state:
    st.session_state.graph_hide_unrelated = False
if "flashcard_idx" not in st.session_state:
    st.session_state.flashcard_idx = 0
if "flashcard_flipped" not in st.session_state:
    st.session_state.flashcard_flipped = False
if "active_nav_view" not in st.session_state:
    st.session_state.active_nav_view = "Dashboard"


# -----------------------------------------------------------------------------
# Helper: Processing Pipeline Execution
# -----------------------------------------------------------------------------
def process_knowledge_graph_pipeline(top_n_concepts: int = 25, min_edge_weight: int = 1, enable_physics: bool = True):
    """
    Executes concept extraction, graph construction, analytics, learning path, and quizzes.
    """
    pdf_res = st.session_state.pdf_data
    if not pdf_res or not pdf_res.get("is_valid"):
        st.error(pdf_res.get("error_message") if pdf_res else "No valid PDF document loaded.")
        return

    progress_bar = st.progress(0, text="Starting NLP analysis...")

    progress_bar.progress(20, text="✨ Analyzing text with spaCy & TF-IDF...")
    concepts_res = extract_all_concepts(
        pdf_res["full_text"],
        top_n_concepts=top_n_concepts,
        pages_data=pdf_res.get("pages")
    )
    st.session_state.concepts_data = concepts_res

    progress_bar.progress(45, text="🕸️ Constructing semantic co-occurrence network...")
    G = build_networkx_graph(
        top_concepts=concepts_res["top_concepts"],
        sentence_concept_map=concepts_res["sentence_concept_map"],
        min_edge_weight=min_edge_weight
    )
    st.session_state.graph = G

    # Pre-compile concept explanations for instant in-canvas click interactivity & cards
    progress_bar.progress(65, text="💡 Building grounded concept explanations & citations...")
    details_map = {}
    categories_map = concepts_res.get("concept_categories", {})
    for c in concepts_res["top_concepts"]:
        expl = generate_concept_explanation(c, pdf_res, concepts_res, G)
        details_map[c] = {
            "definition": expl["definition"],
            "detailed_explanation": expl["detailed_explanation"],
            "practical_example": expl["practical_example"],
            "importance": expl["importance"],
            "category": categories_map.get(c, "Core Concept"),
            "page_number": expl["source_evidence"][0]["page_number"] if expl["source_evidence"] else 1,
            "related_concepts": [r["concept"] for r in expl["related_concepts"][:5]]
        }
    st.session_state.concept_details_map = details_map

    progress_bar.progress(80, text="🎨 Generating interactive physics graph...")
    html_str = generate_pyvis_html(
        G,
        height="620px",
        enable_physics=enable_physics,
        concept_categories=categories_map,
        concept_details_map=details_map
    )
    st.session_state.pyvis_html = html_str

    progress_bar.progress(90, text="📊 Computing graph analytics & study roadmap...")
    st.session_state.analytics_data = calculate_graph_metrics(G)
    st.session_state.learning_path = generate_learning_path(concepts_res, pdf_res, G)
    st.session_state.study_package = generate_study_package(concepts_res, pdf_res, G)
    st.session_state.flashcard_idx = 0
    st.session_state.flashcard_flipped = False

    if concepts_res["top_concepts"]:
        st.session_state.selected_concept = concepts_res["top_concepts"][0]

    st.session_state.processed_filename = pdf_res["filename"]
    progress_bar.progress(100, text="✅ Knowledge Graph & Study Studio ready!")
    st.toast("🌸 Knowledge Graph & Study Studio ready!", icon="🎉")


def reset_active_document():
    """Resets all document-specific session state variables."""
    st.session_state.raw_pdf_bytes = None
    st.session_state.uploaded_file_name = None
    st.session_state.uploaded_file_size = 0
    st.session_state.uploaded_file_size_formatted = "0 B"
    st.session_state.pdf_data = None
    st.session_state.concepts_data = None
    st.session_state.graph = None
    st.session_state.analytics_data = None
    st.session_state.pyvis_html = None
    st.session_state.processed_filename = None
    st.session_state.qa_history = []
    st.session_state.completed_learning_concepts = set()
    st.session_state.learning_path = []
    st.session_state.study_package = None
    st.session_state.quiz_answers = {}
    st.session_state.quiz_submitted = False
    st.session_state.selected_concept = None
    st.session_state.concept_details_map = {}
    st.session_state.flashcard_idx = 0
    st.session_state.flashcard_flipped = False


def load_sample_document():
    """Loads the built-in sample academic study paper into session state."""
    sample_path = os.path.join(os.path.dirname(__file__), "sample_data", "sample_ai_paper.pdf")
    if not os.path.exists(sample_path):
        from sample_data.create_sample_pdf import generate_sample_pdf
        generate_sample_pdf(sample_path)

    with open(sample_path, "rb") as f:
        file_bytes = f.read()

    file_len = len(file_bytes)
    st.session_state.raw_pdf_bytes = file_bytes
    st.session_state.uploaded_file_name = "sample_ai_paper.pdf"
    st.session_state.uploaded_file_size = file_len
    st.session_state.uploaded_file_size_formatted = format_file_size(file_len)
    st.session_state.pdf_data = extract_pdf_data(file_bytes, filename="sample_ai_paper.pdf")
    process_knowledge_graph_pipeline()


# -----------------------------------------------------------------------------
# Sidebar: Minimal Clean Navigation & Active Study Status
# -----------------------------------------------------------------------------

    
with st.sidebar:
    st.html(SIDEBAR_HEADER_HTML)

    # Clean Minimal Navigation Menu (icons styled via purple outline SVGs in CSS)
    nav_options = [
        "Dashboard",
        "My Notes",
        "Knowledge Graph",
        "Concept Explorer",
        "Ask Nova",
        "Learning Path",
        "Quiz & Flashcards",
        "Revision Mode",
        "My Study Library",
        "Settings"
    ]

    selected_nav = st.radio(
        "Navigation",
        options=nav_options,
        index=nav_options.index(st.session_state.active_nav_view) if st.session_state.active_nav_view in nav_options else 0,
        label_visibility="collapsed"
    )
    st.session_state.active_nav_view = selected_nav

    st.html(SIDEBAR_PROMO_HTML)


    #st.divider()

    # # Logout Button
    # if st.button("🚪 Logout", use_container_width=True):
    #     st.session_state.logged_in = False
    #     st.session_state.user_id = None
    #     st.rerun()

    # #st.divider()

    # Active Document Status Card

    # Active Document Status Card
    if st.session_state.pdf_data and st.session_state.pdf_data.get("is_valid"):
        pdf = st.session_state.pdf_data
        st.markdown(
            f"""
            <div style="background: #F5F3FF; border: 1.5px solid #DDD6FE; border-radius: 14px; padding: 0.75rem 0.9rem; margin-bottom: 0.8rem;">
                <div style="font-weight: 800; font-size: 0.85rem; color: #4C1D95; word-break: break-all;">
                    📄 {st.session_state.uploaded_file_name}
                </div>
                <div style="font-size: 0.76rem; color: #64748B; margin-top: 3px;">
                    <b>{st.session_state.uploaded_file_size_formatted}</b> • {pdf['page_count']} pg • {pdf['total_words']:,} words
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            """
            <div style="background: #FFFDF7; border: 1.5px dashed #FEF08A; border-radius: 14px; padding: 0.75rem 0.9rem; margin-bottom: 0.8rem; text-align: center;">
                <div style="font-weight: 700; font-size: 0.84rem; color: #854D0E;">📂 No Notes Loaded</div>
                <div style="font-size: 0.75rem; color: #A16207; margin-top: 2px;">Upload a PDF or try the sample</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    # Quick Action Buttons
    if st.session_state.raw_pdf_bytes is None:
        if st.button("✨ Try Sample Paper", use_container_width=True):
            load_sample_document()
            st.session_state.active_nav_view = "Knowledge Graph"
            st.rerun()
    else:
        sb_col1, sb_col2 = st.columns(2)
        with sb_col1:
            if st.button("💾 Save", use_container_width=True, help="Save to My Study Library"):
                if st.session_state.pdf_data and st.session_state.concepts_data:
                    doc_id = save_study_document(
                        filename=st.session_state.uploaded_file_name,
                        file_size_formatted=st.session_state.uploaded_file_size_formatted,
                        file_size_bytes=st.session_state.uploaded_file_size,
                        pdf_data=st.session_state.pdf_data,
                        concepts_data=st.session_state.concepts_data,
                        graph=st.session_state.graph,
                        learning_path=st.session_state.learning_path,
                        study_package=st.session_state.study_package,
                        analytics_data=st.session_state.analytics_data
                    )
                    st.toast(f"Saved to Study Library (#{doc_id})!", icon="💾")
        with sb_col2:
            if st.button("🗑️ Clear", use_container_width=True, help="Clear active document"):
                reset_active_document()
                st.rerun()


nav_view = st.session_state.active_nav_view


# =============================================================================
# VIEW 1: DASHBOARD (WELCOME BANNER + 4 SHORTCUTS + 2-COLUMN WORKSPACE)
# =============================================================================
if nav_view == "Dashboard":
    # 1. Welcome Banner with Student Illustration (Mint + Lavender + White)
    wb_left, wb_right = st.columns([1.65, 1])
    with wb_left:
        st.markdown(
            """
            <div class="welcome-banner" style="margin-bottom: 0.8rem;">
                <div>
                    <span class="badge-pill badge-mint">🌱 Student Edition</span>
                    <span class="badge-pill badge-purple" style="margin-left: 0.35rem;">✨ AI Study Companion</span>
                    <h1 class="welcome-title">Welcome back! Turn Your Notes Into Knowledge.</h1>
                    <p class="welcome-subtitle">
                        Upload your study PDFs, explore interactive concept networks, practice with quizzes, 
                        and ask <b>Nova</b> anything—from document citations to general study questions.
                    </p>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with wb_right:
        st.markdown(
            """
            <div class="mascot-container" style="padding: 1rem 1.2rem; margin-bottom: 0.8rem;">
                <svg viewBox="0 0 320 155" xmlns="http://www.w3.org/2000/svg" style="width: 100%; max-width: 270px; height: auto;">
                    <defs>
                        <linearGradient id="dashGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#ECFDF5"/>
                            <stop offset="100%" stop-color="#F5F3FF"/>
                        </linearGradient>
                    </defs>
                    <rect x="6" y="6" width="308" height="143" rx="20" fill="url(#dashGrad)" stroke="#DDD6FE" stroke-width="2"/>
                    <line x1="88" y1="50" x2="160" y2="78" stroke="#A78BFA" stroke-width="3" stroke-dasharray="4 3"/>
                    <line x1="232" y1="48" x2="160" y2="78" stroke="#10B981" stroke-width="3"/>
                    <line x1="160" y1="78" x2="112" y2="122" stroke="#EC4899" stroke-width="3"/>
                    <line x1="160" y1="78" x2="215" y2="120" stroke="#8B5CF6" stroke-width="3"/>
                    <!-- Floating Notes -->
                    <rect x="20" y="24" width="48" height="32" rx="7" fill="#FFFFFF" stroke="#DDD6FE" stroke-width="1.8"/>
                    <line x1="28" y1="35" x2="58" y2="35" stroke="#8B5CF6" stroke-width="2.5" stroke-linecap="round"/>
                    <line x1="28" y1="44" x2="48" y2="44" stroke="#CBD5E1" stroke-width="2.5" stroke-linecap="round"/>
                    <!-- Books -->
                    <rect x="242" y="102" width="52" height="12" rx="4" fill="#D1FAE5" stroke="#10B981" stroke-width="1.5"/>
                    <rect x="238" y="116" width="56" height="12" rx="4" fill="#EDE9FE" stroke="#8B5CF6" stroke-width="1.5"/>
                    <rect x="244" y="130" width="50" height="12" rx="4" fill="#FCE7F3" stroke="#EC4899" stroke-width="1.5"/>
                    <!-- Nodes -->
                    <circle cx="88" cy="50" r="14" fill="#EDE9FE" stroke="#8B5CF6" stroke-width="2.5"/>
                    <circle cx="232" cy="48" r="15" fill="#D1FAE5" stroke="#10B981" stroke-width="2.5"/>
                    <circle cx="112" cy="122" r="12" fill="#FCE7F3" stroke="#EC4899" stroke-width="2.5"/>
                    <circle cx="215" cy="120" r="13" fill="#FEFCE8" stroke="#F59E0B" stroke-width="2.5"/>
                    <circle cx="160" cy="78" r="22" fill="#8B5CF6" stroke="#FFFFFF" stroke-width="3"/>
                    <text x="160" y="84" text-anchor="middle" fill="#FFFFFF" font-size="18">🦉</text>
                </svg>
                <div style="font-weight: 800; font-size: 0.95rem; color: #4C1D95; margin-top: 0.2rem;">
                    Your Personal AI Study Studio
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # 2. Four Shortcut Cards: Upload PDF, Ask Nova, Knowledge Graph, Quiz & Flashcards
    sc1, sc2, sc3, sc4 = st.columns(4)
    with sc1:
        st.markdown(
            """
            <div class="shortcut-card shortcut-card-mint">
                <span class="badge-pill badge-mint">📄 Step 1</span>
                <div class="shortcut-title">Upload PDF</div>
                <div class="shortcut-desc">Drop lecture notes or textbooks to extract concepts.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("📥 Upload PDF", key="dash_sc_upload", use_container_width=True):
            st.session_state.active_nav_view = "My Notes"
            st.rerun()

    with sc2:
        st.markdown(
            """
            <div class="shortcut-card shortcut-card-lavender">
                <span class="badge-pill badge-purple">🦉 AI Chat</span>
                <div class="shortcut-title">Ask Nova</div>
                <div class="shortcut-desc">Get PDF-cited answers or general study help.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("💬 Ask Nova", key="dash_sc_nova", use_container_width=True):
            st.session_state.active_nav_view = "Ask Nova"
            st.rerun()

    with sc3:
        st.markdown(
            """
            <div class="shortcut-card shortcut-card-mint">
                <span class="badge-pill badge-mint">🕸️ Visual Map</span>
                <div class="shortcut-title">Knowledge Graph</div>
                <div class="shortcut-desc">Explore connected concepts &amp; relationships.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("🕸️ Knowledge Graph", key="dash_sc_graph", use_container_width=True):
            st.session_state.active_nav_view = "Knowledge Graph"
            st.rerun()

    with sc4:
        st.markdown(
            """
            <div class="shortcut-card shortcut-card-lavender">
                <span class="badge-pill badge-purple">📝 Practice</span>
                <div class="shortcut-title">Quiz &amp; Flashcards</div>
                <div class="shortcut-desc">Test your recall with MCQs and flip cards.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("📝 Quiz & Flashcards", key="dash_sc_quiz", use_container_width=True):
            st.session_state.active_nav_view = "Quiz & Flashcards"
            st.rerun()

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # 3. Two-Column Layout: Knowledge Graph (Left) & Ask Nova (Right)
    col_graph_left, col_nova_right = st.columns([1.35, 1], gap="large")

    # ---------------- LEFT COLUMN: KNOWLEDGE GRAPH ----------------
    with col_graph_left:
        st.markdown(
            """
            <div class="panel-card" style="padding-bottom: 0.7rem;">
                <div class="panel-header">
                    <div class="panel-title">🕸️ Knowledge Graph</div>
                    <div>
                        <span class="badge-pill badge-purple">● Hubs</span>
                        <span class="badge-pill badge-mint">● Concepts</span>
                    </div>
                </div>
            """,
            unsafe_allow_html=True
        )

        if st.session_state.graph is None or st.session_state.pyvis_html is None:
            st.markdown(
                """
                <div style="background: #FAFAF9; border: 2px dashed #DDD6FE; border-radius: 18px; padding: 2.5rem 1.5rem; text-align: center; margin: 0.5rem 0 1rem 0;">
                    <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🕸️</div>
                    <div style="font-size: 1.15rem; font-weight: 800; color: #4C1D95; margin-bottom: 0.35rem;">
                        Interactive Knowledge Graph
                    </div>
                    <div style="font-size: 0.9rem; color: #64748B; max-width: 420px; margin: 0 auto 1rem auto; line-height: 1.5;">
                        Upload a PDF in <b>My Notes</b> or load our sample AI study paper to visualize connected concepts.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            eg_c1, eg_c2 = st.columns(2)
            with eg_c1:
                if st.button("✨ Load Sample Paper", key="dash_left_sample", use_container_width=True):
                    load_sample_document()
                    st.rerun()
            with eg_c2:
                if st.button("📥 Go to Upload PDF", key="dash_left_upload", use_container_width=True):
                    st.session_state.active_nav_view = "My Notes"
                    st.rerun()
        else:
            G_dash = st.session_state.graph
            top_c_dash = st.session_state.concepts_data["top_concepts"]
            cats_dash = st.session_state.concepts_data.get("concept_categories", {})

            dg_c1, dg_c2 = st.columns([1.8, 1])
            with dg_c1:
                dash_focus = st.selectbox(
                    "Spotlight Concept:",
                    options=["All Concepts (Overview)"] + top_c_dash,
                    key="dash_graph_focus",
                    label_visibility="collapsed"
                )
            with dg_c2:
                if st.button("🔍 Full Explorer", key="dash_open_full_graph", use_container_width=True):
                    st.session_state.active_nav_view = "Knowledge Graph"
                    st.rerun()

            focal_dash = None if dash_focus == "All Concepts (Overview)" else dash_focus
            dash_html = generate_pyvis_html(
                G_dash,
                height="470px",
                enable_physics=True,
                selected_concept=focal_dash,
                concept_categories=cats_dash,
                concept_details_map=st.session_state.concept_details_map
            )
            components.html(dash_html, height=490, scrolling=False)

        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------- RIGHT COLUMN: ASK NOVA ----------------
    with col_nova_right:
        st.markdown(
            """
            <div class="panel-card">
                <div class="panel-header">
                    <div class="panel-title">🦉 Ask Nova</div>
                    <span class="badge-pill badge-mint">PDF + General Q&amp;A</span>
                </div>
            """,
            unsafe_allow_html=True
        )

        # Suggested Questions Chips
        st.markdown("<div style='font-size: 0.82rem; font-weight: 700; color: #64748B; margin-bottom: 0.4rem;'>💡 Suggested Questions:</div>", unsafe_allow_html=True)
        if st.session_state.concepts_data and st.session_state.concepts_data.get("top_concepts"):
            top2 = st.session_state.concepts_data["top_concepts"][:2]
            dash_suggestions = [
                f"What is {top2[0]}?",
                f"Explain {top2[1]}" if len(top2) > 1 else "Summarize key concepts",
                "Summarize this document"
            ]
        else:
            dash_suggestions = [
                "What is Machine Learning?",
                "Explain Normalization",
                "What can you do?"
            ]

        sug_cols = st.columns(len(dash_suggestions))
        for idx, sug_text in enumerate(dash_suggestions):
            with sug_cols[idx]:
                if st.button(sug_text, key=f"dash_nova_sug_{idx}", use_container_width=True):
                    nova_res = answer_nova_query(
                        sug_text,
                        st.session_state.pdf_data,
                        st.session_state.concepts_data
                    )
                    st.session_state.qa_history.insert(0, {
                        "question": sug_text,
                        "answer": nova_res["answer"],
                        "citations": nova_res["citations"],
                        "has_answer": nova_res["has_answer"],
                        "source_type": nova_res.get("source_type", "general"),
                        "timestamp": datetime.now().strftime("%I:%M %p")
                    })
                    st.rerun()

        # Nova Chat Bubbles & Answer Cards
        if not st.session_state.qa_history:
            st.markdown(
                """
                <div class="nova-answer-card">
                    <div style="font-weight: 800; color: #059669; margin-bottom: 0.25rem;">🦉 Nova</div>
                    Hi there! Ask me anything about your uploaded PDF or any general study topic like Machine Learning, Normalization, or Active Recall!
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            for item in st.session_state.qa_history[:4]:
                src_badge = (
                    '<span class="badge-pill badge-purple" style="font-size: 0.7rem;">📄 PDF Grounded</span>'
                    if item.get("source_type") == "pdf"
                    else '<span class="badge-pill badge-mint" style="font-size: 0.7rem;">🌐 General Study</span>'
                )
                st.markdown(
                    f"""
                    <div class="chat-user-bubble" style="padding: 0.7rem 1rem; margin: 0.45rem 0; font-size: 0.88rem;">
                        <b>You:</b> {item['question']}
                    </div>
                    <div class="nova-answer-card">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.35rem;">
                            <span style="font-weight: 800; color: #059669;">🦉 Nova</span>
                            {src_badge}
                        </div>
                        {item['answer']}
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                if item.get("citations"):
                    with st.expander(f"📑 View Page Citations ({len(item['citations'])})"):
                        for cit in item["citations"]:
                            st.markdown(
                                f"""
                                <div class="pastel-quote-card" style="font-size: 0.82rem;">
                                    <span class="pastel-evidence-pill">📄 Page {cit['page_number']}</span>
                                    "{cit['snippet']}"
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

        # Bottom Message Input
        with st.form("dash_nova_chat_form", clear_on_submit=True):
            msg_col, send_col = st.columns([3.5, 1])
            with msg_col:
                dash_q = st.text_input(
                    "Message Nova",
                    placeholder="Ask Nova about your PDF or any topic...",
                    label_visibility="collapsed"
                )
            with send_col:
                send_btn = st.form_submit_button("Send 🚀", use_container_width=True)

        if send_btn and dash_q.strip():
            nova_res = answer_nova_query(
                dash_q,
                st.session_state.pdf_data,
                st.session_state.concepts_data
            )
            st.session_state.qa_history.insert(0, {
                "question": dash_q.strip(),
                "answer": nova_res["answer"],
                "citations": nova_res["citations"],
                "has_answer": nova_res["has_answer"],
                "source_type": nova_res.get("source_type", "general"),
                "timestamp": datetime.now().strftime("%I:%M %p")
            })
            st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)



# =============================================================================
# VIEW 2: MY NOTES (STUDY WORKSPACE & PDF UPLOAD)
# =============================================================================
elif nav_view == "My Notes":
    st.markdown(
        """
        <div class="section-title-wrap">
            <span class="section-tag">📚 Study Workspace</span>
            <h2>Your Study Workspace</h2>
            <p>Everything you need to turn your study material into knowledge.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    ws_up_col, ws_opt_col = st.columns([1.45, 1])

    with ws_up_col:
        st.markdown("#### 📥 Upload Study PDF")
        st.caption("Maximum file size: **25 MB** • Supported format: **Selectable-text PDF**")
        uploaded_pdf = st.file_uploader(
            "Drag and drop your PDF lecture notes or paper here",
            type=["pdf"],
            key="workspace_pdf_uploader",
            help="Upload a textbook chapter, lecture slides, or research paper."
        )

        if uploaded_pdf is not None:
            raw_bytes = uploaded_pdf.getvalue()
            if not raw_bytes:
                uploaded_pdf.seek(0)
                raw_bytes = uploaded_pdf.read()

            raw_len = len(raw_bytes) if raw_bytes is not None else 0

            if raw_len == 0:
                st.error(
                    f"⚠️ The uploaded file **'{uploaded_pdf.name}'** is empty (0 bytes). "
                    "Please upload a valid PDF document with text content."
                )
                reset_active_document()
            else:
                is_different = (
                    st.session_state.uploaded_file_name != uploaded_pdf.name
                    or st.session_state.raw_pdf_bytes is None
                    or len(st.session_state.raw_pdf_bytes) != raw_len
                )

                if is_different:
                    st.session_state.raw_pdf_bytes = raw_bytes
                    st.session_state.uploaded_file_name = uploaded_pdf.name
                    st.session_state.uploaded_file_size = raw_len
                    st.session_state.uploaded_file_size_formatted = format_file_size(raw_len)

                    with st.spinner("Extracting text and pages with PyMuPDF..."):
                        extracted_res = extract_pdf_data(raw_bytes, filename=uploaded_pdf.name)
                        st.session_state.pdf_data = extracted_res

                    if not extracted_res.get("is_valid"):
                        st.error(f"⚠️ {extracted_res.get('error_message', 'Invalid PDF document.')}")

                    # Reset downstream states for new document
                    st.session_state.concepts_data = None
                    st.session_state.graph = None
                    st.session_state.analytics_data = None
                    st.session_state.pyvis_html = None
                    st.session_state.processed_filename = None
                    st.session_state.qa_history = []
                    st.session_state.completed_learning_concepts = set()
                    st.session_state.learning_path = []
                    st.session_state.study_package = None
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_submitted = False
                    st.session_state.selected_concept = None
                    st.session_state.concept_details_map = {}

        if st.session_state.raw_pdf_bytes is None:
            st.markdown(
                """
                <div style="background: var(--pastel-cream); border: 1px solid var(--pastel-cream-border); border-radius: 12px; padding: 0.9rem 1.1rem; margin-top: 0.8rem;">
                    <div style="font-weight: 700; color: #854D0E; font-size: 0.9rem;">Want to test it right away?</div>
                    <div style="font-size: 0.82rem; color: #A16207; margin-top: 2px;">Load our sample Artificial Intelligence study notes with one click!</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            if st.button("✨ Load Sample Study Paper", key="ws_load_sample_btn", use_container_width=True):
                load_sample_document()
                st.rerun()

    with ws_opt_col:
        st.markdown("#### ⚙️ Graph Preferences")
        with st.container(border=True):
            ws_top_n = st.slider(
                "Max Concepts (Nodes)",
                min_value=10,
                max_value=60,
                value=25,
                step=5,
                help="Number of core concept nodes to extract and map."
            )
            ws_min_edge = st.slider(
                "Min Edge Co-occurrence",
                min_value=1,
                max_value=5,
                value=1,
                step=1,
                help="Shared sentences needed to connect two concepts."
            )
            ws_physics = st.toggle("Live Spring Physics", value=True, help="Enable interactive force-directed layout.")

    # Active Document Preview & Generate Action
    if st.session_state.pdf_data and st.session_state.pdf_data.get("is_valid"):
        pdata = st.session_state.pdf_data
        page_count_val = pdata.get("page_count", 0)
        total_words_val = pdata.get("total_words", 0)
        total_chars_val = pdata.get("total_chars", pdata.get("total_characters", len(pdata.get("full_text", ""))))
        st.markdown(
            f"""
            <div style="background: #FFFFFF; border: 1.5px solid var(--pastel-lavender-border); border-radius: 18px; padding: 1.2rem 1.6rem; margin: 1rem 0; box-shadow: var(--shadow-sm);">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem;">
                    <div>
                        <div style="font-weight: 800; font-size: 1.15rem; color: #4C1D95;">📄 {st.session_state.uploaded_file_name}</div>
                        <div style="font-size: 0.85rem; color: #64748B; margin-top: 3px;">
                            <b>Size:</b> {st.session_state.uploaded_file_size_formatted} • 
                            <b>Pages:</b> {page_count_val} • 
                            <b>Words:</b> {total_words_val:,} • 
                            <b>Characters:</b> {total_chars_val:,}
                        </div>
                    </div>
                    <div>
                        <span class="badge-pill badge-mint">Ready to Process</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.expander("👁️ Preview Extracted Document Text"):
            preview_txt = get_preview_snippet(pdata.get("full_text", ""), max_chars=900)
            st.text(preview_txt)

        gen_col1, gen_col2, gen_col3 = st.columns([1.6, 1, 1])
        with gen_col1:
            btn_label = "🔄 Regenerate Knowledge Graph" if st.session_state.graph is not None else "🚀 Generate Knowledge Graph"
            if st.button(btn_label, use_container_width=True, key="ws_generate_graph_btn"):
                process_knowledge_graph_pipeline(
                    top_n_concepts=ws_top_n,
                    min_edge_weight=ws_min_edge,
                    enable_physics=ws_physics
                )
                st.rerun()

        with gen_col2:
            if st.session_state.graph is not None:
                if st.button("💾 Save to Library", use_container_width=True, key="ws_save_lib_btn"):
                    doc_id = save_study_document(
                        filename=st.session_state.uploaded_file_name,
                        file_size_formatted=st.session_state.uploaded_file_size_formatted,
                        file_size_bytes=st.session_state.uploaded_file_size,
                        pdf_data=st.session_state.pdf_data,
                        concepts_data=st.session_state.concepts_data,
                        graph=st.session_state.graph,
                        learning_path=st.session_state.learning_path,
                        study_package=st.session_state.study_package,
                        analytics_data=st.session_state.analytics_data
                    )
                    st.toast(f"Saved successfully as Document #{doc_id}!", icon="💾")

        with gen_col3:
            if st.button("🗑️ Remove Document", use_container_width=True, key="ws_clear_btn"):
                reset_active_document()
                st.rerun()

        if st.session_state.graph is not None:
            st.success("✅ Knowledge Graph generated! Use the sidebar or buttons below to explore your study tools.")
            q_nav1, q_nav2, q_nav3, q_nav4 = st.columns(4)
            with q_nav1:
                if st.button("🕸️ Open Graph", use_container_width=True):
                    st.session_state.active_nav_view = "Knowledge Graph"
                    st.rerun()
            with q_nav2:
                if st.button("💡 Concept Cards", use_container_width=True):
                    st.session_state.active_nav_view = "Concept Explorer"
                    st.rerun()
            with q_nav3:
                if st.button("💬 Ask Nova", use_container_width=True):
                    st.session_state.active_nav_view = "Ask Nova"
                    st.rerun()
            with q_nav4:
                if st.button("📝 Take Quiz", use_container_width=True):
                    st.session_state.active_nav_view = "Quiz & Flashcards"
                    st.rerun()

    # Quick Saved Library Preview inside Workspace
    saved_docs = list_saved_documents()
    if saved_docs:
        st.markdown("<br/>", unsafe_allow_html=True)
        st.markdown("### 📂 Recent Documents in Your Study Library")
        for doc in saved_docs[:3]:
            lc1, lc2 = st.columns([3.5, 1])
            with lc1:
                st.markdown(
                    f"""
                    <div class="library-card" style="padding: 1rem 1.2rem; margin-bottom: 0.6rem;">
                        <div class="library-card-title" style="font-size: 1rem;">📄 {doc['filename']}</div>
                        <div class="library-meta-row">
                            <span>{doc['file_size_formatted']}</span>
                            <span>{doc['page_count']} pages</span>
                            <span>{doc['concept_count']} concepts</span>
                            <span>{doc['created_at']}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            with lc2:
                st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
                if st.button("📖 Open", key=f"ws_open_lib_{doc['id']}", use_container_width=True):
                    loaded = load_study_document(doc["id"])
                    if loaded:
                        st.session_state.uploaded_file_name = loaded["filename"]
                        st.session_state.uploaded_file_size = loaded["file_size_bytes"]
                        st.session_state.uploaded_file_size_formatted = loaded["file_size_formatted"]
                        st.session_state.pdf_data = loaded["pdf_data"]
                        st.session_state.concepts_data = loaded["concepts_data"]
                        st.session_state.graph = loaded["graph"]
                        st.session_state.learning_path = loaded["learning_path"]
                        st.session_state.study_package = loaded["study_package"]
                        st.session_state.analytics_data = loaded["analytics_data"]
                        st.session_state.processed_filename = loaded["filename"]

                        det_map = {}
                        cats = loaded["concepts_data"].get("concept_categories", {})
                        for c in loaded["concepts_data"].get("top_concepts", []):
                            expl = generate_concept_explanation(c, loaded["pdf_data"], loaded["concepts_data"], loaded["graph"])
                            det_map[c] = {
                                "definition": expl["definition"],
                                "detailed_explanation": expl["detailed_explanation"],
                                "practical_example": expl["practical_example"],
                                "importance": expl["importance"],
                                "category": cats.get(c, "Core Concept"),
                                "page_number": expl["source_evidence"][0]["page_number"] if expl["source_evidence"] else 1,
                                "related_concepts": [r["concept"] for r in expl["related_concepts"][:5]]
                            }
                        st.session_state.concept_details_map = det_map
                        st.session_state.pyvis_html = generate_pyvis_html(
                            loaded["graph"],
                            height="620px",
                            concept_categories=cats,
                            concept_details_map=det_map
                        )
                        st.session_state.selected_concept = loaded["concepts_data"]["top_concepts"][0] if loaded["concepts_data"].get("top_concepts") else None
                        st.toast(f"Opened '{doc['filename']}'!", icon="📖")
                        st.session_state.active_nav_view = "Knowledge Graph"
                        st.rerun()


# =============================================================================
# VIEW 3: KNOWLEDGE GRAPH EXPLORER & ANALYTICS
# =============================================================================
elif nav_view == "Knowledge Graph":
    st.markdown(
        """
        <div class="section-title-wrap">
            <span class="section-tag">🕸️ Knowledge Graph Explorer</span>
            <h2>Explore Concept Relationships</h2>
            <p>Drag, zoom, filter by category, and click nodes to reveal grounded concept details</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Document Analytics Overview
    pages_val = st.session_state.pdf_data['page_count'] if st.session_state.pdf_data else 0
    words_val = st.session_state.pdf_data['total_words'] if st.session_state.pdf_data else 0
    concepts_val = len(st.session_state.concepts_data['top_concepts']) if st.session_state.concepts_data else 0
    edges_val = st.session_state.analytics_data['edge_count'] if st.session_state.analytics_data else 0
    density_val = st.session_state.analytics_data['density'] if st.session_state.analytics_data else 0.0
    completed_val = len(st.session_state.completed_learning_concepts)

    s1, s2, s3, s4, s5, s6 = st.columns(6)
    with s1:
        st.metric("Pages", pages_val)
    with s2:
        st.metric("Words", f"{words_val:,}")
    with s3:
        st.metric("Concepts", concepts_val)
    with s4:
        st.metric("Relations", edges_val)
    with s5:
        st.metric("Density", f"{density_val:.3f}")
    with s6:
        st.metric("Learned", completed_val)

    st.markdown("<br/>", unsafe_allow_html=True)

    if st.session_state.graph is None or st.session_state.pyvis_html is None:
        st.markdown(
            """
            <div style="background: #FFFFFF; border: 2px dashed #DDD6FE; border-radius: 24px; padding: 3rem 2rem; text-align: center; margin: 1.5rem 0;">
                <div style="font-size: 3rem; margin-bottom: 0.8rem;">🌸</div>
                <div style="font-size: 1.3rem; font-weight: 800; color: #4C1D95; margin-bottom: 0.4rem;">
                    No Knowledge Graph Active
                </div>
                <div style="font-size: 0.95rem; color: #64748B; max-width: 520px; margin: 0 auto 1.4rem auto; line-height: 1.6;">
                    Go to <b>My Notes</b> to upload a PDF or click <b>Try Sample Paper</b> in the sidebar to build your interactive concept map.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        G = st.session_state.graph
        top_concepts = st.session_state.concepts_data["top_concepts"]
        categories_map = st.session_state.concepts_data.get("concept_categories", {})
        unique_cats = sorted(set(categories_map.values())) if categories_map else []

        # Graph Controls Toolbar
        g_ctrl1, g_ctrl2, g_ctrl3, g_ctrl4 = st.columns([1.4, 1.2, 1.1, 0.9])

        with g_ctrl1:
            search_opts = ["All Concepts (Overview)"] + top_concepts
            sel_idx = 0
            if st.session_state.selected_concept in top_concepts:
                sel_idx = search_opts.index(st.session_state.selected_concept)

            focal_choice = st.selectbox(
                "🎯 Search / Spotlight Node:",
                options=search_opts,
                index=sel_idx,
                help="Highlight a concept and its 1-hop connected neighbors."
            )

        with g_ctrl2:
            cat_opts = ["All Categories"] + unique_cats
            selected_cat = st.selectbox(
                "🏷️ Filter by Category:",
                options=cat_opts,
                help="Filter graph nodes by extracted NLP category."
            )

        with g_ctrl3:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            hide_unrelated = st.checkbox(
                "Hide Isolated Nodes",
                value=st.session_state.graph_hide_unrelated,
                help="Hide nodes with no visible connections."
            )
            st.session_state.graph_hide_unrelated = hide_unrelated

        with g_ctrl4:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            if st.button("🔄 Reset Focus", use_container_width=True):
                st.session_state.selected_concept = None
                st.session_state.graph_hide_unrelated = False
                st.rerun()

        target_concept = None if focal_choice == "All Concepts (Overview)" else focal_choice
        if target_concept:
            st.session_state.selected_concept = target_concept

        cat_filter = None if selected_cat == "All Categories" else selected_cat

        dynamic_html = generate_pyvis_html(
            G,
            height="620px",
            enable_physics=True,
            selected_concept=target_concept,
            hide_unrelated=hide_unrelated,
            category_filter=cat_filter,
            concept_categories=categories_map,
            concept_details_map=st.session_state.concept_details_map
        )

        st.markdown(
            """
            <div class="pastel-graph-card">
                <div class="graph-top-bar">
                    <div style="font-weight: 700; font-size: 0.9rem; color: #4C1D95;">
                        💡 Click any node to open its popup details • Scroll to zoom • Drag nodes to arrange
                    </div>
                    <div>
                        <span class="badge-pill badge-purple">● Hubs</span>
                        <span class="badge-pill badge-mint">● Concepts</span>
                        <span class="badge-pill badge-pink">● Target</span>
                    </div>
                </div>
            """,
            unsafe_allow_html=True
        )
        components.html(dynamic_html, height=640, scrolling=False)
        st.markdown("</div>", unsafe_allow_html=True)

        # Neighboring Concepts & Analytics Breakdown
        if target_concept and target_concept in G:
            neighbors = list(G.neighbors(target_concept))
            st.markdown(f"### 🔗 Connected Neighbors of **{target_concept}** ({len(neighbors)})")
            if neighbors:
                nb_cols = st.columns(min(4, len(neighbors)))
                for idx, nb in enumerate(neighbors[:8]):
                    with nb_cols[idx % len(nb_cols)]:
                        weight = G[target_concept][nb].get("weight", 1)
                        if st.button(f"✨ {nb} ({weight}x)", key=f"nb_btn_{nb}_{idx}", use_container_width=True):
                            st.session_state.selected_concept = nb
                            st.rerun()
            else:
                st.info("This concept has no co-occurrence edges at the current threshold.")


# =============================================================================
# VIEW 4: CONCEPT EXPLORER (CARDS, SEARCH & GROUNDED EXPLANATIONS)
# =============================================================================
elif nav_view == "Concept Explorer":
    st.markdown(
        """
        <div class="section-title-wrap">
            <span class="section-tag">💡 Concept Explorer</span>
            <h2>Understand Every Concept</h2>
            <p>Search concepts, browse concept cards, and click any concept for a simple explanation and verified page evidence</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not st.session_state.concepts_data or not st.session_state.graph:
        st.info("Upload and process notes in **My Notes** to explore extracted concepts.")
    else:
        top_concepts = st.session_state.concepts_data["top_concepts"]
        details_map = st.session_state.concept_details_map

        # Concept Search Bar
        search_query = st.text_input(
            "🔍 Search extracted concepts:",
            placeholder="Type a concept name or keyword (e.g., neural, learning, algorithm)...",
            key="concept_search_input"
        ).strip().lower()

        filtered_concepts = [
            c for c in top_concepts
            if not search_query
            or search_query in c.lower()
            or search_query in details_map.get(c, {}).get("definition", "").lower()
        ]

        if not filtered_concepts:
            st.warning(f"No concepts matched '{search_query}'.")
        else:
            st.caption(f"Showing **{len(filtered_concepts)}** concept cards — click **Inspect** on any card to open its full explanation below.")
            card_cols = st.columns(3)
            for idx, c in enumerate(filtered_concepts[:12]):
                det = details_map.get(c, {})
                short_def = det.get("definition", "Core concept identified in the document.")
                if len(short_def) > 105:
                    short_def = short_def[:102].rstrip() + "..."
                pg = det.get("page_number", 1)
                cat = det.get("category", "Core Concept")

                with card_cols[idx % 3]:
                    st.markdown(
                        f"""
                        <div class="feature-box" style="padding: 1.15rem; margin-bottom: 0.6rem; min-height: 170px;">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                                <span class="badge-pill badge-purple" style="font-size: 0.72rem;">{cat}</span>
                                <span class="badge-pill badge-mint" style="font-size: 0.72rem;">Page {pg}</span>
                            </div>
                            <div style="font-weight: 800; font-size: 1.05rem; color: #1E1B4B; margin-bottom: 0.35rem;">{c}</div>
                            <div style="font-size: 0.84rem; color: #475569; line-height: 1.45;">{short_def}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    if st.button(f"🔍 Inspect {c}", key=f"card_inspect_{idx}_{c}", use_container_width=True):
                        st.session_state.selected_concept = c
                        st.rerun()

        st.divider()

        # Detailed Concept Explanation Panel
        curr_idx = 0
        if st.session_state.selected_concept in top_concepts:
            curr_idx = top_concepts.index(st.session_state.selected_concept)

        concept_chosen = st.selectbox(
            "Select Concept for Detailed Breakdown:",
            options=top_concepts,
            index=curr_idx,
            key="concept_explorer_select"
        )
        st.session_state.selected_concept = concept_chosen

        expl = generate_concept_explanation(
            concept_chosen,
            st.session_state.pdf_data,
            st.session_state.concepts_data,
            st.session_state.graph
        )
        cat_label = st.session_state.concepts_data.get("concept_categories", {}).get(concept_chosen, "Core Concept")

        st.markdown(
            f"""
            <div class="pastel-concept-panel">
                <div class="pastel-concept-header">
                    <div class="pastel-concept-name">
                        <span>✨ {expl['concept']}</span>
                    </div>
                    <div>
                        <span class="badge-pill badge-pink">{cat_label}</span>
                        <span class="badge-pill badge-purple">Connections: {expl['degree']}</span>
                        <span class="badge-pill badge-mint">{len(expl['source_evidence'])} Page Citations</span>
                    </div>
                </div>

                <div class="pastel-section-heading">💡 Simple Definition</div>
                <div class="pastel-def-box">
                    {expl['definition']}
                </div>

                <div class="pastel-section-heading">📖 Detailed Explanation</div>
                <div class="pastel-body-text">
                    {expl['detailed_explanation']}
                </div>

                <div class="pastel-section-heading">🔬 Real Example & Application</div>
                <div class="pastel-example-box">
                    <b>Real-world context:</b> {expl['practical_example']}
                </div>

                <div class="pastel-section-heading">⭐ Why This Concept Matters</div>
                <div class="pastel-body-text">
                    {expl['importance']}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        c_rel_col, c_evi_col = st.columns([1, 1.4])
        with c_rel_col:
            st.subheader("🔗 Related Concepts")
            if expl["related_concepts"]:
                for rc in expl["related_concepts"]:
                    st.markdown(
                        f"""
                        <div style="background: #FFFFFF; border: 1.5px solid #DDD6FE; border-radius: 12px; padding: 0.75rem 1rem; margin-bottom: 0.5rem; box-shadow: var(--shadow-sm);">
                            <div style="font-weight: 700; color: #4C1D95; font-size: 0.95rem;">{rc['concept']}</div>
                            <div style="font-size: 0.8rem; color: #64748B;">{rc['relationship']}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            else:
                st.info("No direct connections found above threshold.")

        with c_evi_col:
            st.subheader("📑 Source Evidence & Verification")
            if expl["source_evidence"]:
                with st.expander("👁️ View Source Snippets from PDF", expanded=True):
                    for ev in expl["source_evidence"][:5]:
                        st.markdown(
                            f"""
                            <div class="pastel-quote-card">
                                <span class="pastel-evidence-pill">📄 Page {ev['page_number']}</span>
                                "{ev['snippet']}"
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
            else:
                st.info("The document does not contain verbatim sentence citations for this term.")


# =============================================================================
# VIEW 5: ASK NOVA (PDF + GENERAL Q&A)
# =============================================================================
elif nav_view == "Ask Nova":
    st.markdown(
        """
        <div class="section-title-wrap">
            <span class="section-tag">💬 Ask Your PDF</span>
            <h2>Grounded Document Q&A</h2>
            <p>Ask questions about your uploaded PDF. Every answer is retrieved strictly from document text with page citations</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.session_state.pdf_data is None:
        st.info("No PDF loaded yet — Nova can still answer **general study questions** below! Upload a PDF in **My Notes** for document-cited answers.")

    suggested_q = None
    if st.session_state.concepts_data and st.session_state.concepts_data.get("top_concepts"):
        top3 = st.session_state.concepts_data["top_concepts"][:3]
        st.markdown("**💡 Quick Question Ideas:**")
        chip_cols = st.columns(len(top3))
        for idx, c in enumerate(top3):
            with chip_cols[idx]:
                if st.button(f"What is {c}?", key=f"qa_chip_{idx}", use_container_width=True):
                    suggested_q = f"What is {c} and how is it explained in this document?"
    else:
        general_chips = ["What is Machine Learning?", "Explain Normalization", "What is Active Recall?"]
        st.markdown("**💡 Quick Question Ideas:**")
        chip_cols = st.columns(len(general_chips))
        for idx, gq in enumerate(general_chips):
            with chip_cols[idx]:
                if st.button(gq, key=f"qa_gen_chip_{idx}", use_container_width=True):
                    suggested_q = gq

    with st.form("student_qa_form", clear_on_submit=True):
        user_question = st.text_input(
            "Ask Nova about your uploaded PDF or any general study topic:",
            value=suggested_q if suggested_q else "",
            placeholder="e.g., Summarize the key concepts, or ask a general question..."
        )
        submit_qa = st.form_submit_button("🔍 Ask Nova")

    if submit_qa and user_question.strip():
        with st.spinner("Nova is thinking..."):
            qa_res = answer_nova_query(user_question, st.session_state.pdf_data, st.session_state.concepts_data)
            st.session_state.qa_history.insert(0, {
                "question": user_question,
                "answer": qa_res["answer"],
                "citations": qa_res["citations"],
                "has_answer": qa_res["has_answer"],
                "source_type": qa_res.get("source_type", "general"),
                "timestamp": datetime.now().strftime("%I:%M %p")
            })

    if st.session_state.qa_history:
        st.markdown("<br/>", unsafe_allow_html=True)
        qh_col1, qh_col2 = st.columns([4, 1])
        with qh_col1:
            st.subheader(f"💬 Conversation History ({len(st.session_state.qa_history)} questions)")
        with qh_col2:
            if st.button("🗑️ Clear History", key="clear_qa_history", use_container_width=True):
                st.session_state.qa_history = []
                st.rerun()

        for item in st.session_state.qa_history:
            st.markdown(
                f"""
                <div class="chat-user-bubble">
                    <b>You:</b> {item['question']}
                    <span style="float: right; font-size: 0.78rem; color: #6D28D9;">{item['timestamp']}</span>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                f"""
                <div class="chat-ai-bubble">
                    <div style="font-weight: 800; color: #059669; margin-bottom: 0.4rem;">🦉 Nova's Answer:</div>
                    {item['answer']}
                </div>
                """,
                unsafe_allow_html=True
            )

            if item["citations"]:
                with st.expander(f"👁️ View Source ({len(item['citations'])} PDF citations)"):
                    for cit in item["citations"]:
                        st.markdown(
                            f"""
                            <div class="pastel-quote-card">
                                <span class="pastel-evidence-pill">📄 Page {cit['page_number']}</span>
                                <span style="color: #64748B; font-size: 0.8rem; margin-right: 0.5rem;">(Relevance: {int(cit['score']*100)}%)</span>
                                "{cit['snippet']}"
                            </div>
                            """,
                            unsafe_allow_html=True
                        )


# =============================================================================
# VIEW 6: SMART LEARNING PATH
# =============================================================================
elif nav_view == "Learning Path":
    st.markdown(
        """
        <div class="section-title-wrap">
            <span class="section-tag">🗺️ Smart Learning Path</span>
            <h2>Personalized Study Roadmap</h2>
            <p>A logical beginner-to-advanced study sequence with prerequisite links and progress tracking</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not st.session_state.learning_path:
        st.info("Upload and process notes in **My Notes** to unlock your custom learning path.")
    else:
        path = st.session_state.learning_path
        total_steps = len(path)
        completed_set = st.session_state.completed_learning_concepts
        completed_count = len(completed_set.intersection({item["concept"] for item in path}))
        progress_pct = int((completed_count / max(total_steps, 1)) * 100)

        st.markdown(f"**Learning Progress:** `{completed_count} of {total_steps} concepts completed ({progress_pct}%)`")
        st.progress(progress_pct / 100.0)

        lp_filter_col1, lp_filter_col2 = st.columns([3.5, 1])
        with lp_filter_col1:
            level_filter = st.radio(
                "Filter Tier:",
                ["All Steps", "Foundational", "Core Principles", "Advanced & Applied"],
                horizontal=True,
                key="learning_path_tier_filter"
            )
        with lp_filter_col2:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            if st.button("🔄 Reset Progress", key="reset_path_btn", use_container_width=True):
                st.session_state.completed_learning_concepts = set()
                st.rerun()

        st.markdown("<br/>", unsafe_allow_html=True)

        for step in path:
            if level_filter != "All Steps" and step["level"] != level_filter:
                continue

            concept = step["concept"]
            is_completed = concept in completed_set
            card_class = "path-step-card completed" if is_completed else "path-step-card"
            prereq_str = f" • <b>Prereqs:</b> {', '.join(step['prerequisites'])}" if step["prerequisites"] else ""

            st.markdown(
                f"""
                <div class="{card_class}">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.35rem;">
                        <div style="font-weight: 800; font-size: 1.12rem; color: #1E1B4B;">
                            <span style="color: #7C3AED; margin-right: 0.4rem;">Step {step['step']}.</span>
                            {concept}
                        </div>
                        <div>
                            <span class="badge-pill badge-purple">{step['level']}</span>
                            <span class="badge-pill badge-mint">Page {step['first_page']}</span>
                        </div>
                    </div>
                    <div style="font-size: 0.9rem; color: #475569; line-height: 1.5;">
                        💡 {step['reason']}{prereq_str}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            p_chk_col1, p_chk_col2 = st.columns([1.2, 4])
            with p_chk_col1:
                chk = st.checkbox(
                    "Mark as Completed",
                    value=is_completed,
                    key=f"lp_chk_{step['step']}_{concept}"
                )
                if chk and concept not in completed_set:
                    st.session_state.completed_learning_concepts.add(concept)
                    st.rerun()
                elif not chk and concept in completed_set:
                    st.session_state.completed_learning_concepts.remove(concept)
                    st.rerun()


# =============================================================================
# VIEW 7: QUIZ & FLASHCARDS
# =============================================================================
elif nav_view == "Quiz & Flashcards":
    st.markdown(
        """
        <div class="section-title-wrap">
            <span class="section-tag">📝 Practice & Mastery</span>
            <h2>AI Quiz & Interactive Flashcards</h2>
            <p>Test your knowledge with document-grounded MCQs, short-answer questions, and flip flashcards</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not st.session_state.study_package:
        st.info("Upload and process notes in **My Notes** to generate quizzes and flashcards.")
    else:
        study_pack = st.session_state.study_package
        tab_mcqs, tab_short, tab_flash = st.tabs([
            "📝 Multiple Choice Quiz (MCQs)",
            "✍️ Short-Answer Practice",
            "🗂️ Interactive Flip Flashcards"
        ])

        # MCQs Tab
        with tab_mcqs:
            mcqs = study_pack["mcqs"]
            if not mcqs:
                st.info("No MCQs could be generated from the text.")
            else:
                with st.form("student_mcq_form"):
                    for q in mcqs:
                        q_id = q["id"]
                        st.markdown(f"**Q{q_id}. {q['question']}**")
                        chosen = st.radio(
                            f"Select answer for Q{q_id}:",
                            options=list(range(len(q["options"]))),
                            format_func=lambda i, opts=q["options"]: opts[i],
                            key=f"quiz_mcq_{q_id}",
                            label_visibility="collapsed"
                        )
                        st.session_state.quiz_answers[q_id] = chosen
                        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

                    submit_quiz = st.form_submit_button("📊 Submit Quiz & Calculate Score")

                if submit_quiz:
                    st.session_state.quiz_submitted = True

                if st.session_state.quiz_submitted:
                    correct_count = sum(
                        1 for q in mcqs
                        if st.session_state.quiz_answers.get(q["id"]) == q["correct_index"]
                    )
                    score_pct = int((correct_count / len(mcqs)) * 100)
                    st.markdown("<br/>", unsafe_allow_html=True)
                    st.markdown(
                        f"""
                        <div style="background: var(--pastel-lavender-light); border: 2px solid var(--pastel-lavender-border); border-radius: 20px; padding: 1.5rem; text-align: center; margin: 1rem 0;">
                            <div style="font-size: 2.2rem; font-weight: 900; color: #6D28D9;">{correct_count} / {len(mcqs)} ({score_pct}%)</div>
                            <div style="font-size: 0.95rem; font-weight: 700; color: #4C1D95; text-transform: uppercase;">Final Quiz Score</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    st.markdown("### 📋 Answer Review & Explanations")
                    for q in mcqs:
                        user_ans = st.session_state.quiz_answers.get(q["id"])
                        is_corr = (user_ans == q["correct_index"])
                        status_str = "✅ Correct" if is_corr else "❌ Incorrect"
                        alert_func = st.success if is_corr else st.error

                        alert_func(
                            f"**Q{q['id']}: {status_str}**\n\n"
                            f"**Your Answer:** {q['options'][user_ans] if user_ans is not None else 'None'}\n\n"
                            f"**Correct Answer:** {q['options'][q['correct_index']]}\n\n"
                            f"💡 *{q['explanation']}*"
                        )

        # Short Questions Tab
        with tab_short:
            short_qs = study_pack["short_questions"]
            for sq in short_qs:
                st.markdown(
                    f"""
                    <div style="background: #FFFFFF; border: 1.5px solid var(--pastel-lavender-border); border-radius: 14px; padding: 1.2rem; margin-bottom: 0.8rem; box-shadow: var(--shadow-sm);">
                        <div style="font-weight: 700; font-size: 1.05rem; color: #1E1B4B; margin-bottom: 0.3rem;">
                            Q{sq['id']}. {sq['question']}
                        </div>
                        <span class="badge-pill badge-purple">Page {sq['page_number']}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                with st.expander("👁️ View Source Model Answer"):
                    st.markdown(f"> \"{sq['model_answer']}\"")
                    st.caption(f"Cited from Page {sq['page_number']}.")

        # Interactive Single-Card Flip Flashcard Viewer + Full Deck
        with tab_flash:
            flashcards = study_pack["flashcards"]
            if not flashcards:
                st.info("No flashcards generated for this document.")
            else:
                total_fc = len(flashcards)
                idx = st.session_state.flashcard_idx % total_fc
                current_fc = flashcards[idx]
                fc_concept = current_fc.get("concept", "")
                is_learned = fc_concept in st.session_state.completed_learning_concepts

                st.markdown(f"**Card {idx + 1} of {total_fc}**" + (" • ✅ Learned" if is_learned else ""))

                if not st.session_state.flashcard_flipped:
                    st.markdown(
                        f"""
                        <div class="pastel-flashcard" style="min-height: 220px; text-align: center; justify-content: center; align-items: center;">
                            <div style="margin-bottom: 0.8rem;">
                                <span class="badge-pill badge-purple">FRONT • Concept</span>
                                <span class="badge-pill badge-mint">Page {current_fc['page_number']}</span>
                            </div>
                            <div class="flashcard-q" style="font-size: 1.45rem;">
                                {current_fc['front']}
                            </div>
                            <div style="font-size: 0.82rem; color: #64748B; margin-top: 1rem;">Click 'Flip Card' to reveal the definition</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f"""
                        <div class="pastel-flashcard" style="min-height: 220px; background: linear-gradient(145deg, #ECFDF5 0%, #FFFFFF 100%); border-color: var(--pastel-mint-border); justify-content: center;">
                            <div style="margin-bottom: 0.8rem;">
                                <span class="badge-pill badge-mint">BACK • Grounded Definition</span>
                                <span class="badge-pill badge-purple">Page {current_fc['page_number']}</span>
                            </div>
                            <div class="flashcard-a" style="margin-top: 0; font-size: 1.02rem;">
                                "{current_fc['back']}"
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
                fc_btn1, fc_btn2, fc_btn3, fc_btn4 = st.columns(4)
                with fc_btn1:
                    if st.button("⬅️ Previous", use_container_width=True, key="fc_prev"):
                        st.session_state.flashcard_idx = (idx - 1) % total_fc
                        st.session_state.flashcard_flipped = False
                        st.rerun()
                with fc_btn2:
                    if st.button("🔄 Flip Card", use_container_width=True, key="fc_flip"):
                        st.session_state.flashcard_flipped = not st.session_state.flashcard_flipped
                        st.rerun()
                with fc_btn3:
                    if st.button("Next ➡️", use_container_width=True, key="fc_next"):
                        st.session_state.flashcard_idx = (idx + 1) % total_fc
                        st.session_state.flashcard_flipped = False
                        st.rerun()
                with fc_btn4:
                    if fc_concept:
                        label = "✅ Learned" if is_learned else "☑️ Mark Learned"
                        if st.button(label, use_container_width=True, key="fc_mark_learned"):
                            if is_learned:
                                st.session_state.completed_learning_concepts.discard(fc_concept)
                            else:
                                st.session_state.completed_learning_concepts.add(fc_concept)
                            st.rerun()

                with st.expander(f"🗂️ View All {total_fc} Flashcards"):
                    fc_col1, fc_col2 = st.columns(2)
                    for i, fc in enumerate(flashcards):
                        with (fc_col1 if i % 2 == 0 else fc_col2):
                            st.markdown(
                                f"""
                                <div class="pastel-flashcard" style="min-height: 140px; margin-bottom: 0.7rem;">
                                    <div>
                                        <span class="badge-pill badge-purple">#{fc['id']}</span>
                                        <span class="badge-pill badge-mint" style="float: right;">Page {fc['page_number']}</span>
                                        <div class="flashcard-q" style="margin-top: 0.7rem; font-size: 1rem;">{fc['front']}</div>
                                        <div class="flashcard-a" style="font-size: 0.85rem;">"{fc['back']}"</div>
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True
                            )


# =============================================================================
# VIEW 8: SMART REVISION MODE
# =============================================================================
elif nav_view == "Revision Mode":
    st.markdown(
        """
        <div class="section-title-wrap">
            <span class="section-tag">🔄 Smart Revision Mode</span>
            <h2>Targeted Concept Revision</h2>
            <p>Focus your study time on unlearned concepts, quick definitions, and high-yield network hubs</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not st.session_state.learning_path or not st.session_state.concepts_data:
        st.info("Upload and process notes in **My Notes** to unlock Smart Revision Mode.")
    else:
        path = st.session_state.learning_path
        completed_set = st.session_state.completed_learning_concepts
        unlearned = [s for s in path if s["concept"] not in completed_set]
        learned = [s for s in path if s["concept"] in completed_set]

        rev_stat1, rev_stat2, rev_stat3 = st.columns(3)
        with rev_stat1:
            st.metric("Total Concepts", len(path))
        with rev_stat2:
            st.metric("Learned Concepts", len(learned))
        with rev_stat3:
            st.metric("Needs Revision", len(unlearned))

        rev_tab_unlearned, rev_tab_hubs = st.tabs([
            f"🎯 Concepts to Revise ({len(unlearned)})",
            "🏆 Important Central Hubs"
        ])

        with rev_tab_unlearned:
            if not unlearned:
                st.success("🎉 Awesome! You have marked all concepts as learned!")
            else:
                for step in unlearned:
                    concept = step["concept"]
                    detail = st.session_state.concept_details_map.get(concept, {})
                    definition = detail.get("definition", "Core concept identified in document.")
                    example = detail.get("practical_example", "")
                    page = detail.get("page_number", step.get("first_page", 1))

                    st.markdown(
                        f"""
                        <div class="revision-card">
                            <div class="revision-title">
                                <span>✨ {concept}</span>
                                <div>
                                    <span class="badge-pill badge-purple">{step['level']}</span>
                                    <span class="badge-pill badge-mint">Page {page}</span>
                                </div>
                            </div>
                            <div class="revision-summary-box">
                                <b>Quick Summary:</b> {definition}
                            </div>
                            {f'<div style="font-size: 0.88rem; color: #065F46; margin-top: 4px;"><b>Example:</b> {example}</div>' if example else ''}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    if st.button(f"✅ Mark '{concept}' as Learned", key=f"rev_master_{concept}"):
                        st.session_state.completed_learning_concepts.add(concept)
                        st.rerun()

        with rev_tab_hubs:
            if st.session_state.analytics_data and "hubs_df" in st.session_state.analytics_data:
                hubs_df = st.session_state.analytics_data["hubs_df"]
                st.markdown("These concepts have the highest connectivity in your notes:")
                st.dataframe(hubs_df.head(10), use_container_width=True, hide_index=True)


# =============================================================================
# VIEW 9: PERSONAL STUDY LIBRARY (SQLITE PERSISTENCE)
# =============================================================================
elif nav_view == "My Study Library":
    st.markdown(
        """
        <div class="section-title-wrap">
            <span class="section-tag">📂 Personal Study Library</span>
            <h2>Saved Study Documents</h2>
            <p>Reopen previously processed documents, inspect saved graphs, or manage your local library</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    saved_docs = list_saved_documents()

    if not saved_docs:
        st.markdown(
            """
            <div style="background: #FFFFFF; border: 2px dashed #DDD6FE; border-radius: 20px; padding: 2.5rem; text-align: center;">
                <div style="font-size: 2.8rem; margin-bottom: 0.5rem;">📚</div>
                <div style="font-weight: 800; font-size: 1.15rem; color: #4C1D95; margin-bottom: 0.3rem;">Your Study Library is Empty</div>
                <div style="font-size: 0.9rem; color: #64748B; max-width: 480px; margin: 0 auto 1.2rem auto;">
                    Process any PDF document in <b>My Notes</b> and click <b>"💾 Save to Library"</b> to store it locally!
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        for doc in saved_docs:
            d_col1, d_col2 = st.columns([3.5, 1.2])
            with d_col1:
                st.markdown(
                    f"""
                    <div class="library-card">
                        <div class="library-card-title">📄 {doc['filename']}</div>
                        <div class="library-meta-row">
                            <span><b>Size:</b> {doc['file_size_formatted']}</span>
                            <span><b>Pages:</b> {doc['page_count']}</span>
                            <span><b>Words:</b> {doc['total_words']:,}</span>
                            <span><b>Concepts:</b> {doc['concept_count']}</span>
                            <span><b>Relations:</b> {doc['edge_count']}</span>
                            <span><b>Saved:</b> {doc['created_at']}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            with d_col2:
                st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
                if st.button("📖 Reopen", key=f"lib_load_{doc['id']}", use_container_width=True):
                    loaded = load_study_document(doc["id"])
                    if loaded:
                        st.session_state.uploaded_file_name = loaded["filename"]
                        st.session_state.uploaded_file_size = loaded["file_size_bytes"]
                        st.session_state.uploaded_file_size_formatted = loaded["file_size_formatted"]
                        st.session_state.pdf_data = loaded["pdf_data"]
                        st.session_state.concepts_data = loaded["concepts_data"]
                        st.session_state.graph = loaded["graph"]
                        st.session_state.learning_path = loaded["learning_path"]
                        st.session_state.study_package = loaded["study_package"]
                        st.session_state.analytics_data = loaded["analytics_data"]
                        st.session_state.processed_filename = loaded["filename"]

                        det_map = {}
                        cats = loaded["concepts_data"].get("concept_categories", {})
                        for c in loaded["concepts_data"].get("top_concepts", []):
                            expl = generate_concept_explanation(c, loaded["pdf_data"], loaded["concepts_data"], loaded["graph"])
                            det_map[c] = {
                                "definition": expl["definition"],
                                "detailed_explanation": expl["detailed_explanation"],
                                "practical_example": expl["practical_example"],
                                "importance": expl["importance"],
                                "category": cats.get(c, "Core Concept"),
                                "page_number": expl["source_evidence"][0]["page_number"] if expl["source_evidence"] else 1,
                                "related_concepts": [r["concept"] for r in expl["related_concepts"][:5]]
                            }
                        st.session_state.concept_details_map = det_map
                        st.session_state.pyvis_html = generate_pyvis_html(
                            loaded["graph"],
                            height="620px",
                            concept_categories=cats,
                            concept_details_map=det_map
                        )
                        st.session_state.selected_concept = loaded["concepts_data"]["top_concepts"][0] if loaded["concepts_data"].get("top_concepts") else None
                        st.toast(f"Loaded '{doc['filename']}' from Library!", icon="📖")
                        st.session_state.active_nav_view = "Knowledge Graph"
                        st.rerun()

                if st.button("🗑️ Delete", key=f"lib_del_{doc['id']}", use_container_width=True):
                    delete_study_document(doc["id"])
                    st.toast(f"Deleted #{doc['id']}", icon="🗑️")
                    st.rerun()


# =============================================================================
# VIEW 10: SETTINGS, EXPORTS & DOCUMENT READER
# =============================================================================
elif nav_view == "Settings":
    st.markdown(
        """
        <div class="section-title-wrap">
            <span class="section-tag">⚙️ Settings & Local Backups</span>
            <h2>Export Study Data & Document Reader</h2>
            <p>Download your extracted concepts, flashcards, knowledge graph, learning progress, and full study guide locally</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not st.session_state.concepts_data or not st.session_state.pdf_data:
        st.info("Upload and process notes in **My Notes** to unlock local exports and the page reader.")
    else:
        exp_c1, exp_c2 = st.columns(2)
        base_name = (st.session_state.uploaded_file_name or "study").rsplit(".", 1)[0]

        with exp_c1:
            st.markdown(
                """
                <div style="background: #FFFFFF; border: 1.5px solid var(--pastel-lavender-border); border-radius: 16px; padding: 1.2rem; margin-bottom: 0.6rem; box-shadow: var(--shadow-sm);">
                    <div style="font-weight: 800; color: #4C1D95;">📊 Extracted Concepts (CSV)</div>
                    <div style="font-size: 0.84rem; color: #64748B;">Concepts, categories, definitions, and page citations.</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            csv_data = export_concepts_to_csv(st.session_state.concepts_data, st.session_state.concept_details_map)
            st.download_button(
                "📥 Download Concepts (CSV)",
                data=csv_data,
                file_name=f"{base_name}_concepts.csv",
                mime="text/csv",
                use_container_width=True
            )

        with exp_c2:
            st.markdown(
                """
                <div style="background: #FFFFFF; border: 1.5px solid var(--pastel-mint-border); border-radius: 16px; padding: 1.2rem; margin-bottom: 0.6rem; box-shadow: var(--shadow-sm);">
                    <div style="font-weight: 800; color: #065F46;">🗂️ Flashcard Deck (CSV)</div>
                    <div style="font-size: 0.84rem; color: #64748B;">Front/Back cards ready for Anki or Quizlet import.</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            if st.session_state.study_package:
                flash_csv = export_flashcards_to_csv(st.session_state.study_package)
                st.download_button(
                    "📥 Download Flashcards (CSV)",
                    data=flash_csv,
                    file_name=f"{base_name}_flashcards.csv",
                    mime="text/csv",
                    use_container_width=True
                )

        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        exp_c3, exp_c4 = st.columns(2)

        with exp_c3:
            st.markdown(
                """
                <div style="background: #FFFFFF; border: 1.5px solid var(--pastel-pink-border); border-radius: 16px; padding: 1.2rem; margin-bottom: 0.6rem; box-shadow: var(--shadow-sm);">
                    <div style="font-weight: 800; color: #9D174D;">🗺️ Learning Progress (JSON)</div>
                    <div style="font-size: 0.84rem; color: #64748B;">Roadmap steps, prerequisites, and completion status.</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            if st.session_state.learning_path:
                lp_json = export_learning_path_to_json(st.session_state.learning_path, st.session_state.completed_learning_concepts)
                st.download_button(
                    "📥 Download Progress (JSON)",
                    data=lp_json,
                    file_name=f"{base_name}_learning_progress.json",
                    mime="application/json",
                    use_container_width=True
                )

        with exp_c4:
            st.markdown(
                """
                <div style="background: #FFFFFF; border: 1.5px solid var(--pastel-cream-border); border-radius: 16px; padding: 1.2rem; margin-bottom: 0.6rem; box-shadow: var(--shadow-sm);">
                    <div style="font-weight: 800; color: #854D0E;">📄 Study Summary Guide (Markdown)</div>
                    <div style="font-size: 0.84rem; color: #64748B;">Complete glossary, roadmap, and quiz for offline reading.</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            md_guide = export_study_guide_markdown(
                st.session_state.pdf_data,
                st.session_state.concepts_data,
                st.session_state.concept_details_map,
                st.session_state.learning_path,
                st.session_state.study_package
            )
            st.download_button(
                "📥 Download Study Guide (MD)",
                data=md_guide,
                file_name=f"{base_name}_study_guide.md",
                mime="text/markdown",
                use_container_width=True
            )

        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        exp_c5, exp_c6 = st.columns(2)
        with exp_c5:
            if st.session_state.pyvis_html:
                st.download_button(
                    "🕸️ Download Interactive Graph (HTML)",
                    data=st.session_state.pyvis_html,
                    file_name=f"{base_name}_knowledge_graph.html",
                    mime="text/html",
                    use_container_width=True
                )
        with exp_c6:
            if st.session_state.graph is not None:
                graphml_str = export_graph_to_graphml(st.session_state.graph)
                st.download_button(
                    "🔗 Download Graph Data (GraphML)",
                    data=graphml_str,
                    file_name=f"{base_name}_knowledge_graph.graphml",
                    mime="application/xml",
                    use_container_width=True
                )

        st.divider()
        st.markdown("### 📄 Document Page Inspector")
        pdf = st.session_state.pdf_data
        if pdf.get("is_valid") and pdf.get("pages"):
            selected_p = st.selectbox(
                "Select Page to Inspect:",
                options=[p["page_number"] for p in pdf["pages"]],
                format_func=lambda x: f"Page {x} ({pdf['pages'][x-1]['word_count']:,} words • {pdf['pages'][x-1]['char_count']:,} chars)",
                key="reader_page_select"
            )
            current_page = pdf["pages"][selected_p - 1]
            st.text_area(
                f"Page {selected_p} Extracted Text",
                value=current_page["text"],
                height=240,
                disabled=True
            )


# =============================================================================
# GLOBAL FOOTER (rendered after whichever view is active)
# =============================================================================
# NOTE: Markdown treats indented lines / blank lines inside HTML as a code block,
# so the SVG is flattened to one line and the HTML is built without indentation.
_logo_flat = " ".join(NOTEBOOK_LOGO_SVG.split())
_footer_html = (
    '<div class="pastel-footer" style="margin-top: 2rem; padding: 1.4rem;">'
    '<div class="footer-logo" style="display: inline-flex; align-items: center; gap: 0.45rem;">'
    f'{_logo_flat}'
    '<span>ConceptGraph AI • Student Edition</span>'
    '</div>'
    '<div class="footer-text">'
    'Your personal AI-powered study companion. 100% private, local, and student-friendly.'
    '</div>'
    '</div>'
)
st.markdown(_footer_html, unsafe_allow_html=True)

