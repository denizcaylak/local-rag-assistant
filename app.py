import streamlit as st
import time
from src.retriever import RAGRetriever
from src.generator import generate_answer
from src.config import PEOPLE_DATA_DIR, PLACES_DATA_DIR

# Setup page config
st.set_page_config(page_title="Local Wikipedia RAG", page_icon="📚", layout="centered")

st.title("📚 Local Wikipedia RAG System")
st.markdown("Ask questions about famous people or places. All computations are run locally without external APIs.")

# Initialize the retriever only once
@st.cache_resource
def get_retriever():
    return RAGRetriever()

try:
    retriever = get_retriever()
except Exception as e:
    st.error(f"Error initializing database: {e}")
    st.stop()

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar for reset
with st.sidebar:
    st.header("Settings")
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# Create navigation for the UI
page = st.sidebar.radio("Navigation", ["💬 Chat", "🧠 Database Memory"])

if page == "🧠 Database Memory":
    st.header("Available Knowledge Base")
    st.markdown("The system currently holds offline Wikipedia data for the following entities:")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("👤 People")
        if PEOPLE_DATA_DIR.exists():
            people_files = [f.stem.replace('_', ' ') for f in PEOPLE_DATA_DIR.glob("*.json")]
            if people_files:
                for p in sorted(people_files):
                    st.markdown(f"- {p}")
            else:
                st.write("No people data found.")
        else:
            st.write("Directory not found.")
            
    with col2:
        st.subheader("🌍 Places")
        if PLACES_DATA_DIR.exists():
            places_files = [f.stem.replace('_', ' ') for f in PLACES_DATA_DIR.glob("*.json")]
            if places_files:
                for p in sorted(places_files):
                    st.markdown(f"- {p}")
            else:
                st.write("No places data found.")
        else:
            st.write("Directory not found.")

elif page == "💬 Chat":
    # Display chat messages from history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "latency" in message:
                st.caption(f"⏱️ Generated in {message['latency']:.2f} seconds")
            if "sources" in message and message["sources"]:
                with st.expander("View Retrieved Sources"):
                    for i, source in enumerate(message["sources"]):
                        st.markdown(f"**Source {i+1}: {source['title']}**")
                        st.caption(f"{source['content'][:400]}...")

    # React to user input
    if prompt := st.chat_input("Ask a question..."):
        # Display user message in chat message container
        st.chat_message("user").markdown(prompt)
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Assistant response
        with st.chat_message("assistant"):
            with st.spinner("Retrieving context and thinking..."):
                try:
                    start_time = time.time()
                    # 1. Retrieve Context
                    context_chunks = retriever.retrieve(prompt, top_k=5)
                    
                    # 2. Generate Answer
                    # Pass chat history (excluding the current prompt just appended)
                    chat_history = st.session_state.messages[:-1]
                    if not context_chunks and not chat_history:
                        answer = "I don't know. (No relevant context found in local database)."
                        st.markdown(answer)
                    else:
                        # Stream the response back to the UI
                        stream = generate_answer(prompt, context_chunks, chat_history)
                        answer = st.write_stream(stream)
                    
                    end_time = time.time()
                    latency = end_time - start_time
                    st.caption(f"⏱️ Generated in {latency:.2f} seconds")

                    # Display sources
                    if context_chunks:
                        with st.expander("View Retrieved Sources"):
                            for i, source in enumerate(context_chunks):
                                st.markdown(f"**Source {i+1}: {source['title']}**")
                                st.caption(f"{source['content'][:400]}...")
                                
                    # Add assistant response to chat history
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": answer,
                        "sources": context_chunks,
                        "latency": latency
                    })
                except Exception as e:
                    st.error(f"An error occurred communicating with the local model: {e}. Is Ollama running?")
