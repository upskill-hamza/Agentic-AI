import streamlit as st
from langgraph_backend import chatbot, retrieve_all_threads
from langchain_core.messages import HumanMessage, AIMessage
import uuid


# *********************** Utility functions ***********************************
def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversations(thread_id):
    state = chatbot.get_state(
        config={'configurable': {'thread_id': thread_id}}
    )

    return state.values.get("messages", [])



# ************************** Session Setup *******************************
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()
 
add_thread(st.session_state['thread_id'])
 
 
    
st.sidebar.title('LangGraph Chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('My Conversations')

for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        
        messages = load_conversations(thread_id)

        temp_messages = []
        
        for msg in messages:
            if isinstance(msg, HumanMessage):
                role = 'user'
                content= msg.content
                
            elif isinstance(msg, AIMessage):
                role='ai'
                
                if isinstance(msg.content, str):
                    content = msg.content

                elif isinstance(msg.content, list):
                    content = "".join(
                        block.get("text", "")
                        for block in msg.content
                        if isinstance(block, dict) and block.get("type") == "text"
                    )

                else:
                    content = str(msg.content)
                
            temp_messages.append({'role': role, 'content': content})

        st.session_state['message_history'] = temp_messages

# ************************** Main UI *******************************

# loading the conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.markdown(message['content'])
        

user_input = st.chat_input(placeholder='Type Here')

if user_input:
    
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)
        
    CONFIG= {
           
        "configurable" : {"thread_id" : st.session_state["thread_id"]},
        "metadata": {
            "thread_id": st.session_state["thread_id"]
        },
        "run_name": "chat_turn"
    }
    
    def response_generator():
        for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]}, 
                config=CONFIG,
                stream_mode='messages' 
            ):
                if isinstance(message_chunk.content, list):
                    for block in message_chunk.content:
                        if block.get("type") == "text":
                            yield block.get("text", "")

    with st.chat_message("ai"):
        ai_message = st.write_stream(response_generator())

    st.session_state["message_history"].append(
        {"role": "ai", "content": ai_message}
    )