from .rag_service import (
    add_chunks_to_vector_store,
    search_similar_chunks
)

chunks = [
    "The tenant must pay monthly rent to the landlord.",
    "The employee must follow company rules.",
    "The tenant must maintain the rental property."
]

add_chunks_to_vector_store(chunks)

question = "What are the tenant's rent payment responsibilities?"

results = search_similar_chunks(question)

for result in results:
    print(result)