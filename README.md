# AI Resume Intelligence System

An AI-powered resume screening platform that extracts candidate information, compares resumes against job descriptions using semantic embeddings, identifies skill gaps, and generates recruiter-friendly evaluation reports.

## Features

- Resume PDF parsing
- OCR-based extraction
- AI skill extraction
- Semantic resume-job matching
- Candidate ranking
- Skill gap analysis
- AI recruiter explanation
- PDF candidate reports
- Interactive dashboard

## Technologies

Frontend:
- Streamlit

Backend:
- FastAPI

Database:
- PostgreSQL

AI:
- Sentence Transformers
- Groq LLM API
- ChromaDB Vector Search

Vector Database:
- ChromaDB

Document Processing
- pdfplumber
- pdf2image
- OCR

Reporting
- ReportLab PDF Generator

## System Architecture

                         USER / RECRUITER
                                |
                                |
                                v
                    +------------------------+
                    |  Streamlit Frontend    |
                    |  (Recruiter Dashboard) |
                    +------------------------+
                                |
                                |
              -----------------------------------------
              |                                       |
              v                                       v

     Resume Upload Module                  Job Description Module
     --------------------                  -----------------------
     - Upload PDF Resume                   - Enter Job Description
     - Candidate Information               - Define Required Skills
       Extraction Request                   


                                |
                                v

                    +------------------------+
                    |     FastAPI Backend    |
                    |     REST API Layer     |
                    +------------------------+

                                |
        ------------------------------------------------
        |                       |                      |
        v                       v                      v


+----------------+    +-------------------+    +----------------+
| Resume Parser  |    | Skill Analyzer    |    | AI Explanation |
| Service        |    | Service           |    | Service        |
+----------------+    +-------------------+    +----------------+

        |                       |                      |
        |                       |                      |
        v                       v                      v

+----------------+    +-------------------+    +----------------+
| PDF Extraction |    | Skill Extraction  |    | LLM-based      |
| OCR Processing |    | Skill Comparison  |    | Candidate      |
| Text Cleaning  |    | Gap Identification|    | Assessment     |
+----------------+    +-------------------+    +----------------+


                                |
                                v

                    +------------------------+
                    | Embedding Generation   |
                    | Sentence Transformer   |
                    +------------------------+

                                |
                                v

                    +------------------------+
                    | Vector Database        |
                    | ChromaDB               |
                    |                        |
                    | Resume Embeddings      |
                    +------------------------+

                                |
                                |
                    Semantic Similarity Search
                                |
                                v

                    +------------------------+
                    | Candidate Matching     |
                    | Engine                 |
                    +------------------------+

                                |
                                |
              ------------------------------------------
              |                                        |
              v                                        v


+--------------------------+             +--------------------------+
| PostgreSQL Database      |             | AI Report Generator      |
|                          |             |                          |
| Candidate Data           |             | ReportLab PDF            |
| Job Descriptions         |             | Recruiter Report         |
| Match Results            |             |                          |
+--------------------------+             +--------------------------+


                                |
                                v

                    +------------------------+
                    | Recruiter Dashboard    |
                    |                        |
                    | - Candidate Ranking    |
                    | - Match Score          |
                    | - Skill Gap Analysis   |
                    | - AI Recommendation    |
                    | - PDF Download         |
                    +------------------------+

## Key Modules Explanation

1. Resume Processing Layer
- PDF upload handling
- Text extraction
- OCR for scanned resumes
- Candidate information extraction

2. AI Matching Engine
- Creating resume embeddings
- Creating job description embeddings
- Measuring semantic similarity
- Ranking candidates

3. Skill Intelligence Layer
- Extracting required job skills
- Comparing candidate skills
- Identifying missing skills

4. Generative AI Layer
- Candidate suitability analysis
- Strength identification
- Improvement recommendations

5. Recruiter Interface
- Candidate ranking
- Match score visualization
- Skill gap analytics
- Downloadable AI reports

## Installation

Clone repository:

```bash
git clone <repository-url>
cd AI-Resume-Intelligence-System
```

Create virtual environment:

```bash
python -m venv resume_ai_env
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment:
Create .env

Run backend:

```bash
uvicorn backend.app.main:app --reload
```

Run frontend:

```bash
streamlit run frontend/app.py
```