# Research-Paper-Analyzer

A powerful **Streamlit-based web app** that analyzes academic research papers (PDFs) to extract structure, verify content relevance, check grammar, and highlight key insights. It’s designed to assist students, researchers, and reviewers in evaluating scholarly documents effectively.

---

## 🚀 Features

- 📌 **Heading Detection**: Automatically detects and lists Level-1 section headings like Introduction, Methodology, etc.
- ✅ **Section Validation**: Identifies missing core sections like Abstract, Introduction, Methodology, Results, Conclusion, and References.
- ✏️ **Grammar Checker**: Highlights grammatical issues in objective-related content using LanguageTool.
- 🔍 **Named Entity Filter**: Removes sentences containing entities like PERSON, ORG, and GPE for neutral tone analysis.
- 🧠 **Relevance Scores**:
  - Title ↔ Paper Content
  - Objective ↔ Conclusion
  - Abstract ↔ Conclusion  
  *(Includes both semantic and cosine similarity metrics)*
- 📊 **Word Count Analysis**: Displays word count under each major heading.
- 🗝️ **Keyword Extraction**: Lists top keywords from the document using NLP.
- 🖼️ **Figure Captions**: Extracts and displays all figure captions (e.g., “Fig. 1...”).
- 📋 **Table Extraction**: Detects and renders tables from the PDF.

---

## 🛠️ Tech Stack

| Purpose               | Tools / Libraries                                       |
|----------------------|---------------------------------------------------------|
| Web Interface         | [Streamlit](https://streamlit.io)                       |
| PDF Parsing           | PyPDF2, pdfplumber, fitz (PyMuPDF)                      |
| NLP                   | spaCy, NLTK, scikit-learn                               |
| Grammar Checking      | language-tool-python                                    |
| Similarity Measures   | TF-IDF cosine similarity + spaCy semantic similarity    |
| Visualization         | Matplotlib, NetworkX (planned)                          |

---

## 📦 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/research-paper-analyzer.git
   cd research-paper-analyzer
   ```

2. **(Optional) Create and activate a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download NLTK and spaCy assets**

   Inside a Python shell or script, run:
   ```python
   import nltk
   nltk.download('punkt')
   nltk.download('stopwords')
   nltk.download('wordnet')
   ```

   Then run in the terminal:
   ```bash
   python -m spacy download en_core_web_sm
   python -m spacy download en_core_web_md
   ```

---

## ▶️ Running the App

```bash
streamlit run app.py
```

Upload a research paper in PDF format and start analyzing!

---

## 🧪 Example Use Cases

- Academic content review for thesis submissions
- Automated quality checks for journal article submissions
- Student research evaluation assistance
- Helping non-experts analyze scientific documents

---

## 🧠 Future Enhancements

- PDF export of the final report  
- Visual summaries using keyword graphs  
- Plagiarism detection integration  
- Support for multilingual documents
