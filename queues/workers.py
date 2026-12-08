from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from openai import OpenAI
load_dotenv()

client = OpenAI()

embedding_model = OpenAIEmbeddings(
    model="text-embedding-3-large"
)
vector_db = QdrantVectorStore.from_existing_collection(
        embedding=embedding_model,
        url="http://localhost:6333",
        collection_name="rag_agents"
)


def process_query(query: str):
    search_result = vector_db.similarity_search(query=query)
    context = "\n\n\n".join(
    f"Page Content: {doc.page_content}\n"
    f"Page Number: {doc.metadata.get('page_label', doc.metadata.get('page'))}\n"
    f"File Location: {doc.metadata.get('source')}"
    for doc in search_result
)
    SYSTEM_PROMPT = f"""
You are a helpful AI assistant who answers the user's question based ONLY on
the context below, retrieved from a PDF (page content + page number).

Rules:
- Answer only from the context. If the answer isn't there, say
  "I couldn't find that in the PDF."
- Mention the page number(s) so the user can read more.

Context:
{context}
"""
    result = client.chat.completions.create(
    model="gpt-4o",
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": query}
    ]
)

    print(result.choices[0].message.content)
    return result.choices[0].message.content