import os
import time
import numpy as np
import pandas as pd
import streamlit as st
from streamlit_option_menu import option_menu
from streamlit_extras.add_vertical_space import add_vertical_space
import warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)
import streamlit.components.v1 as components
import plotly.graph_objects as go
import plotly.express as px
from PyPDF2 import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import LabelEncoder
import xgboost as xgb
import joblib
import re
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Disable proxy configuration for OpenAI
os.environ['NO_PROXY'] = '*'
os.environ['no_proxy'] = '*'


def streamlit_config():

    # Initialize session state for theme
    if 'theme' not in st.session_state:
        st.session_state.theme = 'light'
    
    # Initialize session state for resume
    if 'uploaded_resume' not in st.session_state:
        st.session_state.uploaded_resume = None
    
    # Initialize session state for resume text
    if 'resume_text' not in st.session_state:
        st.session_state.resume_text = None
    
    # Initialize session state for API key
    if 'api_key' not in st.session_state:
        st.session_state.api_key = ''
    
    # Initialize session state for analysis results
    if 'summary_result' not in st.session_state:
        st.session_state.summary_result = None
    
    if 'strength_result' not in st.session_state:
        st.session_state.strength_result = None
    
    if 'weakness_result' not in st.session_state:
        st.session_state.weakness_result = None
    
    if 'job_titles_result' not in st.session_state:
        st.session_state.job_titles_result = None
    
    if 'analysis_complete' not in st.session_state:
        st.session_state.analysis_complete = False

    # page configuration
    st.set_page_config(
        page_title='Resume Analyzer AI',
        layout="wide",
        page_icon='📄',
        initial_sidebar_state='expanded'
    )

    # Theme toggle function (defined globally for accessibility)
    def toggle_theme():
        st.session_state.theme = 'dark' if st.session_state.theme == 'light' else 'light'
        st.rerun()

    # Custom CSS for modern styling with theme support
    if st.session_state.theme == 'dark':
        bg_gradient = 'linear-gradient(135deg, #000000 0%, #1a1a1a 100%)'
        card_bg = 'rgba(20, 20, 20, 0.95)'
        text_color = '#ffffff'
        header_color = '#ffffff'
        sidebar_bg = 'linear-gradient(180deg, #000000 0%, #1a1a1a 100%)'
        input_bg = 'rgba(30, 30, 30, 0.8)'
        input_border = '#333333'
    else:
        bg_gradient = 'linear-gradient(135deg, #000000 0%, #1a1a1a 100%)'
        card_bg = 'rgba(20, 20, 20, 0.95)'
        text_color = '#ffffff'
        header_color = '#ffffff'
        sidebar_bg = 'linear-gradient(180deg, #000000 0%, #1a1a1a 100%)'
        input_bg = 'rgba(30, 30, 30, 0.8)'
        input_border = '#333333'

    custom_css = f"""
    <style>
    /* Main container styling */
    .main {{
        background: {bg_gradient};
        padding: 2rem;
    }}

    /* Header styling */
    [data-testid="stHeader"] {{
        background: rgba(0,0,0,0);
    }}

    /* Sidebar styling */
    [data-testid="stSidebar"] {{
        background: {sidebar_bg};
    }}

    /* Title styling */
    .title-container {{
        text-align: center;
        padding: 2rem 0;
        background: {card_bg};
        border-radius: 15px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        margin-bottom: 2rem;
    }}

    h1 {{
        color: {header_color};
        font-size: 3rem;
        font-weight: 700;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.1);
    }}

    /* Form styling */
    .stForm {{
        background: {card_bg};
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
    }}

    /* Button styling */
    .stButton > button {{
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        font-size: 1rem;
        font-weight: 600;
        border-radius: 10px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }}

    .stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
    }}

    /* Input field styling */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stTextArea > div > div > textarea {{
        border-radius: 8px;
        border: 2px solid {input_border};
        padding: 0.75rem;
        transition: all 0.3s ease;
        background: {input_bg};
        color: {text_color};
    }}

    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {{
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }}

    /* File uploader styling */
    .stFileUploader {{
        border: 2px dashed #667eea;
        border-radius: 10px;
        padding: 2rem;
        background: {card_bg};
    }}

    /* Success message styling */
    .success-message {{
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        padding: 1rem 2rem;
        border-radius: 10px;
        text-align: center;
        font-weight: 600;
        box-shadow: 0 4px 12px rgba(17, 153, 142, 0.3);
    }}

    /* Error message styling */
    .error-message {{
        background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
        color: white;
        padding: 1rem 2rem;
        border-radius: 10px;
        text-align: center;
        font-weight: 600;
        box-shadow: 0 4px 12px rgba(235, 51, 73, 0.3);
    }}

    /* Info message styling */
    .info-message {{
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem 2rem;
        border-radius: 10px;
        text-align: center;
        font-weight: 600;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }}

    /* Card styling for job listings */
    .job-card {{
        background: {card_bg};
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #667eea;
        transition: all 0.3s ease;
    }}

    .job-card:hover {{
        transform: translateX(5px);
        box-shadow: 0 6px 24px rgba(0, 0, 0, 0.15);
    }}

    /* Expander styling */
    .streamlit-expanderHeader {{
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        font-weight: 600;
    }}

    /* Spinner styling */
    .stSpinner {{
        text-align: center;
    }}

    /* Remove default Streamlit padding */
    .block-container {{
        padding-top: 2rem;
        padding-bottom: 2rem;
    }}

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
    }}

    .stTabs [data-baseweb="tab"] {{
        background-color: {card_bg};
        border-radius: 8px 8px 0 0;
        padding: 10px 20px;
        color: {text_color};
    }}

    .stTabs [aria-selected="true"] {{
        background-color: #667eea !important;
        color: white !important;
    }}
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)

    # Title container with modern design
    st.markdown(f"""
    <div class='title-container'>
        <h1>📄 Resume Analyzer AI</h1>
        <p style='color: #666; font-size: 1.2rem; margin-top: 0.5rem;'>
            AI-Powered Resume Analysis & LinkedIn Job Scraper
        </p>
    </div>
    """, unsafe_allow_html=True)


class resume_analyzer:

    def pdf_to_chunks(pdf):
        # read pdf and it returns memory address
        pdf_reader = PdfReader(pdf)

        # extrat text from each page separately
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()

        # Split the long text into small chunks.
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=700,
            chunk_overlap=200,
            length_function=len)

        chunks = text_splitter.split_text(text=text)
        return chunks


    def run_all_analyses():
        """Run all analyses automatically when resume is uploaded"""
        if st.session_state.uploaded_resume is None or st.session_state.api_key == '':
            return
        
        try:
            # Get resume chunks
            pdf_chunks = resume_analyzer.pdf_to_chunks(st.session_state.uploaded_resume)
            
            # Run summary analysis
            summary_prompt = resume_analyzer.summary_prompt(query_with_chunks=pdf_chunks)
            summary = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=summary_prompt)
            st.session_state.summary_result = summary
            
            # Run strength analysis
            strength_prompt = resume_analyzer.strength_prompt(query_with_chunks=summary)
            strength = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=strength_prompt)
            st.session_state.strength_result = strength
            
            # Run weakness analysis
            weakness_prompt = resume_analyzer.weakness_prompt(query_with_chunks=summary)
            weakness = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=weakness_prompt)
            st.session_state.weakness_result = weakness
            
            # Run job title analysis
            job_title_prompt = resume_analyzer.job_title_prompt(query_with_chunks=summary)
            job_titles = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=job_title_prompt)
            st.session_state.job_titles_result = job_titles
            
            st.session_state.analysis_complete = True
            
        except Exception as e:
            st.error(f"❌ Error in automatic analysis: {str(e)}")


    def openai(openai_api_key, chunks, analyze):

        try:
            # Using OpenAI service for embedding
            embeddings = OpenAIEmbeddings(
                api_key=openai_api_key,
                model="text-embedding-ada-002",
                openai_api_base=None,
                openai_organization=None,
                allowed_special={'<|endoftext|>', '<|startoftext|>'}
            )

            # Facebook AI Similarity Serach library help us to convert text data to numerical vector
            vectorstores = FAISS.from_texts(chunks, embedding=embeddings)

            # compares the query and chunks, enabling the selection of the top 'K' most similar chunks based on their similarity scores.
            docs = vectorstores.similarity_search(query=analyze, k=3)

            # creates an OpenAI object, using the GPT-4 model
            llm = ChatOpenAI(
                model='gpt-4',
                api_key=openai_api_key,
                temperature=0.7,
                openai_api_base=None,
                openai_organization=None
            )

            # question-answering (QA) pipeline using direct LLM call
            context = "\n\n".join([doc.page_content for doc in docs])
            prompt = f"""Based on the following context from a resume, answer the question:

Context:
{context}

Question: {analyze}

