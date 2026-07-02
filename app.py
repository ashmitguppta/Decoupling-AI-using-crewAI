import streamlit as st
import os
import random
from tools import WORKSPACE_FILE
from agents import run_code_assistant
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

# --- GATEWAY ROUTER ---
def gateway_router(user_input: str, history: str) -> str:
    """A fast, lightweight LLM call to decide if we need the Crew or just a chat."""
    # Using a fast/cheap model for the router
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3) 
    
    system_prompt = """
    You are the front-desk routing assistant for an AI Code Auditing tool.
    Your job is to read the user's message and decide if they need the engineering team.
    
    RULES:
    1. If the user asks to analyze, clean, refactor, review, check security, or explain code, reply EXACTLY with the word: RUN_CREW
    2. If the user is just saying "Hi", asking how you work, or making casual conversation, reply normally as a polite, helpful AI assistant. DO NOT say RUN_CREW.
    """
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Previous Conversation:\n{history}\n\nUser's new message: {user_input}")
    ]
    
    response = llm.invoke(messages)
    return response.content.strip()

# --- UI CONFIGURATION ---
st.set_page_config(page_title="AI Code Auditor", layout="wide", page_icon="⚙️")

# --- DYNAMIC FACTS LIST ---
FUN_FACTS = [
    "Did you know? The first computer bug was an actual moth found in a relay in 1947.",
    "Parallel processing allows agents to analyze security and readability at the exact same time.",
    "Clean code reads like well-written prose. - Robert C. Martin",
    "Code is read much more often than it is written. Make it readable!",
    "Python was named after the British comedy group Monty Python, not the snake."
]

# --- SESSION STATE INITIALIZATION ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_fact" not in st.session_state:
    st.session_state.current_fact = random.choice(FUN_FACTS)

# --- SIDEBAR: FACTS & UTILITIES ---
with st.sidebar:
    st.title("🛠️ Project Hub")
    
    st.info(f"**💡 Fact of the moment:**\n\n{st.session_state.current_fact}")
    if st.button("🔄 Give me another fact"):
        st.session_state.current_fact = random.choice(FUN_FACTS)
        st.rerun()
    
    st.divider()
    
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# --- MAIN APP UI ---
st.title("🤖 Multi-Agent Code Auditor")
st.markdown("Upload a Python file and ask the agents to **clean**, **explain**, or **analyze** it.")

# --- FILE UPLOAD LOGIC ---
uploaded_file = st.file_uploader("Upload your file (.py)", type=["py"])

if uploaded_file is not None:
    code_content = uploaded_file.read().decode("utf-8")
    
    with open(WORKSPACE_FILE, "w", encoding="utf-8") as f:
        f.write(code_content)
        
    st.success(f"File `{uploaded_file.name}` loaded into Agent Workspace!")
    
    with st.expander("👀 Peek at Uploaded Code"):
        st.code(code_content, language='python')
else:
    if os.path.exists(WORKSPACE_FILE):
        os.remove(WORKSPACE_FILE)
    st.warning("Please upload a file to begin.")

# --- CHAT INTERFACE ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Input
if prompt := st.chat_input("E.g., 'Analyze the code', 'Clean it up', or just say 'Hi'"):
    
    # 1. Add user message to UI
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Get Agent Response
    with st.chat_message("assistant"):
        
        # Build history string for memory
        history_string = "Previous Chat Context:\n"
        for msg in st.session_state.messages[-5:-1]: 
            history_string += f"- {msg['role'].capitalize()}: {msg['content'][:200]}...\n"
            
        # STEP A: Ask the Gateway what to do
        with st.spinner("Thinking..."):
            decision = gateway_router(prompt, history_string)
            
        # STEP B: Execute based on decision
        if decision == "RUN_CREW":
            if not os.path.exists(WORKSPACE_FILE):
                response = "Abe file to daal"
                st.error(response)
            else:
                with st.spinner("Ha rukja soch rha hu..."):
                    full_context_prompt = f"{history_string}\n\nUser's Current Request: {prompt}"
                    response = run_code_assistant(full_context_prompt)
                    
                st.markdown(response)
                
                st.download_button(
                    label="📥 Download Output",
                    data=response,
                    file_name="agent_output.md",
                    mime="text/markdown"
                )
        else:
            # It's just a conversational chat!
            response = decision
            st.markdown(response)
            
    # 3. Save assistant message to history
    st.session_state.messages.append({"role": "assistant", "content": response})
    
    # Rotate fact
    st.session_state.current_fact = random.choice(FUN_FACTS)