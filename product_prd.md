# Product Requirements Document (PRD): Local Wikipedia RAG

## 1. Core Goal
The objective is to build a complete, end-to-end Retrieval-Augmented Generation (RAG) AI application that answers user questions about famous people and places. The defining characteristic of this project is strict data privacy and local execution: the entire system—including the language model, embedding generation, database, and retrieval logic—must run entirely on a local machine (localhost) without relying on any external APIs.

## 2. Target Audience
- **Academic Evaluators:** Professors or teaching assistants grading the project based on strict constraints (local execution, no external APIs, custom core logic).
- **End-Users:** Users seeking a highly private, reliable question-answering tool that operates offline and grounds its answers strictly in provided factual data.

## 3. System Architecture & Technology Stack
The application will follow a modular, fully local architecture. To meet project constraints, we will build language-native functionality and avoid heavy wrappers like LangChain for the core pipeline.
- **Language:** Python
- **Local Model Provider:** Ollama (Models: `llama3.2:3b`, `phi3`, or `mistral`)
- **Embedding Model:** `nomic-embed-text` (via Ollama) or `sentence-transformers`
- **Vector Database:** ChromaDB
- **Relational Database:** SQLite (Utilized natively by ChromaDB)
- **User Interface:** Streamlit (Chat-style web interface)

## 4. Architectural Phase Breakdown

The architecture strictly separates data preparation from the runtime application to guarantee offline execution during user interaction.

### Phase 1: Offline Data Pipeline (Preparation Phase)
This pipeline (`ingest.py` and `chunk_embed.py`) executes entirely offline and beforehand. It populates the database long before the chat interface is launched.

#### 4.1. Ingest
- **Mechanism:** A standalone script connects to Wikipedia once to scrape the plain text.
- **Scope:** At least 20 famous people and 20 famous places.
- **Storage:** Saves the raw text locally.

#### 4.2. Chunk
- **Mechanism:** Splits the raw text into chunks of 1000 characters with a 200-character overlap.

#### 4.3. Embed and Store
- **Mechanism:** Generates numerical embeddings locally (e.g., via Sentence Transformers) and saves them into a local ChromaDB.
- **Storage Strategy:** **Option B: Single Vector Store with Metadata.**
- **Justification for Option B:** A single ChromaDB collection with robust metadata (e.g., `{"category": "person"}`) drastically simplifies architecture and natively supports "mixed" queries (e.g., comparing a person and a place) by applying dynamic filters on the fly.

### Phase 2: Online RAG Pipeline (Runtime Phase)
When the Streamlit application is running and a user asks a question, the system **MUST NOT** connect to the internet or scrape Wikipedia live. All operations occur strictly locally via the pre-populated database.

#### 4.4. Retrieve
- **Mechanism:** The system embeds the user's query locally and analyzes it using a lightweight Router to determine the target ("person", "place", or "both/unknown").
- **Execution:** The system searches the pre-populated local Chroma database using metadata filters to fetch the top-K relevant chunks.

#### 4.5. Generate
- **Mechanism:** The retrieved text chunks and query are passed to the local Ollama LLM in a strict prompt.
- **Execution:** The local LLM generates a response based *only* on the context.
- **Constraints:** The prompt explicitly forces the model to output "I don't know" if the answer is missing, preventing hallucination.

## 5. Chat Interface
- **Mechanism:** A Streamlit-based web application providing a conversational interface.
- **Features:** 
  - Input box for queries.
  - Chat history and session memory.
  - Expander/toggle to view retrieved context chunks (citations).
  - "Clear/Reset" button to wipe the current chat session.