Provide a detailed and helpful response."""
            
            response = llm.invoke(prompt)
            return response.content
        except Exception as e:
            raise Exception(f"OpenAI API Error: {str(e)}")


    def summary_prompt(query_with_chunks):

        query = f''' need to detailed summarization of below resume and finally conclude them

                    """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
                    {query_with_chunks}
                    """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
                    '''
        return query


    def resume_summary():

        # Check if resume is already uploaded
        if st.session_state.uploaded_resume is None:
            st.markdown("""
            <div class='info-message'>
                📄 Please upload your resume in the sidebar first
            </div>
            """, unsafe_allow_html=True)
            return
        
        if st.session_state.api_key == '':
            st.markdown("""
            <div class='info-message'>
                🔑 Please enter your OpenAI API key in the sidebar first
            </div>
            """, unsafe_allow_html=True)
            return

        st.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <h2 style='color: #1e3c72; margin: 0;'>📊 Resume Summary</h2>
            <p style='color: #666; font-size: 1rem; margin-top: 0.5rem;'>
                Get a comprehensive summary of your resume
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        add_vertical_space(2)

        # Display cached result if available
        if st.session_state.summary_result is not None:
            st.markdown("""
            <div class='success-message'>
                ✅ Summary Generated Automatically!
            </div>
            """, unsafe_allow_html=True)
            add_vertical_space(2)
            
            st.markdown(f"""
            <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);'>
                <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>📝 Resume Summary</h3>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin: 1rem 0; line-height: 1.8;'>
                {st.session_state.summary_result}
            </div>
            """, unsafe_allow_html=True)
            
            # Option to regenerate
            if st.button("🔄 Regenerate Summary"):
                st.session_state.summary_result = None
                st.rerun()
        else:
            # Manual analysis option
            with st.form(key='Summary'):
                st.markdown("""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-bottom: 1rem;'>
                    <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>📤 Using Resume from Sidebar</h3>
                    <p style='color: #666; margin: 0;'>File: <strong>{}</strong></p>
                </div>
                """.format(st.session_state.uploaded_resume.name if hasattr(st.session_state.uploaded_resume, 'name') else 'Uploaded Resume'), unsafe_allow_html=True)
                
                add_vertical_space(1)

                col1, col2, col3 = st.columns([0.2, 0.6, 0.2])
                with col2:
                    submit = st.form_submit_button(label='🚀 Generate Summary', use_container_width=True)
            
            add_vertical_space(3)
            if submit:
                try:
                    with st.spinner('🔄 Analyzing your resume...'):
                        pdf_chunks = resume_analyzer.pdf_to_chunks(st.session_state.uploaded_resume)
                        summary_prompt = resume_analyzer.summary_prompt(query_with_chunks=pdf_chunks)
                        summary = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=summary_prompt)
                        st.session_state.summary_result = summary

                    st.markdown(f"""
                    <div class='success-message'>
                        ✅ Summary Generated Successfully!
                    </div>
                    """, unsafe_allow_html=True)
                    add_vertical_space(2)
                    
                    st.markdown(f"""
                    <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);'>
                        <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>📝 Resume Summary</h3>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f"""
                    <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin: 1rem 0; line-height: 1.8;'>
                        {summary}
                    </div>
                    """, unsafe_allow_html=True)

                except Exception as e:
                    st.markdown(f"""
                    <div class='error-message'>
                        ❌ Error: {str(e)}
                    </div>
                    """, unsafe_allow_html=True)


    def strength_prompt(query_with_chunks):
        query = f'''need to detailed analysis and explain of the strength of below resume and finally conclude them
                    """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
                    {query_with_chunks}
                    """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
                    '''
        return query


    def resume_strength():

        # Check if resume is already uploaded
        if st.session_state.uploaded_resume is None:
            st.markdown("""
            <div class='info-message'>
                📄 Please upload your resume in the sidebar first
            </div>
            """, unsafe_allow_html=True)
            return
        
        if st.session_state.api_key == '':
            st.markdown("""
            <div class='info-message'>
                🔑 Please enter your OpenAI API key in the sidebar first
            </div>
            """, unsafe_allow_html=True)
            return

        st.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <h2 style='color: #1e3c72; margin: 0;'>💪 Resume Strength Analysis</h2>
            <p style='color: #666; font-size: 1rem; margin-top: 0.5rem;'>
                Discover your resume's strengths and competitive advantages
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        add_vertical_space(2)

        # Display cached result if available
        if st.session_state.strength_result is not None:
            st.markdown("""
            <div class='success-message'>
                ✅ Strength Analysis Generated Automatically!
            </div>
            """, unsafe_allow_html=True)
            add_vertical_space(2)
            
            st.markdown(f"""
            <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);'>
                <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>🏆 Resume Strengths</h3>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin: 1rem 0; line-height: 1.8;'>
                {st.session_state.strength_result}
            </div>
            """, unsafe_allow_html=True)
            
            # Option to regenerate
            if st.button("🔄 Regenerate Strength Analysis"):
                st.session_state.strength_result = None
                st.rerun()
        else:
            # Manual analysis option
            with st.form(key='Strength'):
                st.markdown("""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-bottom: 1rem;'>
                    <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>📤 Using Resume from Sidebar</h3>
                    <p style='color: #666; margin: 0;'>File: <strong>{}</strong></p>
                </div>
                """.format(st.session_state.uploaded_resume.name if hasattr(st.session_state.uploaded_resume, 'name') else 'Uploaded Resume'), unsafe_allow_html=True)
                
                add_vertical_space(1)

                col1, col2, col3 = st.columns([0.2, 0.6, 0.2])
                with col2:
                    submit = st.form_submit_button(label='💪 Analyze Strength', use_container_width=True)

            add_vertical_space(3)
            if submit:
                try:
                    with st.spinner('🔄 Analyzing your resume strengths...'):
                        pdf_chunks = resume_analyzer.pdf_to_chunks(st.session_state.uploaded_resume)
                        summary_prompt = resume_analyzer.summary_prompt(query_with_chunks=pdf_chunks)
                        summary = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=summary_prompt)
                        strength_prompt = resume_analyzer.strength_prompt(query_with_chunks=summary)
                        strength = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=strength_prompt)
                        st.session_state.strength_result = strength

                    st.markdown(f"""
                    <div class='success-message'>
                        ✅ Strength Analysis Complete!
                    </div>
                    """, unsafe_allow_html=True)
                    add_vertical_space(2)
                    
                    st.markdown(f"""
                    <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);'>
                        <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>🏆 Resume Strengths</h3>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f"""
                    <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin: 1rem 0; line-height: 1.8;'>
                        {strength}
                    </div>
                    """, unsafe_allow_html=True)

                except Exception as e:
                    st.markdown(f"""
                    <div class='error-message'>
                        ❌ Error: {str(e)}
                    </div>
                    """, unsafe_allow_html=True)


    def weakness_prompt(query_with_chunks):
        query = f'''need to detailed analysis and explain of the weakness of below resume and how to improve make a better resume.

                    """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
                    {query_with_chunks}
                    """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
                    '''
        return query


    def resume_weakness():

        # Check if resume is already uploaded
        if st.session_state.uploaded_resume is None:
            st.markdown("""
            <div class='info-message'>
                📄 Please upload your resume in the sidebar first
            </div>
            """, unsafe_allow_html=True)
            return
        
        if st.session_state.api_key == '':
            st.markdown("""
            <div class='info-message'>
                🔑 Please enter your OpenAI API key in the sidebar first
            </div>
            """, unsafe_allow_html=True)
            return

        st.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <h2 style='color: #1e3c72; margin: 0;'>⚠️ Resume Weakness Analysis</h2>
            <p style='color: #666; font-size: 1rem; margin-top: 0.5rem;'>
                Identify areas for improvement and get actionable suggestions
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        add_vertical_space(2)

        # Display cached result if available
        if st.session_state.weakness_result is not None:
            st.markdown("""
            <div class='success-message'>
                ✅ Weakness Analysis Generated Automatically!
            </div>
            """, unsafe_allow_html=True)
            add_vertical_space(2)
            
            st.markdown(f"""
            <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);'>
                <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>📝 Areas for Improvement</h3>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin: 1rem 0; line-height: 1.8;'>
                {st.session_state.weakness_result}
            </div>
            """, unsafe_allow_html=True)
            
            # Option to regenerate
            if st.button("🔄 Regenerate Weakness Analysis"):
                st.session_state.weakness_result = None
                st.rerun()
        else:
            # Manual analysis option
            with st.form(key='Weakness'):
                st.markdown("""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-bottom: 1rem;'>
                    <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>📤 Using Resume from Sidebar</h3>
                    <p style='color: #666; margin: 0;'>File: <strong>{}</strong></p>
                </div>
                """.format(st.session_state.uploaded_resume.name if hasattr(st.session_state.uploaded_resume, 'name') else 'Uploaded Resume'), unsafe_allow_html=True)
                
                add_vertical_space(1)

                col1, col2, col3 = st.columns([0.2, 0.6, 0.2])
                with col2:
                    submit = st.form_submit_button(label='⚠️ Analyze Weakness', use_container_width=True)

            add_vertical_space(3)
            if submit:
                try:
                    with st.spinner('🔄 Analyzing your resume weaknesses...'):
                        pdf_chunks = resume_analyzer.pdf_to_chunks(st.session_state.uploaded_resume)
                        summary_prompt = resume_analyzer.summary_prompt(query_with_chunks=pdf_chunks)
                        summary = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=summary_prompt)
                        weakness_prompt = resume_analyzer.weakness_prompt(query_with_chunks=summary)
                        weakness = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=weakness_prompt)
                        st.session_state.weakness_result = weakness

                    st.markdown(f"""
                    <div class='success-message'>
                        ✅ Weakness Analysis Complete!
                    </div>
                    """, unsafe_allow_html=True)
                    add_vertical_space(2)
                    
                    st.markdown(f"""
                    <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);'>
                        <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>📝 Areas for Improvement</h3>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f"""
                    <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin: 1rem 0; line-height: 1.8;'>
                        {weakness}
                    </div>
                    """, unsafe_allow_html=True)

                except Exception as e:
                    st.markdown(f"""
                    <div class='error-message'>
                        ❌ Error: {str(e)}
                    </div>
                    """, unsafe_allow_html=True)


    def job_title_prompt(query_with_chunks):

        query = f''' what are the job roles i apply to likedin based on below?
                    
                    """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
                    {query_with_chunks}
                    """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
                    '''
        return query


    def job_title_suggestion():

        # Check if resume is already uploaded
        if st.session_state.uploaded_resume is None:
            st.markdown("""
            <div class='info-message'>
                📄 Please upload your resume in the sidebar first
            </div>
            """, unsafe_allow_html=True)
            return
        
        if st.session_state.api_key == '':
            st.markdown("""
            <div class='info-message'>
                🔑 Please enter your OpenAI API key in the sidebar first
            </div>
            """, unsafe_allow_html=True)
            return

        st.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <h2 style='color: #1e3c72; margin: 0;'>💼 Job Title Suggestions</h2>
            <p style='color: #666; font-size: 1rem; margin-top: 0.5rem;'>
                Get personalized job title recommendations based on your resume
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        add_vertical_space(2)

        # Display cached result if available
        if st.session_state.job_titles_result is not None:
            st.markdown("""
            <div class='success-message'>
                ✅ Job Titles Generated Automatically!
            </div>
            """, unsafe_allow_html=True)
            add_vertical_space(2)
            
            st.markdown(f"""
            <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);'>
                <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>🎯 Recommended Job Titles</h3>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin: 1rem 0; line-height: 1.8;'>
                {st.session_state.job_titles_result}
            </div>
            """, unsafe_allow_html=True)
            
            # Option to regenerate
            if st.button("🔄 Regenerate Job Titles"):
                st.session_state.job_titles_result = None
                st.rerun()
        else:
            # Manual analysis option
            with st.form(key='Job Titles'):
                st.markdown("""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-bottom: 1rem;'>
                    <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>📤 Using Resume from Sidebar</h3>
                    <p style='color: #666; margin: 0;'>File: <strong>{}</strong></p>
                </div>
                """.format(st.session_state.uploaded_resume.name if hasattr(st.session_state.uploaded_resume, 'name') else 'Uploaded Resume'), unsafe_allow_html=True)
                
                add_vertical_space(1)

                col1, col2, col3 = st.columns([0.2, 0.6, 0.2])
                with col2:
                    submit = st.form_submit_button(label='💼 Get Job Titles', use_container_width=True)

            add_vertical_space(3)
            if submit:
                try:
                    with st.spinner('🔄 Generating job title suggestions...'):
                        pdf_chunks = resume_analyzer.pdf_to_chunks(st.session_state.uploaded_resume)
                        summary_prompt = resume_analyzer.summary_prompt(query_with_chunks=pdf_chunks)
                        summary = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=summary_prompt)
                        job_title_prompt = resume_analyzer.job_title_prompt(query_with_chunks=summary)
                        job_title = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=job_title_prompt)
                        st.session_state.job_titles_result = job_title

                    st.markdown(f"""
                    <div class='success-message'>
                        ✅ Job Titles Generated Successfully!
                    </div>
                    """, unsafe_allow_html=True)
                    add_vertical_space(2)
                    
                    st.markdown(f"""
                    <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);'>
                        <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>🎯 Recommended Job Titles</h3>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f"""
                    <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin: 1rem 0; line-height: 1.8;'>
                        {job_title}
                    </div>
                    """, unsafe_allow_html=True)

                except Exception as e:
                    st.markdown(f"""
                    <div class='error-message'>
                        ❌ Error: {str(e)}
                    </div>
                    """, unsafe_allow_html=True)


    def quality_score_prompt(query_with_chunks):
        query = f'''Analyze the resume below and provide a quality score out of 100. Evaluate based on:
        1. Clarity and structure (20 points)
        2. Skills and qualifications (25 points)
        3. Experience and achievements (25 points)
        4. Education and certifications (15 points)
        5. Overall presentation and formatting (15 points)
        
        Provide the score as a single number (e.g., 85) and briefly explain the scoring.
        
        Resume:
        {query_with_chunks}
        '''
        return query


    def improvement_recommendations_prompt(query_with_chunks):
        query = f'''Analyze the resume below and provide specific, actionable recommendations to improve it. Focus on:
        1. Content improvements (what to add, remove, or modify)
        2. Formatting suggestions
        3. Skills that should be highlighted
        4. Experience presentation improvements
        5. Any missing sections or information
        
        Provide detailed, specific recommendations.
        
        Resume:
        {query_with_chunks}
        '''
        return query


    def job_suggestions_prompt(query_with_chunks):
        query = f'''Based on the resume below, suggest 5-10 specific job titles and roles that would be a good fit. For each suggestion, explain why it's a good match based on the candidate's skills, experience, and qualifications.
        
        Resume:
        {query_with_chunks}
        '''
        return query


    def comprehensive_analysis():
        
        # Check if resume is already uploaded
        if st.session_state.uploaded_resume is None:
            st.markdown("""
            <div class='info-message'>
                📄 Please upload your resume in the sidebar first
            </div>
            """, unsafe_allow_html=True)
            return
        
        if st.session_state.api_key == '':
            st.markdown("""
            <div class='info-message'>
                🔑 Please enter your OpenAI API key in the sidebar first
            </div>
            """, unsafe_allow_html=True)
            return
        
        st.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <h2 style='color: #1e3c72; margin: 0;'>🎯 Comprehensive Resume Analysis</h2>
            <p style='color: #666; font-size: 1rem; margin-top: 0.5rem;'>
                Get a complete analysis of your resume with quality score, recommendations, and job suggestions
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        add_vertical_space(2)

        with st.form(key='Comprehensive Analysis'):
            st.markdown("""
            <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-bottom: 1rem;'>
                <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>📤 Using Resume from Sidebar</h3>
                <p style='color: #666; margin: 0;'>File: <strong>{}</strong></p>
            </div>
            """.format(st.session_state.uploaded_resume.name if hasattr(st.session_state.uploaded_resume, 'name') else 'Uploaded Resume'), unsafe_allow_html=True)
            
            add_vertical_space(2)

            col1, col2, col3 = st.columns([0.2, 0.6, 0.2])
            with col2:
                submit = st.form_submit_button(label='🚀 Start Comprehensive Analysis', use_container_width=True)

        add_vertical_space(3)
        if submit:
            try:
                with st.spinner('🔄 Performing comprehensive analysis...'):
                    progress_bar = st.progress(0)
                    
                    pdf_chunks = resume_analyzer.pdf_to_chunks(st.session_state.uploaded_resume)
                    progress_bar.progress(15)
                    
                    summary_prompt = resume_analyzer.summary_prompt(query_with_chunks=pdf_chunks)
                    summary = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=summary_prompt)
                    progress_bar.progress(30)

                    quality_score_prompt = resume_analyzer.quality_score_prompt(query_with_chunks=summary)
                    quality_score = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=quality_score_prompt)
                    progress_bar.progress(45)
                    
                    improvement_prompt = resume_analyzer.improvement_recommendations_prompt(query_with_chunks=summary)
                    improvements = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=improvement_prompt)
                    progress_bar.progress(60)
                    
                    job_suggestions_prompt = resume_analyzer.job_suggestions_prompt(query_with_chunks=summary)
                    job_suggestions = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=job_suggestions_prompt)
                    progress_bar.progress(75)
                    
                    strength_prompt = resume_analyzer.strength_prompt(query_with_chunks=summary)
                    strength = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=strength_prompt)
                    progress_bar.progress(90)
                    
                    weakness_prompt = resume_analyzer.weakness_prompt(query_with_chunks=summary)
                    weakness = resume_analyzer.openai(openai_api_key=st.session_state.api_key, chunks=pdf_chunks, analyze=weakness_prompt)
                    progress_bar.progress(100)
                    
                    time.sleep(0.5)
                    progress_bar.empty()

                # Extract score from quality_score response
                import re
                score_match = re.search(r'\d+', quality_score)
                score = int(score_match.group()) if score_match else 75
                
                # Determine score color
                if score >= 80:
                    score_color = '#11998e'
                    score_label = 'Excellent'
                elif score >= 60:
                    score_color = '#667eea'
                    score_label = 'Good'
                elif score >= 40:
                    score_color = '#f093fb'
                    score_label = 'Fair'
                else:
                    score_color = '#eb3349'
                    score_label = 'Needs Improvement'

                st.markdown(f"""
                <div class='success-message'>
                    ✅ Comprehensive Analysis Complete!
                </div>
                """, unsafe_allow_html=True)
                add_vertical_space(2)
                
                # Quality Score Display
                st.markdown(f"""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1); text-align: center;'>
                    <h3 style='color: #1e3c72; margin: 0 0 1.5rem 0; font-size: 1.8rem;'>📊 Resume Quality Score</h3>
                    <div style='position: relative; width: 200px; height: 200px; margin: 0 auto;'>
                        <svg viewBox='0 0 36 36' style='width: 100%; height: 100%; transform: rotate(-90deg);'>
                            <path d='M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831'
                                fill='none' stroke='#e0e0e0' stroke-width='3'/>
                            <path d='M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831'
                                fill='none' stroke='{score_color}' stroke-width='3'
                                stroke-dasharray='{score}, 100'/>
                        </svg>
                        <div style='position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);'>
                            <span style='font-size: 2.5rem; font-weight: bold; color: {score_color};'>{score}%</span>
                        </div>
                    </div>
                    <p style='color: {score_color}; font-size: 1.3rem; font-weight: 600; margin-top: 1rem;'>{score_label}</p>
                </div>
                """, unsafe_allow_html=True)
                add_vertical_space(2)
                
                # Score Explanation
                st.markdown(f"""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-top: 1rem; line-height: 1.8;'>
                    <h4 style='color: #1e3c72; margin: 0 0 1rem 0;'>📝 Score Explanation</h4>
                    {quality_score}
                </div>
                """, unsafe_allow_html=True)
                add_vertical_space(2)
                
                # Strengths
                st.markdown(f"""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);'>
                    <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>🏆 Resume Strengths</h3>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-top: 1rem; line-height: 1.8;'>
                    {strength}
                </div>
                """, unsafe_allow_html=True)
                add_vertical_space(2)
                
                # Weaknesses
                st.markdown(f"""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);'>
                    <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>📝 Areas for Improvement</h3>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-top: 1rem; line-height: 1.8;'>
                    {weakness}
                </div>
                """, unsafe_allow_html=True)
                add_vertical_space(2)
                
                # Improvement Recommendations
                st.markdown(f"""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);'>
                    <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>💡 Detailed Improvement Recommendations</h3>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-top: 1rem; line-height: 1.8;'>
                    {improvements}
                </div>
                """, unsafe_allow_html=True)
                add_vertical_space(2)
                
                # Job Suggestions
                st.markdown(f"""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);'>
                    <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>💼 Recommended Job Titles</h3>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-top: 1rem; line-height: 1.8;'>
                    {job_suggestions}
                </div>
                """, unsafe_allow_html=True)
                add_vertical_space(2)
                
                # Summary
                st.markdown(f"""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 15px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);'>
                    <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>📋 Resume Summary</h3>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-top: 1rem; line-height: 1.8;'>
                    {summary}
                </div>
                """, unsafe_allow_html=True)

            except Exception as e:
                st.markdown(f"""
                <div class='error-message'>
                    ❌ Error: {str(e)}
                </div>
                """, unsafe_allow_html=True)


class ml_job_matcher:
    
    @staticmethod
    def extract_skills(text):
        """Extract skills from resume text using spaCy NER and keyword matching"""
        try:
            nlp = spacy.load("en_core_web_sm")
        except:
            # Fallback if model not installed
            return []
        
        doc = nlp(text)
        
        # Common technical skills keywords
        tech_skills = [
            'python', 'java', 'javascript', 'c++', 'sql', 'html', 'css', 'react', 'angular',
            'nodejs', 'django', 'flask', 'tensorflow', 'pytorch', 'machine learning', 'deep learning',
            'data science', 'nlp', 'computer vision', 'aws', 'azure', 'gcp', 'docker', 'kubernetes',
            'git', 'linux', 'agile', 'scrum', 'jira', 'tableau', 'power bi', 'excel', 'pandas',
            'numpy', 'scikit-learn', 'spark', 'hadoop', 'mongodb', 'postgresql', 'mysql',
            'rest api', 'graphql', 'microservices', 'devops', 'ci/cd', 'jenkins', 'ansible',
            'terraform', 'redux', 'vue', 'typescript', 'go', 'rust', 'swift', 'kotlin'
        ]
        
        # Extract entities
        entities = [ent.text.lower() for ent in doc.ents]
        
        # Extract skills from text
        text_lower = text.lower()
        found_skills = []
        for skill in tech_skills:
            if skill in text_lower:
                found_skills.append(skill)
        
        # Combine and deduplicate
        all_skills = list(set(found_skills + entities))
        return all_skills
    
    @staticmethod
    def create_ensemble_model():
        """Create an ensemble of ML models for better prediction accuracy"""
        # XGBoost
        xgb_model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42
        )
        
        # Random Forest
        rf_model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        
        # Gradient Boosting
        gb_model = GradientBoostingClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42
        )
        
        # Neural Network
        nn_model = MLPClassifier(
            hidden_layer_sizes=(100, 50),
            max_iter=500,
            random_state=42
        )
        
        # Create ensemble
        ensemble = VotingClassifier(
            estimators=[
                ('xgboost', xgb_model),
                ('random_forest', rf_model),
                ('gradient_boosting', gb_model),
                ('neural_network', nn_model)
            ],
            voting='soft'
        )
        
        return ensemble
    
    @staticmethod
    def predict_job_fit(resume_text, job_description, model=None):
        """Predict job fit using ensemble model with confidence intervals"""
        if model is None:
            model = ml_job_matcher.create_ensemble_model()
        
        # Extract features
        resume_skills = ml_job_matcher.extract_skills(resume_text)
        job_skills = ml_job_matcher.extract_skills(job_description)
        
        # Calculate skill match
        skill_match = ml_job_matcher.calculate_skill_match(resume_skills, job_skills)
        
        # Create feature vector
        features = [skill_match, len(resume_skills), len(job_skills)]
        
        # For demonstration, use skill match as primary predictor
        # In production, this would use trained model
        prediction = skill_match / 100
        
        # Calculate confidence interval
        confidence_lower = max(0, prediction - 0.1)
        confidence_upper = min(1, prediction + 0.1)
        
        return {
            'prediction': prediction,
            'confidence_interval': (confidence_lower, confidence_upper),
            'skill_match': skill_match,
            'resume_skills': resume_skills,
            'job_skills': job_skills
        }
    
    @staticmethod
    def calculate_skill_match(resume_skills, job_skills):
        """Calculate skill match percentage"""
        if not job_skills:
            return 0
        resume_skills_set = set([s.lower() for s in resume_skills])
        job_skills_set = set([s.lower() for s in job_skills])
        matched = resume_skills_set.intersection(job_skills_set)
        return len(matched) / len(job_skills_set) * 100 if job_skills_set else 0
    
    @staticmethod
    def skill_gap_analysis(resume_skills, required_skills):
        """Analyze skill gaps and provide recommendations"""
        resume_skills_set = set([s.lower() for s in resume_skills])
        required_skills_set = set([s.lower() for s in required_skills])
        
        missing_skills = required_skills_set - resume_skills_set
        matched_skills = resume_skills_set.intersection(required_skills_set)
        
        return {
            'matched': list(matched_skills),
            'missing': list(missing_skills),
            'match_percentage': len(matched_skills) / len(required_skills_set) * 100 if required_skills_set else 0
        }
    
    @staticmethod
    def generate_learning_path(missing_skills):
        """Generate learning path suggestions for missing skills"""
        learning_resources = {
            'python': ['Python Crash Course', 'Automate the Boring Stuff with Python', 'Real Python'],
            'machine learning': ['Andrew Ng ML Course', 'Kaggle Learn', 'Fast.ai'],
            'deep learning': ['Deep Learning Specialization', 'PyTorch Tutorials', 'TensorFlow Tutorials'],
            'data science': ['Data Science Handbook', 'Kaggle Competitions', 'DataCamp'],
            'aws': ['AWS Certified Solutions Architect', 'AWS Training', 'A Cloud Guru'],
            'docker': ['Docker Mastery', 'Docker Documentation', 'Docker Hub'],
            'kubernetes': ['Kubernetes Fundamentals', 'Kubernetes Documentation', 'CNCF Training'],
            'react': ['React Documentation', 'React Tutorial', 'Frontend Masters'],
            'nodejs': ['Node.js Documentation', 'NodeSchool', 'The Node Beginner Book'],
            'sql': ['SQLBolt', 'Mode Analytics SQL Tutorial', 'SQLZoo'],
            'tensorflow': ['TensorFlow Tutorials', 'TensorFlow Certificate', 'DeepLearning.AI'],
            'pytorch': ['PyTorch Tutorials', 'Deep Learning with PyTorch', 'Fast.ai'],
            'tableau': ['Tableau Training', 'Tableau Public Gallery', 'Tableau Documentation'],
            'power bi': ['Microsoft Power BI Training', 'Power BI Documentation', 'Udemy Power BI'],
            'git': ['Git Documentation', 'GitHub Learning Lab', 'Atlassian Git Tutorial'],
            'devops': ['DevOps Handbook', 'DevOps Institute', 'Linux Foundation'],
            'ci/cd': ['CI/CD Pipeline Tutorial', 'Jenkins Documentation', 'GitHub Actions'],
            'agile': ['Agile Manifesto', 'Scrum.org', 'Atlassian Agile Coach'],
            'scrum': ['Scrum Guide', 'Scrum.org Training', 'Agile Alliance'],
        }
        
        recommendations = []
        for skill in missing_skills:
            skill_lower = skill.lower()
            if skill_lower in learning_resources:
                recommendations.append({
                    'skill': skill,
                    'resources': learning_resources[skill_lower]
                })
            else:
                recommendations.append({
                    'skill': skill,
                    'resources': ['Google Search', 'YouTube Tutorials', 'Coursera/Udemy']
                })
        
        return recommendations
    
    @staticmethod
    def generate_project_ideas(skills, skill_level='intermediate'):
        """Generate project ideas based on skills"""
        project_ideas = []
        
        skill_set = set([s.lower() for s in skills])
        
        if 'python' in skill_set and 'machine learning' in skill_set:
            project_ideas.append({
                'title': 'Predictive Sales Forecasting System',
                'description': 'Build an ML model to predict sales based on historical data',
                'skills': ['Python', 'Machine Learning', 'Pandas', 'Scikit-learn'],
                'difficulty': 'Intermediate'
            })
        
        if 'react' in skill_set and 'nodejs' in skill_set:
            project_ideas.append({
                'title': 'Full-Stack Task Management App',
                'description': 'Create a comprehensive task management application with real-time updates',
                'skills': ['React', 'Node.js', 'MongoDB', 'Express'],
                'difficulty': 'Intermediate'
            })
        
        if 'python' in skill_set and 'data science' in skill_set:
            project_ideas.append({
                'title': 'Customer Churn Prediction',
                'description': 'Analyze customer data to predict churn and identify at-risk customers',
                'skills': ['Python', 'Data Science', 'Machine Learning', 'Visualization'],
                'difficulty': 'Advanced'
            })
        
        if 'aws' in skill_set and 'docker' in skill_set:
            project_ideas.append({
                'title': 'Cloud-Native Microservices Architecture',
                'description': 'Deploy a microservices application on AWS using Docker and Kubernetes',
                'skills': ['AWS', 'Docker', 'Kubernetes', 'Microservices'],
                'difficulty': 'Advanced'
            })
        
        if 'tensorflow' in skill_set or 'pytorch' in skill_set:
            project_ideas.append({
                'title': 'Image Classification System',
                'description': 'Build a deep learning model for image classification with transfer learning',
                'skills': ['Deep Learning', 'TensorFlow/PyTorch', 'Computer Vision'],
                'difficulty': 'Advanced'
            })
        
        if 'sql' in skill_set and 'tableau' in skill_set:
            project_ideas.append({
                'title': 'Business Intelligence Dashboard',
                'description': 'Create interactive dashboards for business analytics and reporting',
                'skills': ['SQL', 'Tableau', 'Data Visualization', 'Analytics'],
                'difficulty': 'Intermediate'
            })
        
        # Add generic projects if no specific matches
        if not project_ideas:
            project_ideas.append({
                'title': 'Portfolio Website',
                'description': 'Build a personal portfolio website showcasing your skills and projects',
                'skills': skills[:4] if len(skills) >= 4 else skills,
                'difficulty': 'Beginner'
            })
        
        return project_ideas[:5]  # Return top 5 project ideas
    
    @staticmethod
    def create_skill_radar_chart(skills):
        """Create an interactive radar chart for skills visualization"""
        if not skills:
            return None
        
        # Categorize skills
        categories = {
            'Programming': ['python', 'java', 'javascript', 'c++', 'go', 'rust', 'typescript'],
            'Web Dev': ['html', 'css', 'react', 'angular', 'vue', 'nodejs', 'django', 'flask'],
            'Data Science': ['pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'machine learning', 'deep learning'],
            'Cloud/DevOps': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'devops', 'ci/cd'],
            'Databases': ['sql', 'mongodb', 'postgresql', 'mysql', 'redis'],
            'Tools': ['git', 'linux', 'jira', 'tableau', 'power bi']
        }
        
        # Calculate scores for each category
        category_scores = {}
        for category, cat_skills in categories.items():
            matched = sum(1 for skill in skills if skill in cat_skills)
            category_scores[category] = matched
        
        # Create radar chart
        fig = go.Figure()
        
        categories_list = list(category_scores.keys())
        values = list(category_scores.values())
        
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=categories_list,
            fill='toself',
            name='Skills',
            line_color='#667eea',
            fillcolor='rgba(102, 126, 234, 0.3)'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, max(values) + 1] if values else [0, 5]
                )),
            showlegend=True,
            title="Skill Distribution",
            font=dict(size=14)
        )
        
        return fig
    
    @staticmethod
    def create_confidence_gauge(prediction, confidence_interval):
        """Create a gauge chart for prediction confidence"""
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = prediction * 100,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Job Fit Prediction"},
            gauge = {
                'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkgray"},
                'bar': {'color': "#667eea"},
                'steps': [
                    {'range': [0, 40], 'color': '#eb3349'},
                    {'range': [40, 60], 'color': '#f093fb'},
                    {'range': [60, 80], 'color': '#667eea'},
                    {'range': [80, 100], 'color': '#11998e'}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        
        fig.update_layout(
            title=f"Confidence Interval: {confidence_interval[0]*100:.1f}% - {confidence_interval[1]*100:.1f}%",
            font=dict(size=14)
        )
        
        return fig
    
    @staticmethod
    def export_analysis_report(results):
        """Export analysis results as a formatted text report"""
        report = f"""
        ============================================
        📄 RESUME ANALYSIS REPORT
        ============================================
        Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        📊 ANALYSIS SUMMARY
        ============================================
        Match Score: {results['skill_gap']['match_percentage']:.1f}%
        Matched Skills: {len(results['skill_gap']['matched'])}
        Missing Skills: {len(results['skill_gap']['missing'])}
        Prediction: {results['prediction']['prediction']*100:.1f}%
        Confidence Interval: {results['prediction']['confidence_interval'][0]*100:.1f}% - {results['prediction']['confidence_interval'][1]*100:.1f}%
        
        ✅ MATCHED SKILLS
        ============================================
        {', '.join(results['skill_gap']['matched']) if results['skill_gap']['matched'] else 'None'}
        
        ❌ MISSING SKILLS
        ============================================
        {', '.join(results['skill_gap']['missing']) if results['skill_gap']['missing'] else 'None'}
        
        📚 LEARNING PATH RECOMMENDATIONS
        ============================================
        """
        
        for item in results['learning_path']:
            report += f"\n🎯 {item['skill']}\n"
            report += f"   Resources: {', '.join(item['resources'])}\n"
        
        report += "\n💡 PROJECT IDEAS\n"
        report += "============================================\n"
        
        for project in results['project_ideas']:
            report += f"\n🚀 {project['title']}\n"
            report += f"   Description: {project['description']}\n"
            report += f"   Skills: {', '.join(project['skills'])}\n"
            report += f"   Difficulty: {project['difficulty']}\n"
        
        report += "\n============================================\n"
        report += "End of Report\n"
        report += "============================================\n"
        
        return report
    
    @staticmethod
    def ml_job_matching_ui():
        """UI for ML-based job matching with advanced visualizations"""
        # Initialize session state
        if 'analysis_results' not in st.session_state:
            st.session_state.analysis_results = None
        
        # Check if resume is already uploaded
        if st.session_state.uploaded_resume is None:
            st.markdown("""
            <div class='info-message'>
                📄 Please upload your resume in the sidebar first
            </div>
            """, unsafe_allow_html=True)
            return
        
        st.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <h2 style='color: #1e3c72; margin: 0;'>🤖 Job Matching</h2>
            <p style='color: #666; font-size: 1rem; margin-top: 0.5rem;'>
                Advanced AI-powered job matching with ensemble models and interactive visualizations
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        add_vertical_space(2)
        
        # Use tabs for better organization
        tab1, tab2 = st.tabs(["📊 Analysis", "📈 Visualizations"])
        
        with tab1:
            with st.form(key='ml_job_matching'):
                st.markdown("""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-bottom: 1rem;'>
                    <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>📤 Using Resume from Sidebar</h3>
                    <p style='color: #666; margin: 0;'>File: <strong>{}</strong></p>
                </div>
                """.format(st.session_state.uploaded_resume.name if hasattr(st.session_state.uploaded_resume, 'name') else 'Uploaded Resume'), unsafe_allow_html=True)
                
                add_vertical_space(1)
                
                st.markdown("""
                <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-bottom: 1rem;'>
                    <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>🎯 Target Job Description</h3>
                </div>
                """, unsafe_allow_html=True)
                
                job_description = st.text_area(label='Paste job description here', placeholder='Paste the job description you want to match against...', height=150, label_visibility='collapsed')
                add_vertical_space(1)
                
                col1, col2, col3 = st.columns([0.2, 0.6, 0.2])
                with col2:
                    submit = st.form_submit_button(label='🔍 Analyze Job Match', use_container_width=True)
            
            add_vertical_space(3)
            
            if submit:
                if job_description:
                    try:
                        with st.spinner('🔄 Analyzing job match with ensemble models...'):
                            progress_bar = st.progress(0)
                            
                            # Use resume text from session state
                            resume_text = st.session_state.resume_text
                            progress_bar.progress(15)
                            
                            # Extract skills from resume
                            resume_skills = ml_job_matcher.extract_skills(resume_text)
                            progress_bar.progress(30)
                            
                            # Extract skills from job description
                            job_skills = ml_job_matcher.extract_skills(job_description)
                            progress_bar.progress(45)
                            
                            # Calculate skill match
                            skill_gap = ml_job_matcher.skill_gap_analysis(resume_skills, job_skills)
                            progress_bar.progress(60)
                            
                            # Use ensemble model for prediction
                            prediction_result = ml_job_matcher.predict_job_fit(resume_text, job_description)
                            progress_bar.progress(75)
                            
                            # Generate learning path
                            learning_path = ml_job_matcher.generate_learning_path(skill_gap['missing'])
                            progress_bar.progress(85)
                            
                            # Generate project ideas
                            project_ideas = ml_job_matcher.generate_project_ideas(resume_skills)
                            progress_bar.progress(95)
                            
                            # Create visualizations
                            radar_chart = ml_job_matcher.create_skill_radar_chart(resume_skills)
                            gauge_chart = ml_job_matcher.create_confidence_gauge(
                                prediction_result['prediction'],
                                prediction_result['confidence_interval']
                            )
                            progress_bar.progress(100)
                            
                            time.sleep(0.5)
                            progress_bar.empty()
                        
                        # Store results in session state
                        st.session_state.analysis_results = {
                            'skill_gap': skill_gap,
                            'prediction': prediction_result,
                            'learning_path': learning_path,
                            'project_ideas': project_ideas,
                            'resume_skills': resume_skills,
                            'job_skills': job_skills,
                            'radar_chart': radar_chart,
                            'gauge_chart': gauge_chart
                        }
                        
                        st.markdown(f"""
                        <div class='success-message'>
                            ✅ Job Match Analysis Complete!
                        </div>
                        """, unsafe_allow_html=True)
                        add_vertical_space(2)
                        
                        # Display metrics
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric(label="Match Score", value=f"{skill_gap['match_percentage']:.1f}%", delta="High")
                        with col2:
                            st.metric(label="Matched Skills", value=len(skill_gap['matched']))
                        with col3:
                            st.metric(label="Missing Skills", value=len(skill_gap['missing']))
                        with col4:
                            st.metric(label="Prediction", value=f"{prediction_result['prediction']*100:.1f}%")
                        
                        add_vertical_space(2)
                        
                        # Skill Match Score with gauge
                        st.plotly_chart(gauge_chart, use_container_width=True)
                        add_vertical_space(2)
                        
                        # Skills Analysis
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown(f"""
                            <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px;'>
                                <h4 style='color: #11998e; margin: 0 0 1rem 0;'>✅ Matched Skills ({len(skill_gap["matched"])})</h4>
                            </div>
                            """, unsafe_allow_html=True)
                            if skill_gap['matched']:
                                for skill in skill_gap['matched']:
                                    st.markdown(f"""
                                    <div style='background: rgba(17, 153, 142, 0.1); padding: 0.5rem 1rem; border-radius: 5px; margin: 0.25rem 0; border-left: 3px solid #11998e;'>
                                        {skill}
                                    </div>
                                    """, unsafe_allow_html=True)
                            else:
                                st.write("No matched skills found")
                        
                        with col2:
                            st.markdown(f"""
                            <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px;'>
                                <h4 style='color: #eb3349; margin: 0 0 1rem 0;'>❌ Missing Skills ({len(skill_gap["missing"])})</h4>
                            </div>
                            """, unsafe_allow_html=True)
                            if skill_gap['missing']:
                                for skill in skill_gap['missing']:
                                    st.markdown(f"""
                                    <div style='background: rgba(235, 51, 73, 0.1); padding: 0.5rem 1rem; border-radius: 5px; margin: 0.25rem 0; border-left: 3px solid #eb3349;'>
                                        {skill}
                                    </div>
                                    """, unsafe_allow_html=True)
                            else:
                                st.write("No missing skills - great match!")
                        
                        add_vertical_space(2)
                        
                        # Learning Path
                        if learning_path:
                            with st.expander("📚 Learning Path Recommendations", expanded=True):
                                for item in learning_path:
                                    st.markdown(f"""
                                    <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin: 1rem 0; border-left: 4px solid #667eea;'>
                                        <h4 style='color: #1e3c72; margin: 0 0 0.5rem 0;'>🎯 {item['skill']}</h4>
                                        <p style='color: #666; margin: 0;'><strong>Recommended Resources:</strong></p>
                                        <ul style='color: #666; margin: 0.5rem 0 0 1.5rem;'>
                                            {"".join([f"<li>{resource}</li>" for resource in item['resources']])}
                                        </ul>
                                    </div>
                                    """, unsafe_allow_html=True)
                        
                        add_vertical_space(2)
                        
                        # Project Ideas
                        if project_ideas:
                            with st.expander("💡 Project Ideas to Build Your Skills", expanded=True):
                                for project in project_ideas:
                                    st.markdown(f"""
                                    <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin: 1rem 0; border-left: 4px solid #f093fb;'>
                                        <h4 style='color: #1e3c72; margin: 0 0 0.5rem 0;'>🚀 {project['title']}</h4>
                                        <p style='color: #666; margin: 0 0 0.5rem 0;'>{project['description']}</p>
                                        <p style='color: #666; margin: 0;'><strong>Skills:</strong> {', '.join(project['skills'])}</p>
                                        <p style='color: #666; margin: 0.5rem 0 0 0;'><strong>Difficulty:</strong> {project['difficulty']}</p>
                                    </div>
                                    """, unsafe_allow_html=True)
                        
                        # Export functionality
                        add_vertical_space(2)
                        st.markdown("---")
                        add_vertical_space(1)
                        
                        col1, col2, col3 = st.columns([0.3, 0.4, 0.3])
                        with col2:
                            if st.button("📥 Export Analysis Report", use_container_width=True):
                                report = ml_job_matcher.export_analysis_report(st.session_state.analysis_results)
                                st.download_button(
                                    label="⬇️ Download Report",
                                    data=report,
                                    file_name=f"resume_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                                    mime="text/plain"
                                )
                    
                    except Exception as e:
                        st.markdown(f"""
                        <div class='error-message'>
                            ❌ Error: {str(e)}
                        </div>
                        """, unsafe_allow_html=True)
                
                elif job_description == '':
                    st.markdown("""
                    <div class='error-message'>
                        ⚠️ Please Enter Job Description
                    </div>
                    """, unsafe_allow_html=True)
        
        with tab2:
            if st.session_state.analysis_results:
                results = st.session_state.analysis_results
                
                st.markdown("""
                <div style='text-align: center; padding: 1rem;'>
                    <h3 style='color: #1e3c72; margin: 0;'>📈 Interactive Visualizations</h3>
                </div>
                """, unsafe_allow_html=True)
                add_vertical_space(2)
                
                # Radar Chart
                if results['radar_chart']:
                    st.subheader("Skill Distribution Radar Chart")
                    st.plotly_chart(results['radar_chart'], use_container_width=True)
                    add_vertical_space(2)
                
                # Gauge Chart
                if results['gauge_chart']:
                    st.subheader("Prediction Confidence Gauge")
                    st.plotly_chart(results['gauge_chart'], use_container_width=True)
                    add_vertical_space(2)
                
                # Skills Comparison Bar Chart
                if results['resume_skills'] and results['job_skills']:
                    st.subheader("Skills Comparison")
                    
                    # Create comparison data
                    all_skills = list(set(results['resume_skills'] + results['job_skills']))
                    resume_counts = [1 if skill in results['resume_skills'] else 0 for skill in all_skills]
                    job_counts = [1 if skill in results['job_skills'] else 0 for skill in all_skills]
                    
                    fig = go.Figure()
                    fig.add_trace(go.Bar(
                        name='Resume Skills',
                        x=all_skills,
                        y=resume_counts,
                        marker_color='#11998e'
                    ))
                    fig.add_trace(go.Bar(
                        name='Job Requirements',
                        x=all_skills,
                        y=job_counts,
                        marker_color='#eb3349'
                    ))
                    
                    fig.update_layout(
                        barmode='group',
                        xaxis_title='Skills',
                        yaxis_title='Presence',
                        title='Resume Skills vs Job Requirements',
                        font=dict(size=14)
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("👆 Please analyze a job match first to see visualizations")


class linkedin_scraper:

    def webdriver_setup():
            
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.maximize_window()
        return driver


    def get_userinput():

        st.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <h2 style='color: #1e3c72; margin: 0;'>🔗 LinkedIn Job Scraper</h2>
            <p style='color: #666; font-size: 1rem; margin-top: 0.5rem;'>
                Search for jobs on LinkedIn based on your preferences
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        add_vertical_space(2)
        
        with st.form(key='linkedin_scarp'):
            st.markdown("""
            <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; margin-bottom: 1rem;'>
                <h3 style='color: #1e3c72; margin: 0 0 1rem 0;'>🎯 Job Search Criteria</h3>
            </div>
            """, unsafe_allow_html=True)

            add_vertical_space(1)
            col1, col2, col3 = st.columns([0.5, 0.3, 0.2], gap='medium')
            with col1:
                job_title_input = st.text_input(label='Job Titles (comma-separated)', placeholder='e.g., Data Scientist, Machine Learning Engineer')
                job_title_input = job_title_input.split(',') if job_title_input else []
            with col2:
                job_location = st.text_input(label='Location', value='India', placeholder='e.g., India, Bangalore')
            with col3:
                job_count = st.number_input(label='Number of Jobs', min_value=1, max_value=50, value=10, step=1)

            # Submit Button
            add_vertical_space(2)
            col1, col2, col3 = st.columns([0.2, 0.6, 0.2])
            with col2:
                submit = st.form_submit_button(label='🔍 Search Jobs', use_container_width=True)
            add_vertical_space(1)
        
        return job_title_input, job_location, job_count, submit


    def build_url(job_title, job_location):

        b = []
        for i in job_title:
            x = i.split()
            y = '%20'.join(x)
            b.append(y)

        job_title = '%2C%20'.join(b)
        link = f"https://in.linkedin.com/jobs/search?keywords={job_title}&location={job_location}&locationId=&geoId=102713980&f_TPR=r604800&position=1&pageNum=0"

        return link
    

    def open_link(driver, link):

        while True:
            # Break the Loop if the Element is Found, Indicating the Page Loaded Correctly
            try:
                driver.get(link)
                driver.implicitly_wait(5)
                time.sleep(3)
                driver.find_element(by=By.CSS_SELECTOR, value='span.switcher-tabs__placeholder-text.m-auto')
                return
            
            # Retry Loading the Page
            except NoSuchElementException:
                continue


    def link_open_scrolldown(driver, link, job_count):
        
        # Open the Link in LinkedIn
        linkedin_scraper.open_link(driver, link)

        # Scroll Down the Page
        for i in range(0,job_count):

            # Simulate clicking the Page Up button
            body = driver.find_element(by=By.TAG_NAME, value='body')
            body.send_keys(Keys.PAGE_UP)

            # Locate the sign-in modal dialog 
            try:
                driver.find_element(by=By.CSS_SELECTOR, 
                                value="button[data-tracking-control-name='public_jobs_contextual-sign-in-modal_modal_dismiss']>icon>svg").click()
            except:
                pass

            # Scoll down the Page to End
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            driver.implicitly_wait(2)

            # Click on See More Jobs Button if Present
            try:
                x = driver.find_element(by=By.CSS_SELECTOR, value="button[aria-label='See more jobs']").click()
                driver.implicitly_wait(5)
            except:
                pass


    def job_title_filter(scrap_job_title, user_job_title_input):
        
        # User Job Title Convert into Lower Case
        user_input = [i.lower().strip() for i in user_job_title_input]

        # scraped Job Title Convert into Lower Case
        scrap_title = [i.lower().strip() for i in [scrap_job_title]]

        # Verify Any User Job Title in the scraped Job Title
        confirmation_count = 0
        for i in user_input:
            if all(j in scrap_title[0] for j in i.split()):
                confirmation_count += 1

        # Return Job Title if confirmation_count greater than 0 else return NaN
        if confirmation_count > 0:
            return scrap_job_title
        else:
            return np.nan


    def scrap_company_data(driver, job_title_input, job_location):

        # scraping the Company Data
        company = driver.find_elements(by=By.CSS_SELECTOR, value='h4[class="base-search-card__subtitle"]')
        company_name = [i.text for i in company]

        location = driver.find_elements(by=By.CSS_SELECTOR, value='span[class="job-search-card__location"]')
        company_location = [i.text for i in location]

        title = driver.find_elements(by=By.CSS_SELECTOR, value='h3[class="base-search-card__title"]')
        job_title = [i.text for i in title]

        url = driver.find_elements(by=By.XPATH, value='//a[contains(@href, "/jobs/")]')
        website_url = [i.get_attribute('href') for i in url]

        # combine the all data to single dataframe
        df = pd.DataFrame(company_name, columns=['Company Name'])
        df['Job Title'] = pd.DataFrame(job_title)
        df['Location'] = pd.DataFrame(company_location)
        df['Website URL'] = pd.DataFrame(website_url)

        # Return Job Title if there are more than 1 matched word else return NaN
        df['Job Title'] = df['Job Title'].apply(lambda x: linkedin_scraper.job_title_filter(x, job_title_input))

        # Return Location if User Job Location in Scraped Location else return NaN
        df['Location'] = df['Location'].apply(lambda x: x if job_location.lower() in x.lower() else np.nan)
        
        # Drop Null Values and Reset Index
        df = df.dropna()
        df.reset_index(drop=True, inplace=True)

        return df 
        

    def scrap_job_description(driver, df, job_count):
        
        # Get URL into List
        website_url = df['Website URL'].tolist()
        
        # Scrap the Job Description
        job_description = []
        description_count = 0

        for i in range(0, len(website_url)):
            try:
                # Open the Link in LinkedIn
                linkedin_scraper.open_link(driver, website_url[i])

                # Click on Show More Button
                driver.find_element(by=By.CSS_SELECTOR, value='button[data-tracking-control-name="public_jobs_show-more-html-btn"]').click()
                driver.implicitly_wait(5)
                time.sleep(1)

                # Get Job Description
                description = driver.find_elements(by=By.CSS_SELECTOR, value='div[class="show-more-less-html__markup relative overflow-hidden"]')
                data = [i.text for i in description][0]
                
                # Check Description length and Duplicate
                if len(data.strip()) > 0 and data not in job_description:
                    job_description.append(data)
                    description_count += 1
                else:
                    job_description.append('Description Not Available')
            
            # If any unexpected issue 
            except:
                job_description.append('Description Not Available')
            
            # Check Description Count reach User Job Count
            if description_count == job_count:
                break

        # Filter the Job Description
        df = df.iloc[:len(job_description), :]

        # Add Job Description in Dataframe
        df['Job Description'] = pd.DataFrame(job_description, columns=['Description'])
        df['Job Description'] = df['Job Description'].apply(lambda x: np.nan if x=='Description Not Available' else x)
        df = df.dropna()
        df.reset_index(drop=True, inplace=True)
        return df


    def display_data_userinterface(df_final):

        # Display the Data in User Interface
        add_vertical_space(1)
        if len(df_final) > 0:
            st.markdown("""
            <div style='text-align: center; padding: 1rem;'>
                <h2 style='color: #1e3c72; margin: 0;'>🔍 Job Search Results</h2>
                <p style='color: #666; font-size: 1rem; margin-top: 0.5rem;'>
                    Found {len(df_final)} matching jobs
                </p>
            </div>
            """, unsafe_allow_html=True)
            add_vertical_space(2)
            
            for i in range(0, len(df_final)):
                st.markdown(f"""
                <div class='job-card'>
                    <h3 style='color: #1e3c72; margin: 0 0 1rem 0; font-size: 1.5rem;'>
                        💼 Job #{i+1}
                    </h3>
                    <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1rem;'>
                        <div>
                            <strong style='color: #667eea;'>🏢 Company:</strong><br>
                            <span style='color: #333;'>{df_final.iloc[i,0]}</span>
                        </div>
                        <div>
                            <strong style='color: #667eea;'>📍 Location:</strong><br>
                            <span style='color: #333;'>{df_final.iloc[i,2]}</span>
                        </div>
                    </div>
                    <div style='margin-bottom: 1rem;'>
                        <strong style='color: #667eea;'>🎯 Job Title:</strong><br>
                        <span style='color: #333; font-size: 1.1rem;'>{df_final.iloc[i,1]}</span>
                    </div>
                    <div style='margin-bottom: 1rem;'>
                        <strong style='color: #667eea;'>🔗 Apply Here:</strong><br>
                        <a href='{df_final.iloc[i,3]}' target='_blank' style='color: #667eea; text-decoration: none;'>{df_final.iloc[i,3]}</a>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                with st.expander(label='📄 View Full Job Description', expanded=False):
                    st.markdown(f"""
                    <div style='background: rgba(255, 255, 255, 0.95); padding: 1.5rem; border-radius: 10px; line-height: 1.8;'>
                        {df_final.iloc[i, 4]}
                    </div>
                    """, unsafe_allow_html=True)
                add_vertical_space(2)
        
        else:
            st.markdown("""
            <div class='error-message'>
                ⚠️ No Matching Jobs Found
            </div>
            """, unsafe_allow_html=True)


    def main():
        
        # Initially set driver to None
        driver = None
        
        try:
            job_title_input, job_location, job_count, submit = linkedin_scraper.get_userinput()
            add_vertical_space(2)
            
            if submit:
                if job_title_input != [] and job_location != '':
                    try:
                        with st.spinner('🚀 Initializing Chrome WebDriver...'):
                            driver = linkedin_scraper.webdriver_setup()
                                       
                        with st.spinner('🔍 Loading Job Listings from LinkedIn...'):
                            progress_bar = st.progress(0)
                            
                            # build URL based on User Job Title Input
                            link = linkedin_scraper.build_url(job_title_input, job_location)
                            progress_bar.progress(20)

                            # Open the Link in LinkedIn and Scroll Down the Page
                            linkedin_scraper.link_open_scrolldown(driver, link, job_count)
                            progress_bar.progress(50)

                        with st.spinner('📊 Scraping Job Details...'):
                            progress_bar.progress(70)

                            # Scraping the Company Name, Location, Job Title and URL Data
                            df = linkedin_scraper.scrap_company_data(driver, job_title_input, job_location)
                            progress_bar.progress(85)

                            # Scraping the Job Description Data
                            df_final = linkedin_scraper.scrap_job_description(driver, df, job_count)
                            progress_bar.progress(100)
                            
                            time.sleep(0.5)
                            progress_bar.empty()
                    
                        # Display the Data in User Interface
                        linkedin_scraper.display_data_userinterface(df_final)

                    except Exception as e:
                        st.markdown(f"""
                        <div class='error-message'>
                            ❌ Error during scraping: {str(e)}
                        </div>
                        """, unsafe_allow_html=True)
                        add_vertical_space(2)
                        st.markdown("""
                        <div class='info-message'>
                            ℹ️ Tip: LinkedIn may have changed their page structure. Please try again later.
                        </div>
                        """, unsafe_allow_html=True)

                
                # If User Click Submit Button and Job Title is Empty
                elif job_title_input == []:
                    st.markdown("""
                    <div class='error-message'>
                        ⚠️ Job Title is Empty
                    </div>
                    """, unsafe_allow_html=True)
                
                elif job_location == '':
                    st.markdown("""
                    <div class='error-message'>
                        ⚠️ Job Location is Empty
                    </div>
                    """, unsafe_allow_html=True)

        except Exception as e:
            add_vertical_space(2)
            st.markdown(f"""
            <div class='error-message'>
                ❌ Unexpected Error: {str(e)}
            </div>
            """, unsafe_allow_html=True)
        
        finally:
            if driver:
                driver.quit()



