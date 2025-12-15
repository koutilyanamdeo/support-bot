import sys
import chromadb
from chromadb.utils import embedding_functions
from openai import OpenAI

# REPLACE 'YOUR_OPENAI_KEY' BELOW
API_KEY = "YOUR_OPENAI_API_KEY"

client_ai = OpenAI(api_key=API_KEY)
client_db = chromadb.PersistentClient(path="./chroma_db")
openai_ef = embedding_functions.OpenAIEmbeddingFunction(
                api_key=API_KEY,
                model_name="text-embedding-3-small"
            )
collection = client_db.get_collection(name="support_docs", embedding_function=openai_ef)

def generate_answer(question):
    # 1. RETRIEVE
    results = collection.query(
        query_texts=[question],
        n_results=3
    )
    
    if not results['documents'][0]:
        return "I couldn't find any relevant information in the database."

    context_text = "\n\n".join(results['documents'][0])
    
    # 2. GENERATE (RAG)
    prompt = f"""
    You are a helpful support bot. Answer the question ONLY based on the context below.
    If the answer is not in the context, say "I don't know."
    
    Context:
    {context_text}
    
    Question: {question}
    """
    
    response = client_ai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )
    
    return response.choices[0].message.content

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # sys.argv[1] is the question passed from Node.js
        user_query = sys.argv[1]
        print(generate_answer(user_query))
    else:
        print("Error: No question provided.")