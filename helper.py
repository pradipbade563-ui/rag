import chromadb
from sentence_transformers import SentenceTransformer
import os
from google import genai

google_api_key = os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=google_api_key)
chroma_client = chromadb.PersistentClient("./chromadb")
collection = chroma_client.get_or_create_collection("user_data")

model = SentenceTransformer("BAAI/bge-base-en-v1.5")

def embedd(chunks):
    embeddings = model.encode(chunks)
    return embeddings


def chunk_data(sentence, chunk_size=600, overlap=50):
    print(sentence)
    words = sentence.split()
    chunks = []

    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = words[start:end]
        chunks.append(" ".join(chunk))
        
        start += chunk_size - overlap 

    return chunks


def add_collection(chunks, embeddings):
    data = collection.add(
        documents=chunks,
        ids= [f"chunk_id_{i}" for i in range(len(chunks))],
        embeddings= embeddings
    )
    return "Documents added successfully"


def search_collection(embedding):
    data = collection.query(
        query_embeddings=embedding,
        n_results=5
    )
    return data['documents'][0]



def generate_answer(data, query):
    print(data, query)
    response = client.models.generate_content(
        model="gemini-2.5-flash", 
        contents= f'''You are an helpful assistant for a Rix chatbot, please generate answer based on the content provided
            in the list. Make sure not to answer anything beyond document,if the document does not contain an answer for that,
            respond with "I can't find the answer for this question, Please ask different question."\n
            
            Below are the related document for the user query:\n
            {data} \n
            
            Below is the user query:\n
            {query}'''
    )

    return response.text