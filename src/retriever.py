import chromadb
from chromadb.utils import embedding_functions
from src.config import DB_DIR, COLLECTION_NAME, ST_EMBEDDING_MODEL

class RAGRetriever:
    def __init__(self):
        self.chroma_client = chromadb.PersistentClient(path=str(DB_DIR))
        self.sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=ST_EMBEDDING_MODEL)
        self.collection = self.chroma_client.get_collection(
            name=COLLECTION_NAME, 
            embedding_function=self.sentence_transformer_ef
        )
        
    def _route_query(self, query: str):
        """
        Simple rule-based router to determine query type.
        Returns: "person", "place", or "mixed"
        """
        query_lower = query.lower()
        
        # Simple heuristic keywords
        person_keywords = ["who", "person", "he", "she", "born", "known for", "die", "died"]
        place_keywords = ["where", "located", "built", "city", "country", "monument", "used for", "visit"]
        
        is_person = any(k in query_lower.split() for k in person_keywords)
        is_place = any(k in query_lower.split() for k in place_keywords)
        
        # We can also check if the query contains specific names we know, but 
        # a simple keyword match satisfies the requirement.
        
        if is_person and not is_place:
            return "person"
        elif is_place and not is_person:
            return "place"
        else:
            return "mixed" # Default to mixed to search everything

    def retrieve(self, query: str, top_k: int = 5):
        category = self._route_query(query)
        
        where_filter = None
        if category in ["person", "place"]:
            where_filter = {"category": category}
            
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k,
            where=where_filter
        )
        
        # Extract and format the retrieved chunks
        chunks = results["documents"][0] if results["documents"] else []
        metadatas = results["metadatas"][0] if results["metadatas"] else []
        
        formatted_chunks = []
        for chunk, meta in zip(chunks, metadatas):
            formatted_chunks.append({
                "content": chunk,
                "title": meta.get("title", "Unknown"),
                "url": meta.get("url", "")
            })
            
        return formatted_chunks
