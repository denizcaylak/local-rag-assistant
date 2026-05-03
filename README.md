# Local Wikipedia RAG System

A fully local, privacy-first Retrieval-Augmented Generation (RAG) system. This application answers questions about 20 famous people and 20 famous places by retrieving context from a local Wikipedia database and generating answers using a local language model. 

**Zero external APIs are used.** The entire system (database, embedding, LLM inference, and UI) runs 100% locally on your machine.

---

## 1. Prerequisites (The "Ollama" Thing)

Because this project guarantees strict data privacy, it does not send your data to external companies like OpenAI. Instead, it runs a large language model (LLM) completely locally on your own computer. To do this, we use a tool called **Ollama**.

Ollama is a lightweight application that allows you to easily download, manage, and run powerful AI models locally on your machine.

### Installing and Running Ollama
1. Go to [https://ollama.com/download](https://ollama.com/download) and download the installer for your operating system (Windows/Mac/Linux).
2. Install the application.
3. Open a **new terminal** and download the language model we use in this project (`llama3.2:3b`) by running:
   ```bash
   ollama run llama3.2:3b
   ```
4. It will take a few minutes to download. Once it's done, you will see a `>>>` prompt. You can type `/bye` to exit. 
5. **Important:** The Ollama application must be running in the background of your computer whenever you want to use this RAG system!

---

## 2. How to Install Dependencies

Ensure you have Python 3.8+ installed on your system. 
Open a terminal in the root directory of this project and run:

```bash
pip install -r requirements.txt
```

This will install all necessary Python packages, including `streamlit` for the UI, `chromadb` for the vector database, and `sentence-transformers` for creating text embeddings.

---

## 3. How to Ingest Data (Offline Preparation)

This system uses a strict **two-phase architecture**. Phase 1 prepares the data offline, meaning the system never connects to the internet or scrapes Wikipedia live while you are chatting with it.

If you are running this project from scratch, you must run the data ingestion and vectorization scripts **before** launching the chat interface:

1. **Download Wikipedia Data:**
   Run the ingest script to download articles for the 40 required entities.
   ```bash
   python -m src.ingest
   ```
   *This will save JSON files into the `data/people/` and `data/places/` directories.*

2. **Chunk and Embed Data:**
   Run the chunking script to split the text, embed it using local Sentence Transformers, and save it to the local ChromaDB vector store.
   ```bash
   python -m src.chunk_embed
   ```
   *This will process the JSON files and populate the database in the `data/chroma_db/` directory.*

### Expanding the Database
To add a new Wikipedia page to your system while still respecting the offline-first architecture, use the offline command-line flags rather than the Streamlit interface. For example:

```bash
python -m src.ingest --add_person "Michael Jordan"
python -m src.chunk_embed
```
This safely fetches the article offline and weaves the new embeddings into the local database.

---

## 4. How to Start the Application (Runtime)

Once Ollama is running and the database has been ingested, you can start the Chat interface.

1. Open your terminal in the project directory.
2. Run the Streamlit web application:
   ```bash
   streamlit run app.py
   ```
3. Your browser will automatically open to `http://localhost:8501`, displaying the chat interface.

---

## 5. Example Queries

Here are a few questions you can ask the system in the chat UI to test its retrieval and generation capabilities:

- **Person Query:** "Who is Albert Einstein and what did he win the Nobel Prize for?"
- **Place Query:** "Where is the Eiffel Tower located and when was it built?"
- **Mixed/Comparison Query:** "Compare the achievements of Albert Einstein and Marie Curie."
- **Anti-Hallucination Test:** "Who won the 2024 Super Bowl?" *(The system should securely reply "I don't know" because this fact is not contained within our local Wikipedia database).*

---

## 6. Vector Database Design Choice

For the embedding and storage phase, we implemented **Option B: One vector store with metadata**.

### Why Option B?

1. **Query Flexibility**: When a user asks a comparative question like *"Which is taller, the Eiffel Tower or Big Ben?"*, the system needs to retrieve chunks from multiple entities. Having all embeddings in a single collection allows the vector search to seamlessly compare similarities across all documents simultaneously without having to merge and rerank results from two separate databases.
2. **Metadata Filtering**: We attached a `category` metadata tag (`person` or `place`) to every single chunk during ingestion (see `src/chunk_embed.py`). If a user asks a strictly person-related question (*"Who is Albert Einstein?"*), our custom router dynamically applies a filter (`{"category": "person"}`) to narrow down the search space exclusively to people. This provides the exact same isolation benefits as Option A, but with zero architectural overhead.
3. **Scalability**: A single unified vector store is much easier to maintain. If we ever want to add a third category (like "Events" or "Scientific Discoveries"), we only need to add a new metadata tag rather than provisioning an entirely new vector database collection.
