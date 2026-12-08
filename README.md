# 🕸️ ConceptGraph AI: AI-Powered PDF to Interactive Knowledge Graph Generator

> **A B.Tech Minor Project in Natural Language Processing & Network Science**  
> *Transform unstructured academic papers, textbooks, and technical documentation into interactive, physics-driven semantic knowledge networks, grounded document Q&A, adaptive study curriculums, and automated quizzes.*

---

## 📌 1. Project Overview & Motivation

Voluminous academic literature and technical documentation often present dense, non-linear interconnections between key concepts. Traditional linear reading can make it difficult to grasp the macro-structure of a topic.

**ConceptGraph AI** automates the extraction, conceptual synthesis, and interactive study of academic documents:
1. **Parses selectable PDF documents** page-by-page with metadata recovery via **PyMuPDF**.
2. **Identifies domain entities and key concepts** through a hybrid NLP pipeline: **spaCy Named Entity Recognition (NER)** and **Scikit-learn TF-IDF** (Term Frequency-Inverse Document Frequency) statistical ranking.
3. **Constructs semantic co-occurrence networks** using **NetworkX**.
4. **Renders force-directed interactive physics graphs** with **PyVis** (draggable, zoomable nodes, category filtering, focal node spotlighting).
5. **Clickable Concept Explanations**: Deep conceptual breakdown with student-friendly definitions, detailed explanations, practical examples, importance, and verified page numbers.
6. **Ask Your PDF (Grounded Document Q&A)**: Semantic search and question answering strictly grounded in document text with exact page citations.
7. **Smart Learning Path**: Algorithmic curriculum sequencing from foundational fundamentals to advanced applied topics with completion tracking.
8. **Auto Quiz & Flashcards**: 4-option MCQs with score tracking and page explanations, conceptual short-answer practice, and interactive flashcards.
9. **Topological Graph Analytics**: Mathematical graph theory metrics (Degree Centrality, Betweenness Centrality, Density, Average Degree) isolating core knowledge hubs.
10. **100% Local & Privacy-Preserving**: Operates without paid cloud APIs, subscriptions, or external network dependencies.

---

## 🏛️ 2. System Architecture & Workflow

```mermaid
flowchart TD
    A["📄 Input PDF Document\n(Research paper / Textbook / Notes)"] --> B["⚙️ PyMuPDF (fitz) Extractor\n(Raw text, page metadata, word count)"]
    B --> C["🧹 Text Normalization Engine\n(Linebreak cleaning, hyphen repair, sentence splitting)"]
    
    C --> D1["🧠 spaCy NLP Pipeline\n(Named Entity Recognition & Noun Phrases)"]
    C --> D2["📊 Scikit-learn TF-IDF Vectorizer\n(Statistical Domain Keyword Ranking)"]
    
    D1 --> E["🏷️ Concept Aggregator & Evidence Mapper\n(Top-N salient concepts & exact page provenance)"]
    D2 --> E
    
    E --> F["🌐 Co-occurrence Engine\n(Sentence-level context mapping)"]
    F --> G["🕸️ NetworkX Graph Engine\n(Vertices = Concepts, Edges = Co-occurrences)"]
    
    G --> H1["🎨 PyVis Physics Renderer\n(Focus node highlighting & category filtering)"]
    G --> H2["📈 Topological Network Analytics\n(Degree & Betweenness Centrality, Density)"]
    E --> H3["🔍 Concept Explainer & Evidence Engine\n(Definitions, examples, importance, page citations)"]
    C --> H4["💬 Grounded Document QA Engine\n(TF-IDF semantic retrieval, answer synthesis)"]
    G & E --> H5["🗺️ Smart Learning Path Generator\n(Pedagogical ordering & prerequisite tracking)"]
    E --> H6["📝 Quiz & Flashcard Generator\n(4-option MCQs, short answers, flip cards)"]
    
    H1 & H2 & H3 & H4 & H5 & H6 --> I["🖥️ Streamlit Interactive Dashboard\n(Responsive Blue-Purple Dark Theme, 10 Sections)"]
```

---

## 📂 3. Repository Structure

```text
conceptGraph-AI/
├── .streamlit/
│   └── config.toml             # Custom theme colors (Indigo/Purple/Dark slate)
├── assets/
│   └── style.css               # Modern UI styling, cards, flashcards, and chat bubbles
├── sample_data/
│   ├── create_sample_pdf.py    # Utility script to generate a test academic PDF
│   └── sample_ai_paper.pdf     # Pre-generated sample academic test PDF
├── src/
│   ├── __init__.py             # Package declaration & exports
│   ├── pdf_processor.py        # PyMuPDF text & metadata extraction with size formatting
│   ├── text_cleaner.py         # Whitespace cleaning & sentence tokenization
│   ├── concept_extractor.py    # spaCy NER + Scikit-learn TF-IDF keyword & evidence extractor
│   ├── graph_builder.py        # NetworkX graph and PyVis force-directed HTML builder
│   ├── analytics.py            # Graph theory metrics (Centrality, density, hubs)
│   ├── concept_explainer.py    # Feature 1 & 6: Student-friendly concept profiles & evidence
│   ├── document_qa.py          # Feature 2 & 6: Grounded Q&A with citations
│   ├── learning_path.py        # Feature 3: Curriculum sequencing & completion tracking
│   └── quiz_generator.py       # Feature 4: MCQs, short answers & interactive flashcards
├── tests/
│   └── test_pipeline.py        # Comprehensive 10-test unit and integration test suite
├── app.py                      # Main Streamlit Dashboard entry point (10 navigation sections)
├── requirements.txt            # Python dependencies
├── .gitignore                  # Git exclusions for python/streamlit artifacts
└── README.md                   # Complete academic documentation
```

