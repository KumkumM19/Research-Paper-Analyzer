import re
from PyPDF2 import PdfReader
from nltk.tokenize import sent_tokenize
import language_tool_python
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pdfplumber
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.probability import FreqDist
from nltk.stem import WordNetLemmatizer
nlp = spacy.load("en_core_web_md")
import fitz
import matplotlib.pyplot as plt
import networkx as nx

import os
os.environ["PATH"] += os.pathsep + 'E:\windows_10_msbuild_Release_graphviz-11.0.0-win32\Graphviz\bin'

def process_pdf(pdf_file):
    text = ""
    if pdf_file is not None:
        pdf_reader = PdfReader(pdf_file)
        for page in pdf_reader.pages:
            text += page.extract_text()
    return text

def tokenize_text(text):
    tokens = sent_tokenize(text)
    return tokens

#  Headings of Research Paper
def extract_headings(text):
    headings = []
    level1_pattern = re.compile(r'^\s*([IVX]+)\s*\.\s*(.+?)\s*$', re.MULTILINE| re.IGNORECASE)

    matches = level1_pattern.findall(text)
    for match in matches:
        if match[1].strip() not in ["Acknowledgment", "References"]:
            headings.append({"level": "1", "number": match[0], "text": match[1].strip()})
            
    return headings

# grammar
def grammar_check(text):
    tool = language_tool_python.LanguageTool('en-GB')
    
    # Extract introduction section from the text
    introduction_text = extract_introduction(text)
    
    if introduction_text:
        matches = tool.check(introduction_text)
        return matches
    else:
        return []

# Named entity Removal
def remove_named_entities(sentences):
    nlp = spacy.load("en_core_web_sm")
    filtered_sentences = []
    for sentence in sentences:
        doc = nlp(sentence)
        if not any(ent.label_ == "PERSON" or ent.label_ == "ORG" or ent.label_ == "GPE" for ent in doc.ents):
            filtered_sentences.append(sentence)
    return filtered_sentences

# Tokenisation
def tokenize_text(text):
    tokens = sent_tokenize(text)
    return tokens

# Word tokenisation, Stopword removal and Lemmatisation

def preprocess_text(text):
    words = word_tokenize(text.lower())
    stop_words = set(stopwords.words('english'))
    filtered_words = [word for word in words if word.isalpha() and word not in stop_words]
    lemmatizer = WordNetLemmatizer()
    lemmatized_words = [lemmatizer.lemmatize(word) for word in filtered_words]
    
    return lemmatized_words

def extract_keywords(text, top_n=10):
    # Preprocess the text
    words = preprocess_text(text)
    fdist = FreqDist(words)
    top_words = fdist.most_common(top_n)
    
    return [word for word, freq in top_words] #needs to be corrected


def calculate_wordcount(text):
    main_heading_pattern = re.compile(r'^\s*([IVX]+)\s*\.\s*(.+?)\s*$', re.MULTILINE | re.IGNORECASE)
    main_headings = list(main_heading_pattern.finditer(text))
    heading_wordcounts = {}
    stop_keywords = ["References", "Acknowledgment"]
    conclusion_pattern = re.compile(r'\b([IVXLCDM]+)\.\s*Conclusion\b', re.MULTILINE | re.IGNORECASE)

    for i in range(len(main_headings)):
        if i < len(main_headings) - 1:
            heading_start = main_headings[i].end()
            heading_end = main_headings[i+1].start()
        else:
            heading_start = main_headings[i].end()
            heading_end = len(text)

        section_text = text[heading_start:heading_end].strip()

        heading_text = text[main_headings[i].start():main_headings[i].end()].strip()
        if conclusion_pattern.search(heading_text):
            for stop_keyword in stop_keywords:
                stop_index = section_text.lower().find(stop_keyword.lower())
                if stop_index != -1:
                    section_text = section_text[:stop_index].strip()
                    break

        words = re.findall(r'\b\w+\b', section_text)
        word_count = len(words)

        heading_wordcounts[heading_text] = word_count

    return heading_wordcounts

def calculate_cosine_similarity(paragraph1, paragraph2):
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform([paragraph1, paragraph2])
    print(tfidf_matrix)
    cosine_sim = cosine_similarity(tfidf_matrix[0], tfidf_matrix[1])
    return cosine_sim[0][0]

def calculate_similarity(para1, para2):
    para1_doc = nlp(para1)
    pdf_text_doc = nlp(para2)
    similarity_score = para1_doc.similarity(pdf_text_doc)
    
    return similarity_score
#  Extraction of Conclusion

def extract_conclusion(paper_text):
    conclusions_pattern = r'\b([IVXLCDM]+)\.\s*Conclusion\b'
    conclusions_match = re.search(conclusions_pattern, paper_text, re.IGNORECASE)
    
    if conclusions_match:
        start_index = conclusions_match.end()
        
        end_match = re.search(r'\b(REFERENCES|ACKNOWLEDGEMENT)\b', paper_text[start_index:], re.IGNORECASE)
        
        if end_match:
            end_index = start_index + end_match.start()
        else:
            end_index = len(paper_text)
        
        conclusions_text = paper_text[start_index:end_index].strip()
        return f"Conclusion\n{conclusions_text}"
    else:
        return "Conclusions section not found in the text."

