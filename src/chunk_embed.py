import json
import chromadb
from pathlib import Path
from chromadb.utils import embedding_functions
from src.config import PEOPLE_DATA_DIR, PLACES_DATA_DIR, DB_DIR, COLLECTION_NAME, CHUNK_SIZE, CHUNK_OVERLAP, ST_EMBEDDING_MODEL

def text_splitter(text, chunk_size, chunk_overlap):
    """
    A custom chunker that splits text into chunks of `chunk_size` characters
    with `chunk_overlap` overlap, adhering to the constraint of avoiding LangChain.
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - chunk_overlap
    return chunks

def main():
    # Initialize ChromaDB client
    chroma_client = chromadb.PersistentClient(path=str(DB_DIR))
    
    # Use Sentence Transformers for local embeddings
    sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=ST_EMBEDDING_MODEL)
    
    # Create or get collection (Option B: Single Vector Store)
    collection = chroma_client.get_or_create_collection(
        name=COLLECTION_NAME, 
        embedding_function=sentence_transformer_ef
    )
    
    # Process files
    raw_files = list(PEOPLE_DATA_DIR.glob("*.json")) + list(PLACES_DATA_DIR.glob("*.json"))
    print(f"Found {len(raw_files)} documents to process.")
    
    # Fetch existing IDs to prevent re-embedding everything
    existing_data = collection.get(include=[])
    existing_ids = set(existing_data['ids']) if existing_data else set()

    total_chunks_added = 0
    
    for file_path in raw_files:
        with open(file_path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                print(f"Failed to parse JSON for {file_path}")
                continue
            
        title = data.get("title", "")
        category = data.get("category", "")
        content = data.get("content", "")
        url = data.get("url", "")
        
        # Skip if this article has already been embedded
        if f"{title.replace(' ', '_')}_chunk_0" in existing_ids:
            print(f"Skipping {title}, already embedded.")
            continue
        
        chunks = text_splitter(content, CHUNK_SIZE, CHUNK_OVERLAP)
        
        docs = []
        metadatas = []
        ids = []
        
        for i, chunk in enumerate(chunks):
            docs.append(chunk)
            metadatas.append({
                "title": title,
                "category": category,
                "url": url,
                "chunk_index": i
            })
            ids.append(f"{title.replace(' ', '_')}_chunk_{i}")
        
        if docs:
            # Upsert automatically handles adding or updating existing chunks
            collection.upsert(
                documents=docs,
                metadatas=metadatas,
                ids=ids
            )
            total_chunks_added += len(docs)
            print(f"Added {len(docs)} chunks for {title}")
            
    print(f"Embedding and storage complete. Total chunks in Vector DB: {total_chunks_added}")

if __name__ == "__main__":
    main()