---

## 🧰 4. Technology Stack

| Component | Library | Purpose |
| :--- | :--- | :--- |
| **User Interface** | `Streamlit` | Modern, responsive dashboard with 10-page navigation and file uploader. |
| **PDF Extraction** | `PyMuPDF` (`fitz`) | Fast, local text, structure, and metadata extraction from PDF files. |
| **Natural Language Processing** | `spaCy` | Named Entity Recognition (NER) and noun phrase boundary extraction. |
| **Statistical Analysis & Retrieval**| `scikit-learn` | TF-IDF scoring for ranking terminology and cosine similarity for QA. |
| **Graph Modeling** | `networkx` | Graph structures, co-occurrence edge assignment, and centrality metrics. |
| **Interactive Visualization** | `pyvis` | Physics-based force-directed interactive graphs (HTML5 Canvas). |
| **Data Representation** | `pandas` | Tabular representation of entities, centrality tables, and metrics. |

---

## 🧭 5. Ten Dedicated Navigation Sections

1. **🏠 Overview & Dashboard**: System overview, live metrics, feature highlights, and pipeline workflow.
2. **📄 PDF Processing & Text**: File size, total pages, word count, metadata, page-by-page reader, and text preview.
3. **🧠 Concept & Entity Extraction**: Filterable tables of Named Entities, TF-IDF keywords, and active graph nodes.
4. **🕸️ Interactive Knowledge Graph**: PyVis force-directed graph with concept search, node spotlighting, and category pruning.
5. **🔍 Concept Explorer**: Student-friendly definitions, detailed explanations, practical examples, importance, and exact page evidence.
6. **💬 Ask Your PDF**: Natural language document Q&A grounded strictly in text with verified citations and conversation history.
7. **🗺️ Smart Learning Path**: Ordered study curriculum from foundational to advanced with prerequisite tracking and progress checklist.
8. **📝 Quiz & Flashcards**: Auto-generated 4-option MCQs with score calculation, short-answer practice, and interactive flashcards.
9. **📊 Graph Analytics & Metrics**: Topological metrics (Density, Average Degree, Centrality Leaderboard, Degree Distribution chart).
10. **🎓 B.Tech Project Info**: Academic documentation, architecture diagrams, viva question bank, and design rationale.

---

## 🚀 6. Installation & Execution Guide (Windows / VS Code)

### Step 1: Open Terminal in VS Code
Open your project folder in **VS Code**:
```powershell
cd c:\Users\sneha\Downloads\conceptGraph-AI
```

### Step 2: Create & Activate a Python Virtual Environment
Creating a virtual environment ensures clean dependency management:
```powershell
python -m venv venv
.\venv\Scripts\activate
```

### Step 3: Install Required Dependencies
Install the required packages from `requirements.txt`:
```powershell
pip install -r requirements.txt
```

### Step 4: Download the spaCy English NLP Model
Download the standard small English pipeline for entity extraction:
```powershell
python -m spacy download en_core_web_sm
```

### Step 5: Run Automated Verification Tests
Run the comprehensive 10-test test suite:
```powershell
python -m unittest tests/test_pipeline.py
```
*(All 10 tests run and pass in ~3.5 seconds).*

### Step 6: Launch the Streamlit Application
Run the Streamlit server:
```powershell
streamlit run app.py
```
Streamlit will automatically open your browser at `http://localhost:8501`.

---

## 🎓 7. B.Tech Viva Voce & Evaluation Discussion Points

When presenting this project to external examiners or professors, be prepared to discuss:

- **Graph Construction Logic**: Vertices represent domain concepts identified via TF-IDF and spaCy NER; edges connect concepts co-occurring in the same sentence with weights equal to occurrence count.
- **Explainability & Grounding**: Explain that no text is generated out of thin air; every answer, concept explanation, and quiz item is derived from verbatim document text with page provenance.
- **Curriculum Sequencing Algorithm**: Combines document appearance flow (early introduction) with topological degree centrality (fundamental hub status) to organize concepts from foundational to advanced.
- **Why No Paid APIs?**: Local NLP algorithms ensure 100% data privacy, deterministic execution, zero runtime operational cost, and offline compatibility on standard consumer hardware.

---

## 📄 License
Academic and Educational Open-Source Project. Free to use and extend for academic minor/major projects.
