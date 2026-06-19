import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage

CONFIG ={'configurable': {'thread_id': {'thread-1'}}}
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []
    

for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])
        

user_input = st.chat_input(placeholder='Type Here')

if user_input:
    
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)
    
    
    def response_generator():
        for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]}, 
                config={'configurable': {"thread_id": 'thread-1' }},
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