# Extract Introduction
def extract_introduction(text):
    introduction_pattern = re.compile(r'\b([IVXLCDM]+)\.\s*Introduction\s*$', re.IGNORECASE | re.MULTILINE)
    main_heading_pattern = re.compile(r'^\s*([IVX]+)\s*\.\s*(.+?)\s*$', re.MULTILINE | re.IGNORECASE)

    introduction_match = introduction_pattern.search(text)
    if introduction_match:
        introduction_start = introduction_match.end()

        main_heading_match = main_heading_pattern.search(text[introduction_start:])
        if main_heading_match:
            introduction_end = introduction_start + main_heading_match.start()
        else:
            introduction_end = len(text)
        
        introduction_text = text[introduction_start:introduction_end].strip()

        aim_objective_keywords = re.compile(r'\b(aim|objective)\b', re.IGNORECASE)
        aim_objective_match = aim_objective_keywords.search(introduction_text)

        if aim_objective_match:
            next_heading_match = main_heading_pattern.search(introduction_text[aim_objective_match.end():])
            if next_heading_match:
                introduction_text = introduction_text[:aim_objective_match.end() + next_heading_match.start()]
        else:
            introduction_text = introduction_text

        return introduction_text.strip()
    else:
        return None

def extract_abstract(text):
    abstract_pattern = re.compile(r'\bAbstract\b', re.IGNORECASE)
    introduction_pattern = re.compile(r'\b([IVXLCDM]+)\.\s*Introduction\s*$', re.IGNORECASE | re.MULTILINE)
    
    abstract_match = abstract_pattern.search(text)
    if abstract_match:
        abstract_start_index = abstract_match.end()
    else:
        return "Abstract section not found in the text."

    introduction_match = introduction_pattern.search(text)
    if introduction_match:
        introduction_end_index = introduction_match.start()
    else:
        introduction_end_index = len(text)  # Use end of text if Introduction not found

    extracted_text = text[abstract_start_index:introduction_end_index].strip()
    return extracted_text

def extract_images_from_pdf(pdf_file_path):
    images = []
    pdf_document = fitz.open(pdf_file_path)
    for page_num in range(len(pdf_document)):
        page = pdf_document[page_num]
        image_list = page.get_images(full=True)
        for image_index, img in enumerate(image_list):
            xref = img[0]
            base_image = pdf_document.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]
            images.append((image_bytes, image_ext, page_num + 1))
    pdf_document.close()
    return images


def find_sections(text):
    sections = {
        "Abstract": r'(?i)(?<=\s)Abstract\b',
        "Introduction": r'(?i)(?<=\s)([IVXLCDM]+)\.\s*Introduction\b',
        "Methodology": r'(?i)(?<=\s)([IVXLCDM]+)\.\s*[A-Za-z\s]*\bM(?:ethod(?:ology)?|ETHODS?)\b',
        "Result": r'(?i)(?<=\s)([IVXLCDM]+)\.\s*[A-Za-z\s]*Results?\b',
        "Conclusion": r'(?i)(?<=\s)([IVXLCDM]+)\.\s*Conclusion\b',
        "References": r'(?i)(?<=\s)References\b'
    }
    
    missing_sections = []
    page_style = None

    # Find sections
    for section_name, pattern in sections.items():
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            if section_name != "Abstract" and section_name != "References":
                page_style = match.group(1) if not page_style else page_style
        else:
            missing_sections.append(section_name)

    return missing_sections, page_style

def extract_figure_captions(text):
    pattern = r'Fig\s*\.\s*\d+\d*\.\s*.*'
    matches = re.findall(pattern, text, flags=re.IGNORECASE)
    return [match.strip() for match in matches if match.strip()]


def extract_methodology(text):
    # Define regex pattern to match Methodology section headings
    methodology_pattern = re.compile(r'([IVXLCDM]+)\.\s*[A-Za-z\s]*\bM(?:ethod(?:ology)?|ETHODS?)\b', re.IGNORECASE)
    
    # Search for the Methodology section heading
    match = methodology_pattern.search(text)
    if match:
        start_index = match.start()
        
        # Find the start of the next section or end of text
        next_section_match = re.search(r'([IVXLCDM]+)\.\s*[A-Za-z\s]*\bResults?\b', text[start_index:], re.IGNORECASE)
        if next_section_match:
            end_index = start_index + next_section_match.start()
        else:
            end_index = len(text)
        
        # Extract the Methodology section
        methodology_text = text[start_index:end_index].strip()
        return methodology_text
    else:
        return None
    
def extract_tables_from_pdf(pdf_file_path):
    tables = []
    with pdfplumber.open(pdf_file_path) as pdf:
        for page in pdf.pages:
            page_tables = page.extract_tables()
            if page_tables:
                for table in page_tables:
                    # Filter out empty tables or tables with just one column
                    if len(table) > 1 and all(len(row) > 1 for row in table):
                        tables.append(table)
                        # Print the table if found
                        print("Table Found:")
                        for row in table:
                            print("\t".join(row))
                        print("\n")  # Separate tables with a newline
    return tables
    