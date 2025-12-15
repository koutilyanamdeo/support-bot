import os
import requests
from bs4 import BeautifulSoup
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

# Access the variable
my_api_key = os.getenv("API_KEY")
# 1. SETUP DATABASE
# This saves the database to a folder named 'chroma_db' inside your project
client = chromadb.PersistentClient(path="./chroma_db")

# Use OpenAI embeddings 
# REPLACE 'YOUR_OPENAI_KEY' WITH YOUR ACTUAL KEY
openai_ef = embedding_functions.OpenAIEmbeddingFunction(
                api_key=my_api_key,
                model_name="text-embedding-3-small"
            )

collection = client.get_or_create_collection(
    name="support_docs", 
    embedding_function=openai_ef
)

# 2. CRAWL & CLEAN
def scrape_page(url):
    print(f"Crawling {url}...")
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
        if response.status_code != 200:
            print(f"Failed to retrieve page: {response.status_code}")
            return ""
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Grab text from paragraphs
        text_elements = [p.get_text() for p in soup.find_all('p')]
        clean_text = " ".join(text_elements)
        return clean_text
    except Exception as e:
        print(f"Error scraping: {e}")
        return ""

# 3. CHUNK
def chunk_text(text, chunk_size=500):
    if not text: return []
    return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]

# MAIN PROCESS
if __name__ == "__main__":
    # Example URL (You can change this)
    target_url = "https://example.com/privacy-policy" 
    
    raw_text = scrape_page(target_url)
    
    if raw_text:
        chunks = chunk_text(raw_text)
        print(f"Generated {len(chunks)} chunks. Storing in Vector DB...")
        
        # 4. STORE EMBEDDINGS
        collection.add(
            documents=chunks,
            ids=[f"id_{i}" for i in range(len(chunks))]
        )
        print("Ingestion complete! Database ready.")
    else:
        print("No text found.")