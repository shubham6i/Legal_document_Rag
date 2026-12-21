
from .embedding import model

from .llm_service import (
    generate_answer,
    summarize_document,
    extract_important_clauses
)

from .models import DocumentChunk

import numpy as np


# ---------------- SEARCH SIMILAR CHUNKS ----------------

def search_similar_chunks(
    question,
    document,
    top_k=3,
    threshold=0.35
):

    chunks = DocumentChunk.objects.filter(
        document=document
    ).order_by('page_number', 'chunk_index')

    if not chunks.exists():
        return []

    chunk_texts = [
        chunk.text for chunk in chunks
    ]

    document_embeddings = model.encode(
        chunk_texts,
        convert_to_numpy=True
    )

    query_embedding = model.encode(
        [question],
        convert_to_numpy=True
    )[0]

    document_embeddings = document_embeddings / (
        np.linalg.norm(
            document_embeddings,
            axis=1,
            keepdims=True
        ) + 1e-10
    )

    query_embedding = query_embedding / (
        np.linalg.norm(query_embedding) + 1e-10
    )

    similarities = np.dot(
        document_embeddings,
        query_embedding
    )

    relevant_indices = [
        index
        for index, score in enumerate(similarities)
        if score >= threshold
    ]

    if not relevant_indices:
        return []

    relevant_indices.sort(
        key=lambda index: similarities[index],
        reverse=True
    )

    top_indices = relevant_indices[:top_k]

    return [
        chunk_texts[index]
        for index in top_indices
    ]


# ---------------- ASK QUESTION ----------------

def ask_question(question, document):

    relevant_chunks = search_similar_chunks(
        question,
        document
    )

    if not relevant_chunks:
        return (
            "I could not find relevant information "
            "in the selected document."
        )

    context = "\n\n".join(relevant_chunks)

    answer = generate_answer(
        question,
        context
    )

    return answer


# ---------------- DOCUMENT SUMMARY ----------------

def get_document_summary(document):

    chunks = DocumentChunk.objects.filter(
        document=document
    ).order_by('page_number', 'chunk_index')

    context = "\n\n".join(
        chunk.text for chunk in chunks
    )

    if not context.strip():
        return "No extracted text found in this document."

    return summarize_document(context)


# ---------------- IMPORTANT CLAUSES ----------------

def get_important_clauses(document):

    chunks = DocumentChunk.objects.filter(
        document=document
    ).order_by('page_number', 'chunk_index')

    context = "\n\n".join(
        chunk.text for chunk in chunks
    )

    if not context.strip():
        return []

    clauses = extract_important_clauses(context)

    if not isinstance(clauses, list):
        return []

    return clauses
