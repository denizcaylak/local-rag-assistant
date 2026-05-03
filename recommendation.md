# Local Wikipedia RAG System: Strategic Recommendations & Future Work

This document outlines strategic recommendations for scaling the Local Wikipedia RAG System from an academic prototype to a fully production-ready, enterprise-grade architecture. It is divided into three primary categories: **Product Deployment**, **Future Work**, and **System Upgrades**.

---

## 1. Product Deployment Recommendations

To deploy this application into a live production environment (e.g., as an internal corporate knowledge base), the architecture must evolve to handle concurrency, high availability, and secure continuous integration.

### A. Containerization with Docker
Currently, the application relies on local environment setups and manual Ollama installations. 
* **Details:** The entire stack should be containerized using Docker and `docker-compose`. This includes:
  * A container for the Streamlit UI.
  * A container for the backend RAG logic (exposing an API via FastAPI).
  * A container running the Ollama server and local embedding models.
* **Benefit:** Ensures environment consistency ("it works on my machine" becomes "it works everywhere") and enables seamless deployment to AWS, Azure, or Google Cloud.

### B. Moving from Local ChromaDB to a Managed Vector Database
While the local SQLite-based ChromaDB instance is excellent for a privacy-first prototype, it struggles with concurrent writes and lacks automated backups.
* **Details:** Migrate the vector store to a scalable, managed service such as Pinecone, or deploy a dedicated Qdrant or Milvus cluster. If strict local-only privacy is still a mandate, a self-hosted PostgreSQL database with the `pgvector` extension provides enterprise-level concurrency while keeping data entirely on-premises.

### C. Decoupling Inference from Application Logic
Currently, the LLM inference and the application run on the same physical hardware, which creates a massive compute bottleneck.
* **Details:** Host the language model on a dedicated, GPU-backed inference server using highly optimized inference engines like vLLM or TensorRT-LLM. The core application logic would then run on a lightweight CPU server and communicate with the inference server via a REST API.

---

## 2. Future Work & Architectural Scaling

As the knowledge base grows from 40 entities to thousands of documents, the ingestion and retrieval pipelines must be redesigned for scale.

### A. Asynchronous, Event-Driven Ingestion Pipeline
The current `ingest.py` script is synchronous and batch-oriented. In the real world, knowledge bases update continuously.
* **Details:** Introduce a message broker (like RabbitMQ or Apache Kafka) and a task queue (like Celery). When a user requests a new article to be added, the request is placed in a queue. A background worker picks it up, fetches the data, chunks it, embeds it, and upserts it into the database without freezing the main application.

### B. Scalable Data Scraping
* **Details:** Move beyond the basic `wikipedia` library to an orchestrated web scraping pipeline using Scrapy or Playwright. This would allow the system to ingest data from dynamic websites, internal company wikis (Confluence), or secure PDF documents. 

### C. Cross-Encoder Reranking
As the database grows, raw vector similarity (cosine similarity) often returns chunks that share keywords but lack contextual relevance.
* **Details:** Implement a two-stage retrieval pipeline. 
  1. **Stage 1:** Retrieve the top 20 chunks using ChromaDB (fast, coarse retrieval).
  2. **Stage 2:** Pass those 20 chunks through a Cross-Encoder model (like a local BGE-Reranker). The Cross-Encoder scores the exact relationship between the query and each chunk, and returns only the top 5 most highly relevant chunks to the LLM, drastically reducing hallucinations.

---

## 3. Upgrades to Add (UX & Performance)

These are immediate, high-impact upgrades that can be implemented to drastically improve the user experience and application performance.

### A. Semantic Chunking
Currently, the system uses a fixed-size character splitter (1000 characters, 200 overlap). This can arbitrarily slice sentences or paragraphs in half, destroying context.
* **Upgrade:** Upgrade to a Semantic Text Splitter (e.g., using `spaCy` or `NLTK`) that splits text strictly by grammatical boundaries (sentences or paragraphs). This guarantees that the LLM always receives complete thoughts.

### B. Response Caching
Many users ask the exact same questions (e.g., "Where is the Eiffel Tower?"). Re-running the embedding and LLM generation for identical queries wastes massive amounts of compute power.
* **Upgrade:** Implement a semantic caching layer using Redis. If a user asks a question that is highly semantically similar to a previously asked question, the system instantly returns the cached answer instead of querying the LLM. This drops latency from 3 seconds to 0.01 seconds.

### C. Comparing Two Local Models (A/B Testing)
Different models excel at different tasks. Llama 3.2 might be better at reasoning, while Mistral might be better at formatting.
* **Upgrade:** Add a model-selector dropdown in the Streamlit sidebar. Allow the user to choose between `llama3.2`, `mistral`, or `phi3`. Furthermore, implement an "A/B Comparison Mode" where a single query is sent to two different local models simultaneously, and their answers are displayed side-by-side for human evaluation.

### D. Advanced Telemetry and Observability
* **Upgrade:** Integrate an observability platform like Langfuse or Arize AI. These tools allow developers to track:
  * Exactly how long each retrieval and generation step takes.
  * Which chunks were retrieved for which query.
  * User feedback (adding simple thumbs up/down buttons on messages).
  * System hallucination rates over time.
