
import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL_NAME = "openai/gpt-oss-120b"


# ---------------- GENERATE ANSWER ----------------

def generate_answer(question, context):

    prompt = f"""
Answer the user's question using only the provided legal document context.

If the answer is not available in the context, clearly say that
the information was not found in the document.

Do not invent legal information.
Explain the answer in simple English.
Mention that the response is for information only, not legal advice.

DOCUMENT CONTEXT:
{context}

QUESTION:
{question}
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": "You are a legal document assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content.strip()


# ---------------- SUMMARIZE DOCUMENT ----------------

def summarize_document(context):

    prompt = f"""
Summarize the following legal document in simple English.

Include:
1. Purpose of the document
2. Important parties
3. Main terms and conditions
4. Important dates and amounts
5. Key responsibilities

Do not invent information.

LEGAL DOCUMENT:
{context}
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": "You are a legal document summarization assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content.strip()


# ---------------- EXTRACT IMPORTANT CLAUSES ----------------

def extract_important_clauses(context):

    prompt = f"""
You are a legal document analysis assistant.

Analyze the following legal document and identify its important clauses.

Return ONLY valid JSON.
Do not use Markdown.
Do not add explanations outside the JSON.

Use this exact structure:

{{
    "clauses": [
        {{
            "name": "Termination Clause",
            "status": "Present",
            "explanation": "Explain the clause in simple English.",
            "original_text": "Quote the relevant text from the document."
        }},
        {{
            "name": "Confidentiality Clause",
            "status": "Not Present",
            "explanation": "This clause is not included in the document.",
            "original_text": ""
        }}
    ]
}}

Instructions:
1. Include only important legal clause categories.
2. Do not invent information.
3. Use the actual document text for original_text.
4. If a clause is absent, mark its status as Not Present.
5. Keep explanations simple and clear.

LEGAL DOCUMENT:
{context}
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": "You are a legal document analysis assistant. Return valid JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    result = response.choices[0].message.content.strip()

    if result.startswith("```"):
        result = result.replace("```json", "")
        result = result.replace("```", "").strip()

    try:
        data = json.loads(result)
        return data.get("clauses", [])

    except json.JSONDecodeError:
        return []
