import ollama
from src.config import LLM_MODEL

def generate_answer(query: str, context_chunks: list, chat_history: list = None) -> str:
    """
    Generates an answer using the local Ollama model based STRICTLY on the context, but with conversational memory.
    """
    # Build context string
    context_text = ""
    for i, chunk in enumerate(context_chunks):
        context_text += f"--- Source {i+1} ({chunk['title']}) ---\n{chunk['content']}\n\n"
        
    system_prompt = f"""
You are a highly capable AI assistant in an ongoing conversation.
Your goal is to answer the user's questions accurately based ONLY on the provided CONTEXT and the previous conversation history.
You are fully allowed and expected to logically compare facts found in the CONTEXT with facts discussed previously in the conversation history.
If you cannot find the necessary information in either the CONTEXT or the history to answer the question, simply say "I don't know."
IMPORTANT: Provide a direct, confident answer. Do not explain your thought process. Do not state what information is missing from the context before providing the answer. Just answer the question directly.

CONTEXT:
{context_text}
"""

    messages = [{"role": "system", "content": system_prompt}]
    
    if chat_history:
        for msg in chat_history:
            # only append role and content
            if msg['role'] in ['user', 'assistant']:
                messages.append({"role": msg['role'], "content": msg['content']})
                
    messages.append({"role": "user", "content": query})

    response = ollama.chat(
        model=LLM_MODEL,
        messages=messages,
        options={
            "temperature": 0.0 # Reduce hallucination
        },
        stream=True
    )
    
    for chunk in response:
        yield chunk['message']['content']
