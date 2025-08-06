import streamlit as st
import re
from functions import extract_headings,tokenize_text,remove_named_entities,grammar_check,calculate_similarity,find_sections,extract_figure_captions, extract_tables_from_pdf
from functions import process_pdf, calculate_cosine_similarity,extract_conclusion, extract_abstract,extract_introduction,calculate_wordcount,extract_keywords

def main():
    
    st.set_page_config(page_title="PDF Analyser")
    st.header("PDF Analyser💬")
    
    # Upload file
    pdf = st.file_uploader("Upload your PDF", type="pdf")
    
    title_research = st.text_input("Enter the title of the research paper")
    if pdf:
        # Process PDF to extract text
        text = process_pdf(pdf)
        print(text)
        
        # Extract headings from the PDF text
        headings = extract_headings(text)
        st.subheader("Extracted Headings")
        for heading in headings:
            if heading["level"] == "1":
                st.write(f"Level-1 Heading {heading['number']}: {heading['text']}")
        
        missing_sections, page_style = find_sections(text)
        if missing_sections:
            st.subheader("Missing Sections")
            for section in missing_sections:
                st.write(section)
        else:
            st.subheader(f"All required sections found.")
        
        # Tokenize the text
        sentences = tokenize_text(text)
        
        # Remove sentences containing named entities
        filtered_sentences = remove_named_entities(sentences)
               
        # Grammar check
        st.subheader("Grammar Check Results:")
        total_mistakes = 0
        for i, sentence in enumerate(filtered_sentences, start=1):
            matches = grammar_check(sentence)
            if matches:
                total_mistakes += 1
                st.write(f"Sentence {i}: {sentence}")
                for match in matches:
                    st.write("Message:", match.message)
                    st.write("Correction:", match.replacements[0])
                    st.write("---")
        st.write(f"Total grammatical mistakes found: {total_mistakes}") 
        
        # Top Keywods
        top_keywords = extract_keywords(text, top_n=5)
        st.subheader("Top Keywords")
        st.write(", ".join(top_keywords))
            
        # Calculate and display word counts under each heading
        heading_wordcounts = calculate_wordcount(text)
        st.subheader("Word Count Under Each Heading")
        for heading, word_count in heading_wordcounts.items():
            st.write(f"Word count under '{heading}': {word_count}")
        
        #  Title Relevance Score
        if title_research:
            cosine_score_title = calculate_cosine_similarity(title_research, text)
            similarity_score_title = calculate_similarity(title_research, text)
            st.subheader("Title Relevance Score")
            st.write(f"The cosine similarity score between '{title_research}' and the PDF content is: {cosine_score_title:.2f}")
            st.write(f"The semantic similarity score between '{title_research}' and the PDF content is: {similarity_score_title:.2f}")
        else:
            st.warning("Please enter the title of the research paper above.")
            
        # Introduction and conclusion 
        conclusion_text = extract_conclusion(text)
        introduction_text = extract_introduction(text)
        
        # Calculate similarity score between user title and PDF content
        cosine_score_introconc = calculate_cosine_similarity(introduction_text, conclusion_text)
        similarity_score_introconc = calculate_similarity(introduction_text, conclusion_text)
        
        # Display similarity score
        st.subheader("Objective and Conclusion Relevance Score")
        st.write(f"The cosine similarity score between Objective and Conclusion is: {cosine_score_introconc:.2f}")
        st.write(f"The semantic similarity score between Objective and Conclusion is: {similarity_score_introconc:.2f}")
        
        # Abstract and Conclusion
        abstract_text = extract_abstract(text)
        similarity_score_absconc = calculate_similarity(abstract_text, conclusion_text)
        cosine_score_absconc = calculate_cosine_similarity(abstract_text, conclusion_text)
        
        # Display similarity score
        st.subheader("Abstract and Conclusion Relevance Score")
        st.write(f"The cosine similarity score between Abstract and Conclusion is: {cosine_score_absconc:.2f}")
        st.write(f"The semantic similarity score between Abstract and Conclusion is: {similarity_score_absconc:.2f}")
        
        captions = extract_figure_captions(text)
        if captions is not None:
            st.subheader("Figure Captions")
            for caption in captions:
                st.write(caption)
        else:
            st.warning("No figure captions found.")
            
        
        tables = extract_tables_from_pdf(pdf)
        
        if tables:
            st.subheader("Tables Found:")
            for table_idx, table in enumerate(tables, start=1):
                st.write(f"Table {table_idx}:")
                
                # Display table in a tabular format
                st.table(table)
                
                st.write("---")
        else:
            st.warning("No tables found in the PDF.")
            
        st.subheader("END of REPORT")
if __name__ == '__main__':
    main()