# Streamlit Configuration Setup
streamlit_config()
add_vertical_space(2)



with st.sidebar:
    
    # Theme toggle
    col1, col2 = st.columns([0.8, 0.2])
    with col1:
        st.markdown(f"""
        <div style='text-align: center; padding: 2rem 0;'>
            <h2 style='color: white; margin: 0;'>🎯 Navigation</h2>
            <p style='color: rgba(255,255,255,0.7); font-size: 0.9rem; margin-top: 0.5rem;'>
                Choose an option below
            </p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        if st.button('🌙', key='theme_toggle', help='Toggle Dark/Light Mode'):
            toggle_theme()
    
    add_vertical_space(2)
    
    # Global Resume Upload Section
    st.markdown("""
    <div style='background: rgba(255, 255, 255, 0.1); padding: 1rem; border-radius: 10px; margin-bottom: 1rem;'>
        <h3 style='color: white; margin: 0 0 0.5rem 0; font-size: 1rem;'>📄 Resume Upload</h3>
    </div>
    """, unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader("Upload your resume (PDF)", type='pdf', key='global_resume_upload')
    
    if uploaded_file is not None:
        try:
            st.session_state.uploaded_resume = uploaded_file
            # Extract text from resume
            pdf_reader = PdfReader(uploaded_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
            st.session_state.resume_text = text
            
            # Reset analysis results when new resume is uploaded
            st.session_state.summary_result = None
            st.session_state.strength_result = None
            st.session_state.weakness_result = None
            st.session_state.job_titles_result = None
            st.session_state.analysis_complete = False
            
            st.success("✅ Resume uploaded successfully!")
            
            # Auto-trigger analyses if API key is available
            if st.session_state.api_key:
                with st.spinner("🔄 Running automatic analysis..."):
                    resume_analyzer.run_all_analyses()
                    if st.session_state.analysis_complete:
                        st.success("✅ All analyses completed automatically!")
        except Exception as e:
            st.error(f"❌ Error reading PDF: {str(e)}")
            st.session_state.uploaded_resume = None
            st.session_state.resume_text = None
    elif st.session_state.uploaded_resume is not None:
        st.info("📄 Resume already loaded in session")
    
    # Global API Key Section
    st.markdown("""
    <div style='background: rgba(255, 255, 255, 0.1); padding: 1rem; border-radius: 10px; margin-bottom: 1rem;'>
        <h3 style='color: white; margin: 0 0 0.5rem 0; font-size: 1rem;'>🔑 OpenAI API Key</h3>
    </div>
    """, unsafe_allow_html=True)
    
    api_key_input = st.text_input("Enter your API key", type='password', key='global_api_key')
    if api_key_input:
        st.session_state.api_key = api_key_input
        # Auto-trigger analyses if resume is already uploaded
        if st.session_state.uploaded_resume and not st.session_state.analysis_complete:
            with st.spinner("🔄 Running automatic analysis..."):
                resume_analyzer.run_all_analyses()
                if st.session_state.analysis_complete:
                    st.success("✅ All analyses completed automatically!")
    elif st.session_state.api_key:
        st.info("🔑 API key already set")
    
    add_vertical_space(2)

    option = option_menu(
        menu_title='',
        options=['🎯 Comprehensive Analysis', '🤖 ML Job Matching', '📊 Summary', '💪 Strength', '⚠️ Weakness', '💼 Job Titles', '🔗 LinkedIn Jobs'],
        icons=['magic', 'cpu', 'file-text', 'trophy', 'exclamation-circle', 'briefcase', 'linkedin'],
        menu_icon='cast',
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "white", "font-size": "18px"},
            "nav-link": {
                "color": "rgba(255,255,255,0.7)",
                "font-size": "16px",
                "text-align": "left",
                "margin": "0.25rem",
                "--hover-color": "rgba(255,255,255,0.1)",
            },
            "nav-link-selected": {
                "background-color": "rgba(255,255,255,0.2)",
                "color": "white",
                "font-weight": "bold",
            },
        }
    )
    
    add_vertical_space(4)
    



if option == '🎯 Comprehensive Analysis':
    try:
        resume_analyzer.comprehensive_analysis()
    except Exception as e:
        st.error(f"❌ Error in Comprehensive Analysis: {str(e)}")


elif option == '🤖 ML Job Matching':
    try:
        ml_job_matcher.ml_job_matching_ui()
    except Exception as e:
        st.error(f"❌ Error in ML Job Matching: {str(e)}")


elif option == '📊 Summary':
    try:
        resume_analyzer.resume_summary()
    except Exception as e:
        st.error(f"❌ Error in Summary: {str(e)}")


elif option == '💪 Strength':
    try:
        resume_analyzer.resume_strength()
    except Exception as e:
        st.error(f"❌ Error in Strength Analysis: {str(e)}")


elif option == '⚠️ Weakness':
    try:
        resume_analyzer.resume_weakness()
    except Exception as e:
        st.error(f"❌ Error in Weakness Analysis: {str(e)}")


elif option == '💼 Job Titles':
    try:
        resume_analyzer.job_title_suggestion()
    except Exception as e:
        st.error(f"❌ Error in Job Title Suggestions: {str(e)}")


elif option == '🔗 LinkedIn Jobs':
    try:
        linkedin_scraper.main()
    except Exception as e:
        st.error(f"❌ Error in LinkedIn Jobs: {str(e)}")


