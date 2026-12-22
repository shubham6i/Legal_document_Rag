# Legal Document Intelligence System

An AI-powered application that helps users understand legal PDF documents using Retrieval-Augmented Generation (RAG).

## Features
- Upload legal PDF documents.
- Extract text from PDF files.
- Ask questions about uploaded documents.
- Generate document summaries.
- Extract important legal clauses.
- Maintain chat history.
- User authentication.

## Tech Stack
- Python
- Django
- HTML, CSS
- SQLite / PostgreSQL
- Sentence Transformers
- Groq API
- PyPDF
- Render

## RAG Workflow
PDF Upload → Text Extraction → Chunking → Embeddings → Semantic Search → AI Response

## Run Locally

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Environment Variables

Create a `.env` file:

```env
SECRET_KEY=your_secret_key
DEBUG=True
GROQ_API_KEY=your_groq_api_key
```

## Live Demo

https://legal-document-rag-9qjc.onrender.com

## Disclaimer
This application is for educational and informational purposes only. It does not replace professional legal advice.

## Author
**Shubham S Vernekar**

GitHub: https://github.com/shubham6i
